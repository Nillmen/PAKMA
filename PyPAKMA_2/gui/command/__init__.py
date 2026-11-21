"""
Package `gui.command` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui.command`).
Bao gồm các lệnh tương tác trên Canvas theo Command Pattern và bộ xử lý CommandProcessor phục vụ Undo/Redo.
"""
from gui.command.command import Command, CompoundCommand
from gui.command.command_processor import CommandProcessor
from gui.command.create_widget_cmd import CreateWidgetCommand
from gui.command.delete_widget_cmd import DeleteWidgetCommand
from gui.command.move_widget_cmd import MoveWidgetCommand
from gui.command.resize_widget_cmd import ResizeWidgetCommand
from gui.command.arrow_widget_cmd import ArrowWidgetCommand
from gui.command.rotate_widget_cmd import RotateWidgetCommand
from gui.command.color_widget_cmd import ColorWidgetCommand
from gui.command.text_cmd import EditTextWidgetCommand, SetWidgetLabelCommand
from gui.command.connection_cmd import CreateConnectionCommand, DeleteConnectionCommand
from gui.command.pylon_cmd import InsertPylonCommand, RemovePylonCommand, MovePylonCommand
from gui.command.zorder_cmd import ZOrderCommand
from gui.command.property_cmd import ChangePropertyCommand
from gui.command.paste_widget_cmd import PasteWidgetCommand
from gui.command.event_rules_cmd import ChangeEventRulesCommand

__all__ = [
    "Command",
    "CompoundCommand",
    "CommandProcessor",
    "CreateWidgetCommand",
    "DeleteWidgetCommand",
    "MoveWidgetCommand",
    "ResizeWidgetCommand",
    "ArrowWidgetCommand",
    "RotateWidgetCommand",
    "ColorWidgetCommand",
    "EditTextWidgetCommand",
    "SetWidgetLabelCommand",
    "CreateConnectionCommand",
    "DeleteConnectionCommand",
    "InsertPylonCommand",
    "RemovePylonCommand",
    "MovePylonCommand",
    "ZOrderCommand",
    "ChangePropertyCommand",
    "PasteWidgetCommand",
    "ChangeEventRulesCommand",
]
