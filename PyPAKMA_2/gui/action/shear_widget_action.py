"""
Ánh xạ từ ShearWidgetAction.java trong JPAKMA.

Trong Java, ShearWidgetAction gan ShearModifier (can keo xien tuong tac) len
widget duoc chon. PyPAKMA_2 da trien khai keo xien qua hop thoai thuoc tinh
(tab Winkel/Angle) - xem widget.open_shear_dialog - nen action nay kich hoat
che do do cho moi BorderWidget ho tro shear dang duoc chon (parity hanh vi).
"""
from typing import Optional, Callable
from PyQt6.QtCore import QObject

from gui.action.action_strategy import ActionStrategy
from gui.widget.widget import Widget
from util.constants import ACTION_SHEAR


class ShearWidgetAction(ActionStrategy):
    """kich hoat che do keo xien (shear) cho Widget duoc chon."""

    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_SHEAR, parent=parent, panel_provider=panel_provider)

    def execute(self):
        panel = self.get_panel()
        if not panel:
            return

        selected = [it for it in panel.selectedItems() if isinstance(it, Widget)]
        for w in selected:
            if getattr(w, "supports_shear", False) and hasattr(w, "open_shear_dialog"):
                w.open_shear_dialog()
