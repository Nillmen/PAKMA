"""
Action tái hiện chuyển động từ bộ đệm lưu vết trong PME (Phím tắt F10).
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.i18n import bind_text, bind_tip
from util.constants import Icons, ACTION_SIM_REPLAY, TOOLTIP_SIM_REPLAY, SHORTCUT_SIM_REPLAY


class ReplaySimulationAction(QAction):
    """Action tái hiện chuyển động từ bộ đệm lưu vết (Phím tắt F10)."""
    def __init__(self, engine: PMEEngine, parent=None):
        super().__init__(get_icon(Icons.REPLAY), ACTION_SIM_REPLAY, parent)
        self.engine = engine
        bind_text(self, "ui.replay", ACTION_SIM_REPLAY)
        bind_tip(self, "ui.replay_tip", TOOLTIP_SIM_REPLAY)
        self.setShortcut(QKeySequence(SHORTCUT_SIM_REPLAY))
        self.triggered.connect(self._on_triggered)

    def _on_triggered(self):
        self.engine.replay_trace()
