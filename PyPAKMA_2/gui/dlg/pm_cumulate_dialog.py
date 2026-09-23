"""
Ánh xạ từ PMCumulateDialog.java.
Hộp thoại thuộc tính cho Thẻ Tích phân / Tích lũy (PMCumulateWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QMessageBox
from util.constants import (
    LBL_OUTPUT_ANIMATION, LBL_RATE_OF_CHANGE,
    LBL_INITIAL_VALUE, LBL_VARIATION_NAME
)
from gui.dlg.base_dialog import BasePropertyDialog


class PMCumulateDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Tích phân / Tích lũy (PMCumulateWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        # 1. Tốc độ biến thiên (Formula / Rate of change)
        formula_str = getattr(self.widget, "formula", "0")
        self.edit_formula = QLineEdit(formula_str)
        self.edit_formula.setPlaceholderText("vd: v*dt, a*dt...")
        layout.addRow(LBL_RATE_OF_CHANGE, self.edit_formula)

        # 2. Giá trị ban đầu (Initial value)
        init_val_str = str(getattr(self.widget, "initial_value", 0.0))
        self.edit_init_val = QLineEdit(init_val_str)
        layout.addRow(LBL_INITIAL_VALUE, self.edit_init_val)

        # 3. Tên biến vi phân (Variation name): Tự động gắn 'd + Name' và KHÓA read-only chuẩn Java
        var_name_str = f"d{self.widget.name}"
        self.edit_var_name = QLineEdit(var_name_str)
        self.edit_var_name.setReadOnly(True)
        layout.addRow(LBL_VARIATION_NAME, self.edit_var_name)

        # Tự động cập nhật tên vi phân khi người dùng đổi tên ở ô Name
        if self.edit_name:
            self.edit_name.textChanged.connect(self._on_name_changed)

        # 4. Hiển thị trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def _on_name_changed(self, new_name: str):
        self.edit_var_name.setText(f"d{new_name.strip()}")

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
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.put("start", str(init_val))
            self.widget.model.put("init_val", init_val)
            self.widget.model.put("formula", formula_text)
            self.widget.model.expression = formula_text
            self.widget.model.put("variation_name", self.edit_var_name.text().strip())

        return True
