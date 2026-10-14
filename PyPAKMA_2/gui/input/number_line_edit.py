"""NumberLineEdit: o nhap so hoc (float hoac int) voi live validation.

KHONG phai cong thuc (khac voi FormulaLineEdit) - chi nhan so. Dung cho
Nhom B (cau hinh so thuan nhu dt, t_start, gauge min/max/step, decimal
places, ...).

Cung contract `is_valid()` / `get_error_message()` / dynamic property
`formulaState` nhu FormulaLineEdit → Save Guard (duck-type o Phase 0)
tu dong pick-up.

Kem 3 helper dung chung:
  - run_save_guard(dialog): duyet child is_valid() (dung cho QDialog
    khong ke thua BasePropertyDialog).
  - check_min_lt_max(a, b, dialog): kiem tra cheo `a < b`.
  - check_positive(field, dialog): kiem tra `field > 0`.
"""
import re
from typing import Optional, Tuple

from PyQt6.QtWidgets import QLineEdit, QWidget, QMessageBox, QLabel
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QDoubleValidator, QIntValidator

from util.i18n import tr
from util.constants import ERR_NUMERIC_NOT_NUMBER


class NumberLineEdit(QLineEdit):
    """O nhap so (float | int) + live border (valid/invalid)."""

    validation_changed = pyqtSignal(bool, str, str)  # (is_valid, message, severity)

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        text: str = "",
        *,
        kind: str = "float",   # "float" | "int"
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        allow_negative: bool = True,
        allow_empty: bool = False,
        decimals: int = 15,
    ):
        super().__init__(parent)
        if text:
            self.setText(text)
        self.kind = kind
        self.min_value = min_value
        self.max_value = max_value
        self.allow_negative = allow_negative
        self.allow_empty = allow_empty
        self.status_label: Optional[QLabel] = None
        self._is_valid: bool = True
        self._last_error_message: str = ""

        # QValidator chan ngay ky tu khong phai so luc go (UX som hon live check).
        if kind == "int":
            self.setValidator(QIntValidator(-(2 ** 31), 2 ** 31 - 1, self))
        else:
            v = QDoubleValidator(-(1e30), 1e30, decimals, self)
            v.setNotation(QDoubleValidator.Notation.StandardNotation)
            self.setValidator(v)

        self.textChanged.connect(self._run_validation)
        self._run_validation()

    # ---------- Public API ----------
    def set_range(self, min_value=None, max_value=None):
        self.min_value = min_value
        self.max_value = max_value
        self._run_validation()

    def is_valid(self) -> bool:
        return self._is_valid

    def get_error_message(self) -> str:
        return self._last_error_message

    def get_warning_message(self) -> str:
        """O so khong co muc warn → luon rong (giu dong nhat contract)."""
        return ""

    def severity(self) -> str:
        return "ok" if self._is_valid else "block"

    def set_status_label(self, label: QLabel):
        """Gan nhan thong bao ben duoi o (dong nhat voi FormulaLineEdit)."""
        self.status_label = label
        self._run_validation()

    # ---------- Internal ----------
    def _run_validation(self):
        text = self.text().strip().replace(",", ".")
        if not text:
            if self.allow_empty:
                return self._report(True, "")
            return self._report(False, tr("numeric.err_empty", "Value is required"))

        if self.kind == "int":
            if not re.fullmatch(r"[+-]?\d+", text):
                return self._report(False, tr("numeric.err_integer_only", "Must be a whole number"))
            try:
                v: float = int(text)
            except ValueError:
                return self._report(False, tr("numeric.err_not_number", ERR_NUMERIC_NOT_NUMBER))
        else:
            try:
                v = float(text)
            except ValueError:
                return self._report(False, tr("numeric.err_not_number", ERR_NUMERIC_NOT_NUMBER))

        if not self.allow_negative and v < 0:
            return self._report(
                False,
                tr("numeric.err_negative_not_allowed", "Negative value not allowed"),
            )
        if self.min_value is not None and v < self.min_value:
            return self._report(
                False,
                tr("numeric.err_below_min", "Value must be >= {min}", min=self.min_value),
            )
        if self.max_value is not None and v > self.max_value:
            return self._report(
                False,
                tr("numeric.err_above_max", "Value must be <= {max}", max=self.max_value),
            )
        return self._report(True, "")

    def _report(self, ok: bool, msg: str):
        self._is_valid = ok
        self._last_error_message = "" if ok else msg
        ok_msg = tr("numeric.valid", "\u2713 Valid numerical value") if ok else ""
        self.setProperty("formulaState", "valid" if ok else "invalid")
        self.style().unpolish(self)
        self.style().polish(self)
        self.setToolTip("" if ok else f"\u26a0 {msg}")
        self.validation_changed.emit(ok, ok_msg if ok else msg, "ok" if ok else "block")


# ---------- Save Guard helpers (dung cho QDialog khong phai BasePropertyDialog) ----------

def run_save_guard(dialog: QWidget) -> bool:
    """Duyet moi child co `is_valid()` + `get_error_message()` va bao TAT CA
    loi block (danh sach danh so + ten field), khong chi loi dau tien.
    Tra ve False → caller khong duoc phep Save."""
    from gui.input.status_feedback import collect_validation_errors, format_error_summary
    errors = collect_validation_errors(dialog)
    if errors:
        QMessageBox.warning(
            dialog,
            tr("dialog.save_guard_title"),
            format_error_summary(errors),
        )
        errors[0][0].setFocus()
        return False
    return True


def check_min_lt_max(a: QLineEdit, b: QLineEdit) -> Tuple[bool, str]:
    """Kiem tra choo `a.value < b.value`. Tra ve (True, '') neu
    mot trong hai field chua hop le (de NumberLineEdit tu bao)."""
    try:
        va = float(a.text().strip().replace(",", "."))
        vb = float(b.text().strip().replace(",", "."))
    except (ValueError, AttributeError):
        return True, ""
    if va >= vb:
        return False, tr(
            "numeric.err_min_ge_max",
            "Minimum must be less than maximum (got {min} >= {max})",
            min=va, max=vb,
        )
    return True, ""


def check_positive(field: QLineEdit) -> Tuple[bool, str]:
    """Kiem tra `field.value > 0` (dung cho step/inc/time_step)."""
    try:
        v = float(field.text().strip().replace(",", "."))
    except (ValueError, AttributeError):
        return True, ""
    if v <= 0:
        return False, tr(
            "numeric.err_step_le_zero",
            "Step must be > 0 (got {val})",
            val=v,
        )
    return True, ""


def is_pure_number(text: str) -> bool:
    """Check if a string is a pure number (accepts comma as decimal point). Used to distinguish
    numeric literals from live formulas when reading legacy .pap files."""
    try:
        float(text.strip().replace(",", "."))
        return True
    except (ValueError, AttributeError):
        return False
