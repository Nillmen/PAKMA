"""
Ánh xạ từ PMSteerDialog.java.
Hộp thoại thuộc tính cho Thẻ Điều khiển (PMSteerWidget).
"""
from PyQt6.QtWidgets import (
    QFormLayout, QVBoxLayout, QRadioButton, QButtonGroup,
    QLineEdit, QCheckBox, QLabel, QGroupBox
)
from util.constants import LBL_OUTPUT_ANIMATION
from gui.dlg.base_dialog import BasePropertyDialog

ATTR_RELAIS = "relais"
ATTR_RELAIS_CONDITION = "relaiscondition"


class PMSteerDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Điều khiển (PMSteerWidget) chuẩn PMSteerDialog.java."""

    def init_custom_fields(self, layout: QFormLayout):
        # 1. Khung chế độ điều khiển (Control Mode)
        box_mode = QGroupBox("Control mode")
        vbox_mode = QVBoxLayout(box_mode)
        vbox_mode.setContentsMargins(10, 10, 10, 10)
        vbox_mode.setSpacing(6)

        self.mode_group = QButtonGroup(self)
        self.rb_bit = QRadioButton("Output bit pattern", box_mode)
        self.rb_relay = QRadioButton("Switch relay", box_mode)
        self.mode_group.addButton(self.rb_bit, 0)
        self.mode_group.addButton(self.rb_relay, 1)

        vbox_mode.addWidget(self.rb_bit)
        vbox_mode.addWidget(self.rb_relay)

        # Điều kiện mở rơ-le (Relay condition)
        lbl_cond = QLabel("Set relay open, if:", box_mode)
        vbox_mode.addWidget(lbl_cond)

        cond_str = getattr(self.widget, "relais_condition", "")
        self.edit_relais = QLineEdit(cond_str, box_mode)
        self.edit_relais.setPlaceholderText("Điều kiện logic (vd: t > 5)...")
        vbox_mode.addWidget(self.edit_relais)

        # Khởi tạo trạng thái radio
        relais_mode = getattr(self.widget, "relais_mode", 0)
        if relais_mode == 1:
            self.rb_relay.setChecked(True)
            self.edit_relais.setEnabled(True)
        else:
            self.rb_bit.setChecked(True)
            self.edit_relais.setEnabled(False)

        self.rb_relay.toggled.connect(lambda checked: self.edit_relais.setEnabled(checked))

        layout.addRow(box_mode)

        # 2. Xuất trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        self.widget.relais_mode = 1 if self.rb_relay.isChecked() else 0
        self.widget.relais_condition = self.edit_relais.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True
