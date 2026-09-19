"""
Ánh xạ từ DuplicateAction.java trong JPAKMA.
Nhân bản trực tiếp các đối tượng đang chọn (Ctrl+D) lệch 20px.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.action.clipboard_manager import ClipboardManager
from gui.widget.widget import Widget
from util.constants import ACTION_DUPLICATE, SHORTCUT_DUPLICATE


class DuplicateAction(ActionStrategy):
    """Nhân bản trực tiếp các đối tượng đang chọn (Ctrl+D) lệch 20px."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_DUPLICATE,
            parent=parent,
            shortcut=SHORTCUT_DUPLICATE,
            panel_provider=panel_provider
        )
        self.setToolTip(f"{ACTION_DUPLICATE} ({SHORTCUT_DUPLICATE})")

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if selected:
            ClipboardManager.get_instance().duplicate_widgets(panel, selected)
