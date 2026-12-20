"""
Ánh xạ chuẩn xác 1:1 từ MultiVectorWidget.java & MultiVectorWidgetBase.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hệ vector lược (Vector Comb) dàn trải đồng thời trên một đường chuẩn (Baseline từ x1,y1 đến x2,y2).
Biểu diễn trường lực, phân bố sóng sin (sinusbommel.pap), phân bố vận tốc.
"""
import math
from typing import Optional, List, Tuple
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath, QPainterPathStroker

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_MULTI_VECTOR, MULTI_VECTOR_DEFAULT_WIDTH, MULTI_VECTOR_DEFAULT_HEIGHT,
    ATTR_FROM_X, ATTR_FROM_Y, ATTR_TO_X, ATTR_TO_Y, ATTR_ALIGNMENT,
    ATTR_REL_ANGLES, ATTR_RELATIVE, ATTR_COUNT, ATTR_WEIGHT, ATTR_STYLE,
    ATTR_FOOT_LINE, ATTR_HEAD_LINE, ATTR_FOOT_COLOR, ATTR_HEAD_COLOR,
    MULTI_VECTOR_FOOT_COLOR, MULTI_VECTOR_HEAD_COLOR,
    MULTI_VECTOR_STYLE_PLAIN, MULTI_VECTOR_STYLE_ARROW, MULTI_VECTOR_STYLE_BALL,
    ATTR_COLOR, ATTR_ZORDER, ATTR_ALPHA, ATTR_SCRIPT_SUFFIX, POINT_MARKER_MARGIN
)


