"""
Ánh xạ từ PMSteerDialog.java trong JPAKMA.
Hộp thoại thuộc tính cho Thẻ Điều khiển (PMSteerWidget / Steuerung).
"""
from PyQt6.QtWidgets import (
    QFormLayout, QVBoxLayout, QRadioButton, QButtonGroup,
    QLineEdit, QCheckBox, QLabel, QGroupBox
)
from util.constants import (
    LBL_OUTPUT_ANIMATION, LBL_CONTROL_MODE, LBL_BIT_PATTERN,
    LBL_SWITCH_RELAY, LBL_RELAIS_OPEN_IF
)
from gui.dlg.base_dialog import BasePropertyDialog
from gui.input.formula_line_edit import FormulaLineEdit
from util.i18n import tr


class PMSteerDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Điều khiển (PMSteerWidget) chuẩn PMSteerDialog.java."""

    def init_custom_fields(self, layout: QFormLayout):
        # 1. Khung chế độ điều khiển (Control Mode)
        box_mode = QGroupBox(tr('dialog.lbl_control_mode', LBL_CONTROL_MODE))
        vbox_mode = QVBoxLayout(box_mode)
        vbox_mode.setContentsMargins(10, 10, 10, 10)
        vbox_mode.setSpacing(6)

        self.mode_group = QButtonGroup(self)
        self.rb_bit = QRadioButton(tr('dialog.lbl_bit_pattern', LBL_BIT_PATTERN), box_mode)
        self.rb_relay = QRadioButton(tr('dialog.lbl_switch_relay', LBL_SWITCH_RELAY), box_mode)
        self.mode_group.addButton(self.rb_bit, 0)
        self.mode_group.addButton(self.rb_relay, 1)

        vbox_mode.addWidget(self.rb_bit)
        vbox_mode.addWidget(self.rb_relay)

        # Điều kiện mở rơ-le (Relay condition)
        lbl_cond = QLabel(tr('dialog.lbl_relais_open_if', LBL_RELAIS_OPEN_IF), box_mode)
        vbox_mode.addWidget(lbl_cond)

        cond_str = getattr(self.widget, "relais_condition", "")
        # edit_relais: FormulaLineEdit scope="model" + allow_empty=True (Bit pattern
        # mode khong dung dieu kien; Relay mode kiem tra dung ngu canh Model & @o so tinh).
        _input_vars = self.get_input_variables()
        _model_vars = self.get_model_variables()
        self.edit_relais = FormulaLineEdit(
            box_mode,
            allowed_variables=_input_vars,
            model_variables=_model_vars,
            scope="model",
            allow_empty=True,
        )
        self.edit_relais.setText(cond_str)
        self.edit_relais.setPlaceholderText(tr('dialog.ph_relay_condition', "Logic condition (e.g. t > 5)..."))
        vbox_mode.addWidget(self.edit_relais)

        # Khởi tạo trạng thái radio
        relais_mode = getattr(self.widget, "relais_mode", 0)
        is_relay = (relais_mode == 1)
        self.rb_relay.setChecked(is_relay)
        self.rb_bit.setChecked(not is_relay)
        self.edit_relais.setEnabled(is_relay)
        self.edit_relais.set_validation_enabled(is_relay)

        def _on_relay_toggled(checked: bool):
            self.edit_relais.setEnabled(checked)
            self.edit_relais.set_validation_enabled(checked)

        self.rb_relay.toggled.connect(_on_relay_toggled)

        layout.addRow(box_mode)

        # 2. Xuất trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(tr('dialog.lbl_output_animation', LBL_OUTPUT_ANIMATION))
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        self.widget.relais_mode = 1 if self.rb_relay.isChecked() else 0
        self.widget.relais_condition = self.edit_relais.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()
        return True
