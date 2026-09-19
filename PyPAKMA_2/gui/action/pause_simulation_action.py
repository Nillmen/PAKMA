"""
Action tạm dừng / tiếp tục mô phỏng PME (Phím tắt Space).
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.constants import (
    Icons, ACTION_SIM_PAUSE, TOOLTIP_SIM_PAUSE, TOOLTIP_SIM_RESUME,
    SHORTCUT_SIM_PAUSE, SIM_STATE_RUNNING, SIM_STATE_PAUSED
)


class PauseSimulationAction(QAction):
    """Action tạm dừng / tiếp tục mô phỏng (Phím tắt Space)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(get_icon(Icons.PAUSE), ACTION_SIM_PAUSE, parent)
        self.engine = engine
        self.setToolTip(TOOLTIP_SIM_PAUSE)
        self.setShortcut(QKeySequence(SHORTCUT_SIM_PAUSE))
        self.setEnabled(False)
        self.triggered.connect(self._on_triggered)
        self.engine.state_changed.connect(self._on_state_changed)

    def _on_triggered(self):
        self.engine.toggle_pause()

    def _on_state_changed(self, state: str):
        if state == SIM_STATE_RUNNING:
            self.setEnabled(True)
            self.setIcon(get_icon(Icons.PAUSE))
            self.setToolTip(TOOLTIP_SIM_PAUSE)
        elif state == SIM_STATE_PAUSED:
            self.setEnabled(True)
            self.setIcon(get_icon(Icons.PAUSED))
            self.setToolTip(TOOLTIP_SIM_RESUME)
        else:
            self.setEnabled(False)
            self.setIcon(get_icon(Icons.PAUSE))
            self.setToolTip(TOOLTIP_SIM_PAUSE)
