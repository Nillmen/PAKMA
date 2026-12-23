"""
Action tạm dừng / tiếp tục mô phỏng PME (Phím tắt Space).
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.i18n import tr, bind_call
from util.constants import (
    Icons, ACTION_SIM_PAUSE, TOOLTIP_SIM_PAUSE, TOOLTIP_SIM_RESUME, TOOLTIP_SIM_RUN_AGAIN,
    SHORTCUT_SIM_PAUSE, SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_FINISHED
)


class PauseSimulationAction(QAction):
    """Action tạm dừng / tiếp tục mô phỏng (Phím tắt Space)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(get_icon(Icons.PAUSE), ACTION_SIM_PAUSE, parent)
        self.engine = engine
        self._paused = False
        self._finished = False
        self.setShortcut(QKeySequence(SHORTCUT_SIM_PAUSE))
        self.setEnabled(False)
        self.triggered.connect(self._on_triggered)
        self.engine.state_changed.connect(self._on_state_changed)
        self._apply_text()
        # Tu dong dich lai nhan/tooltip khi nguoi dung doi ngon ngu truc tiep.
        # bind_call tự động bỏ qua khi Qt đã xóa Action (tránh RuntimeError lần sau).
        bind_call(self, "_apply_text")

    def _apply_text(self):
        self.setText(tr('ui.pause', ACTION_SIM_PAUSE))
        if self._finished:
            self.setToolTip(tr('ui.run_again_tip', TOOLTIP_SIM_RUN_AGAIN))
        elif self._paused:
            self.setToolTip(tr('ui.resume_tip', TOOLTIP_SIM_RESUME))
        else:
            self.setToolTip(tr('ui.pause_tip', TOOLTIP_SIM_PAUSE))

    def _on_triggered(self):
        self.engine.toggle_pause()

    def _on_state_changed(self, state: str):
        if state == SIM_STATE_RUNNING:
            self.setEnabled(True)
            self._paused = False
            self._finished = False
            self.setIcon(get_icon(Icons.PAUSE))
        elif state == SIM_STATE_PAUSED:
            self.setEnabled(True)
            self._paused = True
            self._finished = False
            # Dang tam dung -> dung mui Play (run.gif) de nhan tiep, ro hon
            # paused.gif (hai vuong khong noi ro y "chay tiep").
            self.setIcon(get_icon(Icons.RUN))
        elif state == SIM_STATE_FINISHED:
            self.setEnabled(True)
            self._paused = True
            self._finished = True
            self.setIcon(get_icon(Icons.RUN))
        else:
            self.setEnabled(False)
            self._paused = False
            self._finished = False
            self.setIcon(get_icon(Icons.PAUSE))
        self._apply_text()
