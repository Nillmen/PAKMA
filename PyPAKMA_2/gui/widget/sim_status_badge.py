"""
Huy hieu noi goc tren-phai Canvas bao trang thai mo phong (Running / Paused / Replaying)
kem thoi gian mo phong t, giup nguoi dung phan biet ngay che do Chay vs Thiet ke.
"""
from __future__ import annotations

import math
from typing import Any, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel

from util.constants import (
    SIM_STATE_FINISHED,
    SIM_STATE_PAUSED,
    SIM_STATE_REPLAYING,
    SIM_STATE_RUNNING,
    SIM_STATE_STOPPED,
)
from util.i18n import tr

_VISIBLE_STATES = (SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_FINISHED, SIM_STATE_REPLAYING)
_UNSET = object()


class SimStatusBadge(QLabel):
    """Huy hieu trang thai mo phong trong suot chuot, ghim o goc tren-phai WidgetView."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SimStatusBadge")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._state: str = SIM_STATE_STOPPED
        self._time: Optional[float] = None
        self._t_end: Optional[float] = None
        self._is_endless: bool = False
        self._last_styled_state: Optional[str] = None
        self._last_text: Optional[str] = None
        self.setVisible(False)

    def update_status(
        self,
        state: str,
        t: Optional[float] = None,
        *,
        t_end: Any = _UNSET,
        is_endless: Any = _UNSET,
        clear_time: bool = False,
    ) -> None:
        self._state = state or SIM_STATE_STOPPED
        if t_end is not _UNSET:
            self._t_end = (
                float(t_end)
                if (t_end is not None and math.isfinite(float(t_end)))
                else None
            )
        if is_endless is not _UNSET:
            self._is_endless = bool(is_endless)
        if t is not None:
            self._time = float(t)
        elif clear_time or self._state == SIM_STATE_STOPPED:
            self._time = None
            if self._state == SIM_STATE_STOPPED:
                self._t_end = None
                self._is_endless = False

        if self._state not in _VISIBLE_STATES:
            if self.isVisible():
                self.setVisible(False)
            return

        if self._time is not None:
            if self._is_endless:
                t_str = f" (t = {self._time:.2f}s / ∞)"
            elif self._t_end is not None:
                t_str = f" (t = {self._time:.2f} / {self._t_end:.2f}s)"
            else:
                t_str = f" (t = {self._time:.2f}s)"
        else:
            t_str = ""

        if self._state == SIM_STATE_RUNNING:
            txt = tr("ui.sim_badge_running", "Running{t} (F9: Stop)").format(t=t_str)
            prefix = "● "
        elif self._state == SIM_STATE_PAUSED:
            txt = tr("ui.sim_badge_paused", "Paused{t} (Space / F9)").format(t=t_str)
            prefix = "|| "
        elif self._state == SIM_STATE_FINISHED:
            txt = tr("ui.sim_badge_finished", "Finished{t} (Space / F9)").format(t=t_str)
            prefix = "✓ "
        else:
            txt = tr("ui.sim_badge_replaying", "Replaying{t}").format(t=t_str)
            prefix = "> "

        # Chỉ unpolish/polish QSS khi trạng thái thực sự đổi; dùng chữ thường khớp selector simulation.qss.
        if self._state != self._last_styled_state:
            self._last_styled_state = self._state
            self.setProperty("simState", self._state.lower())
            self.style().unpolish(self)
            self.style().polish(self)

        full_text = prefix + txt
        was_visible = self.isVisible()
        size_changed = False
        if full_text != self._last_text:
            self._last_text = full_text
            old_size = self.size()
            self.setText(full_text)
            self.adjustSize()
            size_changed = (self.size() != old_size)

        if not was_visible:
            self.setVisible(True)
            self.raise_()

        if not was_visible or size_changed:
            parent = self.parentWidget()
            if parent is not None and hasattr(parent, "_reposition_floating"):
                parent._reposition_floating()

    def update_time(self, t: Optional[float]) -> None:
        if self._state in _VISIBLE_STATES:
            self.update_status(self._state, t=t, clear_time=(t is None))

