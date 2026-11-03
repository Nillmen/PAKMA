"""
Action tiến 1 bước vi phân dt trong PME (Phím tắt F11).
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.i18n import bind_text, bind_tip
from util.constants import Icons, ACTION_SIM_STEP, TOOLTIP_SIM_STEP, SHORTCUT_SIM_STEP


class StepSimulationAction(QAction):
    """Action tiến 1 bước vi phân dt (Phím tắt F11)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(get_icon(Icons.STEP), ACTION_SIM_STEP, parent)
        self.engine = engine
        bind_text(self, "ui.step", ACTION_SIM_STEP)
        bind_tip(self, "ui.step_tip", TOOLTIP_SIM_STEP)
        self.setShortcut(QKeySequence(SHORTCUT_SIM_STEP))
        self.triggered.connect(self._on_triggered)

    def _on_triggered(self):
        self.engine.single_step()
