"""
Ánh xạ từ PMCumulateDialog.java.
Hộp thoại thuộc tính cho Thẻ Tích phân / Tích lũy (PMCumulateWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QMessageBox
from util.constants import (
    LBL_UNIT, LBL_OUTPUT_ANIMATION,
    LBL_RATE_OF_CHANGE, LBL_INITIAL_VALUE, LBL_VARIATION_NAME
)
from gui.dlg.base_dialog import BasePropertyDialog


class PMCumulateDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Tích phân / Tích lũy (PMCumulateWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        formula_str = getattr(self.widget, "formula", "0")
        self.edit_formula = QLineEdit(formula_str)
        layout.addRow(LBL_RATE_OF_CHANGE, self.edit_formula)

        init_val_str = str(getattr(self.widget, "initial_value", 0.0))
        self.edit_init_val = QLineEdit(init_val_str)
        layout.addRow(LBL_INITIAL_VALUE, self.edit_init_val)

        var_name_str = getattr(self.widget, "variation_name", f"d{self.widget.name}")
        self.edit_var_name = QLineEdit(var_name_str)
        layout.addRow(LBL_VARIATION_NAME, self.edit_var_name)

        unit_str = getattr(self.widget, "unit", "")
        self.edit_unit = QLineEdit(unit_str)
        layout.addRow(LBL_UNIT, self.edit_unit)

        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        init_val_text = self.edit_init_val.text().strip()
        try:
            init_val = float(init_val_text)
        except ValueError:
            QMessageBox.warning(self, "Invalid Value", "Initial value must be a valid numeric value.")
            self.edit_init_val.setFocus()
            return False

        formula_text = self.edit_formula.text().strip()
        if not formula_text:
            QMessageBox.warning(self, "Invalid Formula", "Rate of change formula cannot be empty.")
            self.edit_formula.setFocus()
            return False

        self.widget.initial_value = init_val
        self.widget.formula = formula_text
        self.widget.variation_name = self.edit_var_name.text().strip()
        self.widget.unit = self.edit_unit.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True
