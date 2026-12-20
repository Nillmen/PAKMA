"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  fneuelemente.pas: bskala -> mskalaclick
  pakconst.pas    : zSkala (id 18) -> TSkala-Komponente
Thang chia độ (ruler) có vạch chia + số đọc, tuỳ chọn hiển thị KIM CHỈ vị trí
theo giá trị 'value' trong model (dùng ghép với đồng hồ kim / dụng cụ đo).
Kéo cạnh để thay đổi độ dài thang; xoay 360 độ để dựng thang đứng.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPainterPath, QColor, QPen, QFont

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_SCALE, SCALE_DEFAULT_WIDTH, SCALE_DEFAULT_HEIGHT,
    SCALE_MIN, SCALE_MAX, SCALE_TICKS,
    SCALE_COLOR_LINE, SCALE_COLOR_TICK, SCALE_COLOR_TEXT, SCALE_COLOR_POINTER,
    SCALE_LINE_WIDTH, SCALE_FONT_SIZE, SHAPE_FONT_FAMILY,
    ATTR_SCALE_MIN, ATTR_SCALE_MAX, ATTR_SCALE_TICKS, ATTR_SCALE_VERTICAL,
    ATTR_SCALE_VALUE, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_COLOR, ATTR_CLASS, ATTR_DASHES,
    ATTR_SCALE_REFERENCE, ATTR_SCALE_REF_POINT, ATTR_SCALE_SHOW_NAME, ATTR_SCALE_SPACING,
    ATTR_SCALE_AUTO_DIVISION, ATTR_SCALE_UNIT, ATTR_SCALE_UNIT_POS,
    ATTR_SCALE_KEEP_ZERO, ATTR_SCALE_EXTRA_DIV,
    SCALE_REF_POINT_START, SCALE_REF_POINT_END,
    SCALE_UNIT_POS_ABOVE_LEFT, SCALE_MIN_TICK_DISTANCE,
    ATTR_COORDSYS,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN, POINT_MARKER_MARGIN,
)
from util.dash_utils import parse_dash_pattern
from util.math_util import format_number
from util.shape_style import border_width
from util import scale_ticks
from util.text_scale import scaled_font_size


