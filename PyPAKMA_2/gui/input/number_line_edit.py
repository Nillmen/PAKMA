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
from PyQt6.QtCore import pyqtSignal, QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator

from util.i18n import tr
from util.constants import ERR_NUMERIC_NOT_NUMBER

# Mẫu ký tự cho phép khi ĐANG GÕ. Dùng regex thay cho QDoubleValidator vì
# QDoubleValidator theo LOCALE của hệ thống: trên máy dùng dấu phẩy thập phân,
# phím "." bị coi là ký tự không hợp lệ -> người dùng gõ "0.52" thì dấu chấm
# bị nuốt mất, ô nhập còn "052" (đọc ra 52). Regex dưới đây nhận CẢ "." và ","
# và cho phép các trạng thái trung gian khi đang gõ ("", "-", "1.", "1e").
_DECIMAL_INPUT = re.compile(r"^[+-]?(\d*([.,]\d*)?)([eE][+-]?\d*)?$")
_INTEGER_INPUT = re.compile(r"^[+-]?\d*$")


def make_number_validator(parent=None, kind: str = "float") -> QRegularExpressionValidator:
    """QValidator số KHONG phu thuoc locale (nhan ca '.' va ',').

    Dung cho cac o nhap so ngoai NumberLineEdit (o nhap inline tren canvas,
    o X0/Y0 cua tab Vi tri ...) de tranh bug QDoubleValidator nuot dau '.'.
    """
    pattern = _INTEGER_INPUT if kind == "int" else _DECIMAL_INPUT
    return QRegularExpressionValidator(QRegularExpression(pattern.pattern), parent)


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
        # Dung QRegularExpressionValidator (khong phu thuoc locale) de ca "."
        # lan "," deu go duoc - xem _DECIMAL_INPUT.
        self.setValidator(make_number_validator(self, kind))

        self.textChanged.connect(self._run_validation)
        self._run_validation()

    # ---------- Public API ----------
    def set_range(self, min_value=None, max_value=None):
        self.min_value = min_value
        self.max_value = max_value
        self._run_validation()

    def is_valid(self) -> bool:
        return self._is_valid

    def value(self, default=None):
        """Giá trị số đang gõ (chấp nhận cả '.' và ','). None/'' hoặc sai -> default."""
        return parse_number(self.text(), default)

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
        """Bao ket qua validate: KHONG phat thong bao thanh cong (0.7.6).

        O hop le tro ve trang thai trung tinh (khong vien xanh, khong chu
        "Valid numerical value"); chi khi sai moi to vien do + hien loi ngan
        ngay duoi o. Nho vay hop thoai khong con dong chu lien tuc nhay.
        """
        self._is_valid = ok
        self._last_error_message = "" if ok else msg
        new_state = "neutral" if ok else "invalid"
        if self.property("formulaState") != new_state:
            self.setProperty("formulaState", new_state)
            self.style().unpolish(self)
            self.style().polish(self)
        tip = "" if ok else f"\u26a0 {msg}"
        if self.toolTip() != tip:
            self.setToolTip(tip)
        self.validation_changed.emit(ok, "" if ok else msg, "ok" if ok else "block")


# ---------- Save Guard helpers (dung cho QDialog khong phai BasePropertyDialog) ----------

def parse_number(text, default=None):
    """Đọc số từ chuỗi ô nhập; chấp nhận cả '.' lẫn ',' làm dấu thập phân.

    Dùng ở mọi chỗ save_properties thay cho `float(x.text())` trần: nếu người
    dùng gõ "0,52" (bàn phím / locale dùng dấu phẩy) thì `float()` ném
    ValueError và giá trị bị BỎ IM LẶNG khi lưu.
    """
    try:
        return float(str(text).strip().replace(",", "."))
    except (TypeError, ValueError):
        return default


def normalize_number_text(text, default: str = "0.0") -> str:
    """Chuẩn hoá chuỗi số để LƯU xuống model/engine: dấu phẩy -> dấu chấm.

    Dùng cho các ô lưu dạng CHUỖI (t_start, dt, t_end, speed-up ...): nếu lưu
    nguyên "0,52" thì engine đọc bằng float() sẽ hỏng.
    """
    t = str(text or "").strip().replace(",", ".")
    if not t:
        return default
    try:
        float(t)
    except ValueError:
        return default
    return t


def run_save_guard(dialog: QWidget) -> bool:
    """Duyet moi child co `is_valid()` + `get_error_message()` va bao TAT CA
    loi block (danh sach danh so + ten field), khong chi loi dau tien.
    Tra ve False → caller khong duoc phep Save."""
    from gui.input.status_feedback import (
        arm_validation_errors, collect_validation_errors, format_error_summary)
    # 0.7.6: Save = duyet toan bo -> cho phep cac o hien loi tai cho.
    arm_validation_errors(dialog)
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


def check_step_allow_zero(field: QLineEdit) -> Tuple[bool, str]:
    """Kiem tra `field.value >= 0` (buoc chia 0 nghia la TU DONG).

    Dung cho buoc chia truc do thi: GraphScale.java ghi 'Wenn <= 0.0 gesetzt
    wird, dann wird die Schrittweite automatisch berechnet'. Truoc day dung
    check_positive (> 0) nen hop thoai 'Properties of scale' khong luu duoc
    voi gia tri mac dinh 0.
    """
    try:
        v = float(field.text().strip().replace(",", "."))
    except (ValueError, AttributeError):
        return True, ""
    if v < 0:
        return False, tr(
            "numeric.err_step_lt_zero",
            "Step must be >= 0 (0 = automatic, got {val})",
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
