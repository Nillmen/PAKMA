"""
Ánh xạ từ CutAction, DuplicateAction, DeleteWidgetAction trong de.uniwuerzburg.physik.pakma.gui.action.
Các hành động biên tập đối tượng trên Canvas:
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
from gui.action.clipboard_manager import ClipboardManager
from gui.command.delete_widget_cmd import DeleteWidgetCommand
from gui.widget.widget import Widget
from util.constants import (
    ACTION_CUT, ACTION_COPY, ACTION_PASTE, ACTION_DUPLICATE,
    ACTION_DELETE, ACTION_SELECT_ALL,
    SHORTCUT_CUT, SHORTCUT_COPY, SHORTCUT_PASTE, SHORTCUT_DUPLICATE,
    SHORTCUT_DELETE, SHORTCUT_SELECT_ALL, Icons
)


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
        self.setToolTip(f"{ACTION_CUT} ({SHORTCUT_CUT})")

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
        self.setToolTip(f"{ACTION_COPY} ({SHORTCUT_COPY})")

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if selected:
            ClipboardManager.get_instance().copy_widgets(selected)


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
        self.setToolTip(f"{ACTION_PASTE} ({SHORTCUT_PASTE})")

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        ClipboardManager.get_instance().paste_widgets(panel)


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
