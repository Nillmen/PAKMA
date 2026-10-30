"""
Ánh xạ từ TextSheet.java và TextAreaSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Nội dung chữ và Chế độ kịch bản động (Script mode: text-script).
TextAreaSheet (widget TextArea) thêm HTML mode + Alignment như bản Java.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QComboBox, QSpinBox
)
from PyQt6.QtGui import QFontDatabase
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit
from model.widget_model import WidgetModel
from util.constants import (
    TAB_TEXT, LBL_TEXT_CONTENT, LBL_SCRIPT_MODE, LBL_HTML_MODE, LBL_ALIGNMENT,
    ALIGN_LEFT, ALIGN_CENTER, ALIGN_RIGHT,
    ATTR_TEXT, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM, ATTR_HTML, ATTR_ALIGN,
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

        lbl = QLabel(tr('dialog.text_content', LBL_TEXT_CONTENT), box_text)
        v_box.addWidget(lbl)

        self.edit_text = FormulaLineEdit(box_text, scope="animation")
        self.edit_text.setPlaceholderText(tr('dialog.ph_text', "Enter text or expression..."))
        # Van bang Script/Text: bat ky gia tri phase ra duoc (so/bool/chuoi) deu
        # coi la DETERMINED -> dung chung bo phan loai 3 trang thai voi o vi tri.
        self.edit_text.set_number_expected(False)
        self.res_text = QLabel("", box_text)
        self.res_text.setObjectName("formulaResultLabel")
        row_text = QHBoxLayout()
        row_text.setContentsMargins(0, 0, 0, 0)
        row_text.setSpacing(8)
        row_text.addWidget(self.edit_text, 1)
        row_text.addWidget(self.res_text, 0)
        v_box.addLayout(row_text)

        self.chk_script = QCheckBox(tr('dialog.script_mode', LBL_SCRIPT_MODE), box_text)
        v_box.addWidget(self.chk_script)
        # TextAreaSheet (lop con) chen them HTML mode + Alignment ngay duoi day.
        self.content_layout = v_box

        # Bật/tắt kiểm tra công thức theo chế độ Script:
        # tắt = text thô (không validate), bật = biểu thức (validate + @ + Save Guard)
        self.edit_text.set_validation_enabled(self.chk_script.isChecked())
        self.chk_script.toggled.connect(self.edit_text.set_validation_enabled)

        # Nhan ket qua 3 trang thai (Part F) ben canh o van bang Script.
        self.edit_text.set_result_label(self.res_text)

        layout.addWidget(box_text)
        layout.addStretch()

        # Đăng ký ô nhập để bật Input Assistant (khớp PropertyDialogSheetIA.java)
        self.register_input_target(self.edit_text)

    def load_properties(self, model: WidgetModel):
        script_text = model.get_string(ATTR_TEXT_SCRIPT, "") or model.get_string(ATTR_TEXT_TERM, "")
        if script_text:
            self.edit_text.setText(script_text)
            self.chk_script.setChecked(True)
        else:
            normal_text = model.get_string(ATTR_TEXT, "")
            self.edit_text.setText(normal_text)
            self.chk_script.setChecked(False)

        # Cập nhật danh sách biến hợp lệ (state validate đã tự sync qua toggled)
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        self.edit_text.set_allowed_variables(exported_vars, model_variables=all_vars)

        # Bo doc + widget chu cho bo phan loai 3 trang thai (Part F):
        # trang thai chi can thiet khi Script mode bat (validation enabled).
        _owner_widget = getattr(getattr(self, "owner", None), "widget", None)
        self.edit_text.set_formula_context(
            doc=self.get_document(), widget=_owner_widget
        )

    def save_properties(self, model: WidgetModel):
        val = self.edit_text.text()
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

    def __init__(self, owner=None, title: str = TAB_TEXT, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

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

        # FT-07: Font row (family + size)
        row_font = QHBoxLayout()
        row_font.setContentsMargins(0, 0, 0, 0)
        row_font.setSpacing(6)
        row_font.addWidget(QLabel(tr('dialog.font', "Font:"), self))
        self.cb_font_family = QComboBox(self)
        families = QFontDatabase.families()
        self.cb_font_family.addItems(families if families else [SHAPE_FONT_FAMILY])
        # Chon mac dinh
        default_idx = self.cb_font_family.findText(SHAPE_FONT_FAMILY)
        self.cb_font_family.setCurrentIndex(default_idx if default_idx >= 0 else 0)
        row_font.addWidget(self.cb_font_family, 2)
        self.spin_font_size = QSpinBox(self)
        self.spin_font_size.setRange(6, 200)
        self.spin_font_size.setValue(10)
        self.spin_font_size.setFixedWidth(55)
        row_font.addWidget(self.spin_font_size, 0)
        self.content_layout.addLayout(row_font)

        # FT-07: Style row (Bold + Italic)
        row_style = QHBoxLayout()
        row_style.setContentsMargins(0, 0, 0, 0)
        row_style.setSpacing(12)
        self.chk_bold = QCheckBox(tr('dialog.bold', "Bold"), self)
        self.chk_italic = QCheckBox(tr('dialog.italic', "Italic"), self)
        row_style.addWidget(self.chk_bold)
        row_style.addWidget(self.chk_italic)
        row_style.addStretch(1)
        self.content_layout.addLayout(row_style)

        # FT-02: Script mode va HTML mode loai trau nhau.
        # JPAKMA TextAreaSheet.java cho tick ca hai nhung khong co Save Guard,
        # con o day Script mode bat validate bieu thuc -> noi dung HTML bi coi
        # la sai cú phap va chan nut OK (khong luu duoc). Ke them: khi HTML
        # mode bat, o Text la chu tho -> tat validate.
        self.chk_html.toggled.connect(self._on_html_toggled)
        self.chk_script.toggled.connect(self._on_script_toggled)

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
        self.chk_html.setChecked(model.get_bool(ATTR_HTML, False))
        try:
            idx = int(model.get(ATTR_ALIGN, 0) or 0)
        except (TypeError, ValueError):
            idx = 0
        self.cb_align.setCurrentIndex(idx if 0 <= idx < self.cb_align.count() else 0)
        # FT-07: Load font
        fam = model.get_string("fontfamily", SHAPE_FONT_FAMILY)
        fi = self.cb_font_family.findText(fam)
        self.cb_font_family.setCurrentIndex(fi if fi >= 0 else 0)
        try:
            self.spin_font_size.setValue(max(6, int(model.get("fontsize", 10))))
        except (TypeError, ValueError):
            self.spin_font_size.setValue(10)
        try:
            style = int(model.get("fontstyle", 0))
        except (TypeError, ValueError):
            style = 0
        self.chk_bold.setChecked(bool(style & 1))
        self.chk_italic.setChecked(bool(style & 2))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        # JPAKMA TextAreaSheet.saveProperties: luon ghi ca 2 thuoc tinh
        # (setBoolean ATTR_HTML + setInt ATTR_ALIGN).
        model.put(ATTR_HTML, self.chk_html.isChecked())
        model.put(ATTR_ALIGN, self.cb_align.currentIndex())
        # FT-07: Font settings
        model.put("fontfamily", self.cb_font_family.currentText())
        model.put("fontsize", self.spin_font_size.value())
        style = 0
        if self.chk_bold.isChecked():
            style |= 1
        if self.chk_italic.isChecked():
            style |= 2
        model.put("fontstyle", style)
