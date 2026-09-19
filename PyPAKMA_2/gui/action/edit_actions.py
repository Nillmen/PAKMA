"""
Ánh xạ từ CutAction, DuplicateAction, DeleteWidgetAction trong de.uniwuerzburg.physik.pakma.gui.action.
Tập hợp và tái xuất (re-export) các hành động biên tập đối tượng trên Canvas:
  - CutAction (Ctrl+X)
  - CopyAction (Ctrl+C)
  - PasteAction (Ctrl+V)
  - DuplicateAction (Ctrl+D)
  - DeleteAction (Delete / Backspace)
  - SelectAllAction (Ctrl+A)
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.widget.widget import Widget
from util.constants import ACTION_SELECT_ALL, SHORTCUT_SELECT_ALL

from gui.action.cut_action import CutAction
from gui.action.copy_action import CopyAction
from gui.action.paste_action import PasteAction
from gui.action.duplicate_action import DuplicateAction
from gui.action.delete_action import DeleteAction


class SelectAllAction(ActionStrategy):
    """Chọn toàn bộ đối tượng Widget trên Canvas (Ctrl+A)."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_SELECT_ALL,
            parent=parent,
            shortcut=SHORTCUT_SELECT_ALL,
            panel_provider=panel_provider
        )
        self.setToolTip(f"{ACTION_SELECT_ALL} ({SHORTCUT_SELECT_ALL})")

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        for item in panel.items():
            if isinstance(item, Widget):
                item.setSelected(True)


__all__ = [
    "CutAction",
    "CopyAction",
    "PasteAction",
    "DuplicateAction",
    "DeleteAction",
    "SelectAllAction",
]
