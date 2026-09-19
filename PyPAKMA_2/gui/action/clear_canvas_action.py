"""
Ánh xạ từ ClearCanvasAction.java trong JPAKMA.
Xóa toàn bộ các vết in quỹ đạo chuyển động mô phỏng (Stamps) trên Canvas.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from util.constants import ACTION_CLEAR_CANVAS, Icons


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
