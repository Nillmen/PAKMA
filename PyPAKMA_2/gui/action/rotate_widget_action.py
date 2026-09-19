"""
Ánh xạ từ RotateWidgetAction.java trong JPAKMA.
Kích hoạt chế độ xoay 360° bằng cần xoay RotateModifier trên Widget được chọn.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.widget.widget import Widget
from util.constants import ACTION_ROTATE


class RotateWidgetAction(ActionStrategy):
    """Kích hoạt chế độ xoay 360° bằng cần xoay RotateModifier trên Widget được chọn."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_ROTATE, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        for w in selected:
            if hasattr(w, "enter_rotate_mode"):
                w.enter_rotate_mode()
