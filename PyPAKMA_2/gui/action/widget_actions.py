"""
Ánh xạ từ ChangeColorAction, RotateWidgetAction, EditWidgetLabelAction, EditTextWidgetAction
trong package de.uniwuerzburg.physik.pakma.gui.action.
Các hành động tương tác trực tiếp lên thuộc tính hình thức của Widget:
  - ChangeColorAction: Mở bảng chọn màu QColorDialog và hoàn tác qua ColorWidgetCommand.
  - RotateWidgetAction: Kích hoạt chế độ xoay tự do 360° quanh tâm xoay RotateModifier.
  - EditWidgetLabelAction: Mở biên tập nhãn viền của LabeledWidget qua SetWidgetLabelCommand.
  - EditTextWidgetAction: Kích hoạt bộ soạn thảo trực tiếp (InlineEditor) của EditWidget / TextWidget.
"""
from typing import Optional, Callable
from PyQt6.QtWidgets import QColorDialog
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.color_widget_cmd import ColorWidgetCommand
from gui.widget.widget import Widget
from util.constants import (
    ACTION_CHANGE_COLOR, ACTION_ROTATE, ACTION_LABELS
)


class ChangeColorAction(ActionStrategy):
    """Mở hộp thoại chọn màu và áp dụng lên các Widget đang chọn qua ColorWidgetCommand."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_CHANGE_COLOR, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if not selected:
            return

        # Lấy màu khởi tạo từ widget đầu tiên
        initial_color = getattr(selected[0], "fill_color", None)
        parent_widget = None
        if panel.views():
            parent_widget = panel.views()[0]

        color = QColorDialog.getColor(initial_color if initial_color else None, parent_widget, ACTION_CHANGE_COLOR)
        if color.isValid():
            cmd = ColorWidgetCommand(selected, color)
            processor = self.get_command_processor()
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)


class RotateWidgetAction(ActionStrategy):
    """Kích hoạt chế độ xoay 360° bằng cần xoay RotateModifier trên Widget được chọn."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_ROTATE, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        for w in selected:
            if hasattr(w, "enter_rotate_mode"):
                w.enter_rotate_mode()


class EditWidgetLabelAction(ActionStrategy):
    """Mở bảng thuộc tính hoặc thiết lập nhãn viền trên Widget."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_LABELS, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if not selected:
            return

        w = selected[0]
        parent_view = panel.views()[0] if panel.views() else None
        if hasattr(w, "create_property_dialog"):
            dlg = w.create_property_dialog(parent=parent_view)
            if dlg:
                dlg.exec()


class EditTextWidgetAction(ActionStrategy):
    """Kích hoạt bộ soạn thảo văn bản trực tiếp InlineEditor trên EditWidget hoặc TextWidget."""
    def __init__(self, text: str = "Edit Text", parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=text, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        for w in selected:
            if hasattr(w, "show_inline_editor"):
                w.show_inline_editor()
                break
