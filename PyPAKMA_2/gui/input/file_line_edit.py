"""FileLineEdit: o nhap duong dan file / URL voi live validation.

Dung cho cac o chon tai ngan ben ngoai (vd file .ibe trong MultiImageSheet).
Chap nhan ba dang gia tri:
  -rong            : hop le (ngu dung khong gan resource).
  -URL / resource  : co scheme ("://", "jar:", "file:") -> hop le (khong the kiem tra truc tuyen).
  -duong dan local : phai ton tai tren dia, nguoc lai BLOCK.

Cung contract `is_valid()` / `get_error_message()` / dynamic property
`formulaState` / signal `validation_changed(bool, str, str)` nhu
NumberLineEdit va FormulaLineEdit -> Save Guard (duck-type) va
install_validation_feedback tu dong pick-up.
"""
import os
from typing import Optional

from PyQt6.QtWidgets import QLineEdit, QWidget
from PyQt6.QtCore import pyqtSignal

from util.i18n import tr


class FileLineEdit(QLineEdit):
    """O nhap duong dan file/URL + live border (valid/invalid)."""

    validation_changed = pyqtSignal(bool, str, str)  # (is_valid, message, severity)

    def __init__(self, parent: Optional[QWidget] = None, text: str = ""):
        super().__init__(parent)
        self._is_valid: bool = True
        self._last_error_message: str = ""
        if text:
            self.setText(text)
        self.textChanged.connect(self._run_validation)
        self._run_validation()

    # ---------- Public API ----------
    def is_valid(self) -> bool:
        return self._is_valid

    def get_error_message(self) -> str:
        return self._last_error_message

    def get_warning_message(self) -> str:
        return ""

    def severity(self) -> str:
        return "ok" if self._is_valid else "block"

    # ---------- Internal ----------
    @staticmethod
    def _looks_like_url(text: str) -> bool:
        return "://" in text or text.startswith("jar:") or text.startswith("file:")

    def _run_validation(self):
        text = self.text().strip()
        if not text:
            return self._report(True, "")
        if self._looks_like_url(text):
            return self._report(True, "")
        if os.path.exists(text):
            return self._report(True, "")
        return self._report(
            False,
            tr("file.err_not_found", "File not found: {path}", path=text),
        )

    def _report(self, ok: bool, msg: str):
        self._is_valid = ok
        self._last_error_message = "" if ok else msg
        ok_msg = tr("file.valid", "\u2713 Valid file path") if ok else ""
        self.setProperty("formulaState", "valid" if ok else "invalid")
        self.style().unpolish(self)
        self.style().polish(self)
        self.setToolTip("" if ok else f"\u26a0 {msg}")
        self.validation_changed.emit(ok, ok_msg if ok else msg, "ok" if ok else "block")
