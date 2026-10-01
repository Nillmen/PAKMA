"""
Action khởi tạo lại trạng thái mô phỏng ban đầu t0 trong PME.
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.constants import Icons, ACTION_SIM_RESET, TOOLTIP_SIM_RESET


class ResetSimulationAction(QAction):
    """Action khởi tạo lại trạng thái mô phỏng ban đầu t0 (Ctrl+R)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(get_icon(Icons.STOP), ACTION_SIM_RESET, parent)
        self.engine = engine
        self.setToolTip(f"{TOOLTIP_SIM_RESET} [Ctrl+R]")
        self.setShortcut(QKeySequence("Ctrl+R"))
        self.triggered.connect(self._on_triggered)

    def _on_triggered(self):
        self.engine.reset()
