"""
Ánh xạ từ ArrowWidgetModifier.java và ArrowWidgetControl.java
trong de.uniwuerzburg.physik.pakma.gui.widget và gui.control.

Bộ điều khiển 2 điểm mút dành cho Vector, Arrow và Spring:
- Điểm đuôi (Fusspunkt / from / SPOT_FROM): Điều chỉnh gốc đặt của vector / lò xo.
- Điểm ngọn (Endpunkt / to / SPOT_TO): Vừa xoay 360 độ đổi hướng vừa co giãn chiều dài theo con trỏ chuột.
- Thân đối tượng: Kéo rê di chuyển tịnh tiến cả 2 đầu vector đồng thời.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsEllipseItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QCursor

from util.constants import (
    HOTSPOT_NONE, HOTSPOT_FROM, HOTSPOT_TO,
    ARROW_HANDLE_SIZE, ARROW_HANDLE_BORDER_WIDTH,
    COLOR_ARROW_HANDLE_FILL, COLOR_ARROW_HANDLE_BORDER, COLOR_ARROW_HANDLE_ACTIVE,
    ATTR_FROM, ATTR_TO
)


class ArrowHandle(QGraphicsEllipseItem):
    """
    Điểm neo hình tròn tại đầu mút vector (Ánh xạ từ HotSpot trong ArrowWidgetModifier.java).
    """
    def __init__(self, spot_type: int, parent_widget: "QGraphicsItem"):
        size = ARROW_HANDLE_SIZE
        # Đặt tâm vòng tròn tại (0, 0)
        super().__init__(-size / 2, -size / 2, size, size, parent_widget)
        self.spot_type = spot_type
        self.widget = parent_widget

        self.setBrush(QBrush(QColor(COLOR_ARROW_HANDLE_FILL)))
        self.setPen(QPen(QColor(COLOR_ARROW_HANDLE_BORDER), ARROW_HANDLE_BORDER_WIDTH))
        self.setZValue(50)  # Nổi trên hình vẽ thân vector
        self.setCursor(QCursor(Qt.CursorShape.CrossCursor))
        self.setAcceptHoverEvents(True)
        self.setVisible(False)

        self._is_hovered = False

    def hoverEnterEvent(self, event):
        self._is_hovered = True
        self.setPen(QPen(QColor(COLOR_ARROW_HANDLE_ACTIVE), ARROW_HANDLE_BORDER_WIDTH + 0.5))
        self.setBrush(QBrush(QColor(COLOR_ARROW_HANDLE_ACTIVE)))
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._is_hovered = False
        self.setPen(QPen(QColor(COLOR_ARROW_HANDLE_BORDER), ARROW_HANDLE_BORDER_WIDTH))
        self.setBrush(QBrush(QColor(COLOR_ARROW_HANDLE_FILL)))
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if hasattr(self.widget, "start_dragging_endpoint"):
                self.widget.start_dragging_endpoint(self.spot_type, event.scenePos())
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if hasattr(self.widget, "continue_dragging_endpoint"):
            self.widget.continue_dragging_endpoint(self.spot_type, event.scenePos())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if hasattr(self.widget, "end_dragging_endpoint"):
            self.widget.end_dragging_endpoint(self.spot_type, event.scenePos())
            event.accept()
            return
        super().mouseReleaseEvent(event)


class ArrowWidgetModifier:
    """
    Quản lý bộ 2 điểm neo đầu mút cho các lớp kế thừa từ ArrowWidget (Vector, FatArrow, Spring).
    """
    def __init__(self, target_widget):
        self.widget = target_widget
        self.from_handle = ArrowHandle(HOTSPOT_FROM, target_widget)
        self.to_handle = ArrowHandle(HOTSPOT_TO, target_widget)

    def update_positions(self, from_pos: QPointF, to_pos: QPointF):
        """Cập nhật tọa độ cục bộ của 2 điểm neo theo from và to."""
        if math.isnan(from_pos.x()) or math.isnan(from_pos.y()):
            from_pos = QPointF(0.0, 0.0)
        if math.isnan(to_pos.x()) or math.isnan(to_pos.y()):
            to_pos = from_pos
        self.from_handle.setPos(from_pos)
        self.to_handle.setPos(to_pos)

    def set_visible(self, visible: bool):
        """Ẩn / hiện 2 điểm neo khi vùng chọn thay đổi."""
        self.from_handle.setVisible(visible)
        self.to_handle.setVisible(visible)

    def is_visible(self) -> bool:
        return self.from_handle.isVisible()
