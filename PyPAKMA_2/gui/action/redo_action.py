"""
Hành động Làm lại Redo (Ctrl+Y).
Ánh xạ từ RedoAction trong JPAKMA.
Tự động cập nhật trạng thái bật/tắt và tooltip mô tả chi tiết ("Redo Move Widget...").
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.command_processor import CommandProcessor
from util.constants import ACTION_REDO, SHORTCUT_REDO, Icons
from util.i18n import tr, bind_call


class RedoAction(ActionStrategy):
    """
    Hành động Làm lại Redo (Ctrl+Y).
    Tự động cập nhật trạng thái bật/tắt và tooltip mô tả chi tiết ("Redo Move Widget...").
    """
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_REDO,
            parent=parent,
            icon_name=Icons.REDO,
            shortcut=SHORTCUT_REDO,
            panel_provider=panel_provider
        )
        self.current_processor: Optional[CommandProcessor] = None
        self.setEnabled(False)
        self.setToolTip(f"{tr('ui.redo', ACTION_REDO)} ({SHORTCUT_REDO})")
        # Ngon ngu doi -> tooltip (hint) tinh lai bang tr() ngay, khong can khoi dong lai.
        # bind_call tự động bỏ qua khi Qt đã xóa Action (tránh RuntimeError lần sau).
        bind_call(self, "_update_tooltip")

    def attach_processor(self, processor: Optional[CommandProcessor]):
        """Kết nối tới CommandProcessor của Tab đang hoạt động."""
        if self.current_processor == processor:
            return

        if self.current_processor is not None:
            try:
                self.current_processor.can_redo_changed.disconnect(self._on_can_redo_changed)
                self.current_processor.command_executed.disconnect(self._on_command_executed)
            except (TypeError, RuntimeError):
                pass

        self.current_processor = processor

        if self.current_processor is not None:
            self.current_processor.can_redo_changed.connect(self._on_can_redo_changed)
            self.current_processor.command_executed.connect(self._on_command_executed)
            self.setEnabled(self.current_processor.can_redo())
            self._update_tooltip()
        else:
            self.setEnabled(False)
            self.setToolTip(f"{tr('ui.redo', ACTION_REDO)} ({SHORTCUT_REDO})")

    def _on_can_redo_changed(self, can_redo: bool):
        self.setEnabled(can_redo)
        self._update_tooltip()

    def _on_command_executed(self, cmd):
        if self.current_processor:
            self.setEnabled(self.current_processor.can_redo())
            self._update_tooltip()

    def _update_tooltip(self):
        if self.current_processor and self.current_processor.can_redo():
            desc = self.current_processor.get_redo_description()
            self.setToolTip(f"{tr('ui.redo', ACTION_REDO)} {desc} ({SHORTCUT_REDO})")
        else:
            self.setToolTip(f"{tr('ui.redo', ACTION_REDO)} ({SHORTCUT_REDO})")

    def execute(self):
        processor = self.current_processor or self.get_command_processor()
        if processor and processor.can_redo():
            processor.redo()
            self._update_tooltip()
