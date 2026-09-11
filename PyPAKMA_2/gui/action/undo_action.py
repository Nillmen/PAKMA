"""
Ánh xạ từ UndoAction.java và RedoAction.java trong de.uniwuerzburg.physik.pakma.gui.action.
Hành động Hoàn tác (Undo) và Làm lại (Redo) đa cấp cho Toolbar và Phím tắt,
lắng nghe tín hiệu từ CommandProcessor và cập nhật tooltip sinh động theo ngữ cảnh.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.command_processor import CommandProcessor
from util.constants import (
    ACTION_UNDO, ACTION_REDO, SHORTCUT_UNDO, SHORTCUT_REDO, Icons
)


class UndoAction(ActionStrategy):
    """
    Hành động Hoàn tác Undo (Ctrl+Z).
    Tự động cập nhật trạng thái bật/tắt (enabled/disabled) và tooltip mô tả chi tiết ("Undo Move Widget...").
    """
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_UNDO,
            parent=parent,
            icon_name=Icons.UNDO,
            shortcut=SHORTCUT_UNDO,
            panel_provider=panel_provider
        )
        self.current_processor: Optional[CommandProcessor] = None
        self.setEnabled(False)
        self.setToolTip(f"{ACTION_UNDO} ({SHORTCUT_UNDO})")

    def attach_processor(self, processor: Optional[CommandProcessor]):
        """Kết nối tới CommandProcessor của Tab đang hoạt động."""
        if self.current_processor == processor:
            return

        if self.current_processor is not None:
            try:
                self.current_processor.can_undo_changed.disconnect(self._on_can_undo_changed)
                self.current_processor.command_executed.disconnect(self._on_command_executed)
            except (TypeError, RuntimeError):
                pass

        self.current_processor = processor

        if self.current_processor is not None:
            self.current_processor.can_undo_changed.connect(self._on_can_undo_changed)
            self.current_processor.command_executed.connect(self._on_command_executed)
            self.setEnabled(self.current_processor.can_undo())
            self._update_tooltip()
        else:
            self.setEnabled(False)
            self.setToolTip(f"{ACTION_UNDO} ({SHORTCUT_UNDO})")

    def _on_can_undo_changed(self, can_undo: bool):
        self.setEnabled(can_undo)
        self._update_tooltip()

    def _on_command_executed(self, cmd):
        if self.current_processor:
            self.setEnabled(self.current_processor.can_undo())
            self._update_tooltip()

    def _update_tooltip(self):
        if self.current_processor and self.current_processor.can_undo():
            desc = self.current_processor.get_undo_description()
            self.setToolTip(f"{ACTION_UNDO} {desc} ({SHORTCUT_UNDO})")
        else:
            self.setToolTip(f"{ACTION_UNDO} ({SHORTCUT_UNDO})")

    def execute(self):
        processor = self.current_processor or self.get_command_processor()
        if processor and processor.can_undo():
            processor.undo()
            self._update_tooltip()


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
        self.setToolTip(f"{ACTION_REDO} ({SHORTCUT_REDO})")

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
            self.setToolTip(f"{ACTION_REDO} ({SHORTCUT_REDO})")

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
            self.setToolTip(f"{ACTION_REDO} {desc} ({SHORTCUT_REDO})")
        else:
            self.setToolTip(f"{ACTION_REDO} ({SHORTCUT_REDO})")

    def execute(self):
        processor = self.current_processor or self.get_command_processor()
        if processor and processor.can_redo():
            processor.redo()
            self._update_tooltip()
