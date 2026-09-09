"""
Ánh xạ từ PMSteerDialog.java.
Hộp thoại thuộc tính cho Thẻ Điều khiển (PMSteerWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox
from util.constants import LBL_OUTPUT_ANIMATION, LBL_CONTROL_SIGNAL
from gui.dlg.base_dialog import BasePropertyDialog


class PMSteerDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Điều khiển (PMSteerWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        signal_str = getattr(self.widget, "control_signal", "0")
        self.edit_signal = QLineEdit(signal_str)
        layout.addRow(LBL_CONTROL_SIGNAL, self.edit_signal)

        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        self.widget.control_signal = self.edit_signal.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True
