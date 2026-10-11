"""
Ánh xạ từ SetWidgetLabelCommand.java trong JPAKMA.
Thiết lập một trong 4 nhãn viền (Top, Bottom, Left, Right) cho Widget.
"""
from typing import Any
from gui.command.command import Command
from util.constants import (
    CMD_SET_LABEL,
    ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL
)
from util.i18n import tr


class SetWidgetLabelCommand(Command):
    """
    Thiết lập một trong 4 nhãn viền (Top, Bottom, Left, Right) cho Widget.
    Hỗ trợ Undo / Redo.
    """
    POS_TOP = 0
    POS_BOTTOM = 1
    POS_LEFT = 2
    POS_RIGHT = 3

    ATTR_MAP = {
        POS_TOP: ATTR_TOP_LABEL,
        POS_BOTTOM: ATTR_BOTTOM_LABEL,
        POS_LEFT: ATTR_LEFT_LABEL,
        POS_RIGHT: ATTR_RIGHT_LABEL,
        "top": ATTR_TOP_LABEL,
        "bottom": ATTR_BOTTOM_LABEL,
        "left": ATTR_LEFT_LABEL,
        "right": ATTR_RIGHT_LABEL,
    }

    def __init__(self, widget, old_label: str = "", new_label: str = "", pos_key: Any = "top",
                 position: Any = None, old_text: str = None, new_text: str = None):
        if position is not None:
            self.pos_key = position
            self.old_label = str(old_text if old_text is not None else "")
            self.new_label = str(new_text if new_text is not None else "")
        elif isinstance(old_label, int) and new_text is not None:
            self.pos_key = old_label
            self.old_label = str(new_label)
            self.new_label = str(new_text)
        else:
            self.pos_key = pos_key
            self.old_label = str(old_label)
            self.new_label = str(new_label)

        pos_str = str(self.pos_key).capitalize()
        desc = f"{tr('cmd.set_label', CMD_SET_LABEL)} ({pos_str}): {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget

    def _apply_label(self, text: str) -> bool:
        attr = self.ATTR_MAP.get(self.pos_key, ATTR_TOP_LABEL)
        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.put(attr, text)

        if hasattr(self.widget, "set_label"):
            self.widget.set_label(str(self.pos_key), text)

        self.widget.update()
        if self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_label(self.new_label)

    def undo_it(self) -> bool:
        return self._apply_label(self.old_label)
