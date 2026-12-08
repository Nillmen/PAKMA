"""
Ánh xạ từ TextSheet.java và TextAreaSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Nội dung chữ và Chế độ kịch bản động (Script mode: text-script).
TextAreaSheet (widget TextArea) thêm HTML mode + Alignment như bản Java.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QComboBox, QSpinBox,
    QPushButton, QLineEdit, QPlainTextEdit, QStackedWidget, QSizePolicy, QWidget,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFontDatabase
from gui.dlg import format_pane
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.dlg.dialog_scroll_fit import fit_fixed_width
from gui.input.formula_line_edit import FormulaLineEdit
from gui.util import file_dialog
from model.widget_model import WidgetModel
from util.constants import (
    TAB_TEXT, LBL_TEXT_CONTENT, LBL_SCRIPT_MODE, LBL_HTML_MODE, LBL_ALIGNMENT,
    ALIGN_LEFT, ALIGN_CENTER, ALIGN_RIGHT,
    ATTR_TEXT, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM, ATTR_HTML, ATTR_ALIGN,
    ATTR_NUMBER_FORMAT, ATTR_FONT_FAMILY, ATTR_FONT_SIZE, ATTR_FONT_STYLE,
    ATTR_URL, FILE_DIALOG_FILTER_TEXTS,
    SHAPE_FONT_FAMILY,
)
from util.i18n import tr


class TextSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Văn bản (Ánh xạ 1:1 từ TextSheet.java).
    """
    def __init__(self, owner=None, title: str = TAB_TEXT, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        box_text = self.create_sub_panel(tr('dialog.grp_text', TAB_TEXT))
        v_box = QVBoxLayout(box_text)
        v_box.setContentsMargins(12, 16, 12, 12)
        v_box.setSpacing(10)

        self._syncing_text = False

        hdr_text = QHBoxLayout()
        hdr_text.setContentsMargins(0, 0, 0, 0)
        hdr_text.setSpacing(12)
        lbl = QLabel(tr('dialog.text_content', LBL_TEXT_CONTENT), box_text)
        # Dat Script mode o hang tieu de phia TREN khung nhap de khi bat/tat
        # chinh checkbox khong bi nhay len/xuong 112px theo chieu cao khung nhap.
        self.chk_script = QCheckBox(tr('dialog.script_mode', LBL_SCRIPT_MODE), box_text)
        hdr_text.addWidget(lbl)
        hdr_text.addStretch(1)
        hdr_text.addWidget(self.chk_script)
        v_box.addLayout(hdr_text)

        # Khung soạn văn bản thích ứng theo chế độ:
        # - Tắt Script mode (văn bản thường / HTML): QPlainTextEdit tự xuống dòng
        #   & có thanh cuộn dọc để văn bản dài không bị khuất ngang.
        # - Bật Script mode (công thức động): FormulaLineEdit + nhãn kết quả 3 trạng thái.
        self._text_stack = QStackedWidget(box_text)

        self.edit_multiline = QPlainTextEdit(self._text_stack)
        self.edit_multiline.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.edit_multiline.setTabChangesFocus(True)
        self.edit_multiline.setMinimumHeight(80)
        self.edit_multiline.setMaximumHeight(150)
        self.edit_multiline.setPlaceholderText(
            tr('dialog.ph_text', "Enter text or expression..."))

        self._script_page = QWidget(self._text_stack)
        self.edit_text = FormulaLineEdit(self._script_page, scope="animation")
        self.edit_text.setPlaceholderText(tr('dialog.ph_text', "Enter text or expression..."))
        # Van bang Script/Text: bat ky gia tri phase ra duoc (so/bool/chuoi) deu
        # coi la DETERMINED -> dung chung bo phan loai 3 trang thai voi o vi tri.
        self.edit_text.set_number_expected(False)
        self.res_text = QLabel("", self._script_page)
        self.res_text.setObjectName("formulaResultLabel")
        row_text = QHBoxLayout(self._script_page)
        row_text.setContentsMargins(0, 0, 0, 0)
        row_text.setSpacing(8)
        row_text.addWidget(self.edit_text, 1, Qt.AlignmentFlag.AlignTop)
        row_text.addWidget(self.res_text, 0, Qt.AlignmentFlag.AlignTop)

        self._text_stack.addWidget(self.edit_multiline)   # index 0: văn bản thường / HTML
        self._text_stack.addWidget(self._script_page)     # index 1: Script mode (công thức)
        v_box.addWidget(self._text_stack)

        # TextAreaSheet (lop con) chen them HTML mode + Alignment ngay duoi day.
        self.content_layout = v_box

        # Đồng bộ 2 chiều giữa ô nhiều dòng và ô FormulaLineEdit (giữ tương thích
        # với mọi code/test thao tác trực tiếp qua `sheet.edit_text`).
        self.edit_text.textChanged.connect(self._on_formula_text_changed)
        self.edit_multiline.textChanged.connect(self._on_multiline_text_changed)

        # Bật/tắt kiểm tra công thức + chuyển ô nhập theo chế độ Script:
        # tắt = text nhiều dòng tự xuống dòng (không validate),
        # bật = biểu thức (validate + @ + Save Guard)
        self.edit_text.set_validation_enabled(self.chk_script.isChecked())
        self.chk_script.toggled.connect(self._on_script_mode_toggled)
        self._apply_editor_mode(self.chk_script.isChecked())

        # Nhan ket qua 3 trang thai (Part F) ben canh o van bang Script.
        self.edit_text.set_result_label(self.res_text)

        layout.addWidget(box_text)
        # Sheet con (TextAreaSheet) chen them sub-panel truoc khoang gian trong.
        self.body_layout = layout
        layout.addStretch()

        # Đăng ký cả hai ô nhập để bật Input Assistant (hỗ trợ cả QLineEdit & QPlainTextEdit)
        self.register_input_target(self.edit_text)
        self.register_input_target(self.edit_multiline)

    def _apply_editor_mode(self, is_script: bool):
        """Chuyển trang nhập liệu và co kích thước QStackedWidget theo trang đang hiện."""
        self._text_stack.setCurrentIndex(1 if is_script else 0)
        for idx in range(self._text_stack.count()):
            page = self._text_stack.widget(idx)
            if idx == self._text_stack.currentIndex():
                page.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            else:
                page.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self._text_stack.updateGeometry()

    def _on_formula_text_changed(self, text: str):
        if self._syncing_text:
            return
        self._syncing_text = True
        try:
            if self.edit_multiline.toPlainText() != text:
                self.edit_multiline.setPlainText(text)
        finally:
            self._syncing_text = False

    def _on_multiline_text_changed(self):
        if self._syncing_text:
            return
        plain = self.edit_multiline.toPlainText()
        if "\n" not in plain:
            self._syncing_text = True
            try:
                if self.edit_text.text() != plain:
                    self.edit_text.setText(plain)
            finally:
                self._syncing_text = False

    def _on_script_mode_toggled(self, checked: bool):
        self.edit_text.set_validation_enabled(checked)
        self._syncing_text = True
        try:
            if checked:
                plain = self.edit_multiline.toPlainText()
                single = plain.replace("\n", " ")
                if self.edit_text.text() != single:
                    self.edit_text.setText(single)
            else:
                cur_formula = self.edit_text.text()
                cur_multi = self.edit_multiline.toPlainText()
                if "\n" not in cur_multi and cur_multi != cur_formula:
                    self.edit_multiline.setPlainText(cur_formula)
        finally:
            self._syncing_text = False
        self._apply_editor_mode(checked)

    def get_standard_input_target(self):
        return self.edit_text if self.chk_script.isChecked() else self.edit_multiline

    def load_properties(self, model: WidgetModel):
        _owner_widget = getattr(getattr(self, "owner", None), "widget", None)
        script_text = model.get_string(ATTR_TEXT_SCRIPT, "") or model.get_string(ATTR_TEXT_TERM, "")
        self._syncing_text = True
        try:
            if script_text:
                self.edit_text.setText(script_text)
                self.edit_multiline.setPlainText(script_text)
                self.chk_script.setChecked(True)
            else:
                if model.contains(ATTR_TEXT):
                    normal_text = model.get_string(ATTR_TEXT, "")
                elif _owner_widget is not None and getattr(_owner_widget, "content", None) is not None:
                    normal_text = str(_owner_widget.content)
                else:
                    normal_text = ""
                self.edit_multiline.setPlainText(normal_text)
                self.edit_text.setText(normal_text.replace("\n", " "))
                self.chk_script.setChecked(False)
        finally:
            self._syncing_text = False
        self.edit_text.set_validation_enabled(self.chk_script.isChecked())
        self._apply_editor_mode(self.chk_script.isChecked())

        # Cập nhật danh sách biến hợp lệ (state validate đã tự sync qua toggled)
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        self.edit_text.set_allowed_variables(exported_vars, model_variables=all_vars)

        # Bo doc + widget chu cho bo phan loai 3 trang thai (Part F):
        # trang thai chi can thiet khi Script mode bat (validation enabled).
        self.edit_text.set_formula_context(
            doc=self.get_document(), widget=_owner_widget
        )

    def save_properties(self, model: WidgetModel):
        val = self.edit_text.text() if self.chk_script.isChecked() else self.edit_multiline.toPlainText()
        # JPAKMA TextSheet.saveProperties: LUON dong bo ATTR_TEXT = noi dung o
        # (thong qua EditTextWidgetCommand) bat ke che do, roi moi bat/tat Script.
        # Ban port cu them guard `if not model.get(ATTR_TEXT)` nen khi o Script
        # mode va xoa het chu, ATTR_TEXT van giu text cu -> canvas khong xoa.
        model.put(ATTR_TEXT, val)
        if self.chk_script.isChecked():
            model.put(ATTR_TEXT_SCRIPT, val)
            model.put(ATTR_TEXT_TERM, val)
        else:
            model.remove(ATTR_TEXT_SCRIPT)
            model.remove(ATTR_TEXT_TERM)


class TextAreaSheet(TextSheet):
    """Tab Text của TextAreaWidget (Ánh xạ TextAreaSheet.java).

    Khác TextSheet của TextWidget: thêm checkbox HTML mode và ô chọn Alignment
    (left/center/right) trong cùng nhóm Content, đúng thứ tự bản Java:
    Script mode -> HTML mode -> Alignment.
    """

    ALIGN_ITEMS = (
        ('dialog.align_left', ALIGN_LEFT),
        ('dialog.align_center', ALIGN_CENTER),
        ('dialog.align_right', ALIGN_RIGHT),
    )
    # TextFormatPane.java:formats (dung chung NumberFormatPane)
    FORMAT_PRESETS = format_pane.FORMAT_PRESETS

    def __init__(self, owner=None, title: str = TAB_TEXT, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        # Khung văn bản định dạng (nhiều dòng / HTML) rộng rãi hơn một chút.
        self.edit_multiline.setMinimumHeight(104)

        row_mode = QHBoxLayout()
        row_mode.setContentsMargins(0, 0, 0, 0)
        row_mode.setSpacing(12)
        self.chk_html = QCheckBox(tr('dialog.html_mode', LBL_HTML_MODE), self)
        row_mode.addWidget(self.chk_html)
        row_mode.addStretch(1)
        self.content_layout.addLayout(row_mode)

        row_align = QHBoxLayout()
        row_align.setContentsMargins(0, 0, 0, 0)
        row_align.setSpacing(8)
        row_align.addWidget(QLabel(tr('dialog.alignment', LBL_ALIGNMENT), self))
        self.cb_align = QComboBox(self)
        for key, default in self.ALIGN_ITEMS:
            self.cb_align.addItem(tr(key, default))
        row_align.addWidget(self.cb_align, 1)
        self.content_layout.addLayout(row_align)

        # URL / File ngoại vi (kế thừa tính năng của TextView)
        row_url = QHBoxLayout()
        row_url.setContentsMargins(0, 0, 0, 0)
        row_url.setSpacing(6)
        row_url.addWidget(QLabel(tr('dialog.tv_url', "File or address:"), self))
        self.ed_url = QLineEdit(self)
        self.ed_url.setPlaceholderText(
            tr('dialog.tv_url_placeholder', "e.g. resources/help.html"))
        row_url.addWidget(self.ed_url, 1)
        self.btn_browse = QPushButton(tr('dialog.tv_browse', "Browse..."), self)
        self.btn_browse.clicked.connect(self._on_browse_file)
        row_url.addWidget(self.btn_browse)
        self.btn_clear = QPushButton(tr('dialog.tv_clear', "Clear link"), self)
        self.btn_clear.clicked.connect(self._on_clear_file)
        row_url.addWidget(self.btn_clear)
        self.content_layout.addLayout(row_url)

        # FT-07: Number format (TextFormatPane.java) — pane dung chung.
        box_fmt = self.create_sub_panel(tr('dialog.number_format', "Number format"))
        v_fmt = QVBoxLayout(box_fmt)
        v_fmt.setContentsMargins(12, 16, 12, 12)
        v_fmt.setSpacing(10)
        self.pane_format = format_pane.NumberFormatPane(box_fmt)
        v_fmt.addWidget(self.pane_format)
        # Ten cu (test + scratch verifier dang dung) tro thang vao pane.
        self.cb_format = self.pane_format.combo
        self.edit_format = self.pane_format.edit
        self.body_layout.insertWidget(self.body_layout.count() - 1, box_fmt)

        # FT-07: Font (FontPane.java) — family + co chu + dam/nghieng.
        box_font = self.create_sub_panel(tr('dialog.font_panel', "Font"))
        v_font = QVBoxLayout(box_font)
        v_font.setContentsMargins(12, 16, 12, 12)
        v_font.setSpacing(10)

        row_font = QHBoxLayout()
        row_font.setContentsMargins(0, 0, 0, 0)
        row_font.setSpacing(6)
        row_font.addWidget(QLabel(tr('dialog.font', "Font:"), box_font))
        self.cb_font_family = QComboBox(box_font)
        self.cb_font_family.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.cb_font_family.setMinimumContentsLength(12)
        families = QFontDatabase.families()
        self.cb_font_family.addItems(families if families else [SHAPE_FONT_FAMILY])
        # Chon mac dinh
        default_idx = self.cb_font_family.findText(SHAPE_FONT_FAMILY)
        self.cb_font_family.setCurrentIndex(default_idx if default_idx >= 0 else 0)
        row_font.addWidget(self.cb_font_family, 2)
        v_font.addLayout(row_font)

        row_style = QHBoxLayout()
        row_style.setContentsMargins(0, 0, 0, 0)
        row_style.setSpacing(8)
        row_style.addWidget(QLabel(tr('dialog.font_size', "Size"), box_font))
        self.spin_font_size = QSpinBox(box_font)
        self.spin_font_size.setRange(6, 200)
        self.spin_font_size.setValue(10)
        fit_fixed_width(self.spin_font_size, 55)
        row_style.addWidget(self.spin_font_size, 0)
        self.chk_bold = QCheckBox(tr('dialog.bold', "Bold"), box_font)
        self.chk_italic = QCheckBox(tr('dialog.italic', "Italic"), box_font)
        row_style.addWidget(self.chk_bold)
        row_style.addWidget(self.chk_italic)
        row_style.addStretch(1)
        v_font.addLayout(row_style)

        # Màu nền tùy chọn (bgcolor)
        from PyQt6.QtGui import QColor, QIcon, QPixmap
        self._bg_color = QColor(255, 255, 255)
        row_bg = QHBoxLayout()
        row_bg.setContentsMargins(0, 0, 0, 0)
        row_bg.setSpacing(8)
        self.chk_bgcolor = QCheckBox(tr('sheets.textarea_bgcolor', "Background color"), box_font)
        self.btn_bgcolor = QPushButton("", box_font)
        self.btn_bgcolor.setFixedSize(48, 22)
        self.btn_bgcolor.setEnabled(False)
        self.btn_bgcolor.clicked.connect(self._on_pick_bgcolor)
        self.chk_bgcolor.toggled.connect(self.btn_bgcolor.setEnabled)
        self._refresh_bg_swatch()
        row_bg.addWidget(self.chk_bgcolor)
        row_bg.addWidget(self.btn_bgcolor)
        row_bg.addStretch(1)
        v_font.addLayout(row_bg)

        self.body_layout.insertWidget(self.body_layout.count() - 1, box_font)

        # FT-02: Script mode va HTML mode loai trau nhau.
        # JPAKMA TextAreaSheet.java cho tick ca hai nhung khong co Save Guard,
        # con o day Script mode bat validate bieu thuc -> noi dung HTML bi coi
        # la sai cú phap va chan nut OK (khong luu duoc). Ke them: khi HTML
        # mode bat, o Text la chu tho -> tat validate.
        self.chk_html.toggled.connect(self._on_html_toggled)
        self.chk_script.toggled.connect(self._on_script_toggled)

    def _refresh_bg_swatch(self):
        from PyQt6.QtGui import QIcon, QPixmap
        pm = QPixmap(36, 14)
        pm.fill(self._bg_color)
        self.btn_bgcolor.setIcon(QIcon(pm))
        self.btn_bgcolor.setIconSize(pm.size())
        self.btn_bgcolor.setToolTip(self._bg_color.name())

    def _on_pick_bgcolor(self):
        from PyQt6.QtWidgets import QColorDialog
        col = QColorDialog.getColor(
            self._bg_color, self,
            tr('sheets.textarea_choose_bg', "Choose background color"),
            QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if col.isValid():
            self._bg_color = col
            self._refresh_bg_swatch()

    def _on_browse_file(self):
        path, _ = file_dialog.get_open_file_name(
            self, tr("dialog.tv_choose_file", "Choose a file to display"),
            FILE_DIALOG_FILTER_TEXTS, hint=self.ed_url.text().strip())
        if path:
            self.ed_url.setText(path)

    def _on_clear_file(self):
        self.ed_url.setText("")

    def _on_html_toggled(self, checked: bool):
        if checked and self.chk_script.isChecked():
            self.chk_script.setChecked(False)   # khuyen _on_script_toggled tat validate
        self._sync_validation()

    def _on_script_toggled(self, checked: bool):
        if checked and self.chk_html.isChecked():
            self.chk_html.setChecked(False)
        self._sync_validation()

    def _sync_validation(self):
        self.edit_text.set_validation_enabled(self.chk_script.isChecked())

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        self.ed_url.setText(model.get_string(ATTR_URL, ""))
        self.chk_html.setChecked(model.get_bool(ATTR_HTML, False))
        try:
            idx = int(model.get(ATTR_ALIGN, 0) or 0)
        except (TypeError, ValueError):
            idx = 0
        self.cb_align.setCurrentIndex(idx if 0 <= idx < self.cb_align.count() else 0)
        # FT-07: Number format (TextFormatPane.loadProperties)
        self.pane_format.set_pattern(model.get_string(ATTR_NUMBER_FORMAT, ""))
        # FT-07: Load font
        fam = model.get_string(ATTR_FONT_FAMILY, SHAPE_FONT_FAMILY)
        fi = self.cb_font_family.findText(fam)
        self.cb_font_family.setCurrentIndex(fi if fi >= 0 else 0)
        try:
            self.spin_font_size.setValue(max(6, int(model.get(ATTR_FONT_SIZE, 10))))
        except (TypeError, ValueError):
            self.spin_font_size.setValue(10)
        try:
            style = int(model.get(ATTR_FONT_STYLE, 0))
        except (TypeError, ValueError):
            style = 0
        self.chk_bold.setChecked(bool(style & 1))
        self.chk_italic.setChecked(bool(style & 2))
        from gui.util.color_codec import get_color
        from PyQt6.QtGui import QColor
        bg_c = get_color(model, "bgcolor", None) or get_color(model, "bgColor", None)
        if isinstance(bg_c, QColor) and bg_c.isValid():
            self._bg_color = QColor(bg_c)
            self.chk_bgcolor.setChecked(True)
        else:
            self._bg_color = QColor(255, 255, 255)
            self.chk_bgcolor.setChecked(False)
        self._refresh_bg_swatch()

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        url = self.ed_url.text().strip()
        if url:
            model.put(ATTR_URL, url)
        else:
            model.remove(ATTR_URL)
        # JPAKMA TextAreaSheet.saveProperties: luon ghi ca 2 thuoc tinh
        # (setBoolean ATTR_HTML + setInt ATTR_ALIGN).
        model.put(ATTR_HTML, self.chk_html.isChecked())
        model.put(ATTR_ALIGN, self.cb_align.currentIndex())
        # FT-07: Number format (TextFormatPane.saveProperties: mau 0 hoac
        # rong -> xoa key de file .pap khong bi "ban")
        pattern = self.pane_format.pattern()
        if not pattern:
            model.remove(ATTR_NUMBER_FORMAT)
        else:
            model.put(ATTR_NUMBER_FORMAT, pattern)
        # FT-07: Font settings
        model.put(ATTR_FONT_FAMILY, self.cb_font_family.currentText())
        model.put(ATTR_FONT_SIZE, self.spin_font_size.value())
        style = 0
        if self.chk_bold.isChecked():
            style |= 1
        if self.chk_italic.isChecked():
            style |= 2
        model.put(ATTR_FONT_STYLE, style)
        if self.chk_bgcolor.isChecked():
            model.set_color("bgcolor", self._bg_color)
        else:
            model.remove("bgcolor")
            model.remove("bgColor")