class ScaleWidget(Widget):
    """
    Thang chia độ (Ánh xạ TSkala của PAKMA Delphi: zSkala).

    Thuộc tính model:
      color / bordercolor : màu đường thang / màu vạch chia
      scalemin / scalemax : giá trị 2 đầu thang (mặc định 0 .. 10)
      scaleticks          : số khoảng chia (mặc định 10)
      scalevertical       : 1 = thang đứng (trục y), 0/thiếu = thang ngang (trục x)
      value               : nếu có, vẽ kim chỉ tại vị trí tương ứng
      scalereference      : tên phần tử tham chiếu -> 2 đầu thang lấy theo hệ toạ độ
      scaleshowname       : 1 = vẽ tên phần tử tham chiếu cạnh thang
      scalespacing        : bước chia theo đơn vị giá trị (0 = tự động)
      scaleautodivision   : 1 = luôn tự động chọn bước chia đẹp
      scaleunit           : đơn vị hiển thị (V, A, ...)
      scaleunitpos        : "above_left" / "under_right"
      scalekeepzero       : 1 = luôn kéo dải giá trị cho chứa 0
      scaleextradiv       : 1 = vẽ thêm một khoảng chia mỗi đầu
    """
    PREFIX = SHAPE_PREFIX_SCALE
    # P1/P2 (adapter bbox): 2 góc hộp bao — như rect/oval.
    supports_point_binding = True
    min_resize_width = 40.0
    max_depth_horizontal = 80.0
    max_depth_vertical = 100.0

    @property
    def min_resize_height(self) -> float:
        return 40.0 if self.is_vertical() else 24.0

    @property
    def max_resize_width(self) -> Optional[float]:
        return self.max_depth_vertical if self.is_vertical() else None

    @property
    def max_resize_height(self) -> Optional[float]:
        return None if self.is_vertical() else self.max_depth_horizontal

    def __init__(self, name: str = f"{SHAPE_PREFIX_SCALE}1", parent=None,
                 width: float = SCALE_DEFAULT_WIDTH, height: float = SCALE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = False
        self.line_color = QColor(SCALE_COLOR_LINE)
        self.tick_color = QColor(SCALE_COLOR_TICK)
        self.border_color = QColor(SCALE_COLOR_TICK)
        self.border_width = SCALE_LINE_WIDTH
        self._runtime_value: Optional[float] = None

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            self.model.set_color(ATTR_COLOR, self.line_color)
            self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            self.model.put(ATTR_BORDER, self.border_width)
            self.model.put(ATTR_SCALE_MIN, SCALE_MIN)
            self.model.put(ATTR_SCALE_MAX, SCALE_MAX)
            self.model.put(ATTR_SCALE_TICKS, SCALE_TICKS)

        self._init_handles()

    # ------------------------------------------------------------------
    # Tham số thang
    # ------------------------------------------------------------------
    def set_value(self, val):
        """Đặt giá trị kim chỉ tạm thời lúc chạy mô phỏng (từ valueterm)."""
        try:
            self._runtime_value = float(val)
        except (TypeError, ValueError):
            return
        self.update()

    def update_from_model(self):
        self._runtime_value = None
        super().update_from_model()

    def scale_params(self):
        """(min, max, ticks, vertical, value|None).

        min/max có thể đến từ phần tử tham chiếu (xem `value_range`).
        """
        vmin, vmax = self.value_range()
        ticks, vertical, value = SCALE_TICKS, False, None
        if hasattr(self, "model") and self.model:
            ticks = max(1, self.model.get_int(ATTR_SCALE_TICKS, SCALE_TICKS))
            vertical = self.is_vertical()
            if self._runtime_value is not None:
                value = self._runtime_value
            else:
                # Chỉ đọc ATTR_SCALE_VALUE khi thực sự có trong model.data (tránh rò WidgetModel.value == 0.0).
                has_val = any(k.lower() == ATTR_SCALE_VALUE for k in getattr(self.model, "data", ()))
                raw = self.model.get(ATTR_SCALE_VALUE, None) if has_val else None
                if raw not in (None, ""):
                    try:
                        value = float(raw)
                    except (TypeError, ValueError):
                        value = None
                if value is None:
                    value = self.reference_pointer_value(vmin, vmax)
        return vmin, vmax, ticks, vertical, value

    # ------------------------------------------------------------------
    # Phần tử tham chiếu (TSkala: ReferenzName / ReferenzPunkt)
    # ------------------------------------------------------------------
    def is_vertical(self) -> bool:
        if hasattr(self, "model") and self.model:
            return bool(self.model.get_int(ATTR_SCALE_VERTICAL, 0))
        return False

    def _flag(self, attr: str) -> bool:
        if hasattr(self, "model") and self.model:
            return bool(self.model.get_int(attr, 0))
        return False

    def reference_name(self) -> str:
        if hasattr(self, "model") and self.model:
            return str(self.model.get_string(ATTR_SCALE_REFERENCE, "") or "")
        return ""

    def reference_widget(self):
        """Widget được chọn làm phần tử tham chiếu (None nếu chưa chọn / không thấy)."""
        name = self.reference_name()
        if not name:
            return None
        scene = self.scene()
        if scene is None:
            return None
        from util import scene_index
        try:
            return scene_index.find_widget(scene, name)
        except Exception:
            return None

    def ref_point_kind(self) -> str:
        """Mốc của phần tử tham chiếu (`start` / `end` — PAKMA ReferenzPunkt)."""
        if hasattr(self, "model") and self.model:
            raw = str(self.model.get_string(ATTR_SCALE_REF_POINT, "") or "").strip().lower()
            if raw == SCALE_REF_POINT_END:
                return SCALE_REF_POINT_END
        return SCALE_REF_POINT_START

    def reference_point_scene(self) -> Optional[QPointF]:
        """Toạ độ Scene của mốc Start (P1) hoặc End (P2) trên phần tử tham chiếu."""
        ref = self.reference_widget()
        if ref is None:
            return None
        is_end = self.ref_point_kind() == SCALE_REF_POINT_END
        if hasattr(ref, "to_world") and not hasattr(ref, "p_from"):
            if not is_end:
                if hasattr(ref, "coord_frame") and not hasattr(ref, "get_scale"):
                    ox, oy = ref.to_screen(0.0, 0.0)
                    return QPointF(ox, oy)
                return QPointF(ref.scenePos())
            # CoordinateWidget: vạch chia dương (lùi 23 px theo xdirection/ydirection)
            if not hasattr(ref, "get_scale") and hasattr(ref, "to_screen"):
                from util.constants import ATTR_XRANGE, ATTR_YRANGE
                rm = getattr(ref, "model", None)
                xr = float(rm.get(ATTR_XRANGE, 25.0) or 25.0) if rm is not None else 25.0
                yr = float(rm.get(ATTR_YRANGE, 25.0) or 25.0) if rm is not None else 25.0
                px, py = ref.to_screen(xr, yr)
                return QPointF(px, py)
            r = ref.rect() if hasattr(ref, "rect") else QRectF()
            return ref.mapToScene(QPointF(r.right(), r.top()))
        if hasattr(ref, "p_from") and hasattr(ref, "p_to"):
            return ref.mapToScene(ref.p_to if is_end else ref.p_from)
        if hasattr(ref, "read_point_live"):
            pt = ref.read_point_live("P2" if is_end else "P1")
            if pt is not None:
                return QPointF(float(pt[0]), float(pt[1]))
        return QPointF(ref.scenePos())

    def _resolve_scale_coord_frame(self):
        """Trả về ``(coord_widget, CoordFrame)`` cho thang đo (hỗ trợ cả GraphWidget + coordsysidx)."""
        from util.constants import ATTR_COORDSYS_IDX
        ref = self.reference_widget()
        if ref is not None:
            if hasattr(ref, "coord_frame") or hasattr(ref, "to_screen"):
                idx = self._coordsys_index()
                return ref, self._coord_frame(ref, idx)
            ref_model = getattr(ref, "model", None)
            if ref_model is not None:
                try:
                    cs_name = ref_model.get(ATTR_COORDSYS) or ref_model.get("coordSys")
                except Exception:
                    cs_name = None
                if cs_name:
                    scene = self.scene()
                    if scene is not None:
                        from util import scene_index
                        try:
                            coord = scene_index.find_widget(scene, str(cs_name))
                        except Exception:
                            coord = None
                        if coord is not None and (hasattr(coord, "coord_frame") or hasattr(coord, "to_screen")):
                            try:
                                ridx = int(ref_model.get(ATTR_COORDSYS_IDX, 0) or 0)
                            except (TypeError, ValueError):
                                ridx = 0
                            return coord, self._coord_frame(coord, ridx if ridx >= 0 else 0)
        own = self._resolve_coord_widget()
        if own is not None:
            return own, self._coord_frame(own)
        return None, None

    def reference_pointer_value(self, vmin: float, vmax: float) -> Optional[float]:
        """Giá trị kim chỉ đọc từ mốc Start/End của phần tử tham chiếu (nếu không phải CoordinateWidget)."""
        ref = self.reference_widget()
        if ref is None or hasattr(ref, "coord_frame") or hasattr(ref, "to_world"):
            return None
        rp = self.reference_point_scene()
        if rp is None:
            return None
        coord, frame = self._resolve_scale_coord_frame()
        if coord is not None and frame is not None:
            w = frame.from_scene(rp.x(), rp.y())
            return float(w[1] if self.is_vertical() else w[0])
        p0, p1 = self._geometry()
        s0 = self.mapToScene(p0)
        s1 = self.mapToScene(p1)
        dx, dy = s1.x() - s0.x(), s1.y() - s0.y()
        denom = dx * dx + dy * dy
        if denom <= 1e-9:
            return None
        frac = ((rp.x() - s0.x()) * dx + (rp.y() - s0.y()) * dy) / denom
        return vmin + frac * (vmax - vmin)

    def coordinate_widget(self):
        """Hệ toạ độ dùng để đọc giá trị 2 đầu thang.

        Nếu phần tử tham chiếu chính là hệ toạ độ thì dùng nó; nếu không thì theo
        `coordsys` gắn trên phần tử đó; cuối cùng fallback sang `coordsys` gắn trực
        tiếp trên chính ScaleWidget (kể cả khi ``ref is None``).
        """
        coord, _frame = self._resolve_scale_coord_frame()
        return coord

    def value_range(self):
        """(vmin, vmax) của thang.

        Có phần tử tham chiếu hoặc `coordsys` -> đọc toạ độ vật lý của 2 đầu thang
        qua ``CoordFrame`` (thang tự bám theo trục, đúng tinh thần tsSkala). Không có
        -> dùng scalemin / scalemax. `scalekeepzero` kéo dải cho chứa 0.
        """
        vmin, vmax = SCALE_MIN, SCALE_MAX
        if hasattr(self, "model") and self.model:
            vmin = self.model.get_double(ATTR_SCALE_MIN, SCALE_MIN)
            vmax = self.model.get_double(ATTR_SCALE_MAX, SCALE_MAX)

        coord, frame = self._resolve_scale_coord_frame()
        if coord is not None and frame is not None:
            p0, p1 = self._geometry()
            s0 = self.mapToScene(p0)
            s1 = self.mapToScene(p1)
            w0 = frame.from_scene(s0.x(), s0.y())
            w1 = frame.from_scene(s1.x(), s1.y())
            a0, a1 = (w0[1], w1[1]) if self.is_vertical() else (w0[0], w1[0])
            # Nếu tham chiếu tới CoordinateWidget ở mốc End, dời gốc 0 sang điểm cuối trục.
            ref = self.reference_widget()
            if ref is coord and self.ref_point_kind() == SCALE_REF_POINT_END:
                rp = self.reference_point_scene()
                if rp is not None:
                    rw = frame.from_scene(rp.x(), rp.y())
                    offset = rw[1] if self.is_vertical() else rw[0]
                    a0 -= offset
                    a1 -= offset
            if abs(a1 - a0) > 1e-9:
                vmin, vmax = (a0, a1) if a0 < a1 else (a1, a0)

        if vmax <= vmin:
            vmax = vmin + 1.0
        if self._flag(ATTR_SCALE_KEEP_ZERO):
            if vmin > 0:
                vmin = 0.0
            if vmax < 0:
                vmax = 0.0
        return vmin, vmax

    def spacing_value(self) -> float:
        """StrichAbstand: bước chia theo đơn vị giá trị (0 = tự động)."""
        if not hasattr(self, "model") or not self.model:
            return 0.0
        try:
            return max(0.0, self.model.get_double(ATTR_SCALE_SPACING, 0.0))
        except (TypeError, ValueError):
            return 0.0

    def unit_text(self) -> str:
        if hasattr(self, "model") and self.model:
            return str(self.model.get_string(ATTR_SCALE_UNIT, "") or "").strip()
        return ""

    def unit_position(self) -> str:
        if hasattr(self, "model") and self.model:
            pos = str(self.model.get_string(ATTR_SCALE_UNIT_POS, "") or "")
            if pos:
                return pos
        return SCALE_UNIT_POS_ABOVE_LEFT

    def division_step(self, vmin: float, vmax: float, span_px: float) -> float:
        """Bước chia đang dùng (PAKMA: StrichAbstand, 0 = tự động 1/2/5/10)."""
        spacing = self.spacing_value()
        auto = self._flag(ATTR_SCALE_AUTO_DIVISION)
        if spacing > 0 and not auto:
            return spacing
        return scale_ticks.auto_step(vmin, vmax, span_px, SCALE_MIN_TICK_DISTANCE)

    def pakma_mode(self) -> bool:
        """Có bật các tuỳ chọn kiểu tsSkala (vạch chia theo giá trị) hay không.

        Chưa bật gì -> giữ nguyên cách vẽ cũ (chia đều scaleticks khoảng) để
        thang đã có trong tệp .pap không đổi hình.
        """
        return bool(self.coordinate_widget() is not None
                    or self._flag(ATTR_SCALE_AUTO_DIVISION)
                    or self._flag(ATTR_SCALE_EXTRA_DIV)
                    or self.spacing_value() > 0
                    or self.unit_text()
                    or self._flag(ATTR_SCALE_SHOW_NAME))

    def scale_color(self) -> QColor:
        anim = getattr(self, "_anim_color", None)
        if isinstance(anim, QColor) and anim.isValid():
            return QColor(anim)
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                return QColor(c)
        return self.color if self.color else self.line_color

    def tick_color_value(self) -> QColor:
        if hasattr(self, "model") and self.model:
            c = (get_color(self.model, ATTR_BORDER_COLOR, None)
                 or get_color(self.model, "bordercolor", None))
            if c:
                return QColor(c)
        return self.tick_color

    # ------------------------------------------------------------------
    # Hình học
    # ------------------------------------------------------------------
    def shape(self) -> QPainterPath:
        """Giới hạn vùng bắt click theo đúng khung thước (tránh lấn sang vật lân cận qua lề nhãn)."""
        path = QPainterPath()
        path.addRect(self._rect.adjusted(-4.0, -4.0, 4.0, 4.0))
        return path

    def boundingRect(self) -> QRectF:
        margin = max(RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0, POINT_MARKER_MARGIN)
        # Chừa đủ biên cho nhãn số chia và nhãn đơn vị/tên phần tử ở phía trên/dưới/phải.
        extra_v = max(margin, 56.0)
        extra_h = max(margin, 52.0)
        return self._rect.adjusted(-extra_h, -extra_v, extra_h, extra_v)

    def _pointer_segment(self, p0: QPointF, p1: QPointF, r: QRectF,
                         major_len: float, vertical: bool, frac: float):
        """Trả về 2 đầu mút kim chỉ bám gọn theo thân thước (vạch chia + trục) thay vì kéo xuyên vùng trống."""
        if vertical:
            y = p0.y() + (p1.y() - p0.y()) * frac
            x_start = max(r.left() + 2.0, p0.x() - 2.0)
            x_end = min(r.right() - 2.0, p0.x() + major_len + 4.0)
            if x_end < x_start:
                x_end = x_start
            return QPointF(x_start, y), QPointF(x_end, y)
        x = p0.x() + (p1.x() - p0.x()) * frac
        y_top = max(r.top() + 2.0, p0.y() - major_len - 4.0)
        y_bottom = min(r.bottom() - 2.0, p0.y() + 2.0)
        if y_bottom < y_top:
            y_bottom = y_top
        return QPointF(x, y_top), QPointF(x, y_bottom)

    def _caption_rect(self, r: QRectF, p0: QPointF, major_len: float,
                      label_box: float, vertical: bool, above_left: bool) -> QRectF:
        """Hộp vẽ nhãn đơn vị/tên tham chiếu luôn neo sát phần vạch + số của thước."""
        if vertical:
            x = p0.x() + (6.0 if above_left else major_len + 6.0)
            if above_left:
                y = r.top() - label_box * 1.5 - 2.0
            else:
                y = r.bottom() + label_box * 0.5 + 2.0
            return QRectF(x, y, max(60.0, r.width()), label_box)
        if above_left:
            content_top = p0.y() - major_len - label_box - 2.0
            return QRectF(r.left(), content_top - label_box - 2.0, max(40.0, r.width()), label_box)
        return QRectF(r.left(), r.bottom() + 2.0, max(40.0, r.width()), label_box)

    def _geometry(self):
        """Trả về (điểm đầu, điểm cuối) của đường thang (neo sát mép để không thừa 50% khoảng trống)."""
        r = self.rect()
        depth = max(1.0, r.width() if self.is_vertical() else r.height())
        pad = max(3.0, min(6.0, depth * 0.10))
        if self.is_vertical():
            x = r.left() + pad
            p0 = QPointF(x, r.bottom())
            p1 = QPointF(x, r.top())
        else:
            y = r.bottom() - pad
            p0 = QPointF(r.left(), y)
            p1 = QPointF(r.right(), y)
        return p0, p1

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        vmin, vmax, ticks, vertical, value = self.scale_params()
        line_col = self.scale_color()
        tick_col = self.tick_color_value()

        p0, p1 = self._geometry()
        line_w = border_width(self.model, SCALE_LINE_WIDTH) if (hasattr(self, "model") and self.model) else SCALE_LINE_WIDTH
        if line_w <= 0:
            line_w = SCALE_LINE_WIDTH
        base_pen = QPen(line_col, line_w)
        if hasattr(self, "model") and self.model:
            dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
            if dashes_str:
                dash_pattern = parse_dash_pattern(dashes_str)
                if dash_pattern:
                    base_pen.setDashPattern(dash_pattern)
        painter.setPen(base_pen)
        painter.drawLine(p0, p1)

        span = (p1.y() - p0.y()) if vertical else (p1.x() - p0.x())
        # Bề dày thực của thang chi phối cỡ chữ & chiều dài vạch chia để số nằm gọn trong khung.
        depth = max(1.0, r.width() if vertical else r.height())
        pad = max(3.0, min(6.0, depth * 0.10))
        font = QFont(SHAPE_FONT_FAMILY)
        font.setPointSize(scaled_font_size(SCALE_FONT_SIZE, depth, 42.0, min_size=6, max_factor=2.5))
        painter.setFont(font)
        label_box = float(painter.fontMetrics().height())
        if vertical:
            major_len = max(4.0, min(abs(span) * 0.25, depth * 0.30, 28.0))
        else:
            avail = max(4.0, depth - 2.0 * pad - label_box - 2.0)
            major_len = max(4.0, min(abs(span) * 0.25, depth * 0.36, avail, 28.0))
        minor_len = major_len * 0.5
        if self.pakma_mode():
            self._paint_value_ticks(painter, p0, p1, vmin, vmax, span,
                                    major_len, label_box, vertical, r, tick_col)
        else:
            sub_div = 5
            total_sub = ticks * sub_div
            for i in range(total_sub + 1):
                frac = i / float(total_sub)
                is_major = (i % sub_div == 0)
                length = major_len if is_major else minor_len
                painter.setPen(QPen(tick_col, 1.0 if is_major else 0.8))
                if vertical:
                    pos = QPointF(p0.x(), p0.y() + (p1.y() - p0.y()) * frac)
                    painter.drawLine(pos, QPointF(pos.x() + length, pos.y()))
                    if is_major:
                        val = vmin + (vmax - vmin) * frac
                        painter.setPen(QPen(QColor(SCALE_COLOR_TEXT)))
                        painter.drawText(
                            QRectF(pos.x() + length + 3.0, pos.y() - label_box / 2.0,
                                   max(24.0, r.width() - length - 6.0), label_box),
                            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                            format_number(val))
                else:
                    pos = QPointF(p0.x() + (p1.x() - p0.x()) * frac, p0.y())
                    painter.drawLine(pos, QPointF(pos.x(), pos.y() - length))
                    if is_major:
                        val = vmin + (vmax - vmin) * frac
                        painter.setPen(QPen(QColor(SCALE_COLOR_TEXT)))
                        tick_lbl_w = max(52.0, label_box * 3.0)
                        painter.drawText(
                            QRectF(pos.x() - tick_lbl_w / 2.0, pos.y() - length - label_box - 2.0,
                                   tick_lbl_w, label_box),
                            Qt.AlignmentFlag.AlignCenter, format_number(val))

        # Kim chỉ giá trị (tuỳ chọn) — bám theo thân vạch chia thay vì kéo suốt chiều cao/rộng hộp
        if value is not None:
            frac = (value - vmin) / (vmax - vmin)
            frac = max(0.0, min(1.0, frac))
            painter.setPen(QPen(QColor(SCALE_COLOR_POINTER), 2.0, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap))
            ptr_a, ptr_b = self._pointer_segment(p0, p1, r, major_len, vertical, frac)
            painter.drawLine(ptr_a, ptr_b)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(sel_fill)
            painter.drawRect(r.adjusted(1, 1, -1, -1))
            # Marker P1/P2 đẩy ngoài 2 góc chéo hộp bao (P1 đẩy sang trái để né cả hàng số ngang lẫn nhãn đơn vị dọc).
            self.paint_bbox_point_markers(painter, r, p1_side="left")

        painter.restore()

    # ------------------------------------------------------------------
    # Vẽ kiểu tsSkala: vạch chia theo giá trị + đơn vị + tên phần tử tham chiếu
    # ------------------------------------------------------------------
    def collect_point_marker_specs(self) -> list:
        from gui.widget.point_marker_overlay import bbox_marker_specs
        return bbox_marker_specs(self, self.rect(), p1_side="left")

    def _paint_value_ticks(self, painter, p0, p1, vmin, vmax, span, major_len,
                           label_box, vertical, r, tick_col):
        """Vạch chia đặt tại bội số của bước chia (không chia đều khoảng)."""
        step = self.division_step(vmin, vmax, abs(span))
        if self._flag(ATTR_SCALE_EXTRA_DIV):
            # Một khoảng chia thêm mỗi đầu: nới dải rồi vẫn ánh xạ vào đúng độ
            # dài thang, nhờ vậy vạch thêm không tràn ra ngoài khung.
            vmin -= step
            vmax += step
        values = scale_ticks.tick_values(vmin, vmax, step)
        exponent = scale_ticks.exponent_for(vmin, vmax)
        span_val = vmax - vmin
        if span_val <= 0:
            return

        for val in values:
            frac = (val - vmin) / span_val
            if frac < -1e-9 or frac > 1 + 1e-9:
                continue
            frac = max(0.0, min(1.0, frac))
            label = scale_ticks.format_tick_label(val, exponent)
            painter.setPen(QPen(tick_col, 1.0))
            if vertical:
                pos = QPointF(p0.x(), p0.y() + (p1.y() - p0.y()) * frac)
                painter.drawLine(pos, QPointF(pos.x() + major_len, pos.y()))
                painter.setPen(QPen(QColor(SCALE_COLOR_TEXT)))
                painter.drawText(
                    QRectF(pos.x() + major_len + 3.0, pos.y() - label_box / 2.0,
                           max(24.0, r.width() - major_len - 6.0), label_box),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, label)
            else:
                pos = QPointF(p0.x() + (p1.x() - p0.x()) * frac, p0.y())
                painter.drawLine(pos, QPointF(pos.x(), pos.y() - major_len))
                painter.setPen(QPen(QColor(SCALE_COLOR_TEXT)))
                tick_lbl_w = max(52.0, label_box * 3.0)
                painter.drawText(
                    QRectF(pos.x() - tick_lbl_w / 2.0, pos.y() - major_len - label_box - 2.0,
                           tick_lbl_w, label_box),
                    Qt.AlignmentFlag.AlignCenter, label)

        # Đơn vị (và số mũ nếu có) + tên phần tử tham chiếu
        caption = self.unit_text()
        if exponent:
            caption = (caption + f" · 10^{exponent}") if caption else f"10^{exponent}"
        name_text = self.reference_name() if self._flag(ATTR_SCALE_SHOW_NAME) else ""
        if name_text:
            caption = (caption + "  " + name_text) if caption else name_text
        if not caption:
            return

        painter.setPen(QPen(QColor(SCALE_COLOR_TEXT)))
        above_left = self.unit_position() == SCALE_UNIT_POS_ABOVE_LEFT
        box = self._caption_rect(r, p0, major_len, label_box, vertical, above_left)
        align = (Qt.AlignmentFlag.AlignLeft if vertical else Qt.AlignmentFlag.AlignRight) | Qt.AlignmentFlag.AlignVCenter
        painter.drawText(box, align, caption)

    # ------------------------------------------------------------------
    # Thuộc tính
    # ------------------------------------------------------------------
    def create_property_dialog(self, parent=None):
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.scale_sheet import ScaleSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(ScaleSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        return pd
