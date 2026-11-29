"""
Ánh xạ từ ChangeColorAction.java trong JPAKMA.
Mở hộp thoại chọn màu QColorDialog và áp dụng lên các Widget đang chọn qua ColorWidgetCommand.
"""
from typing import Optional, Callable
from PyQt6.QtWidgets import QColorDialog
from PyQt6.QtGui import QColor
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.command.color_widget_cmd import ColorWidgetCommand
from gui.widget.widget import Widget
from util.constants import ACTION_CHANGE_COLOR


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

        initial_color = getattr(selected[0], "fill_color", None)
        parent_widget = None
        if panel.views():
            parent_widget = panel.views()[0]

        color = QColorDialog.getColor(
            initial_color if initial_color else QColor(),
            parent_widget,
            ACTION_CHANGE_COLOR,
            QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if color.isValid():
            cmd = ColorWidgetCommand(selected, color)
            processor = self.get_command_processor()
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)
