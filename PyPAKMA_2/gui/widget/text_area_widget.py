"""
Ánh xạ từ TextAreaWidget.java & TextViewWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Khung văn bản đa dòng (Multi-line Text Area) hỗ trợ căn lề, định dạng HTML và tự động xuống dòng.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import (QPainter, QColor, QPen, QBrush, QFont, QTextDocument,
                         QTextCursor, QTextCharFormat, QTextOption)

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    SHAPE_PREFIX_TEXTAREA, TEXTAREA_DEFAULT_WIDTH, TEXTAREA_DEFAULT_HEIGHT,
    TEXTAREA_COLOR_BG, TEXTAREA_COLOR_BORDER, TEXTAREA_COLOR_TEXT,
    ATTR_HTML, ATTR_ALIGN, ATTR_TEXT, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM,
    ATTR_FONT_FAMILY, ATTR_FONT_SIZE, ATTR_FONT_STYLE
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

        # FT-04: Text dong (apply_simulation_step ghi vao self.content).
        self.content = None

        # Khoi tao noi dung mau mac dinh
        if not self.model.contains("text"):
            self.model.put("text", "Formatted Text Area\n\u2022 Line 1: Physics notes\n\u2022 Line 2: Simulation info")
            self.model.put(ATTR_HTML, False)
            self.model.put(ATTR_ALIGN, 0)  # 0: Trai, 1: Giua, 2: Phai
            self.model.put(ATTR_FONT_SIZE, 10)
            self.model.put(ATTR_FONT_FAMILY, SHAPE_FONT_FAMILY)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ khung nền (Ánh xạ chuẩn TextAreaWidget.java: Mặc định trong suốt, chỉ tô khi có bgcolor)
        bg_val = self.model.get("bgcolor") or self.model.get("bgColor")
        if bg_val:
            bg_col = get_color(self.model, "bgcolor", QColor(255, 255, 255))
            painter.setBrush(QBrush(bg_col))
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)

        border_val = self.model.get("bordercolor") or self.model.get("borderColor")
        if border_val:
            border_col = get_color(self.model, "bordercolor", QColor(180, 180, 180))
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

        # 2. Ve noi dung van ban da dong (Mau chu lay tu self.color - mac dinh den)
        text_content = (self.content if self.content is not None
                        else str(self.model.get("text", "")))
        is_html = self.model.get_bool(ATTR_HTML, False)
        try:
            align_mode = int(self.model.get(ATTR_ALIGN, 0) or 0)
        except (TypeError, ValueError):
            align_mode = 0

        content_rect = r.adjusted(2.0, 2.0, -2.0, -2.0)

        font_family = str(self.model.get(ATTR_FONT_FAMILY, SHAPE_FONT_FAMILY))
        if font_family.lower() in ("sans serif", "sansserif"):
            font_family = "sans-serif"
        try:
            font_size = max(8, int(self.model.get(ATTR_FONT_SIZE, 10)))
        except (TypeError, ValueError):
            font_size = 10
        font = QFont(font_family)
        font.setPixelSize(font_size)
        try:
            font_style = int(self.model.get(ATTR_FONT_STYLE, 0))
        except (TypeError, ValueError):
            font_style = 0
        if font_style & 1:
            font.setBold(True)
        if font_style & 2:
            font.setItalic(True)
        painter.setFont(font)

        text_color = self.color if self.color else QColor(0, 0, 0)

        if is_html:
            # Render tài liệu HTML phong phú: căn lề + màu chữ + clip trong khung
            doc = QTextDocument()
            doc.setDefaultFont(font)
            # FT-06: Qt dat documentMargin = 4 px -> lech 4 px va wrap hep 8 px.
            doc.setDocumentMargin(0)
            align_css = "left"
            if align_mode == 1:
                align_css = "center"
            elif align_mode == 2:
                align_css = "right"
            doc.setTextWidth(content_rect.width())
            # FT-01: Qt bo qua "text-align" trong style sheet -> boc noi dung
            # trong <div align=...> truoc setHtml (dung cach JPAKMA TextAreaWidget.java).
            # FT-03: rule "color" cua body cung bi bo qua -> boc them <span color>.
            html_text = text_content
            if "<html" not in html_text.lower():
                html_text = (f"<div align=\"{align_css}\">"
                             f"<span style=\"color:{text_color.name()}\">{html_text}</span>"
                             f"</div>")
            doc.setHtml(html_text)
            cursor = QTextCursor(doc)
            # FT-01: ep alignment cho moi block (khong tin <div align> cua
            # bo doc HTML) va cung kieu ngat dong nhu nhanh plain text.
            option = QTextOption()
            option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
            option.setAlignment(self._qalign(align_mode))
            doc.setDefaultTextOption(option)
            qalign = self._qalign(align_mode)
            cursor.beginEditBlock()
            block = doc.begin()
            while block.isValid():
                fmt = block.blockFormat()
                fmt.setAlignment(qalign)
                cursor.setPosition(block.position())
                cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
                cursor.mergeBlockFormat(fmt)
                block = block.next()
            cursor.endEditBlock()
            # FT-03: nap mau cua widget cho phan chua tu dat mau trong HTML
            # (can khi nguoi dung ty viet the <html> -> khong boc <span>).
            self._apply_text_color(doc, cursor, text_color)
            self._draw_doc_in_frame(painter, doc, content_rect)
        else:
            # Văn bản thường: dung chung QTextDocument voi nhanh HTML de hai
            # che do xuong dong giong het nhau (WrapAtWordBoundaryOrAnywhere:
            # chuoi dai khong dau cach cung duoc ngat, drawText chi ngat tai
            # khoang trang).
            doc = QTextDocument()
            doc.setDefaultFont(font)
            doc.setDocumentMargin(0)
            doc.setPlainText(text_content)
            doc.setTextWidth(content_rect.width())
            option = QTextOption()
            option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
            option.setAlignment(self._qalign(align_mode))
            doc.setDefaultTextOption(option)
            # Qt cung bo qua rule "color" cua body voi plain text -> nap tu go.
            self._apply_text_color(doc, QTextCursor(doc), text_color)
            self._draw_doc_in_frame(painter, doc, content_rect)

        painter.restore()

    @staticmethod
    def _qalign(align_mode: int) -> Qt.AlignmentFlag:
        if align_mode == 1:
            return Qt.AlignmentFlag.AlignHCenter
        if align_mode == 2:
            return Qt.AlignmentFlag.AlignRight
        return Qt.AlignmentFlag.AlignLeft

    @staticmethod
    def _draw_doc_in_frame(painter: QPainter, doc: QTextDocument, content_rect: QRectF,
                           offset: float = 0.0):
        """Ve QTextDocument vao khung chu, cat phan tran ra ngoai (FT-05).

        `offset` day noi dung len tren (pixel) — TextViewWidget dung khi cuon.
        """
        painter.save()
        painter.setClipRect(content_rect)
        painter.translate(content_rect.left(), content_rect.top() - offset)
        doc.drawContents(painter)
        painter.restore()

    @staticmethod
    def _apply_text_color(doc, cursor: QTextCursor, text_color: QColor):
        """FT-03: to mau chu cua widget len toan bo noi dung (HTML or plain).

        Qt bo qua rule "color" cua the <body> trong default style sheet ca khi
        setHtml() lan setPlainText(), nen phai nap QTextCharFormat truc tiep.
        Phan nguoi dung tu dat mau (foreground() = SolidPattern) duoc giu nguyen.
        Doan duoc thu nhat truoc roi moi gop dinh dang de khong lam hong
        vong lap duyet fragment.
        """
        fmt = QTextCharFormat()
        fmt.setForeground(QBrush(text_color))
        runs = []
        start = None
        block = doc.begin()
        while block.isValid():
            it = block.begin()
            while not it.atEnd():
                frag = it.fragment()
                if frag.isValid() and frag.length() > 0:
                    explicit = (frag.charFormat().foreground().style()
                                == Qt.BrushStyle.SolidPattern)
                    if explicit:
                        if start is not None:
                            runs.append((start, frag.position()))
                            start = None
                    elif start is None:
                        start = frag.position()
                it += 1
            if start is not None:
                runs.append((start, block.position() + block.length() - 1))
                start = None
            block = block.next()
        cursor.beginEditBlock()
        for begin, end in runs:
            if end > begin:
                cursor.setPosition(begin)
                cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
                cursor.mergeCharFormat(fmt)
        cursor.endEditBlock()

    def update_from_model(self):
        """FT-04: Reset text dong khi mo file / luu Properties."""
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            script_txt = (self.model.get_string(ATTR_TEXT_SCRIPT, "")
                          or self.model.get_string(ATTR_TEXT_TERM, ""))
            if script_txt:
                # Khi chua chay mo phong: hien nguyen bieu thuc (giong TextWidget)
                self.content = script_txt
            else:
                self.content = self.model.get_string(ATTR_TEXT, "")
            self.update()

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
