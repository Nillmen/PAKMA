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
        self.supports_shear = True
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

        # 1. Vẽ khung nền (Ánh xạ chuẩn TextAreaWidget.java: Mặc định trong suốt, chỉ tô khi có bgcolor)
        bg_val = self.model.get("bgcolor") or self.model.get("bgColor")
        if bg_val:
            bg_col = self.model.get_color("bgcolor", QColor(255, 255, 255))
            painter.setBrush(QBrush(bg_col))
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)

        border_val = self.model.get("bordercolor") or self.model.get("borderColor")
        if border_val:
            border_col = self.model.get_color("bordercolor", QColor(180, 180, 180))
            painter.setPen(QPen(border_col, 1.0))
            painter.drawRect(r)
        elif self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r)
        else:
            # Khung viền mờ màu xám trong chế độ thiết kế (như Java JPAKMA: Color.gray)
            painter.setPen(QPen(QColor(200, 200, 200), 1.0))
            painter.drawRect(r)

        # 2. Vẽ nội dung văn bản đa dòng (Màu chữ lấy từ self.color - mặc định đen)
        text_content = str(self.model.get("text", ""))
        is_html = self.model.get(ATTR_HTML, False)
        align_mode = int(self.model.get(ATTR_ALIGN, 0))

        content_rect = r.adjusted(2.0, 2.0, -2.0, -2.0)

        font_family = str(self.model.get("fontfamily", SHAPE_FONT_FAMILY))
        if font_family.lower() in ("sans serif", "sansserif"):
            font_family = "sans-serif"
        font_size = max(8, int(self.model.get("fontsize", 10)))
        font = QFont(font_family)
        font.setPixelSize(font_size)
        font_style = int(self.model.get("fontstyle", 0))
        if font_style & 1:
            font.setBold(True)
        if font_style & 2:
            font.setItalic(True)
        painter.setFont(font)

        text_color = self.color if self.color else QColor(0, 0, 0)

        if is_html:
            # Render tài liệu HTML phong phú với màu chữ đồng bộ và căn lề chuẩn
            doc = QTextDocument()
            doc.setDefaultFont(font)
            align_css = "left"
            if align_mode == 1:
                align_css = "center"
            elif align_mode == 2:
                align_css = "right"
            doc.setDefaultStyleSheet(f"body {{ color: {text_color.name()}; text-align: {align_css}; margin: 0; padding: 0; }}")
            doc.setTextWidth(content_rect.width())
            doc.setHtml(text_content)
            painter.save()
            painter.translate(content_rect.topLeft())
            doc.drawContents(painter)
            painter.restore()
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

            painter.setPen(QPen(text_color))
            painter.drawText(content_rect, flags, text_content)

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho TextAreaWidget (Text, Ort, Farb,
        Coordinate system, Event script).
        Khop JPAKMA: TextAreaWidget extends BorderWidget -> AnimWidgetBase nen CO
        tab Coordinate system."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.text_sheet import TextAreaSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # JPAKMA TextAreaWidget.java: addSheet(new TextAreaSheet(pd, LT("Text")), FRONT).
        # TextAreaSheet = TextSheet + HTML mode + Alignment (khac TextWidget).
        pd.add_sheet(TextAreaSheet(pd), PropertyDialog.FRONT)
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd
