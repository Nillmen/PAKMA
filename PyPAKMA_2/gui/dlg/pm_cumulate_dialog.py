"""
Ánh xạ từ PMCumulateDialog.java.
Hộp thoại thuộc tính cho Thẻ Tích phân / Tích lũy (PMCumulateWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QMessageBox, QLabel
from util.constants import LBL_OUTPUT_ANIMATION
from gui.dlg.base_dialog import BasePropertyDialog
from util.i18n import tr
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.status_feedback import create_status_label


class PMCumulateDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Tích phân / Tích lũy (PMCumulateWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        disp_name = (getattr(self.widget, "display_name", None) or self.widget.name or "x").strip()

        # 1. Tính toán độ biến thiên trong bước dt (Calculation of variation: d<name> = ... * dt)
        formula_str = getattr(self.widget, "formula", "0")
        input_vars = self.get_input_variables()
        model_vars = self.get_model_variables()

        self.edit_formula = FormulaLineEdit(self, allowed_variables=input_vars, model_variables=model_vars)
        self.edit_formula.setText(formula_str)
        self.edit_formula.setPlaceholderText(tr('dialog.ph_formula_cumulate', "e.g. a*dt, {name}*dt (change in each dt step)...", name=disp_name))
        self.lbl_formula = QLabel(tr('dialog.lbl_calc_variation', "Calculation of variation (d{name}):", name=disp_name))
        self.lbl_formula_status = create_status_label(self, retain_slot=True)
        self.lbl_formula_status._field = self.edit_formula
        self.edit_formula.set_status_label(self.lbl_formula_status)

        layout.addRow(self.lbl_formula, self.edit_formula)
        layout.addRow("", self.lbl_formula_status)

        # 2. Giá trị ban đầu (Start value for <name>)
        init_val_str = str(getattr(self.widget, "initial_value", 0.0))
        self.edit_init_val = FormulaLineEdit(
            self,
            allowed_variables=input_vars,
            model_variables=model_vars,
            scope="model",
        )
        self.edit_init_val.setText(init_val_str)
        self.lbl_init_val = QLabel(tr('dialog.lbl_start_value', "Start value for {name}:", name=disp_name))
        layout.addRow(self.lbl_init_val, self.edit_init_val)

        # 3. Tên biến vi phân (Name of variation: d<name>): Tự động gắn 'd + Name' và KHÓA read-only chuẩn Java
        var_name_str = f"d{disp_name}"
        self.edit_var_name = QLineEdit(var_name_str)
        self.edit_var_name.setReadOnly(True)
        self.lbl_var_name = QLabel(tr('dialog.lbl_name_variation', "Name of variation (d{name}):", name=disp_name))
        layout.addRow(self.lbl_var_name, self.edit_var_name)

        # Tự động cập nhật các nhãn d<name> khi người dùng đổi tên ở ô Name
        if self.edit_name:
            self.edit_name.textChanged.connect(self._on_name_changed)

        # 4. Hiển thị trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(tr('dialog.lbl_output_animation', LBL_OUTPUT_ANIMATION))
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def _on_name_changed(self, new_name: str):
        name = new_name.strip() or "x"
        self.edit_var_name.setText(f"d{name}")
        if hasattr(self, "lbl_formula"):
            self.lbl_formula.setText(tr('dialog.lbl_calc_variation', "Calculation of variation (d{name}):", name=name))
        if hasattr(self, "lbl_init_val"):
            self.lbl_init_val.setText(tr('dialog.lbl_start_value', "Start value for {name}:", name=name))
        if hasattr(self, "lbl_var_name"):
            self.lbl_var_name.setText(tr('dialog.lbl_name_variation', "Name of variation (d{name}):", name=name))
        if hasattr(self, "edit_formula") and isinstance(self.edit_formula, FormulaLineEdit):
            input_vars = self.get_input_variables()
            model_vars = self.get_model_variables()
            self.edit_formula.set_allowed_variables(input_vars, model_variables=model_vars)
        if hasattr(self, "edit_init_val") and isinstance(self.edit_init_val, FormulaLineEdit):
            self.edit_init_val.set_allowed_variables(input_vars, model_variables=model_vars)

    def apply_custom_fields(self) -> bool:
        init_val_text = self.edit_init_val.text().strip()
        try:
            init_val = float(init_val_text)
        except ValueError:
            QMessageBox.warning(self, tr('dialog.invalid_value_title', "Invalid Value"), tr('dialog.invalid_init_value_body', "Initial value must be a valid numeric value."))
            self.edit_init_val.setFocus()
            return False

        formula_text = self.edit_formula.text().strip()
        if not formula_text:
            QMessageBox.warning(self, tr('dialog.invalid_formula_title', "Invalid Formula"), tr('dialog.empty_rate_formula_body', "Rate of change formula cannot be empty."))
            self.edit_formula.setFocus()
            return False

        # Kiểm tra thông minh: nếu công thức tính biến thiên không chứa 'dt' (trừ số 0)
        # và người dùng có thể nhầm lẫn giữa đạo hàm dv/dt và độ biến thiên dv
        if formula_text != "0" and "dt" not in formula_text.lower():
            name = (getattr(self.widget, "display_name", None) or self.widget.name or "x").strip()
            reply = QMessageBox.question(
                self,
                tr('dialog.missing_dt_title', "Missing dt factor?"),
                tr('dialog.missing_dt_body',
                    "Formula '{formula}' does not include time step 'dt'.\n\n"
                    "In JPAKMA, Cumulate nodes calculate variation:\n"
                    "    d{name} = ({formula}) * dt\n\n"
                    "Without '*dt', Euler simulation step is scaled by dt=1.0 and will explode.\n\n"
                    "Would you like to automatically append '* dt'?",
                    formula=formula_text, name=name),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            if reply == QMessageBox.StandardButton.Yes:
                if any(op in formula_text for op in ["+", "-", "*", "/"]):
                    formula_text = f"({formula_text})*dt"
                else:
                    formula_text = f"{formula_text}*dt"
                self.edit_formula.setText(formula_text)

        self.widget.initial_value = init_val
        self.widget.formula = formula_text
        self.widget.variation_name = self.edit_var_name.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.put("start", str(init_val))
            self.widget.model.put("init_val", init_val)
            self.widget.model.put("formula", formula_text)
            self.widget.model.expression = formula_text
            self.widget.model.put("variation_name", self.edit_var_name.text().strip())

        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()

        return True
