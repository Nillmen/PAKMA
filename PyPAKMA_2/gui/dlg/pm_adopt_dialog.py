"""
Ánh xạ từ PMAdoptDialog.java.
Hộp thoại thuộc tính cho Thẻ Kế thừa giá trị (PMAdoptWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QCheckBox
from util.constants import LBL_OUTPUT_ANIMATION, LBL_ADOPT_VARIABLE
from gui.dlg.base_dialog import BasePropertyDialog


class PMAdoptDialog(BasePropertyDialog):
    """Hộp thoại thuộc tính cho Thẻ Kế thừa giá trị (PMAdoptWidget)."""

    def init_custom_fields(self, layout: QFormLayout):
        target_str = getattr(self.widget, "target_variable", "")
        self.edit_target = QLineEdit(target_str)
        layout.addRow(LBL_ADOPT_VARIABLE, self.edit_target)

        is_output = getattr(self.widget, "output_in_animation", False)
        self.cb_output = QCheckBox(LBL_OUTPUT_ANIMATION)
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

    def apply_custom_fields(self) -> bool:
        self.widget.target_variable = self.edit_target.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()
        return True
