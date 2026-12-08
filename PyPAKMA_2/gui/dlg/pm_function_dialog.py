"""
Ánh xạ từ PMFunctionDialog.java.
Hộp thoại thuộc tính cho Thẻ Hàm số (PMFunctionWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QMessageBox, QLabel
from util.constants import LBL_FORMULA, LBL_OUTPUT_ANIMATION
from util.i18n import tr
from gui.dlg.base_dialog import BasePropertyDialog
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.status_feedback import create_status_label


class PMFunctionDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Hàm số (PMFunctionWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        formula_str = getattr(self.widget, "formula", "0")
        input_vars = self.get_input_variables()
        model_vars = self.get_model_variables()

        self.edit_formula = FormulaLineEdit(self, allowed_variables=input_vars, model_variables=model_vars, scope="model")
        self.edit_formula.setText(formula_str)
        self.edit_formula.setPlaceholderText(tr('dialog.ph_func_formula', "Function formula (e.g. sin(omega*t), Ur/R...)"))

        self.lbl_formula_status = create_status_label(self, retain_slot=True)
        self.lbl_formula_status._field = self.edit_formula
        self.edit_formula.set_status_label(self.lbl_formula_status)

        layout.addRow(tr('dialog.lbl_formula', LBL_FORMULA), self.edit_formula)
        layout.addRow("", self.lbl_formula_status)

        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(tr('dialog.output_animation', LBL_OUTPUT_ANIMATION))
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        formula_text = self.edit_formula.text().strip()
        if not formula_text:
            QMessageBox.warning(self, tr('dialog.invalid_formula_title', "Invalid Formula"), tr('dialog.invalid_formula_msg', "Function formula expression cannot be empty."))
            self.edit_formula.setFocus()
            return False

        self.widget.formula = formula_text
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.expression = formula_text
            self.widget.model.put("formula", formula_text)

        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()

        return True
