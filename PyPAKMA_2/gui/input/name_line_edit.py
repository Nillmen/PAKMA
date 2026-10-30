"""NameLineEdit: o nhap dinh danh / nhan (Nhom C) voi live validation.

Hai "profile":
  kind="identifier" – ten widget / bien PM (dua cong thuc PASCL). Pyt hon:
      phai la Python identifier hop le (khong space, khong toan tu, khong dau
      bang chu so), khong la keyword. VD: `ball1`, `x`, `vec_a`.
  kind="label"      – nhan hien thi (curve/scale trong Graph). Chi can:
      khong rong, khong ky tu dieu khien. Duoc phep co space.
  VD: `Voltage [V]`, `Time axis`.

Tien quyet backward-compat: neu text == `current_value` (nguoi dung chua
sua ten goc) → xem nhu hop le (bo qua rule) de mo file cu khong bi chan.

Cung contract `is_valid()` / `get_error_message()` / dynamic property
`formulaState` → Save Guard (duck-type) tu dong pick-up.
"""
import keyword
from typing import Callable, Optional

from PyQt6.QtWidgets import QLineEdit, QWidget, QLabel
from PyQt6.QtCore import pyqtSignal

from util.i18n import tr


class NameLineEdit(QLineEdit):
    """O nhap ten dinh danh / nhan voi live check + Save Guard."""

    validation_changed = pyqtSignal(bool, str, str)  # (is_valid, message, severity)

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        text: str = "",
        *,
        kind: str = "identifier",          # "identifier" | "label"
        allow_empty: bool = False,
        max_length: int = 64,
        uniqueness_provider: Optional[Callable[[str], bool]] = None,
        current_value: str = "",
    ):
        super().__init__(parent)
        if kind not in ("identifier", "label"):
            raise ValueError(f"NameLineEdit kind must be 'identifier' or 'label', got {kind!r}")
        self.kind = kind
        self.allow_empty = allow_empty
        self.max_length = max_length
        self.uniqueness_provider = uniqueness_provider
        # "current_value" la ten goc khi mo dialog – dung de tranh bao
        # trung/chan khi nguoi dung chua sua gi.
        self.current_value = current_value if current_value is not None else text
        self.status_label: Optional[QLabel] = None
        self._is_valid: bool = True
        self._last_error_message: str = ""

        if text:
            self.setText(text)
        self.textChanged.connect(self._run_validation)
        self._run_validation()

    # ---------- Public API ----------
    def set_uniqueness_provider(self, provider: Optional[Callable[[str], bool]]):
        """provider(name) -> True neu `name` DA bi don (trùng)."""
        self.uniqueness_provider = provider
        self._run_validation()

    def set_current_value(self, v: str):
        """Cap nhat 'ten goc' (dung sau khi Save thanh cong)."""
        self.current_value = v or ""
        self._run_validation()

    def is_valid(self) -> bool:
        return self._is_valid

    def get_error_message(self) -> str:
        return self._last_error_message

    def get_warning_message(self) -> str:
        """O ten khong co muc warn → luon rong (giu dong nhat contract)."""
        return ""

    def severity(self) -> str:
        return "ok" if self._is_valid else "block"

    def set_status_label(self, label: QLabel):
        """Gan nhan thong bao ben duoi o (dong nhat voi FormulaLineEdit)."""
        self.status_label = label
        self._run_validation()

    # ---------- Internal ----------
    def _run_validation(self):
        raw = self.text()
        t = raw.strip()

        # Backward-compat: neu nguoi dung chua sua so voi ten goc → cho qua
        # (tranh chan file cu co ten "Ky la ten" chua space). Van phai
        # kiem tra uniqueness neu ten khac current_value.
        untouched = (raw == self.current_value)

        if not t:
            if self.allow_empty:
                return self._report(True, "")
            return self._report(False, tr("name.err_empty", "Name is required"))

        if len(t) > self.max_length:
            return self._report(
                False,
                tr("name.err_too_long",
                   "Name must be at most {max} characters (got {got})",
                   max=self.max_length, got=len(t)),
            )

        if not untouched:
            if self.kind == "identifier":
                if not t.isidentifier():
                    return self._report(
                        False,
                        tr("name.err_invalid_identifier",
                           "Name must be a valid identifier (letters/digits/underscore, "
                           "starting with a letter or underscore, no spaces or operators)"),
                    )
                if keyword.iskeyword(t):
                    return self._report(
                        False,
                        tr("name.err_reserved",
                           "'{name}' is a reserved keyword", name=t),
                    )
            else:  # "label"
                if any(ord(c) < 32 for c in raw):
                    return self._report(
                        False,
                        tr("name.err_control_char",
                           "Name cannot contain control characters"),
                    )

            if self.uniqueness_provider is not None and t != self.current_value:
                try:
                    taken = bool(self.uniqueness_provider(t))
                except Exception:
                    taken = False
                if taken:
                    return self._report(
                        False,
                        tr("name.err_duplicate",
                           "An object named '{name}' already exists", name=t),
                    )

        return self._report(True, "")

    def _report(self, ok: bool, msg: str):
        """Bao ket qua validate: KHONG phat thong bao thanh cong (0.7.6).

        Ten hop le tro ve trang thai trung tinh; chi khi sai moi to vien do va
        hien loi ngan ngay duoi o (truoc day luon hien "Valid name").
        """
        self._is_valid = ok
        self._last_error_message = "" if ok else msg
        self.setProperty("formulaState", "neutral" if ok else "invalid")
        self.style().unpolish(self)
        self.style().polish(self)
        self.setToolTip("" if ok else f"\u26a0 {msg}")
        self.validation_changed.emit(ok, "" if ok else msg, "ok" if ok else "block")
