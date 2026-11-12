"""Status feedback: gan nhan thong bao chu duoi O NHAP va tong hop loi khi bam OK.

Phase 11. Moi o nhap validate (FormulaLineEdit / NumberLineEdit / NameLineEdit)
deu cung cap contract duck-type:

    is_valid() -> bool                 # False = CHAN nut OK (block)
    get_error_message() -> str         # message block (rong neu khong)
    get_warning_message() -> str       # message warn (rong neu khong)
    severity() -> str                  # 'ok' | 'warn' | 'block'
    validation_changed(bool, str, str) # signal (is_valid, message, severity)
    set_status_label(QLabel)           # gan nhan chu ben duoi o

Module nay cung cap:
  - create_status_label(): tao QLabel dang style 'formulaStatusLabel'.
  - install_validation_feedback(root): duyet toan bo o validate con cua `root`
    va TU DONG chen nhan chu xuong duoi o trong layout cua no (QFormLayout /
    QGridLayout / QVBoxLayout). Khong can sua 60 cho dung field thu cong.
  - collect_validation_errors(root): gom MOI truong block-error (khi bam OK).
  - format_error_summary(errors): danh sach danh so de hup thoai bao loi.

Nhan chien text duoc cap nhat truc tiep qua signal validation_changed →
widget khong can biet ve layout; install chi la cau noi widget <-> label.
"""
from typing import List, Optional, Tuple

from PyQt6.QtCore import QEvent, QObject, QTimer
from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QLayout, QFormLayout, QGridLayout, QVBoxLayout,
    QHBoxLayout, QSizePolicy,
)

from util.i18n import tr


# ---------- Chinh sach hien thi (ap dung CHO TOAN BO Properties Dialog) ----------
# 0.7.6: khong con thong bao thanh cong ("✓ Valid name", "✓ Valid numerical
# value"...) va khong hien van ban khi du lieu dung. Nhan chi duoc dung de
# bao LOI, va chi hien sau khi nguoi dung Roi o (editingFinished) hoac bam OK.
SHOW_SUCCESS_MESSAGES = False


def _errors_are_visible(field: QWidget) -> bool:
    """True neu field da duoc 'arm' de hien loi (roi o hoac da bam OK)."""
    return bool(getattr(field, "_errors_visible", False))


def arm_field_errors(field: QWidget):
    """Cho phep field hien loi tu thoi diem nay (goi khi roi o / bam OK)."""
    if field is None:
        return
    field._errors_visible = True
    runner = getattr(field, "_run_validation", None)
    if callable(runner):
        runner()


def arm_validation_errors(root: QWidget) -> int:
    """Bat hien loi cho MOI o trong `root` — dung ngay truoc Save Guard (OK)."""
    count = 0
    for field in root.findChildren(QLineEdit):
        if not field.isEnabled() or field.isHidden():
            continue
        if _has_validation_contract(field):
            # Dung chung duong voi "roi o": dat co VA validate lai, de nhan
            # loi hien ngay thay vi de trong toi lan sua tiep theo.
            arm_field_errors(field)
            count += 1
    return count



def _has_validation_contract(widget: QWidget) -> bool:
    return (
        isinstance(widget, QLineEdit)
        and hasattr(widget, "is_valid")
        and hasattr(widget, "get_error_message")
        and hasattr(widget, "validation_changed")
    )


def create_status_label(parent: Optional[QWidget] = None) -> QLabel:
    """Tao nhan thong bao trang thai dat ben duoi o nhap (style tap trung QSS)."""
    label = QLabel("", parent)
    label.setObjectName("formulaStatusLabel")
    label.setProperty("status", "neutral")
    label.setWordWrap(True)
    # Bao dam layout khong nen chieu cao duoi muc text can (tranh cut off).
    label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
    label.setTextInteractionFlags(
        label.textInteractionFlags()
    )
    return label


# ---------- Noi dung nhan theo trang thai ----------

# Map severity nội bộ ('ok'|'warn'|'block') → khea 'status' QSS (matching
# FormulaLineEdit._update_appearance va dialog.qss).
_SEVERITY_TO_QSS = {"ok": "valid", "warn": "warning", "block": "invalid"}


class _EnabledChangeFilter(QObject):
    """EventFilter: an/hidden label khi field bi disable/enable (vd polar box).

    Khi RE-enable, phai chay lai _run_validation(): lan render dau tien luc
    install bi _render_status chan (field dang disabled) nen label van rong;
    chi setVisible(True) khong thi user thay o hop le khong co thong bao.
    """

    def __init__(self, label: QLabel, field: QWidget):
        super().__init__(field)
        self._label = label
        self._field = field

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.EnabledChange:
            self._label.setVisible(self._field.isEnabled())
            if self._field.isEnabled():
                runner = getattr(self._field, "_run_validation", None)
                if callable(runner):
                    runner()  # emit validation_changed -> _render_status bo text
                else:
                    _render_status(self._label, _safe_valid(self._field),
                                   _current_message(self._field),
                                   _field_severity(self._field))
        return super().eventFilter(obj, event)


