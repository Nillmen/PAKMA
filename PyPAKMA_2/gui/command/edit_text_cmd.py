"""
Ánh xạ từ EditTextWidgetCommand.java trong JPAKMA.
Thay đổi giá trị văn bản / số học của EditWidget hoặc TextWidget.
"""
from gui.command.command import Command
from util.constants import CMD_EDIT_TEXT, ATTR_VALUE
from util.i18n import tr


class EditTextWidgetCommand(Command):
    """
    Thay đổi giá trị văn bản / số học của EditWidget hoặc TextWidget.
    Hỗ trợ Undo / Redo.
    """
    def __init__(self, widget, old_text: str, new_text: str, attr_name: str = ATTR_VALUE):
        desc = f"{tr('cmd.edit_text', CMD_EDIT_TEXT)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.attr_name = attr_name
        self.old_text = str(old_text)
        self.new_text = str(new_text)

    def _apply_text(self, val: str) -> bool:
        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.put(self.attr_name, val)
        if hasattr(self.widget, "value"):
            self.widget.value = val
        if hasattr(self.widget, "text"):
            self.widget.text = val
        self.widget.update()
        if self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_text(self.new_text)

    def undo_it(self) -> bool:
        return self._apply_text(self.old_text)
