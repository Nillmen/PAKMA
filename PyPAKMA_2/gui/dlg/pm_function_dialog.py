"""
Ánh xạ từ PMFunctionDialog.java.
Hộp thoại thuộc tính cho Thẻ Hàm số (PMFunctionWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QMessageBox
from util.constants import LBL_FORMULA, LBL_UNIT, LBL_OUTPUT_ANIMATION
from gui.dlg.base_dialog import BasePropertyDialog


class PMFunctionDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Hàm số (PMFunctionWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        formula_str = getattr(self.widget, "formula", "x")
        self.edit_formula = QLineEdit(formula_str)
        layout.addRow(LBL_FORMULA, self.edit_formula)

        unit_str = getattr(self.widget, "unit", "")
        self.edit_unit = QLineEdit(unit_str)
        layout.addRow(LBL_UNIT, self.edit_unit)

        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        formula_text = self.edit_formula.text().strip()
        if not formula_text:
            QMessageBox.warning(self, "Invalid Formula", "Function formula expression cannot be empty.")
            self.edit_formula.setFocus()
            return False

        self.widget.formula = formula_text
        self.widget.unit = self.edit_unit.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True
