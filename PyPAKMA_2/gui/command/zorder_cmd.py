"""
Lệnh thay đổi thứ tự hiển thị Z-Order (Bring to Front, Send to Back, Bring Forward, Send Backward).
Ánh xạ chuẩn xác 1:1 từ ZOrderAction.java và WidgetPanel.java trong JPAKMA.
Đồng bộ cả zValue (Qt) và thuộc tính zorder (WidgetModel).
"""
from typing import Sequence, Optional, List
from PyQt6.QtWidgets import QGraphicsItem
from gui.command.command import Command
from util.constants import (
    CMD_ZORDER, ACTION_BRING_TO_FRONT, ACTION_SEND_TO_BACK,
    ACTION_BRING_FORWARD, ACTION_SEND_BACKWARD, ATTR_ZORDER
)
from util.i18n import tr

# Ánh xạ mode (định danh) -> (i18n key, fallback English) chỉ cho phần hiển thị desc Undo/Redo.
_ZORDER_MODE_LABELS = {
    ACTION_BRING_TO_FRONT: ("action.bring_to_front", "Bring to Front"),
    ACTION_SEND_TO_BACK: ("action.send_to_back", "Send to Back"),
    ACTION_BRING_FORWARD: ("action.bring_forward", "Bring Forward"),
    ACTION_SEND_BACKWARD: ("action.send_backward", "Send Backward"),
}


class ZOrderCommand(Command):
    """
    Thay đổi thứ tự hiển thị zValue của các Item trên Canvas.
    Hỗ trợ Undo (khôi phục zValue cũ) và Redo (áp dụng zValue mới).
    Đồng bộ trực tiếp thuộc tính zorder vào WidgetModel để bảo toàn khi lưu/nạp file .pap.
    """
    def __init__(self, panel, items: Sequence[QGraphicsItem], mode: str = ACTION_BRING_TO_FRONT, custom_new_z: Optional[dict] = None):
        _mode_key, _mode_default = _ZORDER_MODE_LABELS.get(mode, (None, mode))
        _mode_label = tr(_mode_key, _mode_default) if _mode_key else mode
        super().__init__(description=f"{tr('cmd.change_zorder', CMD_ZORDER)}: {_mode_label}")
        self.panel = panel
        self.items = list(items)
        self.mode = mode

        self.old_zorder_map = {}
        self.new_zorder_map = {}

        if custom_new_z is not None:
            self.new_zorder_map = dict(custom_new_z)
        else:
            self._compute_new_z()

    def _get_canvas_widgets(self) -> List:
        """Lọc danh sách các Widget hợp lệ trên Canvas (bỏ qua Handles, Modifiers, Rubberband)."""
        from gui.widget.widget import Widget
        all_items = self.panel.items() if hasattr(self.panel, "items") else []
        widgets = []
        for it in all_items:
            if not isinstance(it, Widget):
                continue
            if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                continue
            if it.__class__.__name__ in ("ResizeHandle", "RotateModifier", "ArrowWidgetModifier"):
                continue
            if it.parentItem() is not None:
                continue
            widgets.append(it)
        return widgets

    def _compute_new_z(self):
        all_widgets = self._get_canvas_widgets()
        if not all_widgets:
            return

        def get_sort_key(it):
            if hasattr(it, "model") and it.model:
                z = it.model.get_int(ATTR_ZORDER, None)
                if z is not None:
                    return (0, z)
            return (1, -it.zValue())

        # Sắp xếp các widget theo thứ tự từ trên cùng (rank 0) xuống dưới cùng (rank N-1)
        current_order = sorted(all_widgets, key=get_sort_key)
        self.old_zorder_map = {it: idx for idx, it in enumerate(current_order)}

        selected = [it for it in current_order if it in self.items]
        others = [it for it in current_order if it not in self.items]

        if self.mode == ACTION_BRING_TO_FRONT:
            # Đưa các đối tượng được chọn lên đỉnh (rank 0, 1, ...)
            new_order = selected + others

        elif self.mode == ACTION_SEND_TO_BACK:
            # Đưa các đối tượng được chọn xuống đáy (rank N-k, ..., N-1)
            new_order = others + selected

        elif self.mode == ACTION_BRING_FORWARD:
            new_order = list(current_order)
            for it in selected:
                idx = new_order.index(it)
                if idx > 0 and new_order[idx - 1] not in selected:
                    new_order[idx], new_order[idx - 1] = new_order[idx - 1], new_order[idx]

        elif self.mode == ACTION_SEND_BACKWARD:
            new_order = list(current_order)
            for it in reversed(selected):
                idx = new_order.index(it)
                if idx < len(new_order) - 1 and new_order[idx + 1] not in selected:
                    new_order[idx], new_order[idx + 1] = new_order[idx + 1], new_order[idx]

        else:
            new_order = list(current_order)

        self.new_zorder_map = {it: idx for idx, it in enumerate(new_order)}

    def do_it(self) -> bool:
        for it, rank in self.new_zorder_map.items():
            if hasattr(it, "model") and it.model:
                it.model.set_int(ATTR_ZORDER, rank)
            it.setZValue(-float(rank))
            it.update()
        if hasattr(self.panel, "update"):
            self.panel.update()
        return True

    def undo_it(self) -> bool:
        for it, rank in self.old_zorder_map.items():
            if hasattr(it, "model") and it.model:
                it.model.set_int(ATTR_ZORDER, rank)
            it.setZValue(-float(rank))
            it.update()
        if hasattr(self.panel, "update"):
            self.panel.update()
        return True
