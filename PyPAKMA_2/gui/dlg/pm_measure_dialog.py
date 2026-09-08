"""
Ánh xạ từ PMMeasureDialog.java.
Hộp thoại thuộc tính cho Thẻ Đo lường cảm biến (PMMeasureWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox, QComboBox
from util.constants import LBL_UNIT, LBL_OUTPUT_ANIMATION
from gui.dlg.base_dialog import BasePropertyDialog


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
