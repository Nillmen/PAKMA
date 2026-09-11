"""
Ánh xạ từ ArrowWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (fatarrow.gif).
Lớp cơ sở cho toàn bộ các mũi tên và lò xo 2 đầu (Arrow, Vector, Spring).
Quản lý 2 điểm mút (Fusspunkt / from và Endpunkt / to) qua ArrowWidgetModifier.
Cho phép xoay 360 độ và co giãn chiều dài tương tác trực tiếp khi kéo điểm ngọn.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF

from gui.widget.widget import Widget
from gui.widget.arrow_widget_modifier import ArrowWidgetModifier
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_ARROW, ARROW_DEFAULT_WIDTH, ARROW_DEFAULT_HEIGHT,
    ARROW_SHAPE_COLOR_FILL, ARROW_SHAPE_COLOR_BORDER, ARROW_SHAPE_BORDER_WIDTH,
    HOTSPOT_FROM, HOTSPOT_TO, ATTR_FROM, ATTR_TO, ATTR_BREADTH
)


class ArrowWidget(Widget):
    """
    Mũi tên khối bản to (Ánh xạ từ ArrowWidget.java / fatarrow.gif).
    Thân dày hình đa giác khối và đầu mũi tên lớn, định hướng tự do 360 độ qua 2 điểm mút.
    """
    PREFIX = SHAPE_PREFIX_ARROW

    def __init__(self, name: str = f"{SHAPE_PREFIX_ARROW}1", parent=None,
                 width: float = ARROW_DEFAULT_WIDTH, height: float = ARROW_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        # Các đối tượng 2 điểm mút không dùng 8 hộp co giãn tĩnh mà dùng ArrowWidgetModifier
        self.is_resizable = False

        self.fill_color = QColor(ARROW_SHAPE_COLOR_FILL)
        self.border_color = QColor(ARROW_SHAPE_COLOR_BORDER)
        self.border_width = ARROW_SHAPE_BORDER_WIDTH
        self.breadth = max(24.0, height)

        # 2 điểm mút cục bộ (Local Coordinates)
        self.p_from = QPointF(0.0, 0.0)
        self.p_to = QPointF(width, 0.0)

        # Khởi tạo dữ liệu from / to trong model nếu chưa có
        if hasattr(self, "model") and self.model:
            pt_from = self.model.get_point(ATTR_FROM, None)
            pt_to = self.model.get_point(ATTR_TO, None)
            if pt_from is not None and pt_to is not None:
                fx, fy = float(pt_from[0]), float(pt_from[1])
                tx, ty = float(pt_to[0]), float(pt_to[1])
                self.setPos(fx, fy)
                self.p_from = QPointF(0.0, 0.0)
                self.p_to = QPointF(tx - fx, ty - fy)
                self.model.put("x", fx)
                self.model.put("y", fy)
            else:
                sp = self.scenePos()
                self.model.set_point(ATTR_FROM, sp.x(), sp.y())
                self.model.set_point(ATTR_TO, sp.x() + width, sp.y())
                self.model.put("x", sp.x())
                self.model.put("y", sp.y())
                self.model.put(ATTR_BREADTH, self.breadth)

        # Bộ điều khiển 2 điểm mút (ArrowWidgetModifier)
        self.arrow_modifier = ArrowWidgetModifier(self)
        self.arrow_modifier.update_positions(self.p_from, self.p_to)

    def boundingRect(self) -> QRectF:
        """Tính toán khung bao quanh động bao phủ cả điểm gốc, ngọn và bề rộng."""
        pad = max(self.breadth, 20.0) + 12.0
        min_x = min(self.p_from.x(), self.p_to.x()) - pad
        min_y = min(self.p_from.y(), self.p_to.y()) - pad
        max_x = max(self.p_from.x(), self.p_to.x()) + pad
        max_y = max(self.p_from.y(), self.p_to.y()) + pad
        return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)

    def start_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Bắt đầu kéo rê điểm mút."""
        pass

    def continue_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Kéo rê điểm mút -> Vừa xoay 360 độ vừa thay đổi chiều dài theo thời gian thực."""
        if spot_type == HOTSPOT_TO:
            local_pos = self.mapFromScene(scene_pos)
            self.set_to_point(local_pos.x(), local_pos.y())
        elif spot_type == HOTSPOT_FROM:
            old_tip_scene = self.mapToScene(self.p_to)
            self.setPos(scene_pos)
            new_tip_local = old_tip_scene - scene_pos
            self.p_from = QPointF(0.0, 0.0)
            self.set_to_point(new_tip_local.x(), new_tip_local.y())

    def end_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Kết thúc kéo rê điểm mút."""
        self.update()

    def set_to_point(self, x: float, y: float):
        """Cập nhật điểm ngọn (To point) và đồng bộ vào WidgetModel."""
        self.prepareGeometryChange()
        self.p_to = QPointF(x, y)

        if hasattr(self, "model") and self.model:
            scene_from = self.mapToScene(self.p_from)
            scene_to = self.mapToScene(self.p_to)
            self.model.set_point(ATTR_FROM, scene_from.x(), scene_from.y())
            self.model.set_point(ATTR_TO, scene_to.x(), scene_to.y())
            self.model.put("x", scene_from.x())
            self.model.put("y", scene_from.y())

        self.arrow_modifier.update_positions(self.p_from, self.p_to)
        self.update()

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            self.arrow_modifier.set_visible(bool(value))
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            if hasattr(self, "model") and self.model:
                new_pos = value
                dx = self.p_to.x() - self.p_from.x()
                dy = self.p_to.y() - self.p_from.y()
                self.model.set_point(ATTR_FROM, new_pos.x(), new_pos.y())
                self.model.set_point(ATTR_TO, new_pos.x() + dx, new_pos.y() + dy)
                self.model.put("x", new_pos.x())
                self.model.put("y", new_pos.y())
        return super().itemChange(change, value)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ mũi tên khối đa giác 360 độ từ p_from đến p_to."""
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        p1 = self.p_from
        p2 = self.p_to

        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        length = math.hypot(dx, dy)
        if length < 1.0:
            length = 1.0

        # Vector đơn vị hướng theo mũi tên
        mx = dx / length
        my = dy / length

        # Vector pháp tuyến vuông góc
        nx = -my
        ny = mx

        breadth = self.breadth
        stem_h2 = breadth * 0.22  # Bề dày nửa thân
        head_h2 = breadth * 0.5   # Bề rộng nửa đầu mũi tên
        head_len = min(length * 0.4, breadth * 1.3)

        # Điểm cổ nối giữa thân và đầu mũi tên
        neck_x = p2.x() - mx * head_len
        neck_y = p2.y() - my * head_len

        # Tạo đa giác thân mũi tên khối 7 điểm chuẩn xác 1:1 theo ArrowWidget.java
        poly = QPolygonF([
            QPointF(p1.x() + nx * stem_h2, p1.y() + ny * stem_h2),
            QPointF(neck_x + nx * stem_h2, neck_y + ny * stem_h2),
            QPointF(neck_x + nx * head_h2, neck_y + ny * head_h2),
            QPointF(p2.x(), p2.y()),  # Đỉnh nhọn mũi tên
            QPointF(neck_x - nx * head_h2, neck_y - ny * head_h2),
            QPointF(neck_x - nx * stem_h2, neck_y - ny * stem_h2),
            QPointF(p1.x() - nx * stem_h2, p1.y() - ny * stem_h2),
        ])

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width,
                            Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPolygon(poly)

        painter.restore()

    def update_from_model(self):
        """Cập nhật tọa độ và kích thước từ model sau khi lưu PropertyDialog."""
        if hasattr(self, "model") and self.model:
            pt_from = self.model.get_point(ATTR_FROM, None)
            pt_to = self.model.get_point(ATTR_TO, None)
            if pt_from is not None and pt_to is not None:
                self.prepareGeometryChange()
                fx, fy = float(pt_from[0]), float(pt_from[1])
                tx, ty = float(pt_to[0]), float(pt_to[1])
                self.setPos(fx, fy)
                self.p_from = QPointF(0.0, 0.0)
                self.p_to = QPointF(tx - fx, ty - fy)
                self.model.put("x", fx)
                self.model.put("y", fy)
                self.arrow_modifier.update_positions(self.p_from, self.p_to)

            b = self.model.get_double(ATTR_BREADTH, -1.0)
            if b > 0:
                self.breadth = b

            c = self.model.get_color("color", None)
            if c:
                if hasattr(self, "fill_color"):
                    self.fill_color = c
                if hasattr(self, "line_color"):
                    self.line_color = c
                if hasattr(self, "head_color"):
                    self.head_color = c
                if hasattr(self, "spring_color"):
                    self.spring_color = c

            bc = self.model.get_color("bordercolor", None)
            if bc and hasattr(self, "border_color"):
                self.border_color = bc

            self.update()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho ArrowWidget (FusspunktSheet, EndpunktSheet, FarbSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.fusspunkt_sheet import FusspunktSheet, EndpunktSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent)
        pd.add_sheet(FusspunktSheet(pd))
        pd.add_sheet(EndpunktSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd
