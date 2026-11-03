"""
Ánh xạ từ PMConstantDialog.java trong JPAKMA.
Hộp thoại thuộc tính cho Thẻ Hằng số (PMConstantWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QMessageBox
from util.constants import LBL_VALUE, LBL_OUTPUT_ANIMATION, ATTR_FORMULA
from util.i18n import tr
from gui.dlg.base_dialog import BasePropertyDialog
from gui.input.formula_line_edit import FormulaLineEdit


class PMConstantDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Hằng số (PMConstantWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        # Ưu tiên hiển thị nguyên vẹn chuỗi formula từ file .pap (ví dụ "0.6", "1E6", "9.81")
        formula_str = getattr(self.widget, "formula", "")
        if not formula_str or formula_str == "0":
            formula_str = str(getattr(self.widget, "value", 1.0))

        # edit_val giờ là FormulaLineEdit (scope model) → hỗ trợ live check + `@`
        # gợi ý biến nối vào + PMConstant toàn cục + t/dt. Số tĩnh vẫn hop le.
        input_vars = self.get_input_variables()
        model_vars = self.get_model_variables()
        self.edit_val = FormulaLineEdit(
            self,
            allowed_variables=input_vars,
            model_variables=model_vars,
            scope="model",
        )
        self.edit_val.setText(formula_str)
        layout.addRow(tr('dialog.lbl_value', LBL_VALUE), self.edit_val)

        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(tr('dialog.output_animation', LBL_OUTPUT_ANIMATION))
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        val_text = self.edit_val.text().strip()
        if not val_text:
            QMessageBox.warning(self, tr('dialog.invalid_value_title', "Invalid Value"), tr('dialog.invalid_value_msg', "Please enter a value for constant."))
            self.edit_val.setFocus()
            return False

        try:
            val = float(val_text)
        except ValueError:
            # Chuoi nay la bieu thuc (vi du "2*gm", "9,81" kieu goa vet pha).
            # Save Guard da chan bieu thuc sai cu phap o on_accept, nen day chi
            # la truong hop so khong doi so duoc. Truong hop cu im lang ep ve 0
            # se pha gia tri dang co ma nguoi dung khong hieu vi sao; gi nguyen
            # so cu va luu nguyen bieu thuc de kiem soat doc lai khi chay.
            val = getattr(self.widget, "value", 0.0)
            try:
                val = float(val)
            except (TypeError, ValueError):
                val = 0.0

        self.widget.value = val
        self.widget.formula = val_text
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.value = val
            self.widget.model.put("value", val)
            self.widget.model.put("val", val)
            self.widget.model.put(ATTR_FORMULA, val_text)

        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()

        return True
