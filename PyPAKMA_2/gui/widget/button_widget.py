"""
Ánh xạ từ ButtonWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (button.gif).
Nút bấm tương tác trên Canvas hoạt họa.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    INPUT_PREFIX_BUTTON, BUTTON_DEFAULT_WIDTH, BUTTON_DEFAULT_HEIGHT,
    BUTTON_COLOR_BG, BUTTON_COLOR_BORDER, BUTTON_COLOR_TEXT
)


class ButtonWidget(Widget):
    """
    Nút bấm tương tác trên Canvas (Ánh xạ từ ButtonWidget.java / button.gif).
    """
    PREFIX = INPUT_PREFIX_BUTTON

    def __init__(self, name: str = f"{INPUT_PREFIX_BUTTON}1", parent=None,
                 width: float = BUTTON_DEFAULT_WIDTH, height: float = BUTTON_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        painter.setBrush(QBrush(QColor(BUTTON_COLOR_BG)))
        painter.setPen(QPen(QColor(BUTTON_COLOR_BORDER), 1.5))
        painter.drawRoundedRect(r, 5.0, 5.0)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 5.0, 5.0)

        text = self.model.get("text", "")
        if text:
            painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Bold))
            painter.setPen(QPen(QColor(BUTTON_COLOR_TEXT)))
            painter.drawText(r, Qt.AlignmentFlag.AlignCenter, str(text))

        painter.restore()
