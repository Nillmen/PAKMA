"""
Ánh xạ từ DeleteWidgetAction.java trong JPAKMA.
Xóa các đối tượng đang chọn khỏi Canvas qua DeleteWidgetCommand.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.delete_widget_cmd import DeleteWidgetCommand
from util.constants import ACTION_DELETE, SHORTCUT_DELETE, Icons


class DeleteAction(ActionStrategy):
    """Xóa các đối tượng đang chọn khỏi Canvas qua DeleteWidgetCommand."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_DELETE,
            parent=parent,
            icon_name=Icons.TRASH,
            shortcut=SHORTCUT_DELETE,
            panel_provider=panel_provider
        )
        self.setToolTip(f"{ACTION_DELETE} ({SHORTCUT_DELETE})")

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = list(panel.selectedItems())
        if not selected:
            return

        cmd = DeleteWidgetCommand(panel, selected)
        processor = self.get_command_processor()
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)
