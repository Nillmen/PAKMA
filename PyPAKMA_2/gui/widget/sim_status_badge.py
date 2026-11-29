"""
Huy hieu noi goc tren-phai Canvas bao trang thai mo phong (Running / Paused / Replaying)
kem thoi gian mo phong t, giup nguoi dung phan biet ngay che do Chay vs Thiet ke.
"""
from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel

from util.constants import (
    SIM_STATE_PAUSED,
    SIM_STATE_REPLAYING,
    SIM_STATE_RUNNING,
    SIM_STATE_STOPPED,
)
from util.i18n import tr

_VISIBLE_STATES = (SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_REPLAYING)


class SimStatusBadge(QLabel):
    """Huy hieu trang thai mo phong trong suot chuot, ghim o goc tren-phai WidgetView."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SimStatusBadge")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._state: str = SIM_STATE_STOPPED
        self._time: Optional[float] = None
        self.setVisible(False)

    def update_status(self, state: str, t: Optional[float] = None) -> None:
        self._state = state or SIM_STATE_STOPPED
        if t is not None:
            self._time = float(t)
        elif self._state == SIM_STATE_STOPPED:
            self._time = None

        if self._state not in _VISIBLE_STATES:
            self.setVisible(False)
            return

        t_str = f" (t = {self._time:.2f}s)" if self._time is not None else ""
        if self._state == SIM_STATE_RUNNING:
            txt = tr("ui.sim_badge_running", "Running{t} (F9: Stop)").format(t=t_str)
            prefix = "● "
        elif self._state == SIM_STATE_PAUSED:
            txt = tr("ui.sim_badge_paused", "Paused{t} (Space / F9)").format(t=t_str)
            prefix = "|| "
        else:
            txt = tr("ui.sim_badge_replaying", "Replaying{t}").format(t=t_str)
            prefix = "> "

        self.setProperty("simState", self._state)
        self.style().unpolish(self)
        self.style().polish(self)
        self.setText(prefix + txt)
        self.adjustSize()
        self.setVisible(True)
        self.raise_()
        parent = self.parentWidget()
        if parent is not None and hasattr(parent, "_reposition_floating"):
            parent._reposition_floating()

    def update_time(self, t: float) -> None:
        if self._state in _VISIBLE_STATES:
            self.update_status(self._state, t=t)

