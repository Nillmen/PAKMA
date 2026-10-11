"""
Bao buoc phan hoi UI khi nap du an PAKMA (tui file .pap / .xml).

Ly do co module nay:
  - Tang parse XML/GZIP cua DocumentReader rat nhanh (< 100ms voi toan bo demo).
  - Nhung viec dung hang loat QGraphicsItem trong GraphView/PMView.set_document
    chay DONG BO tren GUI thread. Voi du an lon (trang - ngan widget), UI se treo
    cung ma khong ve lai giua chung => nguoi dung tuong ung ung do.

Chinh sach:
  - Luon doi con tro thanh WaitCursor trong suot qua trinh dung widget.
  - CHI hien hop thoai tien do (co vong xoay + nut Huy) khi so doi tuong vuot
    nguong LOAD_PROGRESS_THRESHOLD, tranh "nhay" hop thoai voi tep nho.
  - Nut Huy hoat dong THAT: vong lap dung widget goi tick() dinh ky, LoadProgress
    tu kiem tra wasCanceled() va pump su kien; khi bi huy, cac vong lap dung break.
"""
from PyQt6.QtWidgets import QApplication, QProgressDialog
from PyQt6.QtCore import Qt


class LoadProgress:
    """Don gom con tro cho + hop thoai tien do (tuy chon) cho luc nap du an."""

    def __init__(self, parent=None, label="", total=0, threshold=0,
                 cancel_text="Cancel", title="Loading"):
        self.canceled = False
        self._total = max(int(total), 1)
        self._count = 0
        self._dialog = None
        self._cursor_active = False

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        self._cursor_active = True

        # Chi mo hop thoai khi khoi luong du lon de tranh nhay hop thoai.
        if int(total) > threshold:
            dlg = QProgressDialog(label, cancel_text, 0, self._total, parent)
            dlg.setWindowTitle(title)
            dlg.setWindowModality(Qt.WindowModality.ApplicationModal)
            dlg.setAutoReset(False)
            dlg.setAutoClose(False)
            dlg.setMinimumDuration(0)
            dlg.setValue(0)
            dlg.show()
            QApplication.processEvents()
            self._dialog = dlg

    def tick(self, n=1):
        """Tien tien do them n buoc; tra ve True nen dung (user da bam Huy)."""
        if self.canceled:
            return True
        self._count += n
        if self._dialog is not None:
            self._dialog.setValue(min(self._count, self._total))
            QApplication.processEvents()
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
