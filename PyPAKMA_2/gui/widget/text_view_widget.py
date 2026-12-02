"""
Ánh xạ từ TextViewWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (textview.gif).
Khung XEM văn bản / HTML CHỈ ĐỌC trên Canvas hoạt họa.

Khác TextAreaWidget (khung ghi chú sửa được tại chỗ), đây là "trang xem": nội dung
lấy từ thuộc tính ``text`` hoặc từ tệp trong ``url``. JPAKMA nhúng một JEditorPane
thật nên có thanh cuộn và bấm được liên kết; PyPAKMA vẽ trên QGraphicsScene nên:
  - cuộn bằng lăn chuột (WidgetView chuyển tiếp sự kiện cho widget này),
  - liên kết trong HTML chỉ hiển thị, không mở trình duyệt,
  - địa chỉ mạng (http/https) chỉ hiện địa chỉ, không tải qua mạng.
"""
import os
from typing import Optional, Tuple

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import (QColor, QFont, QPainter, QPen, QTextCursor,
                         QTextDocument, QTextOption)
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget

from gui.widget.text_area_widget import TextAreaWidget
from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_COLOR, ATTR_DASHES,
    ATTR_HTML, ATTR_TEXT, ATTR_URL,
    COLOR_SELECTION_BORDER, SHAPE_FONT_FAMILY, SHAPE_PREFIX_TEXTVIEW,
    TEXTVIEW_COLOR_BG, TEXTVIEW_COLOR_BORDER, TEXTVIEW_COLOR_TEXT,
    TEXTVIEW_DEFAULT_BORDER, TEXTVIEW_DEFAULT_CONTENT, TEXTVIEW_DEFAULT_HEIGHT,
    TEXTVIEW_DEFAULT_WIDTH, TEXTVIEW_FONT_SIZE, TEXTVIEW_HTML_SUFFIXES,
    TEXTVIEW_PADDING, TEXTVIEW_SCROLL_STEP,
)
from util.dash_utils import parse_dash_pattern
from util.i18n import tr
from util.path_util import local_path_from_source

# Nguồn nội dung: (văn bản, là HTML?, khoá nhận dạng để cache document).
SourceSpec = Tuple[str, bool, tuple]


def _looks_like_html(text: str) -> bool:
    """Java TextViewWidget.setText(): chuỗi bắt đầu bằng <html> là trang HTML."""
    stripped = (text or "").lstrip().lower()
    return stripped.startswith("<html") or stripped.startswith("<!doctype html")


