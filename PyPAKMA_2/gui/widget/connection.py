"""
Ánh xạ từ ConnectionWidget.java.
Mũi tên quan hệ liên kết dữ liệu giữa hai Widget trên Tab Model.
Tự động tính toán lại đường vẽ và góc nhọn của mũi tên khi di chuyển các Node.
"""
import math
from PyQt6.QtWidgets import QGraphicsPathItem, QGraphicsItem
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainterPath, QPen, QColor, QPolygonF, QBrush

from util.constants import (
    ARROW_HEAD_SIZE, ARROW_DEST_OFFSET, ARROW_MIN_DISTANCE,
    ARROW_COLOR_NORMAL, ARROW_COLOR_SELECTED,
    ARROW_WIDTH_NORMAL, ARROW_WIDTH_SELECTED
)


class ConnectionWidget(QGraphicsPathItem):
    """
    Đường mũi tên liên kết giữa Widget nguồn và Widget đích (Ánh xạ từ ConnectionWidget.java).
    Kế thừa QGraphicsPathItem để tận dụng khả năng vẽ đường cong và mũi tên tối ưu.
    """
    ARROW_SIZE = ARROW_HEAD_SIZE

    def __init__(self, source_widget, dest_widget, parent=None):
        super().__init__(parent)
        self.source = source_widget
        self.dest = dest_widget

        # Đăng ký với 2 widget để nhận thông báo khi chúng di chuyển
        self.source.add_arrow(self)
        self.dest.add_arrow(self)

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
        )
        self.setZValue(-1)  # Nằm bên dưới các Node để không đè lên Icon

        self.pen_normal = QPen(QColor(ARROW_COLOR_NORMAL), ARROW_WIDTH_NORMAL, Qt.PenStyle.SolidLine)
        self.pen_selected = QPen(QColor(ARROW_COLOR_SELECTED), ARROW_WIDTH_SELECTED, Qt.PenStyle.SolidLine)
        self.setPen(self.pen_normal)

        self.update_position()

    def update_position(self):
        """Tính toán lại đường nối và hình mũi tên tam giác khi Node di chuyển."""
        if not self.source or not self.dest:
            return

        p1 = self.source.scenePos()
        p2 = self.dest.scenePos()

        # Đường thẳng từ tâm nguồn đến tâm đích
        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        distance = math.hypot(dx, dy)

        if distance < ARROW_MIN_DISTANCE:
            self.setPath(QPainterPath())
            return

        # Tính toán điểm kết thúc lùi lại một chút để không bị icon của đích đè lên
        offset = ARROW_DEST_OFFSET
        ratio = max(0.0, (distance - offset) / distance)
        end_point = QPointF(p1.x() + dx * ratio, p1.y() + dy * ratio)

        path = QPainterPath(p1)
        path.lineTo(end_point)

        # Tính góc mũi tên
        angle = math.atan2(dy, dx)

        # Vẽ 2 cánh của mũi tên tam giác
        arrow_p1 = end_point - QPointF(
            math.cos(angle - math.pi / 7) * self.ARROW_SIZE,
            math.sin(angle - math.pi / 7) * self.ARROW_SIZE
        )
        arrow_p2 = end_point - QPointF(
            math.cos(angle + math.pi / 7) * self.ARROW_SIZE,
            math.sin(angle + math.pi / 7) * self.ARROW_SIZE
        )

        arrow_head = QPolygonF([end_point, arrow_p1, arrow_p2])
        path.addPolygon(arrow_head)

        self.setPath(path)

    def paint(self, painter, option, widget=None):
        """Vẽ mũi tên với màu sắc tương ứng trạng thái chọn."""
        if self.isSelected():
            self.setPen(self.pen_selected)
            self.setBrush(QBrush(QColor(ARROW_COLOR_SELECTED)))
        else:
            self.setPen(self.pen_normal)
            self.setBrush(QBrush(QColor(ARROW_COLOR_NORMAL)))
        super().paint(painter, option, widget)

    def remove_self(self):
        """Dọn dẹp liên kết khi mũi tên bị xóa."""
        if self.source:
            self.source.remove_arrow(self)
        if self.dest:
            self.dest.remove_arrow(self)
        if self.scene():
            self.scene().removeItem(self)


# Bí danh tương thích ngược
EffectArrow = ConnectionWidget