def _render_status(label: QLabel, is_valid: bool, message: str, severity: str):
    """Cap nhat text + mau nhan theo severity.

    Chinh sach 0.7.6:
    - 'block' : chi hien khi field da duoc arm (roi o / bam OK) → '⚠ ...'.
    - 'warn'  : nhu tren (van cho phep luu).
    - 'ok'    : KHONG hien thong bao thanh cong, an nhan, ve neutral.
    - khac    : an nhan.

    Khi khong co gi de bao thi nhan bi an han (khong chiem cho trong layout).
    """
    fld = getattr(label, "_field", None)
    # An label khi field disabled (vd polar box trong EndpunktSheet).
    if fld is not None and not fld.isEnabled():
        label.setVisible(False)
        return

    show = severity in ("block", "warn") and (
        fld is None or _errors_are_visible(fld))
    text = (f"\u26a0 {message}" if message else "") if show else ""

    qss = _SEVERITY_TO_QSS.get(severity, "neutral") if show else "neutral"
    label.setProperty("status", qss)
    label.style().unpolish(label)
    label.style().polish(label)
    label.setText(text)
    label.setVisible(bool(text))
    # Defer height fix until layout assigns actual width (wordWrap needs it).
    QTimer.singleShot(0, lambda _l=label: _fix_label_height(_l))


def _fix_label_height(label: QLabel):
    """Recalculate minimum height after layout assigns width.

    QLabel with wordWrap has minimumSizeHint = 1 line (ignores wrapping).
    This forces the layout to allocate the REAL multi-line height."""
    try:
        if not label or not label.text():
            label.setMinimumHeight(0)
            return
        w = label.width()
        if w > 0:
            h = label.heightForWidth(w)
            if h > 0:
                label.setMinimumHeight(h)
    except RuntimeError:
        # Sheet da dong (doi tuong C++ bi xoa) truoc khi timer chay -> bo qua.
        return


def _field_severity(field: QWidget) -> str:
    sev_fn = getattr(field, "severity", None)
    if callable(sev_fn):
        try:
            return sev_fn()
        except Exception:
            pass
    # Fallback: suy ra tu is_valid.
    try:
        return "ok" if field.is_valid() else "block"
    except Exception:
        return "ok"


# ---------- Chen nhan vao layout ben duoi field ----------

def _containing_layout(field: QWidget) -> Optional[QLayout]:
    """Layout chua `field` = layout cua cha truc tiep (Qt6 khong co parentLayout())."""
    pw = field.parentWidget()
    return pw.layout() if pw is not None else None


def _shift_grid_rows_down(layout: QGridLayout, from_row: int):
    """Qt khong co QGridLayout.insertRow → tu don TOAN BO item (widget +
    sub-layout) co row bat dau >= `from_row` xuong mot hang, de cho trong
    chen nhan status."""
    entries = []  # (row, col, rowspan, colspan, widget_or_none, layout_or_none)
    for i in range(layout.count()):
        it = layout.itemAt(i)
        if it is None:
            continue
        r, c, rs, cs = layout.getItemPosition(i)
        if r >= from_row:
            w = it.widget()
            sub = it.layout()
            if w is not None or sub is not None:
                entries.append((r, c, rs, cs, w, sub))
    for _r, _c, _rs, _cs, w, sub in entries:
        if w is not None:
            layout.removeWidget(w)
        elif sub is not None:
            layout.removeItem(sub)
    for r, c, rs, cs, w, sub in entries:
        if w is not None:
            layout.addWidget(w, r + 1, c, rs, cs)
        elif sub is not None:
            layout.addLayout(sub, r + 1, c, rs, cs)


def _row_has_feedback_label(layout: QGridLayout, row: int) -> bool:
    """True neu `row` da chua mot nhan feedback (QLabel co thuoc tinh `_field`)
    do chinh co che nay chen vao. Dung de NHIEU field cung nam tren mot hang
    (vd x1 & y1) tai dung mot hang feedback chung, thay vi chen moi field mot
    hang -> bi lech (stagger) thang doc."""
    for i in range(layout.count()):
        it = layout.itemAt(i)
        if it is None:
            continue
        w = it.widget()
        if w is not None and getattr(w, "_field", None) is not None:
            r, _c, _rs, _cs = layout.getItemPosition(i)
            if r == row:
                return True
    return False


