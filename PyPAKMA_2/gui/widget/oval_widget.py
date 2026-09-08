"""
Ánh xạ từ OvalWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Khối hình bầu dục / quả cầu tròn đồ họa tùy biến màu sắc và co giãn 8 chiều.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_OVAL, OVAL_DEFAULT_WIDTH, OVAL_DEFAULT_HEIGHT,
    OVAL_COLOR_FILL, OVAL_COLOR_BORDER, OVAL_BORDER_WIDTH
)


class OvalWidget(Widget):
    """
    Khối hình bầu dục / quả cầu tròn đồ họa (Ánh xạ từ OvalWidget.java).
    """
    PREFIX = SHAPE_PREFIX_OVAL

    def __init__(self, name: str = f"{SHAPE_PREFIX_OVAL}1", parent=None,
                 width: float = OVAL_DEFAULT_WIDTH, height: float = OVAL_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        # Thuộc tính thẩm mỹ từ constants
        self.fill_color = QColor(OVAL_COLOR_FILL)
        self.border_color = QColor(OVAL_COLOR_BORDER)
        self.border_width = OVAL_BORDER_WIDTH

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ hình Elip
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawEllipse(r)

        # 2. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawEllipse(r.adjusted(1, 1, -1, -1))

        # 3. Vẽ nhãn tên ở tâm
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QPen(self.border_color))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()
