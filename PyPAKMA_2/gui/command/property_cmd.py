"""
Lệnh thay đổi thuộc tính Widget tổng quát (Ánh xạ từ ChangePropertyCommand trong Java JPAKMA).
"""
from typing import Dict, Any
from gui.command.command import Command
from util.constants import CMD_CHANGE_PROPERTY
from util.i18n import tr


class ChangePropertyCommand(Command):
    """
    Lệnh ghi nhận và hoàn tác việc thay đổi tập thuộc tính của Widget/Model
    (thường được gọi khi người dùng nhấn OK/Apply trong PropertyDialog).
    """
    def __init__(self, widget, old_properties: Dict[str, Any], new_properties: Dict[str, Any]):
        desc = f"{tr('cmd.change_properties', CMD_CHANGE_PROPERTY)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.old_properties = dict(old_properties)
        self.new_properties = dict(new_properties)

    def _apply_properties(self, props: Dict[str, Any]) -> bool:
        model = getattr(self.widget, "model", None)
        for key, val in props.items():
            if model:
                model.put(key, val)
            if hasattr(self.widget, key):
                setattr(self.widget, key, val)

        if hasattr(self.widget, "update_from_model"):
            self.widget.update_from_model()
        else:
            self.widget.update()

        if self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_properties(self.new_properties)

    def undo_it(self) -> bool:
        return self._apply_properties(self.old_properties)
