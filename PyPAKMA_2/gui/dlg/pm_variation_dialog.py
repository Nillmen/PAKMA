"""
Ánh xạ từ PMVariationDialog.java.
Hộp thoại thuộc tính cho Thẻ Biến thiên (PMVariationWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QLabel
from util.constants import LBL_OUTPUT_ANIMATION
from gui.dlg.base_dialog import BasePropertyDialog
from util.i18n import tr
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.status_feedback import create_status_label


class PMVariationDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Biến thiên (PMVariationWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        disp_name = (getattr(self.widget, "display_name", None) or self.widget.name or "x").strip()

        # 1. Công thức tính toán (Calculation of variation)
        formula_str = getattr(self.widget, "formula", "0")
        input_vars = self.get_input_variables()
        model_vars = self.get_model_variables()

        self.edit_formula = FormulaLineEdit(self, allowed_variables=input_vars, model_variables=model_vars)
        self.edit_formula.setText(formula_str)
        self.lbl_formula = QLabel(tr('dialog.lbl_calc_variation', "Calculation of variation (d{name}):", name=disp_name))
        self.lbl_formula_status = create_status_label(self, retain_slot=True)
        self.lbl_formula_status._field = self.edit_formula
        self.edit_formula.set_status_label(self.lbl_formula_status)

        layout.addRow(self.lbl_formula, self.edit_formula)
        layout.addRow("", self.lbl_formula_status)

        # 2. Tên vi phân (Name of variation: d<name>): read-only, tự động 'd + Name' chuẩn Java
        var_name_str = f"d{disp_name}"
        self.edit_var_name = QLineEdit(var_name_str)
        self.edit_var_name.setReadOnly(True)
        self.lbl_var_name = QLabel(tr('dialog.lbl_name_variation', "Name of variation (d{name}):", name=disp_name))
        layout.addRow(self.lbl_var_name, self.edit_var_name)

        if self.edit_name:
            self.edit_name.textChanged.connect(self._on_name_changed)

        # 3. Xuất trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(tr('dialog.lbl_output_animation', LBL_OUTPUT_ANIMATION))
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def _on_name_changed(self, new_name: str):
        name = new_name.strip() or "x"
        self.edit_var_name.setText(f"d{name}")
        if hasattr(self, "lbl_formula"):
            self.lbl_formula.setText(tr('dialog.lbl_calc_variation', "Calculation of variation (d{name}):", name=name))
        if hasattr(self, "lbl_var_name"):
            self.lbl_var_name.setText(tr('dialog.lbl_name_variation', "Name of variation (d{name}):", name=name))
        if hasattr(self, "edit_formula") and isinstance(self.edit_formula, FormulaLineEdit):
            input_vars = self.get_input_variables()
            model_vars = self.get_model_variables()
            self.edit_formula.set_allowed_variables(input_vars, model_variables=model_vars)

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

        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()

        return True
