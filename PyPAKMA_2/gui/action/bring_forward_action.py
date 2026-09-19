"""
Action nâng đối tượng lên một mức hiển thị (+1).
Ánh xạ từ ZOrderAction.java trong JPAKMA.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.zorder_cmd import ZOrderCommand
from gui.widget.widget import Widget
from util.constants import ACTION_BRING_FORWARD


class BringForwardAction(ActionStrategy):
    """Nâng các đối tượng đang chọn lên một mức hiển thị (+1)."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_BRING_FORWARD, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if not selected:
            return

        cmd = ZOrderCommand(panel, selected, ACTION_BRING_FORWARD)
        processor = self.get_command_processor()
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)
