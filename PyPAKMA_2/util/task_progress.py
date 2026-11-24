"""
Bao buoc phan hoi UI khi chay tac vu dai (nap / xuat du an PAKMA, Paste/Delete
hang loat, Export CSV, mo dialog nang, in an...).

Chinh sach:
  - `wait_cursor()`: context manager doi con tro thanh WaitCursor cho tac vu
    dong bo ngan (~150ms - 1s) khong cat ngang duoc.
  - `TaskProgress`: luon doi con tro thanh WaitCursor; chi hien hop thoai tien
    do kem nut Cancel khi vuot nguong so luong (`total > threshold`) HOAC thoi
    gian chay vuot `min_duration_ms` (mac dinh 400ms).
  - Throttle `processEvents()` moi `pump_interval_ms` (mac dinh 40ms) de khong
    lam cham vong lap lon (vd xuat CSV hang chuc nghin dong) va tranh re-entrancy.
"""
from contextlib import contextmanager
import time

from PyQt6.QtWidgets import QApplication, QProgressDialog
from PyQt6.QtCore import Qt


@contextmanager
def wait_cursor():
    """Doi con tro chuot sang WaitCursor trong suot block; tu khoi phuc khi thoat."""
    app = QApplication.instance()
    if app is None:
        yield
        return
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        yield
    finally:
        QApplication.restoreOverrideCursor()


class TaskProgress:
    """Don gom con tro cho + hop thoai tien do (tuy chon) cho bat ky tac vu dai nao."""

    def __init__(self, parent=None, label="", total=0, threshold=0,
                 cancel_text="Cancel", title="Loading",
                 min_duration_ms: int = 400, pump_interval_ms: int = 40):
        self.canceled = False
        self._parent = parent
        self._label = label
        self._cancel_text = cancel_text
        self._title = title
        self._total = max(int(total), 1)
        self._threshold = int(threshold)
        self._min_duration_s = max(float(min_duration_ms), 0.0) / 1000.0
        self._pump_interval_s = max(float(pump_interval_ms), 0.0) / 1000.0
        self._count = 0
        self._dialog = None
        self._cursor_active = False
        self._t0 = time.perf_counter()
        self._last_pump = self._t0

        if QApplication.instance() is not None:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            self._cursor_active = True

            # Mo ngay neu khoi luong vuot nguong (giu hanh vi tuong thich nguoc).
            if int(total) > self._threshold:
                self._ensure_dialog()

    def _ensure_dialog(self):
        """Tao va hien thi QProgressDialog (chi goi 1 lan khi vuot nguong)."""
        if self._dialog is not None or QApplication.instance() is None:
            return
        dlg = QProgressDialog(self._label, self._cancel_text, 0, self._total, self._parent)
        dlg.setWindowTitle(self._title)
        dlg.setWindowModality(Qt.WindowModality.ApplicationModal)
        dlg.setAutoReset(False)
        dlg.setAutoClose(False)
        dlg.setMinimumDuration(0)
        dlg.setValue(min(self._count, self._total))
        dlg.show()
        QApplication.processEvents()
        self._last_pump = time.perf_counter()
        self._dialog = dlg

    def tick(self, n=1):
        """Tien tien do them n buoc; tra ve True nen dung (user da bam Huy)."""
        if self.canceled:
            return True
        self._count += n
        now = time.perf_counter()

        # Neu chua mo dialog nhung da chay lau hon min_duration_s -> tu bat dialog + nut Cancel.
        if self._dialog is None and self._min_duration_s > 0.0:
            if (now - self._t0) >= self._min_duration_s and self._count < self._total:
                self._ensure_dialog()

        if self._dialog is not None:
            if self._pump_interval_s <= 0.0 or (now - self._last_pump) >= self._pump_interval_s or self._count >= self._total:
                self._dialog.setValue(min(self._count, self._total))
                QApplication.processEvents()
                self._last_pump = time.perf_counter()
            if self._dialog.wasCanceled():
                self.canceled = True
        return self.canceled

    def finish(self):
        """Dong hop thoai va hoan tac con tro. Luon goi trong finally."""
        if self._dialog is not None:
            # Dung de autoClose/autoReset khong vo tinh gay nhay them lan cuoi.
            self._dialog.reset()
            self._dialog.close()
            self._dialog.deleteLater()
            self._dialog = None
        if self._cursor_active:
            QApplication.restoreOverrideCursor()
            self._cursor_active = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.finish()
        return False
