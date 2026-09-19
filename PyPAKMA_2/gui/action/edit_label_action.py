"""
Ánh xạ từ EditWidgetLabelAction.java trong JPAKMA.
Mở bảng thuộc tính hoặc thiết lập nhãn viền trên Widget.
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject
from gui.action.action_strategy import ActionStrategy
from gui.widget.widget import Widget
from util.constants import ACTION_LABELS


class EditWidgetLabelAction(ActionStrategy):
    """Mở bảng thuộc tính hoặc thiết lập nhãn viền trên Widget."""
    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_LABELS, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        if not selected:
            return

        w = selected[0]
        parent_view = panel.views()[0] if panel.views() else None
        if hasattr(w, "create_property_dialog"):
            dlg = w.create_property_dialog(parent=parent_view)
            if dlg:
                dlg.exec()
