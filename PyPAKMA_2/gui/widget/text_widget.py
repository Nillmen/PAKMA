"""
Ánh xạ từ TextWidget.java & TextAreaWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (text.gif).
Hộp văn bản / Ghi chú trên Canvas hoạt họa.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    SHAPE_PREFIX_TEXT, TEXT_DEFAULT_WIDTH, TEXT_DEFAULT_HEIGHT,
    TEXT_COLOR_BG, TEXT_COLOR_BORDER, TEXT_COLOR_TEXT, TEXT_DEFAULT_CONTENT
)


class TextWidget(Widget):
    """
    Hộp văn bản / Ghi chú trên Canvas (Ánh xạ từ TextWidget.java & TextAreaWidget.java / text.gif).
    """
    PREFIX = SHAPE_PREFIX_TEXT

    def __init__(self, name: str = f"{SHAPE_PREFIX_TEXT}1", parent=None,
                 width: float = TEXT_DEFAULT_WIDTH, height: float = TEXT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.content = TEXT_DEFAULT_CONTENT
        self.text_color = QColor(TEXT_COLOR_TEXT)

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r, 4.0, 4.0)
        else:
            painter.setPen(QPen(QColor(TEXT_COLOR_BORDER), 1.0, Qt.PenStyle.DotLine))
            painter.setBrush(QBrush(QColor(TEXT_COLOR_BG)))
            painter.drawRoundedRect(r, 4.0, 4.0)

        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Normal))
        painter.setPen(QPen(self.text_color))
        display_text = f"{self.name}: {self.content}"
        painter.drawText(r.adjusted(6, 2, -6, -2), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, display_text)

        painter.restore()