def _insert_label_below(field: QWidget, label: QLabel) -> bool:
    """Chen `label` xuong ngay ben duoi `field` trong layout chua no.

    Tra ve True neu chen duoc, False neu layout khong ho tro.
    Ho tro ca truong hop field nam trong sub-layout long trong parent layout
    (vd: NameLineEdit trong QHBoxLayout 'name_bar' long trong QVBoxLayout chinh).
    """
    layout = _containing_layout(field)
    if layout is None:
        return False

    if isinstance(layout, QFormLayout):
        row = _form_row_of(layout, field)
        if row is None:
            return False
        layout.insertRow(row + 1, "", label)
        return True

    if isinstance(layout, QGridLayout):
        item = _grid_item_of(layout, field)
        if item is None:
            return False
        r, c, rs, cs = layout.getItemPosition(layout.indexOf(item))
        target = r + rs
        # Chi doi hang khi chua co hang feedback -> nhieu field cung hang se
        # dung chung mot hang nhan, giu thang doi xung (khong bi lech).
        if not _row_has_feedback_label(layout, target):
            _shift_grid_rows_down(layout, target)  # do row duoc cho field duoi xuong 1
        label.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(label, target, c, 1, max(cs, 2))
        return True

    if isinstance(layout, QVBoxLayout):
        idx = layout.indexOf(field)
        if idx >= 0:
            layout.insertWidget(idx + 1, label)
            return True
        # Field co the nam trong sub-layout long trong QVBoxLayout nay
        sub_idx = _find_sublayout_index(layout, field)
        if sub_idx is not None:
            layout.insertWidget(sub_idx + 1, label)
            return True
        return False

    # Truong hop field nam trong QHBoxLayout: tim layout cha cua no
    if isinstance(layout, QHBoxLayout):
        sub_idx = _find_sublayout_index_in_parent(layout, field)
        if sub_idx is not None:
            parent_lay = layout.parentWidget().layout() if layout.parentWidget() else None
            if isinstance(parent_lay, QVBoxLayout):
                parent_lay.insertWidget(sub_idx + 1, label)
                return True
            if isinstance(parent_lay, QGridLayout):
                # Insert below the row containing the sub-layout
                item = None
                for i in range(parent_lay.count()):
                    if parent_lay.itemAt(i) is layout:
                        item = parent_lay.itemAt(i)
                        break
                if item:
                    r, c, rs, cs = parent_lay.getItemPosition(parent_lay.indexOf(item))
                    _shift_grid_rows_down(parent_lay, r + rs)
                    label.setContentsMargins(0, 0, 0, 0)
                    parent_lay.addWidget(label, r + rs, c, 1, max(cs, 2))
                    return True
        return False

    return False


def _find_sublayout_index(layout: QVBoxLayout, field: QWidget):
    """Tim index cua sub-layout trong `layout` ma chua `field`."""
    for i in range(layout.count()):
        item = layout.itemAt(i)
        if item is None:
            continue
        sub = item.layout()
        if sub is not None:
            # Kiem tra field co trong sub-layout nay khong
            for j in range(sub.count()):
                si = sub.itemAt(j)
                if si is not None and si.widget() is field:
                    return i
    return None


def _find_sublayout_index_in_parent(hbox: QHBoxLayout, field: QWidget):
    """Khi field nam trong `hbox`, tra ve index cua chinh `hbox` trong layout cha."""
    pw = hbox.parentWidget()
    if pw is None:
        return None
    parent_lay = pw.layout()
    if parent_lay is None:
        return None
    for i in range(parent_lay.count()):
        item = parent_lay.itemAt(i)
        if item is not None and item.layout() is hbox:
            return i
    return None


def _form_row_of(layout: QFormLayout, field: QWidget) -> Optional[int]:
    for row in range(layout.rowCount()):
        if layout.itemAt(row, QFormLayout.ItemRole.FieldRole) is not None:
            w = layout.itemAt(row, QFormLayout.ItemRole.FieldRole).widget()
            if w is field:
                return row
    return None


def _grid_item_of(layout: QGridLayout, field: QWidget) -> Optional[object]:
    for i in range(layout.count()):
        it = layout.itemAt(i)
        if it is not None and it.widget() is field:
            return it
    return None


# ---------- API cong khai ----------