class TextViewWidget(Widget):
    """
    Khung xem văn bản / HTML chỉ đọc (Ánh xạ TextViewWidget.java / textview.gif).
    """

    PREFIX = SHAPE_PREFIX_TEXTVIEW
    # Tab TextViewSheet quản lý độ dày khung (ATTR_BORDER) -> tránh trùng ghi đè ở Display.
    supports_border_width = False

    def __init__(self, name: str = f"{SHAPE_PREFIX_TEXTVIEW}1", parent=None,
                 width: float = TEXTVIEW_DEFAULT_WIDTH,
                 height: float = TEXTVIEW_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = False
        self.has_labels = True
        self.fill_color = QColor(TEXTVIEW_COLOR_BG)
        self.border_color = QColor(TEXTVIEW_COLOR_BORDER)
        self._init_handles()

        # Trạng thái xem: chỉ là vị trí cuộn tạm thời, KHÔNG lưu vào .pap.
        self._scroll = 0.0
        self._doc: Optional[QTextDocument] = None
        self._doc_key = None
        self._file_signature = None
        self._file_text = ""

        # Nội dung mẫu: JEditorPane của Java mở trang trắng; PyPAKMA để sẵn một
        # trang HTML ngắn cho người dùng thấy ngay công dụng của khung xem.
        if not self.model.contains(ATTR_TEXT):
            self.model.put(ATTR_TEXT, TEXTVIEW_DEFAULT_CONTENT)
            self.model.put(ATTR_HTML, True)
            self.model.put(ATTR_BORDER, TEXTVIEW_DEFAULT_BORDER)
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)

    # ------------------------------------------------------------------ nguồn
    def source_spec(self) -> SourceSpec:
        """(nội dung, là HTML?, khoá nhận dạng) của trang đang xem.

        Ưu tiên ``url`` (tệp cục bộ, tự nạp lại khi tệp đổi), sau đó tới
        ``text`` trong model.
        """
        url = self.model.get_string(ATTR_URL, "").strip()
        forced_html = self.model.get_bool(ATTR_HTML, False)

        if not url:
            text = self.model.get_string(ATTR_TEXT, "")
            return text, forced_html or _looks_like_html(text), ("text", text, forced_html)

        path = local_path_from_source(url)
        if path is None:
            # Địa chỉ mạng/giao thức khác: hiển thị chính địa chỉ làm nội dung.
            return url, False, ("remote", url)

        try:
            stat = os.stat(path)
        except OSError:
            return self._file_error(url), False, ("missing", url)

        signature = ("file", path, stat.st_mtime_ns, stat.st_size)
        if signature != self._file_signature:
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as handle:
                    self._file_text = handle.read()
            except OSError:
                self._file_text = self._file_error(url)
            self._file_signature = signature

        is_html = (forced_html
                   or path.lower().endswith(TEXTVIEW_HTML_SUFFIXES)
                   or _looks_like_html(self._file_text))
        return self._file_text, is_html, signature

    @staticmethod
    def _file_error(url: str) -> str:
        return tr("widget.textview.file_missing", "Cannot open file: {path}", path=url)

    def document(self, width: float) -> QTextDocument:
        """QTextDocument dựng sẵn cho bề rộng khung (cache theo nội dung + cỡ)."""
        text, is_html, signature = self.source_spec()
        key = (round(width, 2), is_html, signature)
        if self._doc is not None and self._doc_key == key:
            return self._doc

        doc = QTextDocument()
        font = QFont(SHAPE_FONT_FAMILY)
        font.setPixelSize(TEXTVIEW_FONT_SIZE)
        doc.setDefaultFont(font)
        # FT-06: Qt đặt documentMargin = 4 px -> lệch lề và hẹp dòng.
        doc.setDocumentMargin(0)
        if is_html:
            doc.setHtml(text)
        else:
            doc.setPlainText(text)
        doc.setTextWidth(max(1.0, width))

        option = QTextOption()
        option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        option.setAlignment(Qt.AlignmentFlag.AlignLeft)
        doc.setDefaultTextOption(option)
        # FT-03: Qt bỏ qua rule color của <body> -> nạp màu chữ trực tiếp.
        TextAreaWidget._apply_text_color(doc, QTextCursor(doc),
                                         QColor(TEXTVIEW_COLOR_TEXT))

        self._doc, self._doc_key = doc, key
        return doc

    # ------------------------------------------------------------------ hình
    def _content_rect(self) -> QRectF:
        return self.rect().adjusted(TEXTVIEW_PADDING, TEXTVIEW_PADDING,
                                    -TEXTVIEW_PADDING, -TEXTVIEW_PADDING)

    def max_scroll(self) -> float:
        """Số pixel tối đa có thể cuộn (0 = nội dung đã vừa khung)."""
        content_rect = self._content_rect()
        height = self.document(content_rect.width()).size().height()
        return max(0.0, height - content_rect.height())

    def scroll_by_wheel(self, event) -> bool:
        """Cuộn nội dung theo bánh xe chuột; False nếu không có gì để cuộn.

        WidgetView gọi hàm này trước khi zoom canvas, nhờ vậy lăn chuột trên
        khung có nội dung dài không làm cả sân khấu phóng to.
        """
        limit = self.max_scroll()
        if limit <= 0.0:
            return False
        notches = event.angleDelta().y() / 120.0
        if not notches:
            return False
        # Lăn ra xa người dùng (delta > 0) = cuộn lên; kẹp trong [0, limit].
        target = min(limit, max(0.0, self._scroll - notches * TEXTVIEW_SCROLL_STEP))
        if abs(target - self._scroll) < 1e-6:
            return False
        self._scroll = target
        self.update()
        return True

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Nền: màu trong model (Java initializeModel đặt LIGHT_GRAY).
        painter.fillRect(r, self.color if self.color else QColor(TEXTVIEW_COLOR_BG))

        # 2. Viền: độ dày = model.getInt("border", 1), tôn trọng màu viền và nét đứt từ Display.
        border = self.model.get_int(ATTR_BORDER, TEXTVIEW_DEFAULT_BORDER)
        if border > 0:
            b_col = (get_color(self.model, ATTR_BORDER_COLOR, None)
                     or get_color(self.model, "bordercolor", None)
                     or QColor(TEXTVIEW_COLOR_BORDER))
            pen = QPen(b_col, float(border))
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dp = parse_dash_pattern(ds)
                if dp:
                    pen.setDashPattern(dp)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(r)

        # 3. Nội dung: cắt trong khung, vị trí cuộn giới hạn theo chiều cao thật.
        content_rect = self._content_rect()
        doc = self.document(content_rect.width())
        limit = max(0.0, doc.size().height() - content_rect.height())
        self._scroll = min(max(0.0, self._scroll), limit)
        TextAreaWidget._draw_doc_in_frame(painter, doc, content_rect, self._scroll)

        # 4. Viền nét đứt khi được chọn (giống TextAreaWidget).
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(r)

        self._paint_border_labels(painter)
        painter.restore()

    def update_from_model(self):
        """Nội dung / kích thước đổi -> bỏ cache document và về đầu trang."""
        super().update_from_model()
        self._doc = None
        self._doc_key = None
        self._scroll = 0.0
        self.update()

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính: Text view (nguồn), Ort, Farb, Coordinate system.

        Khớp JPAKMA: TextViewWidget extends InteractiveWidgetBase -> CO tab
        Coordinate system, nhưng KHÔNG có tab Text riêng (nội dung do model
        quyết định); PyPAKMA thêm tab nguồn để người dùng chọn tệp/URL.
        """
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.text_view_sheet import TextViewSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(TextViewSheet(pd), PropertyDialog.FRONT)
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd
