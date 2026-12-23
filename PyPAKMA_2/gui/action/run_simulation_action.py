"""
Ánh xạ 1:1 từ RunScriptAction.java trong JPAKMA.
Action chạy / dừng mô phỏng PME (Phím tắt F9).
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.i18n import tr, bind_call
from util.constants import (
    Icons, ACTION_SIM_RUN, ACTION_SIM_STOP,
    TOOLTIP_SIM_RUN, TOOLTIP_SIM_STOP,
    SHORTCUT_SIM_RUN, SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_FINISHED, SIM_STATE_REPLAYING
)


class RunSimulationAction(QAction):
    """Action chạy / dừng mô phỏng (Phím tắt F9)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(get_icon(Icons.RUN), ACTION_SIM_RUN, parent)
        self.engine = engine
        self._running = False
        self.setShortcut(QKeySequence(SHORTCUT_SIM_RUN))
        self.triggered.connect(self._on_triggered)
        self.engine.state_changed.connect(self._on_state_changed)
        self._apply_text()
        # Tu dong dich lai nhan/tooltip khi nguoi dung doi ngon ngu truc tiep.
        # bind_call tự động bỏ qua khi Qt đã xóa Action (tránh RuntimeError lần sau).
        bind_call(self, "_apply_text")

    def _apply_text(self):
        if self._running:
            self.setText(tr('ui.stop', ACTION_SIM_STOP))
            self.setToolTip(tr('ui.stop_tip', TOOLTIP_SIM_STOP))
        else:
            self.setText(tr('ui.run', ACTION_SIM_RUN))
            self.setToolTip(tr('ui.run_tip', TOOLTIP_SIM_RUN))

    def _on_triggered(self):
        self.engine.run_or_stop()

    def _on_state_changed(self, state: str):
        was_running = self._running
        self._running = (state in (SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_FINISHED, SIM_STATE_REPLAYING))
        if self._running != was_running:
            self.setIcon(get_icon(Icons.STOP if self._running else Icons.RUN))
        self._apply_text()
