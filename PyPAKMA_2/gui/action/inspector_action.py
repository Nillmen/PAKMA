"""
Ánh xạ từ InspectorAction.java (gui.action).

Java mo/ta'i su' du'ng InspectorFrame theo Document (luu vao Application
attribute 'widgetInspector'). O day cache InspectorDialog theo panel dang hoat
dong: an lai se nap lai va dua cua so len truoc, khong mo tran lot.
"""
from typing import Optional, Callable

from PyQt6.QtCore import QObject

from gui.action.action_strategy import ActionStrategy
from gui.dlg.inspector_dialog import InspectorDialog
from util.constants import ACTION_INSPECTOR


# Cache toan cuc: panel id -> InspectorDialog (guong Application attribute cua Java).
_open_inspectors = {}


class InspectorAction(ActionStrategy):
    """Mo cua so inspector doi tuong cho canvas dang hien thi."""

    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_INSPECTOR, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if panel is None:
            return
        key = id(panel)
        dlg = _open_inspectors.get(key)
        # Kiem tra dialog con song (C++ object chua bi destroy).
        if dlg is not None:
            try:
                dlg.isVisible
            except RuntimeError:
                dlg = None
                _open_inspectors.pop(key, None)
        from util.task_progress import wait_cursor
        with wait_cursor():
            if dlg is None:
                dlg = InspectorDialog(panel)
                _open_inspectors[key] = dlg
            else:
                dlg.set_panel(panel)
            dlg.refresh()
        dlg.show()
        dlg.raise_()
