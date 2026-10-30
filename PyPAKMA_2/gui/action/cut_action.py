"""
Ánh xạ từ CutAction.java trong JPAKMA.
Cắt các đối tượng đang chọn vào Clipboard nội bộ và xóa khỏi Canvas.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.action.clipboard_manager import ClipboardManager
from gui.command.delete_widget_cmd import DeleteWidgetCommand
from gui.widget.widget import Widget
from util.constants import ACTION_CUT, SHORTCUT_CUT, Icons
from util.i18n import tr, bind_call


class CutAction(ActionStrategy):
    """Cắt các đối tượng đang chọn vào Clipboard nội bộ và xóa khỏi Canvas qua DeleteWidgetCommand."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_CUT,
            parent=parent,
            icon_name=Icons.CUT,
            shortcut=SHORTCUT_CUT,
            panel_provider=panel_provider
        )
        self._update_tooltip()
        # Ngon ngu doi -> hint (tooltip) tinh lai bang tr() ngay.
        # bind_call (khong phai lambda) de khong nom RuntimeError khi Qt da xoa
        # Action nay (chuong trinh dong, hoac MainView bi tao lai trong test).
        bind_call(self, "_update_tooltip")

    def _update_tooltip(self):
        self.setToolTip(f"{tr('ui.cut', ACTION_CUT)} ({SHORTCUT_CUT})")

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if not selected:
            return

        # 1. Lưu vào Clipboard
        ClipboardManager.get_instance().copy_widgets(selected)

        # 2. Xóa khỏi Canvas thông qua CommandProcessor để hỗ trợ Undo
        cmd = DeleteWidgetCommand(panel, selected)
        processor = self.get_command_processor()
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)
