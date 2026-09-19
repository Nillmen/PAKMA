"""
Ánh xạ 1:1 từ RunScriptAction.java trong JPAKMA.
Action chạy / dừng mô phỏng PME (Phím tắt F9).
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.constants import (
    Icons, ACTION_SIM_RUN, ACTION_SIM_STOP,
    TOOLTIP_SIM_RUN, TOOLTIP_SIM_STOP,
    SHORTCUT_SIM_RUN, SIM_STATE_RUNNING, SIM_STATE_PAUSED
)


class RunSimulationAction(QAction):
    """Action chạy / dừng mô phỏng (Phím tắt F9)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(get_icon(Icons.RUN), ACTION_SIM_RUN, parent)
        self.engine = engine
        self.setToolTip(TOOLTIP_SIM_RUN)
        self.setShortcut(QKeySequence(SHORTCUT_SIM_RUN))
        self.triggered.connect(self._on_triggered)
        self.engine.state_changed.connect(self._on_state_changed)

    def _on_triggered(self):
        self.engine.run_or_stop()

    def _on_state_changed(self, state: str):
        if state == SIM_STATE_RUNNING or state == SIM_STATE_PAUSED:
            self.setIcon(get_icon(Icons.STOP))
            self.setText(ACTION_SIM_STOP)
            self.setToolTip(TOOLTIP_SIM_STOP)
        else:
            self.setIcon(get_icon(Icons.RUN))
            self.setText(ACTION_SIM_RUN)
            self.setToolTip(TOOLTIP_SIM_RUN)
