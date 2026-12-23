"""
Ánh xạ chuẩn xác 1:1 từ ChainVectorWidget.java & MultiVectorWidgetBase.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Chuỗi vector nối tiếp đầu-ngọn (Vector Chain) và vector tổng hợp kết quả (Resultant Sum Vector).
"""
import math
import os
from pathlib import Path
from typing import Optional, List, Tuple
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QPixmap, QTransform, QPainterPath,
    QPainterPathStroker,
)

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_CHAIN_VECTOR, CHAIN_VECTOR_DEFAULT_WIDTH, CHAIN_VECTOR_DEFAULT_HEIGHT,
    ATTR_SUM_VECTOR, ATTR_SUM_COLOR, CHAIN_VECTOR_SUM_COLOR,
    ATTR_REL_ANGLES, ATTR_RELATIVE, ATTR_COUNT, ATTR_WEIGHT, ATTR_STYLE,
    MULTI_VECTOR_STYLE_PLAIN, MULTI_VECTOR_STYLE_ARROW, MULTI_VECTOR_STYLE_BALL,
    ATTR_COLOR, ATTR_ZORDER, ATTR_ALPHA, ATTR_SCRIPT_SUFFIX,
    ATTR_IMAGE_URL, ATTR_IMAGE_DATA, ATTR_IMAGE_FLIP_H, ATTR_IMAGE_FLIP_V,
    ATTR_BITMAP_ORIGIN_X, ATTR_BITMAP_ORIGIN_Y,
)


class ChainVectorWidget(Widget):
    """
    Chuỗi vector nối tiếp đầu-ngọn (Ánh xạ từ ChainVectorWidget.java / chainarrow.gif).
    Mỗi vector tiếp nối từ ngọn của vector trước đó.
    """
    PREFIX = SHAPE_PREFIX_CHAIN_VECTOR
    # P1-only (gốc posx/posy của chuỗi vector nối tiếp).
    supports_point_binding = True
    point_geometry_kind = "single_posxy"
    point_names = ("P1",)

    def __init__(self, name: str = f"{SHAPE_PREFIX_CHAIN_VECTOR}1", parent=None,
                 width: float = CHAIN_VECTOR_DEFAULT_WIDTH, height: float = CHAIN_VECTOR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # ChainVector di chuyển và co giãn qua các vector thành phần

        self._vectors: List[Tuple[QPointF, QPointF, QColor]] = []
        self._sum_vector: Optional[Tuple[QPointF, QPointF, QColor]] = None
        self._origin = QPointF(0.0, 0.0)
        self._bounding_rect = QRectF(0, 0, width, height)

        # Bitmap gắn trên ngọn (PAKMA 2002) - cache ảnh đã lật + gốc X/Y.
        self._bitmap_pixmap: Optional[QPixmap] = None
        self._bitmap_origin_x = 0
        self._bitmap_origin_y = 0

        # Cấu hình mặc định trong WidgetModel nếu chưa có
        if not self.model.contains("count"):
            self.model.put("count", 3)
            self.model.put(ATTR_SUM_VECTOR, True)
            self.model.put(ATTR_SUM_COLOR, CHAIN_VECTOR_SUM_COLOR)
            self.model.put("posx", 100.0)
            self.model.put("posy", 100.0)
            self.model.put("length", 40.0)
            self.model.put("angle", 0.393)
            self.model.put(ATTR_RELATIVE, True)
            self.model.put(ATTR_WEIGHT, 2)
            self.model.put(ATTR_STYLE, MULTI_VECTOR_STYLE_ARROW)

        self.update_from_model()

    def update_from_model(self):
        """
        Đồng bộ toàn bộ mô hình toán học theo ChainVectorWidget.java:
        - Đọc posx, posy (hoặc x, y)
        - Đọc count, relative, sumVector, sumColor, weight, style
        - Đọc per-vector: length{i}, angle{i}, posx{i}, posy{i}, color{i}
        - Tính chuỗi vector nối tiếp từng bước
        - Tính vector tổng hợp (Resultant Vector)
        - Cập nhật bounding box động
        """
        if not hasattr(self, "model") or not self.model:
            return
        self.reset_dynamic_color()
        alpha = self.model.get_int(ATTR_ALPHA, 255)
        self.setOpacity(max(0.0, min(1.0, float(alpha) / 255.0)))
        self._recompute_chain(overrides=None)

    def _recompute_chain(self, overrides: Optional[dict] = None):
        """Tính toán lại chuỗi vector nối tiếp (hỗ trợ overrides runtime từ `*-script`)."""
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

        x_pos = float(ov["posx"]) if ("posx" in ov and ov["posx"] is not None) else float(self.model.get("posx", self.model.get("x", 0.0)))
        y_pos = float(ov["posy"]) if ("posy" in ov and ov["posy"] is not None) else float(self.model.get("posy", self.model.get("y", 0.0)))
        self._origin = QPointF(0.0, 0.0)

        count = _get_i(ATTR_COUNT, 3)
        if count < 0:
            count = 0
        count = min(count, 256)

        rel_flag = self.model.get(ATTR_REL_ANGLES, None)
        if rel_flag is not None:
            relative_default = bool(int(rel_flag))
        else:
            relative_default = bool(int(self.model.get(ATTR_RELATIVE, 1)))

        weight = max(1, _get_i(ATTR_WEIGHT, 2))
        self._weight = weight
        self._style = int(self.model.get(ATTR_STYLE, MULTI_VECTOR_STYLE_ARROW))
        self._sum_vector_enabled = bool(int(self.model.get(ATTR_SUM_VECTOR, 0)))

        default_color = self.color if self.color else QColor(0, 0, 255)
        sum_color = get_color(self.model, ATTR_SUM_COLOR, QColor(CHAIN_VECTOR_SUM_COLOR))

        r_default = _get_f("length", 25.0)
        phi_default = _get_f("angle", 0.0)

        self._vectors.clear()
        self._sum_vector = None

        curr_x = 0.0
        curr_y = 0.0
        curr_angle = 0.0

        min_x = 0.0
        max_x = 0.0
        min_y = 0.0
        max_y = 0.0

        coord_w = self._resolve_coord_widget()
        frame = self._coord_frame(coord_w) if coord_w is not None else None
        orig_sx, orig_sy = frame.to_scene(x_pos, y_pos) if frame is not None else (x_pos, y_pos)
        sin_sign = 1.0 if (frame is not None and frame.sy < 0.0) else -1.0

        def _world_to_local(wx: float, wy: float) -> QPointF:
            if frame is None:
                return QPointF(wx, wy)
            sx, sy = frame.to_scene(x_pos + wx, y_pos + wy)
            return QPointF(sx - orig_sx, sy - orig_sy)

        for i in range(count):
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
                cx = _get_f(posx_key, curr_x + x_pos)
                cy = _get_f(posy_key, curr_y + y_pos)
                if rel:
                    xt = curr_x + cx
                    yt = curr_y + cy
                else:
                    xt = cx - x_pos
                    yt = cy - y_pos
            else:
                r = _get_f(f"length{i}", r_default)
                phi = _get_f(f"angle{i}", phi_default)

                if rel:
                    angle = phi + curr_angle
                else:
                    angle = phi

                xt = curr_x + r * math.cos(angle)
                yt = curr_y + sin_sign * r * math.sin(angle)
                curr_angle = angle

            vec_col = get_color(self.model, f"color{i}", default_color)
            p_from = _world_to_local(curr_x, curr_y)
            p_to = _world_to_local(xt, yt)

            self._vectors.append((p_from, p_to, vec_col))

            min_x = min(min_x, p_from.x(), p_to.x())
            max_x = max(max_x, p_from.x(), p_to.x())
            min_y = min(min_y, p_from.y(), p_to.y())
            max_y = max(max_y, p_from.y(), p_to.y())

            curr_x = xt
            curr_y = yt

        # Vector tổng hợp nếu được bật (Resultant Vector từ origin tới ngọn cuối)
        if self._sum_vector_enabled and count > 0:
            self._sum_vector = (QPointF(0.0, 0.0), _world_to_local(curr_x, curr_y), sum_color)

        z = self.model.get_int(ATTR_ZORDER, None)
        if z is not None:
            self.setZValue(-float(z))

        self._in_init = True
        self.setPos(orig_sx, orig_sy)
        self._in_init = False

        # Nap bitmap ngon (PAKMA 2002) va gian rong vien de anh khong bi cat.
        self._load_bitmap_from_model()
        margin = max(float(weight) * 6.0, 14.0)
        if self._bitmap_pixmap is not None and not self._bitmap_pixmap.isNull():
            half_w = self._bitmap_pixmap.width() / 2.0 + abs(self._bitmap_origin_x)
            half_h = self._bitmap_pixmap.height() / 2.0 + abs(self._bitmap_origin_y)
            margin = max(margin, half_w, half_h)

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
            val = self._finite_term_value(expr, ctx, is_x=(not base_key.startswith("posy")))
            if val is not None:
                overrides[base_key] = val
        if overrides:
            self._recompute_chain(overrides=overrides)
            self._has_runtime_geometry = True

    def get_anchor_scene_pos(self, anchor: str) -> Optional[QPointF]:
        """Tọa độ Scene điểm đầu/cuối/giữa chuỗi vector cho tham chiếu @o."""
        prop = (anchor or "").strip().lower()
        end_pt = self._origin
        if getattr(self, "_sum_vector", None) is not None:
            end_pt = self._sum_vector[1]
        elif getattr(self, "_vectors", None):
            end_pt = self._vectors[-1][1]
        if prop in ("startx", "starty", "start"):
            return self.mapToScene(self._origin)
        if prop in ("endx", "endy", "end"):
            return self.mapToScene(end_pt)
        if prop in ("center", "middlex", "middley", "middle"):
            mid = QPointF(
                (self._origin.x() + end_pt.x()) / 2.0,
                (self._origin.y() + end_pt.y()) / 2.0,
            )
            return self.mapToScene(mid)
        return super().get_anchor_scene_pos(anchor)

    def relative_ref_points(self) -> list:
        return [
            ("P1", "P1 (Start)"),
            ("Center", "Center (Middle)"),
            ("End", "End (Tip)"),
        ]

    def canonical_ref_point(self, ref_point: str) -> str:
        low = (ref_point or "").strip().lower()
        if low == "start":
            return "P1"
        if low == "middle":
            return "Center"
        return (ref_point or "").strip()

    def boundingRect(self) -> QRectF:
        return self._bounding_rect

    def shape(self) -> QPainterPath:
        base_path = QPainterPath()
        for p_from, p_to, _ in self._vectors:
            base_path.moveTo(p_from)
            base_path.lineTo(p_to)
        if self._sum_vector:
            base_path.moveTo(self._sum_vector[0])
            base_path.lineTo(self._sum_vector[1])

        stroker = QPainterPathStroker()
        stroker.setWidth(max(float(self._weight) * 3.0, 12.0))
        stroker.setCapStyle(Qt.PenCapStyle.RoundCap)
        stroker.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        stroke_path = stroker.createStroke(base_path)

        # Chốt neo Origin tại điểm xuất phát chuỗi vector (0, 0)
        origin_rect = QRectF(self._origin.x() - 8.0, self._origin.y() - 8.0, 16.0, 16.0)
        stroke_path.addRect(origin_rect)
        return stroke_path

    # ---------------------------------------------------------------- bitmap
    def _raw_bitmap_bytes(self) -> Optional[bytes]:
        """Nội dung ảnh nhúng (hex) nếu có, ngược lại None."""
        hex_data = self.model.get_string(ATTR_IMAGE_DATA, "") if self.model else ""
        if not hex_data:
            return None
        try:
            return bytes.fromhex(hex_data)
        except ValueError:
            return None

    def _build_bitmap(self, raw: Optional[bytes], path: str, flip_h: bool, flip_v: bool):
        """Tạo QPixmap từ nội dung/đường dẫn, áp lật; None nếu không có ảnh."""
        pm = QPixmap()
        if raw:
            if not pm.loadFromData(raw):
                return None
        elif path:
            pm = QPixmap(path)
        if pm.isNull():
            return None
        if flip_h or flip_v:
            transform = QTransform()
            transform.scale(-1 if flip_h else 1, -1 if flip_v else 1)
            pm = pm.transformed(transform, Qt.TransformationMode.SmoothTransformation)
        return pm

    def _load_bitmap_from_model(self):
        """Giải mã ảnh ngon từ model (hex > URL) + cờ lật + gốc X/Y."""
        if not hasattr(self, "model") or not self.model:
            self._bitmap_pixmap = None
            return
        flip_h = self.model.get(ATTR_IMAGE_FLIP_H, False) in (True, 1, "1", "true", "True")
        flip_v = self.model.get(ATTR_IMAGE_FLIP_V, False) in (True, 1, "1", "true", "True")
        self._bitmap_origin_x = int(self.model.get(ATTR_BITMAP_ORIGIN_X, 0) or 0)
        self._bitmap_origin_y = int(self.model.get(ATTR_BITMAP_ORIGIN_Y, 0) or 0)

        raw = self._raw_bitmap_bytes()
        if raw is not None:
            self._bitmap_pixmap = self._build_bitmap(raw, "", flip_h, flip_v)
            return

        path = self.model.get_string(ATTR_IMAGE_URL, "")
        if path and not os.path.isfile(path):
            from util.resource_manager import get_image_path
            alt = get_image_path(os.path.basename(path))
            path = alt if os.path.exists(alt) else ""
        self._bitmap_pixmap = self._build_bitmap(None, path, flip_h, flip_v) if path else None

    def preview_bitmap(self, path_or_hex: str = "", removed: bool = False,
                       flip_h: bool = False, flip_v: bool = False,
                       origin_x: int = 0, origin_y: int = 0):
        """Xem SỐNG ảnh ngon khi tab Image đang chọn (chưa bấm OK)."""
        self.prepareGeometryChange()
        self._bitmap_origin_x = int(origin_x)
        self._bitmap_origin_y = int(origin_y)
        if removed:
            self._bitmap_pixmap = None
        else:
            raw = None
            path = ""
            if path_or_hex:
                if os.path.isfile(path_or_hex):
                    path = path_or_hex
                else:  # cho phép truyền thẳng hex khi test
                    try:
                        raw = bytes.fromhex(path_or_hex)
                    except ValueError:
                        raw = None
            self._bitmap_pixmap = self._build_bitmap(raw, path, flip_h, flip_v)
        self.update()

    def _draw_single_arrow(self, painter: QPainter, p_from: QPointF, p_to: QPointF, col: QColor, weight: int, style: int):
        pen_vec = QPen(col, weight, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.BevelJoin)
        painter.setPen(pen_vec)
        painter.drawLine(p_from, p_to)

        if style == MULTI_VECTOR_STYLE_ARROW:
            dx = p_to.x() - p_from.x()
            dy = p_to.y() - p_from.y()
            b = math.hypot(dx, dy)
            if b > 1e-4:
                mx = dx / b
                my = dy / b
                nx_arr = my
                ny_arr = -mx
                head_size = weight * 5.0
                hl = min(2.0 * head_size / 3.0, b)
                p1 = QPointF(
                    p_to.x() - hl * mx - nx_arr * head_size / 2.0,
                    p_to.y() - hl * my - ny_arr * head_size / 2.0
                )
                p2 = QPointF(
                    p_to.x() - hl * mx + nx_arr * head_size / 2.0,
                    p_to.y() - hl * my + ny_arr * head_size / 2.0
                )
                painter.drawLine(p1, p_to)
                painter.drawLine(p2, p_to)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        weight = self._weight
        style = self._style

        # 1. Vẽ chuỗi vector nối tiếp
        for p_from, p_to, col in self._vectors:
            self._draw_single_arrow(painter, p_from, p_to, col, weight, style)

        # 1b. Bitmap trên ngọn mỗi vector (PAKMA 2002) - vẽ sau mũi tên.
        self._draw_bitmaps(painter)

        # 2. Vẽ vector tổng hợp (Resultant Vector) nếu bật
        if self._sum_vector:
            p_from, p_to, col = self._sum_vector
            self._draw_single_arrow(painter, p_from, p_to, col, weight, MULTI_VECTOR_STYLE_ARROW)

        # 3. Khi được chọn: vẽ chốt neo tại điểm xuất phát (Origin)
        if self.isSelected():
            handle_size = 8.0
            painter.setBrush(QBrush(QColor(COLOR_SELECTION_BORDER)))
            painter.setPen(QPen(QColor(Qt.GlobalColor.white), 1.2))
            painter.drawRect(QRectF(
                self._origin.x() - handle_size / 2,
                self._origin.y() - handle_size / 2,
                handle_size, handle_size
            ))

        painter.restore()

    def _draw_bitmaps(self, painter: QPainter):
        """Vẽ ảnh đã nạp lên ngọn (p_to) của mỗi vector, lấy tâm làm gốc + dịch."""
        pm = self._bitmap_pixmap
        if pm is None or pm.isNull() or not self._vectors:
            return
        hw = pm.width() / 2.0
        hh = pm.height() / 2.0
        for _p_from, p_to, _col in self._vectors:
            cx = p_to.x() + self._bitmap_origin_x
            cy = p_to.y() + self._bitmap_origin_y
            painter.drawPixmap(QPointF(cx - hw, cy - hh), pm)

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            if getattr(self, "_in_init", False):
                return super().itemChange(change, value)
            if hasattr(self, "model") and self.model:
                new_pos = value
                self.model.put("posx", new_pos.x())
                self.model.put("posy", new_pos.y())
                self.model.put("x", new_pos.x())
                self.model.put("y", new_pos.y())
        return super().itemChange(change, value)

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho ChainVectorWidget.
        Anh xa 1:1 JPAKMA ChainVectorWidget.java createPropertyDialog():
        [General (FRONT), Vectors (MultiVectorElementsSheet), Coordinate system]."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.chain_vector_prop_sheet import ChainVectorPropSheet
        from gui.dlg.multi_vector_elements_sheet import MultiVectorElementsSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.chain_vector_bitmap_sheet import ChainVectorBitmapSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        # Thu tu them: Vectors, Geometry (P1), Coordinate, Image (BACK), General (FRONT chen dau)
        pd.add_sheet(MultiVectorElementsSheet(pd))
        pd.add_sheet(OrtSheet(pd, points_only=True))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(ChainVectorBitmapSheet(pd))
        pd.add_sheet(ChainVectorPropSheet(pd), PropertyDialog.FRONT)
        return pd
