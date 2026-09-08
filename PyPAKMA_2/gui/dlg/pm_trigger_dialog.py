"""
Ánh xạ từ PMTriggerDialog.java.
Hộp thoại thuộc tính cho Thẻ Kích hoạt (PMTriggerWidget).
"""
from PyQt6.QtWidgets import QFormLayout, QLineEdit
from gui.dlg.base_dialog import BasePropertyDialog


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
