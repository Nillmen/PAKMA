"""
Ánh xạ từ TextSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Nội dung chữ và Chế độ kịch bản động (Script mode: text-script).
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit
from model.widget_model import WidgetModel
from util.constants import (
    TAB_TEXT, LBL_TEXT_CONTENT, LBL_SCRIPT_MODE,
    ATTR_TEXT, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM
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

