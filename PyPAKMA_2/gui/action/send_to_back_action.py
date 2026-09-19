"""
Action đưa đối tượng xuống lớp dưới cùng (Send to Back).
Ánh xạ từ ZOrderAction.java trong JPAKMA.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.zorder_cmd import ZOrderCommand
from gui.widget.widget import Widget
from util.constants import ACTION_SEND_TO_BACK


class SendToBackAction(ActionStrategy):
    """Đưa các đối tượng đang chọn xuống sau toàn bộ các đối tượng khác."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_SEND_TO_BACK, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if not selected:
            return

        cmd = ZOrderCommand(panel, selected, ACTION_SEND_TO_BACK)
        processor = self.get_command_processor()
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)
