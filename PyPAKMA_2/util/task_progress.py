"""
Bao buoc phan hoi UI khi chay tac vu dai (nap / xuat du an PAKMA).

Ly do co module nay:
  - Tang parse XML/GZIP cua DocumentReader rat nhanh (< 100ms voi toan bo demo).
  - Nhung viec dung hang loat QGraphicsItem trong GraphView/PMView.set_document
    chay DONG BO tren GUI thread. Voi du an lon (trang - ngan widget), UI se treo
    cung ma khong ve lai giua chung => nguoi dung tuong ung ung do.
  - Tuong tu khi xuat (DocumentWriter.generate_xml) du an lon.

Chinh sach:
  - Luon doi con tro thanh WaitCursor trong suot qua trinh chay tac vu.
  - CHI hien hop thoai tien do (co vong xoay + nut Huy) khi so doi tuong vuot
    nguong *_PROGRESS_THRESHOLD, tranh "nhay" hop thoai voi tep nho.
  - Nut Huy hoat dong THAT: vong lap goi tick() dinh ky, TaskProgress
    tu kiem tra wasCanceled() va pump su kien; khi bi huy, vong lap break.
"""
from PyQt6.QtWidgets import QApplication, QProgressDialog
from PyQt6.QtCore import Qt


class TaskProgress:
    """Don gom con tro cho + hop thoai tien do (tuy chon) cho bat ky tac vu dai nao."""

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
