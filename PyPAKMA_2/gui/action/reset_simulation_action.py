"""
Action khởi tạo lại trạng thái mô phỏng ban đầu t0 trong PME.
"""
from PyQt6.QtGui import QAction
from pme.pme_engine import PMEEngine
from util.constants import ACTION_SIM_RESET, TOOLTIP_SIM_RESET


class ResetSimulationAction(QAction):
    """Action khởi tạo lại trạng thái mô phỏng ban đầu t0."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(ACTION_SIM_RESET, parent)
        self.engine = engine
        self.setToolTip(TOOLTIP_SIM_RESET)
        self.triggered.connect(self._on_triggered)

    def _on_triggered(self):
        self.engine.reset()
