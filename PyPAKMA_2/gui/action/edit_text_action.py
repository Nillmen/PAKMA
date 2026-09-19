"""
Ánh xạ từ EditTextWidgetAction.java trong JPAKMA.
Kích hoạt bộ soạn thảo văn bản trực tiếp InlineEditor trên EditWidget hoặc TextWidget.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.widget.widget import Widget


class EditTextWidgetAction(ActionStrategy):
    """Kích hoạt bộ soạn thảo văn bản trực tiếp InlineEditor trên EditWidget hoặc TextWidget."""
    def __init__(self, text: str = "Edit Text", parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=text, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        for w in selected:
            if hasattr(w, "show_inline_editor"):
                w.show_inline_editor()
                break
