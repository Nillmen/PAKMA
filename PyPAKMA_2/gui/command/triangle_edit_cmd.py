"""
Lệnh đổi hình học tam giác (kéo đỉnh TriangleVertexHandle) kèm Undo/Redo.

Giữ bất biến "_rect định tâm tại pos" giống PolygonEditCommand nên ảnh chụp Undo
lưu đầy đủ 3 đỉnh cục bộ, cờ custom, khung bao và tâm pos.
"""
from PyQt6.QtCore import QPointF, QRectF

from gui.command.command import Command
from util.constants import CMD_TRIANGLE_EDIT
from util.i18n import tr


class TriangleEditCommand(Command):
    """Đổi toạ độ đỉnh tam giác sau một thao tác kéo TriangleVertexHandle."""

    def __init__(self, widget, old_state: dict, new_state: dict):
        desc = f"{tr('cmd.triangle_edit', CMD_TRIANGLE_EDIT)}: " \
               f"{getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.old_state = self._copy_state(old_state)
        self.new_state = self._copy_state(new_state)

    @staticmethod
    def _copy_state(state: dict) -> dict:
        return {
            "points": [(float(x), float(y)) for x, y in state.get("points", [])],
            "has_custom_points": bool(state.get("has_custom_points", False)),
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