def install_validation_feedback(root: QWidget) -> int:
    """Gan nhan chu status duoi moi o validate con cua `root` (đệ quy qua
    findChildren). Idempotent: o da co nhan se bo qua. Tra ve so nhan da them.

    Goi mot lan sau khi dialog/sheet da build xong toan bo UI.
    """
    installed = 0
    for field in root.findChildren(QLineEdit):
        if not _has_validation_contract(field):
            continue
        if getattr(field, "_feedback_installed", False):
            continue
        if getattr(field, "status_label", None) is not None:
            # Da co nhan handcrafted (vd 3 dialog PM) → _update_appearance tu lo.
            continue
        label = create_status_label(root)
        label._field = field
        if not _insert_label_below(field, label):
            label.setParent(None)
            label.deleteLater()
            continue
        # 0.7.6: KHONG hien thong bao thanh cong; nhan chi dung cho LOI va chi
        # hien khi da "arm" (roi o hoac bam OK) — xem SHOW_SUCCESS_MESSAGES.
        field._show_ok_message = SHOW_SUCCESS_MESSAGES
        field._errors_visible = False
        # KHONG gan field.status_label (tranhh ghi dup qua
        # _update_appearance cua chinh no); chi dựa vao signal → _render_status.
        field._feedback_installed = True
        field.validation_changed.connect(
            lambda ok, msg, sev, _lbl=label: _render_status(_lbl, ok, msg, sev)
        )
        # Roi khoi o -> bat dau duoc phep bao loi cua CHINH o do (validate lai
        # de hien ngay thay vi doi den lan sua tiep theo).
        field.editingFinished.connect(
            lambda _f=field: arm_field_errors(_f)
        )
        # An label khi field bi disable (vd polar box trong EndpunktSheet).
        fld_filter = _EnabledChangeFilter(label, field)
        field.installEventFilter(fld_filter)
        # Trigger re-validation de emit signal → label duoc cap nhat dung
        # message (fix timing: validation chay trong __init__ TRUOC khi
        # signal duoc connect, nen label gan dau se trong).
        if hasattr(field, '_run_validation'):
            field._run_validation()
        else:
            _render_status(label, _safe_valid(field), _current_message(field), _field_severity(field))
        installed += 1
    return installed


def _safe_valid(field: QWidget) -> bool:
    try:
        return bool(field.is_valid())
    except Exception:
        return True


def _current_message(field: QWidget) -> str:
    sev = _field_severity(field)
    if sev == "warn" and hasattr(field, "get_warning_message"):
        return field.get_warning_message()
    return field.get_error_message() or ""


def field_display_label(field: QWidget) -> str:
    """Nhan goi y cua field (text cua QLabel cung hang trong layout) phuc vu
    thong bao tong hop. fallback ten doi tuong."""
    text = getattr(field, "_field_label_text", None)
    if text:
        return text.strip()
    layout = _containing_layout(field)
    if isinstance(layout, QFormLayout):
        row = _form_row_of(layout, field)
        if row is not None:
            lab_item = layout.itemAt(row, QFormLayout.ItemRole.LabelRole)
            if lab_item and lab_item.widget() and lab_item.widget().text():
                return lab_item.widget().text().rstrip(":").strip()
    if isinstance(layout, QGridLayout):
        item = _grid_item_of(layout, field)
        if item is not None:
            r, c, _rs, _cs = layout.getItemPosition(layout.indexOf(item))
            for i in range(layout.count()):
                it = layout.itemAt(i)
                w = it.widget() if it else None
                if isinstance(w, QLabel) and not isinstance(w, QLineEdit):
                    rr, cc, _rs, _cs = layout.getItemPosition(i)
                    if rr == r and cc < c and w.text():
                        return w.text().rstrip(":").strip()
    name = field.objectName() or type(field).__name__
    return name


def collect_validation_errors(root: QWidget) -> List[Tuple[QWidget, str, str]]:
    """Tra ve danh sach (field, nhan_hien_thi, message) cho MOI o dang BLOCK.

    Thu ty duyet theo findChildren (thuong tren → duoi, theo cay widget).
    """
    errors: List[Tuple[QWidget, str, str]] = []
    for field in root.findChildren(QLineEdit):
        if not field.isEnabled() or field.isHidden():
            continue
        if not _has_validation_contract(field):
            continue
        if not hasattr(field, "get_error_message"):
            continue
        try:
            ok = bool(field.is_valid())
        except Exception:
            continue
        if not ok:
            errors.append((field, field_display_label(field), field.get_error_message()))
    return errors


def format_error_summary(errors: List[Tuple[QWidget, str, str]],
                         tab_name: Optional[str] = None) -> str:
    """Dinh danh sach loi (tu collect_validation_errors) thanh chu danh sach
    danh so, kem ten field va (tuy chon) ten tab."""
    lines: List[str] = []
    for i, (_field, label, message) in enumerate(errors, start=1):
        where = f"[{tab_name}] " if tab_name else ""
        lines.append(f"{i}. {where}{label}: {message}" if label else f"{i}. {where}{message}")
    header = tr("dialog.save_guard_msg",
                "Please fix the following before saving:")
    return header + "\n\n" + "\n".join(lines)
