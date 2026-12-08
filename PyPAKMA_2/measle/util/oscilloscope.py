"""
Anh xa tu Oscilloscope.java (de.uniwuerzburg.physik.pakma.measle.util).
Dao dong ky hien song tin hieu theo thoi gian thuc: nen luoi toi, duong trol
xanh cuon trai (guong hieu ung vet quen dan cua ban goc).

Ban Java dung JPanel + ScopeTimer tu poll source; o day dung pyqtgraph
PlotWidget + QTimer poll MeasleManager (nganhan da them P30/P31):
    tick -> manager.poll() (tien 1 mau) -> get_channel_value(kenh) -> them diem.

Dung doc lap hoan toan voi phan cung: nhan kenh tu SyntheticDevice la thay song.
"""
from collections import deque

import pyqtgraph as pg
from PyQt6.QtCore import QSize, QTimer, Qt
from PyQt6.QtWidgets import QSizePolicy

from util.i18n import tr


class Oscilloscope(pg.PlotWidget):
    """Dao dong ky cuon thoi gian thuc (anh xa Oscilloscope.java)."""

    def __init__(self, parent=None, time_span: float = 10.0):
        super().__init__(parent=parent, background="k")
        self.showGrid(x=True, y=True, alpha=0.35)
        self.setLabel("left", tr("measle.osc_voltage", "Value"))
        self.setLabel("bottom", tr("measle.osc_time", "Time (s)"))

        # Tham so hien thi (guong range / timebase cua Java).
        self._time_span = max(0.5, float(time_span))
        self._poll_ms = 100.0
        self._auto_range = True
        self._y_lo, self._y_hi = -1.5, 1.5

        # Nguon du lieu
        self._manager = None
        self._channel = None

        # Vong diem (t, v): du phong theo so mau hien thi duoc trong time_span.
        self._points = deque(maxlen=4096)
        self._sample_idx = 0

        self._curve = self.plot(pen=pg.mkPen("g", width=1))
        self.setMenuEnabled(False)
        # Nen luoi tinh: khong cho keo/thay doi tam nhin (Java chi click = chay/dung).
        self.setMouseEnabled(x=False, y=False)
        # Bao dam khung ve du chieu cao toi thieu de nhan truc Y ("Value") va so vach
        # khong bi ep chong de khi hop thoai co nhieu kenh hoac man hinh nho.
        self.setMinimumSize(360, 190)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setXRange(0.0, self._time_span, padding=0.0)
        self.setYRange(self._y_lo, self._y_hi, padding=0.0)

        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._timer.timeout.connect(self._tick)

    def sizeHint(self) -> QSize:
        return QSize(480, 210)

    # ------------------------------------------------------------------
    # Cau hinh
    # ------------------------------------------------------------------
    def attach(self, manager, channel: str) -> None:
        """Gan nguon do (MeasleManager) va ten kenh can ve."""
        self._manager = manager
        self._channel = channel
        self.clear_trace()

    def set_time_span(self, seconds: float) -> None:
        self._time_span = max(0.5, float(seconds))
        self._refresh_view()

    def time_span(self) -> float:
        return self._time_span

    def set_y_range(self, lo: float, hi: float) -> None:
        """Cai dat range Y co dinh (tat che do tu dong)."""
        self._y_lo, self._y_hi = float(lo), float(hi)
        self._auto_range = False
        self.setYRange(self._y_lo, self._y_hi, padding=0.05)

    def set_auto_range(self, enabled: bool) -> None:
        self._auto_range = bool(enabled)

    # ------------------------------------------------------------------
    # Chay / dung
    # ------------------------------------------------------------------
    def start(self, poll_ms: float = None) -> None:
        """Khoi dong dong ho quet. poll_ms = chu ky lay mau (ms)."""
        if poll_ms and poll_ms > 0:
            self._poll_ms = float(poll_ms)
        if self._manager is None:
            return
        if not self._timer.isActive():
            self._timer.start(int(max(10.0, self._poll_ms)))

    def stop(self) -> None:
        if self._timer.isActive():
            self._timer.stop()

    def is_running(self) -> bool:
        return self._timer.isActive()

    def clear_trace(self) -> None:
        self._points.clear()
        self._sample_idx = 0
        self._curve.setData([], [])

    # ------------------------------------------------------------------
    # vong lap ve
    # ------------------------------------------------------------------
    def _tick(self) -> None:
        if self._manager is None or self._channel is None:
            return
        try:
            # Tien thiet bi 1 mau roi doc gia tri kenh dang chon.
            poll = getattr(self._manager, "poll", None)
            if callable(poll):
                poll()
            value = float(self._manager.get_channel_value(self._channel))
        except Exception:
            return
        t = self._sample_idx * self._poll_ms / 1000.0
        self._sample_idx += 1
        self._points.append((t, value))

        # Cat bo diem nam ngoai cua so time_span ben trai.
        t_now = t
        t_left = t_now - self._time_span
        while self._points and self._points[0][0] < t_left:
            self._points.popleft()

        xs = [p[0] for p in self._points]
        ys = [p[1] for p in self._points]
        self._curve.setData(xs, ys)

        if self._auto_range and ys:
            lo, hi = min(ys), max(ys)
            pad = max(0.1, (hi - lo) * 0.15)
            self.setYRange(lo - pad, hi + pad, padding=0.0)
        self.setXRange(max(0.0, t_left), t_now + self._time_span * 0.02, padding=0.0)

    def _refresh_view(self) -> None:
        if self._points:
            t_now = self._points[-1][0]
            self.setXRange(max(0.0, t_now - self._time_span), t_now, padding=0.0)
        else:
            self.setXRange(0.0, self._time_span, padding=0.0)