class MultiVectorWidget(Widget):
    """
    Hệ vector lược phân bố dọc theo đường gốc chuẩn xác 1:1 theo MultiVectorWidget.java.
    Tọa độ được định vị bởi đường chuẩn (x1, y1) -> (x2, y2).
    """
    PREFIX = SHAPE_PREFIX_MULTI_VECTOR
    # Ràng buộc P1/P2: 2 điểm x1/y1 (P1) và x2/y2 (P2) — toạ độ scene tuyệt đối.
    supports_point_binding = True
    point_geometry_kind = "fromto_xy"

    def __init__(self, name: str = f"{SHAPE_PREFIX_MULTI_VECTOR}1", parent=None,
                 width: float = MULTI_VECTOR_DEFAULT_WIDTH, height: float = MULTI_VECTOR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # MultiVector dùng 2 chốt mút (x1,y1) và (x2,y2) thay vì 8 hộp co giãn

        # Các điểm vector được tính toán trong local coordinate (= scene coordinate khi pos=(0,0))
        self._vectors: List[Tuple[QPointF, QPointF, QColor]] = []
        self._tips: List[QPointF] = []
        self._p_from = QPointF(0.0, 0.0)
        self._p_to = QPointF(width, 0.0)
        self._bounding_rect = QRectF(0, 0, width, height)

        # Trạng thái tương tác kéo chỉnh điểm mút
        self._active_hotspot: Optional[int] = None  # 1: x1/y1, 2: x2/y2
        self._drag_start_pt: Optional[QPointF] = None

        # Cấu hình mặc định trong WidgetModel nếu chưa có
        if not self.model.contains(ATTR_FROM_X):
            self.model.put(ATTR_FROM_X, 0.0)
            self.model.put(ATTR_FROM_Y, 0.0)
            self.model.put(ATTR_TO_X, float(width))
            self.model.put(ATTR_TO_Y, 0.0)
            self.model.put(ATTR_COUNT, 5)
            self.model.put(ATTR_RELATIVE, True)
            self.model.put(ATTR_FOOT_LINE, True)
            self.model.put(ATTR_HEAD_LINE, False)
            self.model.put(ATTR_FOOT_COLOR, MULTI_VECTOR_FOOT_COLOR)
            self.model.put(ATTR_HEAD_COLOR, MULTI_VECTOR_HEAD_COLOR)
            self.model.put("length", 50.0)
            self.model.put("angle", 0.0)
            self.model.put(ATTR_WEIGHT, 1)
            self.model.put(ATTR_STYLE, MULTI_VECTOR_STYLE_ARROW)

        # Co cham trang thai khoi tao: update_from_model KHONG duoc fold pos()
        # (con ng (0,0)) va tranh phan ung vong khi setPos ben duoi.
        self._in_init = True
        self.update_from_model()
        self._in_init = False

    def update_from_model(self):
        """
        Đồng bộ toàn bộ mô hình toán học từ WidgetModel theo MultiVectorWidget.java:
        - Đọc x1, y1, x2, y2
        - Đọc count, alignment, relative, style, weight, footLine, headLine
        - Đọc per-vector: length{i}, angle{i}, posx{i}, posy{i}, color{i}
        - Tính toán tọa độ chân và ngọn của từng vector
        - Tính toán bounding box động
        """
        if not hasattr(self, "model") or not self.model:
            return
        for _cache_attr in ("_anim_last_value", "_anim_last_text"):
            if hasattr(self, _cache_attr):
                delattr(self, _cache_attr)
        # Nếu vừa chạy mô phỏng hoặc đang phục hồi trạng thái thiết kế (pos() đã bị
        # xterm/yterm/Event Board/PASCL dịch chuyển tạm): KHÔNG cộng dồn pos() runtime
        # vào x1/y1/x2/y2 của model, mà đưa pos() về gốc (0, 0).
        if getattr(self, "_has_runtime_geometry", False) or getattr(self, "_restoring_design_state", False):
            self._has_runtime_geometry = False
            self._in_init = True
            self.setPos(0.0, 0.0)
            self._in_init = False
        self.reset_dynamic_color()
        alpha = self.model.get_int(ATTR_ALPHA, 255)
        self.setOpacity(max(0.0, min(1.0, float(alpha) / 255.0)))
        if hasattr(self, "setRotation"):
            # `angle` của MultiVectorWidget là góc mặc định (rad) của từng vector con
            # trong _recompute_vectors(), KHÔNG phải góc xoay (độ) của cả item quanh (0, 0).
            if abs(float(self.rotation())) > 1e-9:
                self.setRotation(0.0)
        if not self.is_design_mode:
            self.setVisible(not self.model.get_bool("hidden", False))
        else:
            self.setVisible(True)
        self._recompute_vectors(overrides=None)

    def _recompute_vectors(self, overrides: Optional[dict] = None):
        """Tính toán lại toàn bộ mảng vector (hỗ trợ overrides runtime từ `*-script`)."""
        if not hasattr(self, "model") or not self.model:
            return
        ov = overrides or {}

        def _get_f(key: str, default: float) -> float:
            if key in ov and ov[key] is not None:
                return float(ov[key])
            return float(self.model.get(key, default))

        def _get_i(key: str, default: int) -> int:
            if key in ov and ov[key] is not None:
                return int(round(float(ov[key])))
            return int(self.model.get(key, default))

        self.prepareGeometryChange()

        coord_w = self._resolve_coord_widget()
        frame = self._coord_frame(coord_w) if coord_w is not None else None

        if overrides is None and not getattr(self, "_in_init", False):
            cur = self.pos()
            if abs(cur.x()) > 1e-9 or abs(cur.y()) > 1e-9:
                if frame is not None:
                    dmx, dmy = frame.delta_from_scene(cur.x(), cur.y())
                else:
                    dmx, dmy = cur.x(), cur.y()
                self.model.put(ATTR_FROM_X, float(self.model.get(ATTR_FROM_X, 0.0)) + dmx)
                self.model.put(ATTR_FROM_Y, float(self.model.get(ATTR_FROM_Y, 0.0)) + dmy)
                self.model.put(ATTR_TO_X, float(self.model.get(ATTR_TO_X, 100.0)) + dmx)
                self.model.put(ATTR_TO_Y, float(self.model.get(ATTR_TO_Y, 0.0)) + dmy)
                self._in_init = True
                self.setPos(0.0, 0.0)
                self._in_init = False

        x1 = _get_f(ATTR_FROM_X, 0.0)
        y1 = _get_f(ATTR_FROM_Y, 0.0)
        x2 = _get_f(ATTR_TO_X, 100.0)
        y2 = _get_f(ATTR_TO_Y, 0.0)

        def _to_scene_pt(wx: float, wy: float) -> QPointF:
            if frame is None:
                return QPointF(wx, wy)
            sx, sy = frame.to_scene(wx, wy)
            return QPointF(sx, sy)

        self._p_from = _to_scene_pt(x1, y1)
        self._p_to = _to_scene_pt(x2, y2)

        count = _get_i(ATTR_COUNT, 5)
        if count < 0:
            count = 0
        count = min(count, 256)

        alignment = int(self.model.get(ATTR_ALIGNMENT, 0))

        # relativeAngles hoặc relative
        rel_flag = self.model.get(ATTR_REL_ANGLES, None)
        if rel_flag is not None:
            relative_default = bool(int(rel_flag))
        else:
            relative_default = bool(int(self.model.get(ATTR_RELATIVE, 1)))

        weight = max(1, _get_i(ATTR_WEIGHT, 1))
        self._weight = weight
        self._style = int(self.model.get(ATTR_STYLE, MULTI_VECTOR_STYLE_ARROW))
        self._foot_line = bool(int(self.model.get(ATTR_FOOT_LINE, 1)))
        self._head_line = bool(int(self.model.get(ATTR_HEAD_LINE, 0)))

        # Màu sắc
        default_color = self.color if self.color else QColor(0, 0, 255)
        self._foot_color = get_color(self.model, ATTR_FOOT_COLOR, QColor(MULTI_VECTOR_FOOT_COLOR))
        self._head_color = get_color(self.model, ATTR_HEAD_COLOR, QColor(MULTI_VECTOR_HEAD_COLOR))

        # Vector baseline
        dx = x2 - x1
        dy = y2 - y1
        bl = math.hypot(dx, dy)

        if bl == 0.0:
            bx, by = 0.0, 0.0
            nx, ny = 0.0, 0.0
        else:
            bx = dx / bl
            by = dy / bl
            # nx, ny: vector pháp tuyến vuông góc với baseline
            nx = by
            ny = -bx

        if count < 2 or alignment == 0:
            divisions = max(1, count - 1)
            offset = 0.0
        else:
            divisions = count
            offset = 0.5

        r_default = _get_f("length", 50.0)
        phi_default = _get_f("angle", 0.0)

        self._vectors.clear()
        self._tips.clear()

        min_x = min(self._p_from.x(), self._p_to.x())
        max_x = max(self._p_from.x(), self._p_to.x())
        min_y = min(self._p_from.y(), self._p_to.y())
        max_y = max(self._p_from.y(), self._p_to.y())
        sin_sign = 1.0 if (frame is not None and frame.sy < 0.0) else -1.0

        for i in range(count):
            xf = x1 + (dx * (i + offset)) / divisions
            yf = y1 + (dy * (i + offset)) / divisions

            rel_i = self.model.get(f"relative{i}", None)
            rel = bool(int(rel_i)) if rel_i is not None else relative_default

            posx_key = f"posx{i}"
            posy_key = f"posy{i}"
            has_cart = (
                posx_key in ov or posy_key in ov
                or self.model.contains(posx_key) or self.model.contains(posy_key)
                or self.model.contains(posx_key + ATTR_SCRIPT_SUFFIX)
                or self.model.contains(posy_key + ATTR_SCRIPT_SUFFIX)
            )

            if has_cart:
                cx = _get_f(posx_key, 0.0)
                cy = _get_f(posy_key, 0.0)
                if rel:
                    xt = xf + cx
                    yt = yf + cy
                else:
                    xt = cx
                    yt = cy
            else:
                length = _get_f(f"length{i}", r_default)
                phi = _get_f(f"angle{i}", phi_default)

                if rel:
                    rx = nx * length
                    ry = ny * length
                    co = math.cos(phi)
                    si = math.sin(phi)
                    xt = xf + (rx * co + ry * si)
                    yt = yf + (-rx * si + ry * co)
                else:
                    xt = xf + length * math.cos(phi)
                    yt = yf + sin_sign * length * math.sin(phi)

            vec_col = get_color(self.model, f"color{i}", default_color)
            foot_pt = _to_scene_pt(xf, yf)
            tip_pt = _to_scene_pt(xt, yt)

            self._vectors.append((foot_pt, tip_pt, vec_col))
            self._tips.append(tip_pt)

            min_x = min(min_x, foot_pt.x(), tip_pt.x())
            max_x = max(max_x, foot_pt.x(), tip_pt.x())
            min_y = min(min_y, foot_pt.y(), tip_pt.y())
            max_y = max(max_y, foot_pt.y(), tip_pt.y())

        # Cập nhật thứ tự lớp (zorder)
        z = self.model.get_int(ATTR_ZORDER, None)
        if z is not None:
            self.setZValue(-float(z))

        self._in_init = True
        self.setPos(0.0, 0.0)
        self._in_init = False

        # Khung bao quanh động kèm lề an toàn cho nét vẽ và đầu mũi tên
        margin = max(float(weight) * 6.0, POINT_MARKER_MARGIN)
        self._bounding_rect = QRectF(
            min_x - margin,
            min_y - margin,
            max(1.0, max_x - min_x) + 2 * margin,
            max(1.0, max_y - min_y) + 2 * margin
        )

        self.update()

    def apply_simulation_step(self, t: float, variables: Optional[dict] = None,
                              *, skip_graph: bool = False):
        """Đánh giá mọi khóa `*-script` (count/length/angle/weight & per-vector) khi mô phỏng."""
        super().apply_simulation_step(t, variables, skip_graph=skip_graph)
        if not hasattr(self, "model") or not self.model:
            return
        script_keys = [k for k in self.model.data.keys() if isinstance(k, str) and k.endswith(ATTR_SCRIPT_SUFFIX)]
        if not script_keys:
            return
        ctx = dict(variables) if variables else {}
        ctx["t"] = t
        overrides = {}
        for sk in script_keys:
            base_key = sk[:-len(ATTR_SCRIPT_SUFFIX)]
            expr = self.model.get_string(sk, "")
            if not expr:
                continue
            val = self._finite_term_value(expr, ctx, is_x=(not base_key.startswith("y") and not base_key.startswith("posy")))
            if val is not None:
                overrides[base_key] = val
        if overrides:
            self._recompute_vectors(overrides=overrides)
            self._has_runtime_geometry = True

    def get_anchor_scene_pos(self, anchor: str) -> Optional[QPointF]:
        """Tọa độ Scene các điểm neo mút đường chuẩn (start/end/middle) cho tham chiếu @o."""
        prop = (anchor or "").strip().lower()
        if prop in ("startx", "starty", "start"):
            return self.mapToScene(self._p_from)
        if prop in ("endx", "endy", "end"):
            return self.mapToScene(self._p_to)
        if prop in ("center", "middlex", "middley", "middle"):
            mid = QPointF(
                (self._p_from.x() + self._p_to.x()) / 2.0,
                (self._p_from.y() + self._p_to.y()) / 2.0,
            )
            return self.mapToScene(mid)
        return super().get_anchor_scene_pos(anchor)

    def relative_ref_points(self) -> list:
        return [
            ("P1", "P1 (Start)"),
            ("Center", "Center (Middle)"),
            ("P2", "P2 (End)"),
        ]

    def canonical_ref_point(self, ref_point: str) -> str:
        low = (ref_point or "").strip().lower()
        if low == "start":
            return "P1"
        if low == "end":
            return "P2"
        if low == "middle":
            return "Center"
        return (ref_point or "").strip()

    def boundingRect(self) -> QRectF:
        """Khu vực bao quanh động bao phủ toàn bộ đường chuẩn, các thân vector và ngọn."""
        return self._bounding_rect

    def shape(self) -> QPainterPath:
        """Đường dẫn chính xác phục vụ chọn và nhấp chuột (hit-testing)."""
        base_path = QPainterPath()
        # Vùng đường chuẩn
        base_path.moveTo(self._p_from)
        base_path.lineTo(self._p_to)

        # Vùng các vector
        for foot_pt, tip_pt, _ in self._vectors:
            base_path.moveTo(foot_pt)
            base_path.lineTo(tip_pt)

        stroker = QPainterPathStroker()
        stroker.setWidth(max(float(self._weight) * 3.0, 12.0))
        stroker.setCapStyle(Qt.PenCapStyle.RoundCap)
        stroker.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        stroke_path = stroker.createStroke(base_path)

        # Thêm 2 điểm chốt neo ở đầu mút đường chuẩn để nhấp chuột chính xác
        stroke_path.addEllipse(self._p_from, 8.0, 8.0)
        stroke_path.addEllipse(self._p_to, 8.0, 8.0)
        return stroke_path

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        weight = self._weight
        style = self._style

        # 1. Vẽ đường chuẩn (Foot Line) nếu được bật
        if self._foot_line:
            pen_foot = QPen(self._foot_color, weight, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            painter.setPen(pen_foot)
            painter.drawLine(self._p_from, self._p_to)

        # 2. Vẽ dàn vector lược
        head_size = weight * 5.0
        for foot_pt, tip_pt, col in self._vectors:
            pen_vec = QPen(col, weight, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.BevelJoin)
            painter.setPen(pen_vec)
            painter.drawLine(foot_pt, tip_pt)

            # Kiểu mũi tên (STYLE_ARROW = 1)
            if style == MULTI_VECTOR_STYLE_ARROW:
                dx = tip_pt.x() - foot_pt.x()
                dy = tip_pt.y() - foot_pt.y()
                b = math.hypot(dx, dy)
                if b > 1e-4:
                    mx = dx / b
                    my = dy / b
                    nx_arr = my
                    ny_arr = -mx
                    hl = min(2.0 * head_size / 3.0, b)
                    p1 = QPointF(
                        tip_pt.x() - hl * mx - nx_arr * head_size / 2.0,
                        tip_pt.y() - hl * my - ny_arr * head_size / 2.0
                    )
                    p2 = QPointF(
                        tip_pt.x() - hl * mx + nx_arr * head_size / 2.0,
                        tip_pt.y() - hl * my + ny_arr * head_size / 2.0
                    )
                    painter.drawLine(p1, tip_pt)
                    painter.drawLine(p2, tip_pt)

            # STYLE_PLAIN (0) và STYLE_BALL (2):
            # Trong Java JPAKMA, BallVectorShape gặp lỗi ép kiểu GeneralPath (sniff)
            # nên luôn hiển thị dưới dạng nét trơn đầu tròn (RoundCap).
            # Điều này khớp 100% với hiển thị của JPAKMA trong sinusbommel.pap.

        # 3. Vẽ đường nối các ngọn vector (Head Line) nếu được bật
        if self._head_line and len(self._tips) >= 2:
            pen_head = QPen(self._head_color, weight, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            painter.setPen(pen_head)
            for i in range(len(self._tips) - 1):
                painter.drawLine(self._tips[i], self._tips[i + 1])

        # 4. Khi đối tượng được chọn (Selection): Vẽ 2 chốt neo tại (x1, y1) và (x2, y2)
        if self.isSelected():
            handle_size = 8.0
            painter.setBrush(QBrush(QColor(COLOR_SELECTION_BORDER)))
            painter.setPen(QPen(QColor(Qt.GlobalColor.white), 1.2))

            r1 = QRectF(self._p_from.x() - handle_size / 2, self._p_from.y() - handle_size / 2, handle_size, handle_size)
            r2 = QRectF(self._p_to.x() - handle_size / 2, self._p_to.y() - handle_size / 2, handle_size, handle_size)
            painter.drawRect(r1)
            painter.drawRect(r2)

            # Đường nét đứt nối 2 chốt neo nếu footLine không bật để người dùng nhận diện baseline
            if not self._foot_line:
                pen_guide = QPen(QColor(COLOR_SELECTION_BORDER), 1.0, Qt.PenStyle.DashLine)
                painter.setPen(pen_guide)
                painter.drawLine(self._p_from, self._p_to)

            # Marker P1/P2 đẩy ra ngoài 2 chốt neo.
            self.paint_segment_point_markers(painter, self._p_from, self._p_to)

        painter.restore()

    def mousePressEvent(self, event):
        """Xác định xem người dùng nhấn vào chốt neo (x1, y1) hay (x2, y2) hay thân baseline."""
        pos = event.pos()
        r = 8.0
        if math.hypot(pos.x() - self._p_from.x(), pos.y() - self._p_from.y()) <= r:
            self._active_hotspot = 1
            self._drag_start_pt = pos
            event.accept()
            return
        elif math.hypot(pos.x() - self._p_to.x(), pos.y() - self._p_to.y()) <= r:
            self._active_hotspot = 2
            self._drag_start_pt = pos
            event.accept()
            return

        self._active_hotspot = None
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Kéo rê trực tiếp một trong hai đầu mút của đường chuẩn."""
        if self._active_hotspot == 1:
            pos = event.pos()
            self.model.put(ATTR_FROM_X, pos.x())
            self.model.put(ATTR_FROM_Y, pos.y())
            self.update_from_model()
            event.accept()
            return
        elif self._active_hotspot == 2:
            pos = event.pos()
            self.model.put(ATTR_TO_X, pos.x())
            self.model.put(ATTR_TO_Y, pos.y())
            self.update_from_model()
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Kết thúc thao tác kéo thả và đồng bộ lại tọa độ."""
        if self._active_hotspot is not None:
            self._active_hotspot = None
            self._drag_start_pt = None
            event.accept()
            return

        # Nếu di chuyển cả Widget bằng ItemIsMovable, Qt cập nhật pos()
        delta = self.pos()
        if delta.x() != 0.0 or delta.y() != 0.0:
            x1 = float(self.model.get(ATTR_FROM_X, 0.0)) + delta.x()
            y1 = float(self.model.get(ATTR_FROM_Y, 0.0)) + delta.y()
            x2 = float(self.model.get(ATTR_TO_X, 100.0)) + delta.x()
            y2 = float(self.model.get(ATTR_TO_Y, 0.0)) + delta.y()

            self.model.put(ATTR_FROM_X, x1)
            self.model.put(ATTR_FROM_Y, y1)
            self.model.put(ATTR_TO_X, x2)
            self.model.put(ATTR_TO_Y, y2)
            self.setPos(0.0, 0.0)
            self.update_from_model()

        super().mouseReleaseEvent(event)

    def collect_point_marker_specs(self) -> list:
        from gui.widget.point_marker_overlay import segment_marker_specs
        return segment_marker_specs(self, self._p_from, self._p_to)

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho MultiVectorWidget.
        Anh xa 1:1 JPAKMA MultiVectorWidget.java createPropertyDialog():
        [General (FRONT), Vectors (MultiVectorElementsSheet), Coordinate system]."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.multi_vector_prop_sheet import MultiVectorPropSheet
        from gui.dlg.multi_vector_elements_sheet import MultiVectorElementsSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.ort_sheet import OrtSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        # Thu tu them: Vectors, Geometry (P1/P2), Coordinate (BACK), General (FRONT chen dau)
        pd.add_sheet(MultiVectorElementsSheet(pd))
        pd.add_sheet(OrtSheet(pd, points_only=True))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(MultiVectorPropSheet(pd), PropertyDialog.FRONT)
        return pd
