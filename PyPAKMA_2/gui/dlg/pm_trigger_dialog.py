"""
Ánh xạ chuẩn 1:1 từ PMTriggerDialog.java trong JPAKMA.
Hộp thoại thuộc tính cho Thẻ Kích hoạt (PMTriggerWidget / Auslöser).
"""
from PyQt6.QtWidgets import (
    QFormLayout, QHBoxLayout, QLabel, QComboBox, QRadioButton, QButtonGroup, QWidget, QCheckBox
)

from util.constants import (
    LBL_OUTPUT_ANIMATION, LBL_TRIGGER_KEY, LBL_TRIGGER_NUM,
    ATTR_TRIGGER_KEY, ATTR_TRIGGER_NUMBER
)
from gui.dlg.base_dialog import BasePropertyDialog
from util.i18n import tr


class PMTriggerDialog(BasePropertyDialog):
    """
    Hộp thoại thuộc tính cho Thẻ Kích hoạt (PMTriggerWidget).
    Ánh xạ 1:1 từ PMTriggerDialog.java của JPAKMA.
    """

    def init_custom_fields(self, layout: QFormLayout):
        # 1. Chọn phím kích hoạt (Key: 'a' đến 'z')
        self.combo_key = QComboBox()
        letters = [chr(c) for c in range(ord('a'), ord('z') + 1)]
        self.combo_key.addItems(letters)

        trig_key = getattr(self.widget, "trigger_key", 0)
        if 0 <= trig_key < len(letters):
            self.combo_key.setCurrentIndex(trig_key)
        else:
            self.combo_key.setCurrentIndex(0)

        layout.addRow(tr('dialog.lbl_trigger_key', LBL_TRIGGER_KEY), self.combo_key)

        # 2. Chọn số hiệu kênh kích hoạt (Trigger Number: 1, 2, 3, 4)
        num_widget = QWidget()
        num_layout = QHBoxLayout(num_widget)
        num_layout.setContentsMargins(0, 0, 0, 0)
        num_layout.setSpacing(16)

        self.bg_num = QButtonGroup(self)
        self.radios_num = []
        for i in range(4):
            rb = QRadioButton(str(i + 1), num_widget)
            rb.setObjectName("triggerNumRadio")
            self.bg_num.addButton(rb, i)
            num_layout.addWidget(rb)
            self.radios_num.append(rb)
        num_layout.addStretch()

        trig_num = getattr(self.widget, "trigger_number", 0)
        if 0 <= trig_num < 4:
            self.radios_num[trig_num].setChecked(True)
        else:
            self.radios_num[0].setChecked(True)

        layout.addRow(tr('dialog.lbl_trigger_num', LBL_TRIGGER_NUM), num_widget)

        # 3. Xuất trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(tr('dialog.lbl_output_animation', LBL_OUTPUT_ANIMATION))
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        self.widget.trigger_key = self.combo_key.currentIndex()
        self.widget.trigger_number = max(0, self.bg_num.checkedId())
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()
        return True
