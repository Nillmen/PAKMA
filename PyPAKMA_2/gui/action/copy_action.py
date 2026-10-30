"""
Sao chép các đối tượng đang chọn vào Clipboard nội bộ.
Ánh xạ từ Action trong JPAKMA.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.action.clipboard_manager import ClipboardManager
from gui.widget.widget import Widget
from util.constants import ACTION_COPY, SHORTCUT_COPY, Icons
from util.i18n import tr, bind_call


class CopyAction(ActionStrategy):
    """Sao chép các đối tượng đang chọn vào Clipboard nội bộ."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_COPY,
            parent=parent,
            icon_name=Icons.COPY,
            shortcut=SHORTCUT_COPY,
            panel_provider=panel_provider
        )
        self._update_tooltip()
        # Ngon ngu doi -> hint (tooltip) tinh lai bang tr() ngay.
        # bind_call (khong phai lambda) de khong nom RuntimeError khi Qt da xoa
        # Action nay (chuong trinh dong, hoac MainView bi tao lai trong test).
        bind_call(self, "_update_tooltip")

    def _update_tooltip(self):
        self.setToolTip(f"{tr('ui.copy', ACTION_COPY)} ({SHORTCUT_COPY})")

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if selected:
            ClipboardManager.get_instance().copy_widgets(selected)
