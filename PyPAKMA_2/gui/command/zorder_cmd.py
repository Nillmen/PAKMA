"""
Lệnh thay đổi thứ tự hiển thị Z-Order (Bring to Front, Send to Back, Bring Forward, Send Backward).
"""
from typing import Sequence, Optional
from PyQt6.QtWidgets import QGraphicsItem
from gui.command.command import Command
from util.constants import (
    CMD_ZORDER, ACTION_BRING_TO_FRONT, ACTION_SEND_TO_BACK,
    ACTION_BRING_FORWARD, ACTION_SEND_BACKWARD
)


class ZOrderCommand(Command):
    """
    Thay đổi thứ tự hiển thị zValue của các Item trên Canvas.
    Hỗ trợ Undo (khôi phục zValue cũ) và Redo (áp dụng zValue mới).
    """
    def __init__(self, panel, items: Sequence[QGraphicsItem], mode: str = ACTION_BRING_TO_FRONT, custom_new_z: Optional[dict] = None):
        super().__init__(description=f"{CMD_ZORDER}: {mode}")
        self.panel = panel
        self.items = list(items)
        self.mode = mode

        # Ghi nhận zValue hiện tại (trước khi thay đổi)
        self.old_z_map = {item: item.zValue() for item in self.items}
        self.new_z_map = {}

        if custom_new_z is not None:
            self.new_z_map = dict(custom_new_z)
        else:
            self._compute_new_z()

    def _compute_new_z(self):
        all_items = self.panel.items() if hasattr(self.panel, "items") else []
        other_z_values = [item.zValue() for item in all_items if item not in self.items]

        if not other_z_values:
            other_z_values = [0.0]

        max_z = max(other_z_values)
        min_z = min(other_z_values)

        if self.mode == ACTION_BRING_TO_FRONT:
            # Xếp theo thứ tự tương đối hiện tại rồi đặt lên đỉnh
            sorted_items = sorted(self.items, key=lambda x: self.old_z_map[x])
            start_z = max_z + 1.0
            for idx, item in enumerate(sorted_items):
                self.new_z_map[item] = start_z + idx

        elif self.mode == ACTION_SEND_TO_BACK:
            sorted_items = sorted(self.items, key=lambda x: self.old_z_map[x])
            start_z = min_z - len(sorted_items)
            for idx, item in enumerate(sorted_items):
                self.new_z_map[item] = start_z + idx

        elif self.mode == ACTION_BRING_FORWARD:
            for item in self.items:
                self.new_z_map[item] = self.old_z_map[item] + 1.0

        elif self.mode == ACTION_SEND_BACKWARD:
            for item in self.items:
                self.new_z_map[item] = self.old_z_map[item] - 1.0

        else:
            for item in self.items:
                self.new_z_map[item] = self.old_z_map[item]

    def do_it(self) -> bool:
        for item, z in self.new_z_map.items():
            item.setZValue(z)
        if hasattr(self.panel, "update"):
            self.panel.update()
        return True

    def undo_it(self) -> bool:
        for item, z in self.old_z_map.items():
            item.setZValue(z)
        if hasattr(self.panel, "update"):
            self.panel.update()
        return True
