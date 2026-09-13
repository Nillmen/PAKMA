"""
Ánh xạ từ TextAreaWidget.java & TextViewWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Khung văn bản đa dòng (Multi-line Text Area) hỗ trợ căn lề, định dạng HTML và tự động xuống dòng.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QTextDocument

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    SHAPE_PREFIX_TEXTAREA, TEXTAREA_DEFAULT_WIDTH, TEXTAREA_DEFAULT_HEIGHT,
    TEXTAREA_COLOR_BG, TEXTAREA_COLOR_BORDER, TEXTAREA_COLOR_TEXT,
    ATTR_HTML, ATTR_ALIGN
)


class TextAreaWidget(Widget):
    """
    Khung ghi chú văn bản đa dòng phong phú trên Canvas (Ánh xạ từ TextAreaWidget.java / textarea.gif).
    """
    PREFIX = SHAPE_PREFIX_TEXTAREA

    def __init__(self, name: str = f"{SHAPE_PREFIX_TEXTAREA}1", parent=None,
                 width: float = TEXTAREA_DEFAULT_WIDTH, height: float = TEXTAREA_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self._init_handles()

        # Khởi tạo nội dung mẫu mặc định
        if not self.model.contains("text"):
            self.model.put("text", "Formatted Text Area\n• Line 1: Physics notes\n• Line 2: Simulation info")
            self.model.put(ATTR_HTML, False)
            self.model.put(ATTR_ALIGN, 0)  # 0: Trái, 1: Giữa, 2: Phải
            self.model.put("fontsize", 10)
            self.model.put("fontfamily", SHAPE_FONT_FAMILY)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ khung nền
        fill_col = self.color if self.color else QColor(TEXTAREA_COLOR_BG)
        painter.setBrush(QBrush(fill_col))
        border_col = self.model.get("bordercolor", TEXTAREA_COLOR_BORDER)
        painter.setPen(QPen(QColor(border_col), 1.2))
        painter.drawRoundedRect(r, 4.0, 4.0)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 4.0, 4.0)

        # 2. Vẽ nội dung văn bản đa dòng
        text_content = str(self.model.get("text", ""))
        is_html = self.model.get(ATTR_HTML, False)
        align_mode = int(self.model.get(ATTR_ALIGN, 0))

        content_rect = r.adjusted(6.0, 6.0, -6.0, -6.0)

        font_family = str(self.model.get("fontfamily", SHAPE_FONT_FAMILY))
        font_size = int(self.model.get("fontsize", 10))
        font = QFont(font_family, font_size)
        painter.setFont(font)

        if is_html:
            # Render tài liệu HTML phong phú
            doc = QTextDocument()
            doc.setDefaultFont(font)
            doc.setTextWidth(content_rect.width())
            doc.setHtml(text_content)
            painter.translate(content_rect.topLeft())
            doc.drawContents(painter)
        else:
            # Render văn bản thường tự xuống dòng
            flags = Qt.TextFlag.TextWordWrap
            if align_mode == 1:
                flags |= Qt.AlignmentFlag.AlignHCenter
            elif align_mode == 2:
                flags |= Qt.AlignmentFlag.AlignRight
            else:
                flags |= Qt.AlignmentFlag.AlignLeft
            flags |= Qt.AlignmentFlag.AlignTop

            painter.setPen(QPen(QColor(TEXTAREA_COLOR_TEXT)))
            painter.drawText(content_rect, flags, text_content)

        painter.restore()
