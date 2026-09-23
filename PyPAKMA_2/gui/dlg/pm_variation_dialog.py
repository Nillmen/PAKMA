"""
Ánh xạ từ PMVariationDialog.java.
Hộp thoại thuộc tính cho Thẻ Biến thiên (PMVariationWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox
from util.constants import LBL_FORMULA, LBL_OUTPUT_ANIMATION, LBL_VARIATION_NAME
from gui.dlg.base_dialog import BasePropertyDialog


class PMVariationDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Biến thiên (PMVariationWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        # 1. Công thức tính toán (Formula)
        formula_str = getattr(self.widget, "formula", "0")
        self.edit_formula = QLineEdit(formula_str)
        layout.addRow(LBL_FORMULA, self.edit_formula)

        # 2. Tên vi phân (Name of variation): read-only, tự động 'd + Name' chuẩn Java
        var_name_str = f"d{self.widget.name}"
        self.edit_var_name = QLineEdit(var_name_str)
        self.edit_var_name.setReadOnly(True)
        layout.addRow(LBL_VARIATION_NAME, self.edit_var_name)

        if self.edit_name:
            self.edit_name.textChanged.connect(self._on_name_changed)

        # 3. Xuất trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def _on_name_changed(self, new_name: str):
        self.edit_var_name.setText(f"d{new_name.strip()}")

    def apply_custom_fields(self) -> bool:
        formula_text = self.edit_formula.text().strip()
        var_name = self.edit_var_name.text().strip()
        self.widget.formula = formula_text
        self.widget.variation_name = var_name
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.expression = formula_text
            self.widget.model.put("formula", formula_text)
            self.widget.model.put("variation_name", var_name)

        return True
