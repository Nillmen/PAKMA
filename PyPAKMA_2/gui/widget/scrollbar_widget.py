"""
Ánh xạ từ ScrollbarWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (scrollbar.gif).
Thanh trượt điều khiển số liệu trên Canvas hoạt họa.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY,
    INPUT_PREFIX_SCROLLBAR, SCROLLBAR_DEFAULT_WIDTH, SCROLLBAR_DEFAULT_HEIGHT,
    SCROLLBAR_COLOR_TRACK, SCROLLBAR_COLOR_THUMB, SCROLLBAR_COLOR_BORDER
)


class ScrollbarWidget(Widget):
    """
    Thanh trượt điều khiển số liệu trên Canvas (Ánh xạ từ ScrollbarWidget.java / scrollbar.gif).
    """
    PREFIX = INPUT_PREFIX_SCROLLBAR

    def __init__(self, name: str = f"{INPUT_PREFIX_SCROLLBAR}1", parent=None,
                 width: float = SCROLLBAR_DEFAULT_WIDTH, height: float = SCROLLBAR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # Rãnh trượt (Track)
        painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_TRACK)))
        painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 1.2))
        painter.drawRoundedRect(r, 4.0, 4.0)

        # Con trượt (Thumb) ở giữa
        thumb_w = min(40.0, r.width() * 0.3)
        thumb_rect = QRectF(r.center().x() - thumb_w / 2, r.top() + 2, thumb_w, r.height() - 4)
        painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_THUMB)))
        painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 1.0))
        painter.drawRoundedRect(thumb_rect, 3.0, 3.0)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 4.0, 4.0)

        painter.setFont(QFont(SHAPE_FONT_FAMILY, 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(thumb_rect, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()
