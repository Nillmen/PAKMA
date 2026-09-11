"""
Ánh xạ từ ZOrderAction.java trong de.uniwuerzburg.physik.pakma.gui.action.
Các hành động thay đổi thứ tự lớp hiển thị (Z-Order) trên Canvas:
  - BringToFrontAction: Đưa đối tượng lên lớp trên cùng.
  - SendToBackAction: Đưa đối tượng xuống lớp dưới cùng.
  - BringForwardAction: Nâng đối tượng lên một lớp (+1).
  - SendBackwardAction: Hạ đối tượng xuống một lớp (-1).
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.zorder_cmd import ZOrderCommand
from gui.widget.widget import Widget
from util.constants import (
    ACTION_BRING_TO_FRONT, ACTION_SEND_TO_BACK,
    ACTION_BRING_FORWARD, ACTION_SEND_BACKWARD
)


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


class SendBackwardAction(ActionStrategy):
    """Hạ các đối tượng đang chọn xuống một mức hiển thị (-1)."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_SEND_BACKWARD, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if not selected:
            return

        cmd = ZOrderCommand(panel, selected, ACTION_SEND_BACKWARD)
        processor = self.get_command_processor()
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)
