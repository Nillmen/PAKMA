"""
Ánh xạ từ ConnectionWidget.java, ConnectionLineWidget.java & ConnectionRubberBandWidget.java.
Mũi tên quan hệ liên kết dữ liệu giữa hai Widget trên Tab Model.
Tự động tính toán lại đường vẽ và góc nhọn của mũi tên khi di chuyển các Node.
Hỗ trợ dây chun đàn hồi tương tác (ConnectionRubberBandWidget) khi kéo thả chuột để nối dây.
"""
import math
from PyQt6.QtWidgets import QGraphicsPathItem, QGraphicsItem
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainterPath, QPen, QColor, QPolygonF, QBrush

from util.constants import (
    ARROW_HEAD_SIZE, ARROW_DEST_OFFSET, ARROW_MIN_DISTANCE,
    ARROW_COLOR_NORMAL, ARROW_COLOR_SELECTED,
    ARROW_WIDTH_NORMAL, ARROW_WIDTH_SELECTED,
    RUBBERBAND_COLOR_SEARCHING, RUBBERBAND_COLOR_VALID,
    RUBBERBAND_COLOR_INVALID, RUBBERBAND_WIDTH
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


class ConnectionRubberBandWidget(QGraphicsPathItem):
    """
    Dây chun đàn hồi hiển thị liên kết tạm thời khi đang kéo thả chuột từ Node nguồn tới Node đích.
    Ánh xạ chuẩn 1:1 từ ConnectionRubberBandWidget.java & ConnectionRubberbandStrategy.java.
    """
    def __init__(self, source_widget, parent=None):
        super().__init__(parent)
        self.source = source_widget
        self.to_pos = source_widget.scenePos()
        self.to_widget = None
        self.setZValue(50)  # Nằm trên các đường nối bình thường

        self.pen_searching = QPen(QColor(RUBBERBAND_COLOR_SEARCHING), RUBBERBAND_WIDTH, Qt.PenStyle.DashLine)
        self.pen_valid = QPen(QColor(RUBBERBAND_COLOR_VALID), RUBBERBAND_WIDTH + 0.5, Qt.PenStyle.SolidLine)
        self.pen_invalid = QPen(QColor(RUBBERBAND_COLOR_INVALID), RUBBERBAND_WIDTH, Qt.PenStyle.DashLine)
        self.setPen(self.pen_searching)

    def set_target_pos(self, scene_pos: QPointF, target_widget=None):
        """Cập nhật tọa độ đích và trạng thái kiểm tra tính hợp lệ của liên kết."""
        self.to_widget = target_widget
        if target_widget and target_widget != self.source:
            self.to_pos = target_widget.scenePos()
            self.setPen(self.pen_valid)
            arrow_color = QColor(RUBBERBAND_COLOR_VALID)
        elif target_widget == self.source:
            self.to_pos = scene_pos
            self.setPen(self.pen_invalid)
            arrow_color = QColor(RUBBERBAND_COLOR_INVALID)
        else:
            self.to_pos = scene_pos
            self.setPen(self.pen_searching)
            arrow_color = QColor(RUBBERBAND_COLOR_SEARCHING)

        self._update_path(arrow_color)

    def _update_path(self, arrow_color: QColor):
        """Vẽ lại đường dây chun và mũi tên tam giác bám theo chuột."""
        if not self.source:
            return

        p1 = self.source.scenePos()
        p2 = self.to_pos
        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        distance = math.hypot(dx, dy)

        if distance < 6:
            self.setPath(QPainterPath())
            return

        path = QPainterPath(p1)
        path.lineTo(p2)

        angle = math.atan2(dy, dx)
        arrow_size = ARROW_HEAD_SIZE
        arrow_p1 = p2 - QPointF(
            math.cos(angle - math.pi / 7) * arrow_size,
            math.sin(angle - math.pi / 7) * arrow_size
        )
        arrow_p2 = p2 - QPointF(
            math.cos(angle + math.pi / 7) * arrow_size,
            math.sin(angle + math.pi / 7) * arrow_size
        )
        path.addPolygon(QPolygonF([p2, arrow_p1, arrow_p2]))

        self.setBrush(QBrush(arrow_color))
        self.setPath(path)

    def remove_self(self):
        """Dọn dẹp dây chun khi hoàn thành hoặc hủy bỏ."""
        if self.scene():
            self.scene().removeItem(self)


# Bí danh tương thích ngược
EffectArrow = ConnectionWidget
ConnectionRubberband = ConnectionRubberBandWidget
