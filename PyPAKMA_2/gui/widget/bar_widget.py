"""
Ánh xạ từ BarWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (bar.gif).
Thanh chắn / Thước đo chữ nhật tùy biến màu sắc và co giãn.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_BAR, BAR_DEFAULT_WIDTH, BAR_DEFAULT_HEIGHT,
    BAR_COLOR_FILL, BAR_COLOR_BORDER, BAR_BORDER_WIDTH
)


class BarWidget(Widget):
    """
    Thanh chắn / Thước đo chữ nhật (Ánh xạ từ BarWidget.java / bar.gif).
    """
    PREFIX = SHAPE_PREFIX_BAR

    def __init__(self, name: str = f"{SHAPE_PREFIX_BAR}1", parent=None,
                 width: float = BAR_DEFAULT_WIDTH, height: float = BAR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.fill_color = QColor(BAR_COLOR_FILL)
        self.border_color = QColor(BAR_COLOR_BORDER)
        self.border_width = BAR_BORDER_WIDTH

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, QFont.Weight.Bold))
        painter.setPen(QPen(self.border_color))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()
