"""
Ánh xạ từ GridAction.java và ClearCanvasAction.java trong de.uniwuerzburg.physik.pakma.gui.action.
Các hành động thao tác vĩ mô trên mặt phẳng Canvas:
  - GridAction: Bật/tắt hiển thị lưới tọa độ thông minh vô cực (Ctrl+G).
  - ClearCanvasAction: Dọn dẹp sạch sẽ toàn bộ các vết in quỹ đạo mô phỏng (Stamps).
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from util.constants import (
    ACTION_GRID, ACTION_CLEAR_CANVAS, SHORTCUT_GRID, Icons
)


class GridAction(ActionStrategy):
    """Bật / tắt hiển thị lưới tọa độ trên Canvas (Ctrl+G)."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_GRID,
            parent=parent,
            icon_name=Icons.GRID,
            shortcut=SHORTCUT_GRID,
            panel_provider=panel_provider
        )
        self.setToolTip(f"{ACTION_GRID} ({SHORTCUT_GRID})")

    def execute(self):
        panel = self.get_panel()
        if panel and hasattr(panel, "toggle_grid"):
            panel.toggle_grid()


class ClearCanvasAction(ActionStrategy):
    """Xóa toàn bộ các vết in quỹ đạo chuyển động mô phỏng (Stamps) trên Canvas."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(
            text=ACTION_CLEAR_CANVAS,
            parent=parent,
            icon_name=Icons.CLEAR_CANVAS,
            panel_provider=panel_provider
        )
        self.setToolTip(ACTION_CLEAR_CANVAS)

    def execute(self):
        panel = self.get_panel()
        if panel and hasattr(panel, "clear_stamped_canvas"):
            panel.clear_stamped_canvas()
