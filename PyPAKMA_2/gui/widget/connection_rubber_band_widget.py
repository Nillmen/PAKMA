"""
Ánh xạ từ ConnectionRubberBandWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Dây chun đàn hồi hiển thị liên kết tạm thời khi đang kéo thả chuột từ Node nguồn tới Node đích.
"""
import math
from PyQt6.QtWidgets import QGraphicsPathItem
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainterPath, QPen, QColor, QPolygonF, QBrush, QPainter

from util.constants import (
    ARROW_HEAD_SIZE,
    RUBBERBAND_COLOR_SEARCHING, RUBBERBAND_COLOR_VALID,
    RUBBERBAND_COLOR_INVALID, RUBBERBAND_WIDTH
)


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
        self._arrow_color = QColor(RUBBERBAND_COLOR_SEARCHING)

    def set_target_pos(self, scene_pos: QPointF, target_widget=None, is_invalid: bool = False):
        """Cập nhật tọa độ đích và trạng thái kiểm tra tính hợp lệ của liên kết."""
        self.to_widget = target_widget
        if is_invalid:
            self.to_pos = target_widget.scenePos() if target_widget else scene_pos
            self.setPen(self.pen_invalid)
            arrow_color = QColor(RUBBERBAND_COLOR_INVALID)
        elif target_widget and target_widget != self.source:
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
        """Vẽ lại đường dây chun và mũi tên tam giác bám theo chuột xuất phát từ mép viền."""
        if not self.source:
            return

        c1 = self.source.scenePos()
        if hasattr(self.source, "get_boundary_point"):
            p1 = c1 + self.source.get_boundary_point(self.to_pos)
        else:
            p1 = c1

        if self.to_widget and hasattr(self.to_widget, "get_boundary_point"):
            c2 = self.to_widget.scenePos()
            p2 = c2 + self.to_widget.get_boundary_point(p1)
        else:
            p2 = self.to_pos

        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        distance = math.hypot(dx, dy)

        if distance < 6:
            self.setPath(QPainterPath())
            return

        line_path = QPainterPath(p1)
        line_path.lineTo(p2)
        self._line_path = line_path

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
        self._arrow_head = QPolygonF([p2, arrow_p1, arrow_p2])
        self._arrow_color = arrow_color

        combined_path = QPainterPath(line_path)
        combined_path.addPolygon(self._arrow_head)
        self.setPath(combined_path)

    def paint(self, painter, option, widget=None):
        """Vẽ dây chun đàn hồi và đầu mũi tên."""
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        if hasattr(self, "_line_path") and not self._line_path.isEmpty():
            painter.setPen(self.pen())
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(self._line_path)

        if hasattr(self, "_arrow_head") and not self._arrow_head.isEmpty():
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(self._arrow_color))
            painter.drawPolygon(self._arrow_head)

    def remove_self(self):
        """Dọn dẹp dây chun khi hoàn thành hoặc hủy bỏ."""
        if self.scene():
            self.scene().removeItem(self)
