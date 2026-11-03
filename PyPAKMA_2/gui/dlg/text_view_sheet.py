"""
TextViewSheet - tab Properties cho TextViewWidget (nguồn nội dung: tệp / địa chỉ / text).

JPAKMA khong co sheet rieng cho TextViewWidget (noi dung do model quyet dinh);
tab nay la phan bo sung cua PyPAKMA de nguoi dung chon duoc trang HTML can xem
ma khong phai sua tay file .pap.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox,
    QLineEdit, QPlainTextEdit, QSpinBox,
)

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.util import file_dialog
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_BORDER, ATTR_HTML, ATTR_TEXT, ATTR_URL,
    FILE_DIALOG_FILTER_TEXTS, TEXTVIEW_DEFAULT_BORDER,
)
from util.i18n import tr

TAB_TITLE = "Text view"


class TextViewSheet(PropertyDialogSheet):
    """Tab cau hinh khung xem: nguon (url hoac text), che do HTML, do day vien."""

    def __init__(self, owner=None, title: str = TAB_TITLE, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        box_source = self.create_sub_panel(
            tr("dialog.tv_source", "Content source"), QVBoxLayout())

        row_url = QHBoxLayout()
        row_url.addWidget(QLabel(tr("dialog.tv_url", "File or address:"), box_source))
        self.ed_url = QLineEdit(box_source)
        self.ed_url.setPlaceholderText(
            tr("dialog.tv_url_placeholder", "e.g. resources/help.html"))
        row_url.addWidget(self.ed_url, 1)
        self.btn_browse = QPushButton(tr("dialog.tv_browse", "Browse..."), box_source)
        self.btn_browse.clicked.connect(self._on_browse)
        row_url.addWidget(self.btn_browse)
        self.btn_clear = QPushButton(tr("dialog.tv_clear", "Clear link"), box_source)
        self.btn_clear.clicked.connect(self._on_clear)
        row_url.addWidget(self.btn_clear)
        box_source.layout().addLayout(row_url)

        row_mode = QHBoxLayout()
        self.chk_html = QCheckBox(tr("dialog.html_mode", "HTML mode"), box_source)
        row_mode.addWidget(self.chk_html)
        row_mode.addSpacing(12)
        row_mode.addWidget(QLabel(tr("dialog.tv_border", "Frame width:"), box_source))
        self.spin_border = QSpinBox(box_source)
        self.spin_border.setRange(0, 10)
        self.spin_border.setValue(TEXTVIEW_DEFAULT_BORDER)
        row_mode.addWidget(self.spin_border)
        row_mode.addStretch(1)
        box_source.layout().addLayout(row_mode)

        self.lbl_hint = QLabel(box_source)
        self.lbl_hint.setWordWrap(True)
        self.lbl_hint.setText(tr(
            "dialog.tv_hint",
            "A file/URL is shown instead of the text below. Web addresses are "
            "displayed as text only (no download)."))
        box_source.layout().addWidget(self.lbl_hint)
        layout.addWidget(box_source)

        box_text = self.create_sub_panel(
            tr("dialog.text_content", "Text:"), QVBoxLayout())
        self.edit_text = QPlainTextEdit(box_text)
        self.edit_text.setMinimumHeight(110)
        self.edit_text.setPlaceholderText(
            tr("dialog.ph_text", "Enter text or expression..."))
        box_text.layout().addWidget(self.edit_text)
        layout.addWidget(box_text, 1)

        self._selected_path: str = ""
        self._orig_url: str = ""

    # ------------------------------------------------------------------ hành vi
    def _on_browse(self):
        path, _ = file_dialog.get_open_file_name(
            self, tr("dialog.tv_choose_file", "Choose a file to display"),
            FILE_DIALOG_FILTER_TEXTS, hint=self.ed_url.text().strip())
        if path:
            self._selected_path = path
            self.ed_url.setText(path)

    def _on_clear(self):
        self._selected_path = ""
        self.ed_url.setText("")

    def load_properties(self, model: WidgetModel):
        self._orig_url = model.get_string(ATTR_URL, "")
        self._selected_path = ""
        self.ed_url.setText(self._orig_url)
        self.chk_html.setChecked(model.get_bool(ATTR_HTML, False))
        self.spin_border.setValue(model.get_int(ATTR_BORDER, TEXTVIEW_DEFAULT_BORDER))
        self.edit_text.setPlainText(model.get_string(ATTR_TEXT, ""))

    def save_properties(self, model: WidgetModel):
        url = self.ed_url.text().strip() or self._selected_path
        if url:
            model.put(ATTR_URL, url)
        else:
            model.remove(ATTR_URL)
        model.put(ATTR_HTML, 1 if self.chk_html.isChecked() else 0)
        model.put(ATTR_BORDER, int(self.spin_border.value()))
        model.put(ATTR_TEXT, self.edit_text.toPlainText())
