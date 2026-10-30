"""
Ánh xạ chuẩn xác 1:1 từ ChainVectorWidget.java & MultiVectorWidgetBase.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Chuỗi vector nối tiếp đầu-ngọn (Vector Chain) và vector tổng hợp kết quả (Resultant Sum Vector).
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
    SHAPE_PREFIX_CHAIN_VECTOR, CHAIN_VECTOR_DEFAULT_WIDTH, CHAIN_VECTOR_DEFAULT_HEIGHT,
    ATTR_SUM_VECTOR, ATTR_SUM_COLOR, CHAIN_VECTOR_SUM_COLOR,
    ATTR_REL_ANGLES, ATTR_RELATIVE, ATTR_COUNT, ATTR_WEIGHT, ATTR_STYLE,
    MULTI_VECTOR_STYLE_PLAIN, MULTI_VECTOR_STYLE_ARROW, MULTI_VECTOR_STYLE_BALL,
    ATTR_COLOR, ATTR_ZORDER
)


class ChainVectorWidget(Widget):
    """
    Chuỗi vector nối tiếp đầu-ngọn (Ánh xạ từ ChainVectorWidget.java / chainarrow.gif).
    Mỗi vector tiếp nối từ ngọn của vector trước đó.
    """
    PREFIX = SHAPE_PREFIX_CHAIN_VECTOR

    def __init__(self, name: str = f"{SHAPE_PREFIX_CHAIN_VECTOR}1", parent=None,
                 width: float = CHAIN_VECTOR_DEFAULT_WIDTH, height: float = CHAIN_VECTOR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # ChainVector di chuyển và co giãn qua các vector thành phần

        self._vectors: List[Tuple[QPointF, QPointF, QColor]] = []
        self._sum_vector: Optional[Tuple[QPointF, QPointF, QColor]] = None
        self._origin = QPointF(0.0, 0.0)
        self._bounding_rect = QRectF(0, 0, width, height)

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

        self.prepareGeometryChange()

        x_pos = float(self.model.get("posx", self.model.get("x", 0.0)))
        y_pos = float(self.model.get("posy", self.model.get("y", 0.0)))
        self._origin = QPointF(0.0, 0.0)

        count = int(self.model.get(ATTR_COUNT, 3))
        if count < 0:
            count = 0

        rel_flag = self.model.get(ATTR_REL_ANGLES, None)
        if rel_flag is not None:
            relative_default = bool(int(rel_flag))
        else:
            relative_default = bool(int(self.model.get(ATTR_RELATIVE, 1)))

        weight = max(1, int(self.model.get(ATTR_WEIGHT, 2)))
        self._weight = weight
        self._style = int(self.model.get(ATTR_STYLE, MULTI_VECTOR_STYLE_ARROW))
        self._sum_vector_enabled = bool(int(self.model.get(ATTR_SUM_VECTOR, 0)))

        default_color = self.color if self.color else QColor(0, 0, 255)
        sum_color = get_color(self.model, ATTR_SUM_COLOR, QColor(CHAIN_VECTOR_SUM_COLOR))

        r_default = float(self.model.get("length", 25.0))
        phi_default = float(self.model.get("angle", 0.0))

        self._vectors.clear()
        self._sum_vector = None

        curr_x = 0.0
        curr_y = 0.0
        curr_angle = 0.0

        min_x = 0.0
        max_x = 0.0
        min_y = 0.0
        max_y = 0.0

        for i in range(count):
            rel_i = self.model.get(f"relative{i}", None)
            rel = bool(int(rel_i)) if rel_i is not None else relative_default

            posx_key = f"posx{i}"
            posy_key = f"posy{i}"

            if self.model.contains(posx_key) or self.model.contains(posy_key):
                cx = float(self.model.get(posx_key, curr_x + x_pos))
                cy = float(self.model.get(posy_key, curr_y + y_pos))
                if rel:
                    xt = curr_x + cx
                    yt = curr_y + cy
                else:
                    xt = cx - x_pos
                    yt = cy - y_pos
            else:
                r = float(self.model.get(f"length{i}", r_default))
                phi = float(self.model.get(f"angle{i}", phi_default))

                if rel:
                    angle = phi + curr_angle
                else:
                    angle = phi

                xt = curr_x + r * math.cos(angle)
                yt = curr_y - r * math.sin(angle)
                curr_angle = angle

            vec_col = get_color(self.model, f"color{i}", default_color)
            p_from = QPointF(curr_x, curr_y)
            p_to = QPointF(xt, yt)

            self._vectors.append((p_from, p_to, vec_col))

            min_x = min(min_x, curr_x, xt)
            max_x = max(max_x, curr_x, xt)
            min_y = min(min_y, curr_y, yt)
            max_y = max(max_y, curr_y, yt)

            curr_x = xt
            curr_y = yt

        # Vector tổng hợp nếu được bật (Resultant Vector từ origin tới ngọn cuối)
        if self._sum_vector_enabled and count > 0:
            self._sum_vector = (QPointF(0.0, 0.0), QPointF(curr_x, curr_y), sum_color)

        z = self.model.get_int(ATTR_ZORDER, None)
        if z is not None:
            self.setZValue(-float(z))

        self._in_init = True
        self.setPos(x_pos, y_pos)
        self._in_init = False

        margin = max(float(weight) * 6.0, 14.0)
        self._bounding_rect = QRectF(
            min_x - margin,
            min_y - margin,
            max(1.0, max_x - min_x) + 2 * margin,
            max(1.0, max_y - min_y) + 2 * margin
        )

        self.update()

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
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        # Thu tu them: Vectors + Coordinate (BACK noi duoi), General (FRONT chen dau)
        # -> thu tu tab hoan chinh [General, Vectors, Coordinate system].
        pd.add_sheet(MultiVectorElementsSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(ChainVectorPropSheet(pd), PropertyDialog.FRONT)
        return pd
