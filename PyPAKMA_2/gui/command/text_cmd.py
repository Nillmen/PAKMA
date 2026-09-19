"""
Lệnh chỉnh sửa văn bản và gán nhãn cho Widget (Ánh xạ từ EditTextWidgetCommand.java & SetWidgetLabelCommand.java).
Tập hợp và tái xuất (re-export):
  - EditTextWidgetCommand
  - SetWidgetLabelCommand
"""
from gui.command.edit_text_cmd import EditTextWidgetCommand
from gui.command.set_label_cmd import SetWidgetLabelCommand

__all__ = [
    "EditTextWidgetCommand",
    "SetWidgetLabelCommand",
]
