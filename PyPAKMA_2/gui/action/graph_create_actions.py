"""
Ánh xạ từ GraphCreateCurveAction.java & GraphCreateScaleAction.java (gui.action).

- GraphCreateScaleAction: them mot thang do (scale) moi len GraphWidget duoc
  chon (guong GraphCreateScaleCommand -> widget.add_scale()).
- GraphCreateCurveAction: hoi so thu thang do ma duong cong se thuoc ve
  (guong JOptionPane.showInputDialog cua Java) roi them duong cong
  (widget.add_curve(attached_scale=...)).

Logic ap duoc tach ra `create_scale_on` / `create_curve_on` (static) de test
headless khong can QInputDialog.
"""
from typing import Optional, Callable, List

from PyQt6.QtWidgets import QInputDialog
from PyQt6.QtCore import QObject

from gui.action.action_strategy import ActionStrategy
from util.constants import ACTION_GRAPH_CREATE_CURVE, ACTION_GRAPH_CREATE_SCALE
from util.i18n import tr


def _is_graph_widget(w) -> bool:
    return hasattr(w, "add_curve") and hasattr(w, "add_scale") and hasattr(w, "scales")


class GraphActionBase(ActionStrategy):
    def _selected_graph_widgets(self) -> List:
        panel = self.get_panel()
        if not panel:
            return []
        return [it for it in panel.selectedItems() if _is_graph_widget(it)]

    @staticmethod
    def create_scale_on(widget) -> None:
        widget.add_scale()

    @staticmethod
    def create_curve_on(widget, scale_index: int) -> None:
        # Clamp chi so thang do ve trong pham vi hop le (0-based).
        max_idx = max(0, len(widget.scales) - 1)
        idx = max(0, min(int(scale_index), max_idx))
        widget.add_curve(attached_scale=idx)


class GraphCreateScaleAction(GraphActionBase):
    """Them thang do moi cho GraphWidget duoc chon (GraphCreateScaleAction.java)."""

    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_GRAPH_CREATE_SCALE, parent=parent, panel_provider=panel_provider)

    def execute(self):
        for w in self._selected_graph_widgets():
            self.create_scale_on(w)


class GraphCreateCurveAction(GraphActionBase):
    """Them duong cong moi cho GraphWidget duoc chon (GraphCreateCurveAction.java)."""

    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_GRAPH_CREATE_CURVE, parent=parent, panel_provider=panel_provider)

    def execute(self):
        widgets = self._selected_graph_widgets()
        if not widgets:
            return
        parent_widget = None
        panel = self.get_panel()
        if panel and panel.views():
            parent_widget = panel.views()[0]
        # Java hoi "number of the scale" (1-based). Doi sang 0-based khi ap.
        number, ok = QInputDialog.getInt(
            parent_widget, tr("action.graph_create_curve", ACTION_GRAPH_CREATE_CURVE),
            tr("action.graph_curve_scale_prompt", "Scale number the curve shall belong to:"),
            1, 1, 999, 1)
        if not ok:
            return
        scale_index = max(0, number - 1)
        for w in widgets:
            self.create_curve_on(w, scale_index)
