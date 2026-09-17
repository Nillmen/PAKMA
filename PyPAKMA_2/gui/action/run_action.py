"""
Ánh xạ 1:1 từ RunScriptAction.java.
Hệ thống các Action chuẩn hóa điều khiển mô phỏng PME:
- RunSimulationAction (F9 / Run & Stop toggle)
- PauseSimulationAction (Space / Pause & Resume toggle)
- StepSimulationAction (F11 / Single Step)
- ReplaySimulationAction (F10 / Replay Trace)
- ResetSimulationAction (Reset to t0)
Tuân thủ 100% việc sử dụng Constants và Resource Manager.
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.constants import (
    Icons,
    ACTION_SIM_RUN, ACTION_SIM_STOP, ACTION_SIM_PAUSE, ACTION_SIM_STEP,
    ACTION_SIM_RESET, ACTION_SIM_REPLAY,
    TOOLTIP_SIM_RUN, TOOLTIP_SIM_STOP, TOOLTIP_SIM_PAUSE, TOOLTIP_SIM_RESUME,
    TOOLTIP_SIM_STEP, TOOLTIP_SIM_REPLAY, TOOLTIP_SIM_RESET,
    SHORTCUT_SIM_RUN, SHORTCUT_SIM_REPLAY, SHORTCUT_SIM_STEP, SHORTCUT_SIM_PAUSE,
    SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_STOPPED, SIM_STATE_REPLAYING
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


class ReplaySimulationAction(QAction):
    """Action tái hiện chuyển động từ bộ đệm lưu vết (Phím tắt F10)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(ACTION_SIM_REPLAY, parent)
        self.engine = engine
        self.setToolTip(TOOLTIP_SIM_REPLAY)
        self.setShortcut(QKeySequence(SHORTCUT_SIM_REPLAY))
        self.triggered.connect(self._on_triggered)

    def _on_triggered(self):
        self.engine.replay_trace()


class ResetSimulationAction(QAction):
    """Action khởi tạo lại trạng thái mô phỏng ban đầu t0."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(ACTION_SIM_RESET, parent)
        self.engine = engine
        self.setToolTip(TOOLTIP_SIM_RESET)
        self.triggered.connect(self._on_triggered)

    def _on_triggered(self):
        self.engine.reset()
