"""
Ánh xạ từ các lớp PM*Dialog.java:
  - PMConstantDialog.java
  - PMFunctionDialog.java
  - PMCumulateDialog.java
  - PMVariationDialog.java
  - PMMeasureDialog.java
  - PMAdoptDialog.java
  - PMSteerDialog.java
  - PMTriggerDialog.java
Cung cấp các hộp thoại thuộc tính chuyên biệt cho từng loại Widget trong Tab Model.
"""
from PyQt6.QtWidgets import (
    QFormLayout, QLineEdit, QCheckBox, QComboBox, QMessageBox
)

from util.constants import (
    LBL_VALUE, LBL_UNIT, LBL_FORMULA, LBL_OUTPUT_ANIMATION
)
from gui.dlg.base_dialog import BasePropertyDialog


class PMConstantDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Hằng số (PMConstantWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        val_str = str(getattr(self.widget, "value", 1.0))
        self.edit_val = QLineEdit(val_str)
        layout.addRow(LBL_VALUE, self.edit_val)

        unit_str = getattr(self.widget, "unit", "")
        self.edit_unit = QLineEdit(unit_str)
        layout.addRow(LBL_UNIT, self.edit_unit)

        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        val_text = self.edit_val.text().strip()
        try:
            val = float(val_text)
        except ValueError:
            QMessageBox.warning(self, "Invalid Value", "Please enter a valid numeric value for constant.")
            self.edit_val.setFocus()
            return False

        self.widget.value = val
        self.widget.unit = self.edit_unit.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True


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


class PMCumulateDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Tích phân / Tích lũy (PMCumulateWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        formula_str = getattr(self.widget, "formula", "0")
        self.edit_formula = QLineEdit(formula_str)
        layout.addRow("Rate of change (dx/dt):", self.edit_formula)

        init_val_str = str(getattr(self.widget, "initial_value", 0.0))
        self.edit_init_val = QLineEdit(init_val_str)
        layout.addRow("Initial value (x₀):", self.edit_init_val)

        var_name_str = getattr(self.widget, "variation_name", f"d{self.widget.name}")
        self.edit_var_name = QLineEdit(var_name_str)
        layout.addRow("Variation variable name:", self.edit_var_name)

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


class PMVariationDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Biến thiên (PMVariationWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        formula_str = getattr(self.widget, "formula", "0")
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
        self.widget.formula = self.edit_formula.text().strip()
        self.widget.unit = self.edit_unit.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True


class PMMeasureDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Đo lường cảm biến (PMMeasureWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        self.combo_channel = QComboBox()
        self.combo_channel.addItems([
            "Channel 1 (Analog)",
            "Channel 2 (Analog)",
            "DIG/SONIC 1 (Motion)",
            "DIG/SONIC 2 (Photogate)",
            "Internal Timer (Clock)"
        ])
        current_ch = getattr(self.widget, "channel", "Channel 1 (Analog)")
        idx = self.combo_channel.findText(current_ch)
        if idx >= 0:
            self.combo_channel.setCurrentIndex(idx)
        layout.addRow("Sensor Input:", self.combo_channel)

        unit_str = getattr(self.widget, "unit", "V")
        self.edit_unit = QLineEdit(unit_str)
        layout.addRow(LBL_UNIT, self.edit_unit)

        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        self.widget.channel = self.combo_channel.currentText()
        self.widget.unit = self.edit_unit.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True


class PMAdoptDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Kế thừa giá trị (PMAdoptWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        target_str = getattr(self.widget, "target_variable", "")
        self.edit_target = QLineEdit(target_str)
        layout.addRow("Adopt Variable:", self.edit_target)

        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        self.widget.target_variable = self.edit_target.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True


class PMSteerDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Điều khiển (PMSteerWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        signal_str = getattr(self.widget, "control_signal", "0")
        self.edit_signal = QLineEdit(signal_str)
        layout.addRow("Control Signal:", self.edit_signal)

        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        self.widget.control_signal = self.edit_signal.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True


class PMTriggerDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Kích hoạt (PMTriggerWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        cond_str = getattr(self.widget, "condition", "t > 1.0")
        self.edit_cond = QLineEdit(cond_str)
        layout.addRow("Trigger Condition:", self.edit_cond)

        action_str = getattr(self.widget, "action_script", "")
        self.edit_action = QLineEdit(action_str)
        layout.addRow("Action Script:", self.edit_action)

    def apply_custom_fields(self) -> bool:
        self.widget.condition = self.edit_cond.text().strip()
        self.widget.action_script = self.edit_action.text().strip()
        return True
