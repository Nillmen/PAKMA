"""
Ánh xạ từ GridAction.java trong JPAKMA.
Bật/tắt hiển thị lưới tọa độ trên Canvas (Ctrl+G).
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from util.constants import ACTION_GRID, SHORTCUT_GRID, Icons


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
