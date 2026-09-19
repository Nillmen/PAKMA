"""
Action tiến 1 bước vi phân dt trong PME (Phím tắt F11).
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.constants import ACTION_SIM_STEP, TOOLTIP_SIM_STEP, SHORTCUT_SIM_STEP


class StepSimulationAction(QAction):
    """Action tiến 1 bước vi phân dt (Phím tắt F11)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(ACTION_SIM_STEP, parent)
        self.engine = engine
        self.setToolTip(TOOLTIP_SIM_STEP)
        self.setShortcut(QKeySequence(SHORTCUT_SIM_STEP))
        self.triggered.connect(self._on_triggered)

    def _on_triggered(self):
        self.engine.single_step()
