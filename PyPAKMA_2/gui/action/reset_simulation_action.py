"""
Action khởi tạo lại trạng thái mô phỏng ban đầu t0 trong PME.
"""
from PyQt6.QtGui import QAction, QKeySequence
from pme.pme_engine import PMEEngine
from util.resource_manager import get_icon
from util.i18n import bind_text, bind_tip
from util.constants import Icons, ACTION_SIM_RESET, TOOLTIP_SIM_RESET


class ResetSimulationAction(QAction):
    """Action khởi tạo lại trạng thái mô phỏng ban đầu t0 (Ctrl+R)."""
    def __init__(self, engine: PMEEngine, parent=None):
        # 0.8.8: icon "về đầu" riêng (reset.png) — trước đây mượn stop.gif nên
        # nút Reset và nút Dừng trên toolbar trùng hình, khó phân biệt.
        super().__init__(get_icon(Icons.RESET), ACTION_SIM_RESET, parent)
        self.engine = engine
        bind_text(self, "ui.reset", ACTION_SIM_RESET)
        bind_tip(self, "ui.reset_tip", TOOLTIP_SIM_RESET)
        self.setShortcut(QKeySequence("Ctrl+R"))
        self.triggered.connect(self._on_triggered)

    def _on_triggered(self):
        self.engine.reset()
