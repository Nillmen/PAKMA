"""
Ánh xạ từ PinWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Chốt ghim trục quay cơ học (Mechanical Pivot Pin) định vị tâm quay cho các đối tượng trên Canvas.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_PIN, PIN_DIAMETER, PIN_COLOR_DEFAULT, PIN_COLOR_BORDER, PIN_COLOR_CENTER,
    ATTR_RIGID_CONNECTION, ATTR_ANGLE
)


class PinWidget(Widget):
    """
    Chốt ghim trục quay cơ học (Ánh xạ từ PinWidget.java / pinpoint.gif).
    Đường kính cố định 18px, đĩa tròn vàng kim, tâm đen và kim chỉ góc quay phi.
    """
    PREFIX = GAUGE_PREFIX_PIN

    def __init__(self, name: str = f"{GAUGE_PREFIX_PIN}1", parent=None,
                 width: float = PIN_DIAMETER, height: float = PIN_DIAMETER):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # Chốt ghim có kích thước cố định chuẩn 18px

        # Cấu hình mặc định trong WidgetModel
        if not self.model.contains(ATTR_RIGID_CONNECTION):
            self.model.put(ATTR_RIGID_CONNECTION, 1)
            self.model.put(ATTR_ANGLE, 0.0)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        d = PIN_DIAMETER
        center_x = r.x() + d / 2.0
        center_y = r.y() + d / 2.0

        # Viền chọn sáng khi chốt được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.5, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawEllipse(QPointF(center_x, center_y), d / 2.0 + 3.0, d / 2.0 + 3.0)

        # 1. Đĩa tròn ngoài màu vàng kim đặc trưng
        pin_color = self.color if self.color else QColor(PIN_COLOR_DEFAULT)
        painter.setBrush(QBrush(pin_color))
        painter.setPen(QPen(QColor(PIN_COLOR_BORDER), 1.2))
        painter.drawEllipse(QPointF(center_x, center_y), d / 2.0 - 0.5, d / 2.0 - 0.5)

        # 2. Lỗ tâm trục tròn màu đen ở giữa (đường kính d / 3 = 6px)
        inner_radius = d / 6.0
        painter.setBrush(QBrush(QColor(PIN_COLOR_CENTER)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), inner_radius, inner_radius)

        # 3. Kim chỉ hướng góc quay (Radial angle line)
        phi = float(self.model.get(ATTR_ANGLE, 0.0))
        arm_len = d / 3.0 + 1.0
        tip_x = center_x + arm_len * math.cos(phi)
        tip_y = center_y + arm_len * math.sin(phi)
        painter.setPen(QPen(QColor(PIN_COLOR_CENTER), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(center_x, center_y), QPointF(tip_x, tip_y))

        painter.restore()
