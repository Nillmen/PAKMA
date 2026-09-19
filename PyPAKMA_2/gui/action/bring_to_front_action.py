"""
Action đưa đối tượng lên lớp trên cùng (Bring to Front).
Ánh xạ từ ZOrderAction.java trong JPAKMA.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.zorder_cmd import ZOrderCommand
from gui.widget.widget import Widget
from util.constants import ACTION_BRING_TO_FRONT


class BringToFrontAction(ActionStrategy):
    """Đưa các đối tượng đang chọn lên trước toàn bộ các đối tượng khác."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_BRING_TO_FRONT, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if not selected:
            return

        cmd = ZOrderCommand(panel, selected, ACTION_BRING_TO_FRONT)
        processor = self.get_command_processor()
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)
