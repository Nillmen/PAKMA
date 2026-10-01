"""
Ánh xạ từ PMCumulateDialog.java.
Hộp thoại thuộc tính cho Thẻ Tích phân / Tích lũy (PMCumulateWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QMessageBox, QLabel
from util.constants import LBL_OUTPUT_ANIMATION
from gui.dlg.base_dialog import BasePropertyDialog
from gui.dlg.formula_line_edit import FormulaLineEdit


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
        self.edit_formula.setPlaceholderText(f"vd: a*dt, {disp_name}*dt (độ biến thiên trong bước dt)...")
        self.lbl_formula = QLabel(f"Calculation of variation (d{disp_name}):")
        self.lbl_formula_status = QLabel("")
        self.lbl_formula_status.setObjectName("formulaStatusLabel")
        self.edit_formula.set_status_label(self.lbl_formula_status)

        layout.addRow(self.lbl_formula, self.edit_formula)
        layout.addRow("", self.lbl_formula_status)

        # 2. Giá trị ban đầu (Start value for <name>)
        init_val_str = str(getattr(self.widget, "initial_value", 0.0))
        self.edit_init_val = QLineEdit(init_val_str)
        self.lbl_init_val = QLabel(f"Start value for {disp_name}:")
        layout.addRow(self.lbl_init_val, self.edit_init_val)

        # 3. Tên biến vi phân (Name of variation: d<name>): Tự động gắn 'd + Name' và KHÓA read-only chuẩn Java
        var_name_str = f"d{disp_name}"
        self.edit_var_name = QLineEdit(var_name_str)
        self.edit_var_name.setReadOnly(True)
        self.lbl_var_name = QLabel(f"Name of variation (d{disp_name}):")
        layout.addRow(self.lbl_var_name, self.edit_var_name)

        # Tự động cập nhật các nhãn d<name> khi người dùng đổi tên ở ô Name
        if self.edit_name:
            self.edit_name.textChanged.connect(self._on_name_changed)

        # 4. Hiển thị trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def _on_name_changed(self, new_name: str):
        name = new_name.strip() or "x"
        self.edit_var_name.setText(f"d{name}")
        if hasattr(self, "lbl_formula"):
            self.lbl_formula.setText(f"Calculation of variation (d{name}):")
        if hasattr(self, "lbl_init_val"):
            self.lbl_init_val.setText(f"Start value for {name}:")
        if hasattr(self, "lbl_var_name"):
            self.lbl_var_name.setText(f"Name of variation (d{name}):")
        if hasattr(self, "edit_formula") and isinstance(self.edit_formula, FormulaLineEdit):
            input_vars = self.get_input_variables()
            model_vars = self.get_model_variables()
            self.edit_formula.set_allowed_variables(input_vars, model_variables=model_vars)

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

        # Kiểm tra thông minh: nếu công thức tính biến thiên không chứa 'dt' (trừ số 0)
        # và người dùng có thể nhầm lẫn giữa đạo hàm dv/dt và độ biến thiên dv
        if formula_text != "0" and "dt" not in formula_text.lower():
            name = (getattr(self.widget, "display_name", None) or self.widget.name or "x").strip()
            reply = QMessageBox.question(
                self,
                "Missing dt factor?",
                f"Formula '{formula_text}' does not include time step 'dt'.\n\n"
                f"In JPAKMA, Cumulate nodes calculate variation:\n"
                f"    d{name} = ({formula_text}) * dt\n\n"
                f"Without '*dt', Euler simulation step is scaled by dt=1.0 and will explode.\n\n"
                f"Would you like to automatically append '* dt'?",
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
