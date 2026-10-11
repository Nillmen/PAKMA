"""
Ánh xạ từ PasteAction.java trong JPAKMA.
Dán các đối tượng từ Clipboard nội bộ lên Canvas tại vị trí lệch +20px.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.action.clipboard_manager import ClipboardManager
from util.constants import ACTION_PASTE, SHORTCUT_PASTE, Icons
from util.i18n import tr, I18nManager


class PasteAction(ActionStrategy):
    """Dán các đối tượng từ Clipboard nội bộ lên Canvas tại vị trí lệch +20px."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_PASTE,
            parent=parent,
            icon_name=Icons.PASTE,
            shortcut=SHORTCUT_PASTE,
            panel_provider=panel_provider
        )
        self.setToolTip(f"{tr('ui.paste', ACTION_PASTE)} ({SHORTCUT_PASTE})")
        # Ngon ngu doi -> hint (tooltip) tinh lai bang tr() ngay.
        I18nManager.get_instance().language_changed.connect(
            lambda *_: self.setToolTip(f"{tr('ui.paste', ACTION_PASTE)} ({SHORTCUT_PASTE})"))

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        ClipboardManager.get_instance().paste_widgets(panel)
