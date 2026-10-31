"""
Lệnh đổi hình học đa giác (kéo đỉnh / chèn đỉnh) — tương ứng
ReplaceVertexCommand / InsertVertexCommand.java nhưng lưu cả khung + tâm.

PyPAKMA giữ bất biến "_rect định tâm tại pos" nên ảnh chụp Undo phải gồm cả
đỉnh, khung và tâm; chỉ phục hồi đỉnh sẽ làm vật nhảy lệch.
"""
from PyQt6.QtCore import QPointF, QRectF

from gui.command.command import Command
from util.constants import CMD_POLYGON_EDIT
from util.i18n import tr


class PolygonEditCommand(Command):
    """Đổi toạ độ đỉnh đa giác (một lần kéo hoặc một lần chèn đỉnh)."""

    def __init__(self, widget, old_state: dict, new_state: dict):
        desc = f"{tr('cmd.polygon_edit', CMD_POLYGON_EDIT)}: " \
               f"{getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.old_state = self._copy_state(old_state)
        self.new_state = self._copy_state(new_state)

    @staticmethod
    def _copy_state(state: dict) -> dict:
        return {
            "points": [(float(x), float(y)) for x, y in state.get("points", [])],
            "rect": QRectF(state["rect"]),
            "pos": QPointF(state["pos"]),
        }

    def _apply(self, state: dict) -> bool:
        self.widget.restore_edit_state(state)
        return True

    def do_it(self) -> bool:
        return self._apply(self.new_state)

    def undo_it(self) -> bool:
        return self._apply(self.old_state)
