"""
Ánh xạ từ PMConstantDialog.java.
Hộp thoại thuộc tính cho Thẻ Hằng số (PMConstantWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QMessageBox
from util.constants import LBL_VALUE, LBL_OUTPUT_ANIMATION
from gui.dlg.base_dialog import BasePropertyDialog


class PMConstantDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Hằng số (PMConstantWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        val_str = str(getattr(self.widget, "value", 1.0))
        self.edit_val = QLineEdit(val_str)
        layout.addRow(LBL_VALUE, self.edit_val)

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
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.value = val
            self.widget.model.put("value", val)
            self.widget.model.put("val", val)
            self.widget.model.put("formula", str(val))

        return True
