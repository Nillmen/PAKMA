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

from PyQt6.QtCore import QEvent, QObject, QPoint, QRect, Qt, QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QApplication, QFrame, QGraphicsDropShadowEffect, QWidget, QLabel, QLineEdit,
    QLayout, QFormLayout, QGridLayout, QVBoxLayout, QHBoxLayout, QScrollArea,
    QSizePolicy, QToolButton,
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


def _status_line_height(label: QLabel) -> int:
    """Chieu cao co dinh dung 1 dong cho nhan loi (tu tang theo font he thong)."""
    return max(16, label.fontMetrics().height() + 2)


def _elide_status_text(label: QLabel, full_text: str) -> str:
    if not full_text:
        return ""
    w = label.width()
    if w <= 30:
        return full_text
    return label.fontMetrics().elidedText(full_text, Qt.TextElideMode.ElideRight, max(24, w - 2))


def _invalidate_ancestor_layouts(
    widget: Optional[QWidget],
    stop_at: Optional[QWidget] = None,
    *,
    visited: Optional[set] = None,
) -> None:
    """Pha cache layout tren chuoi cha (QGridLayout -> QGroupBox -> QStackedWidget
    -> Sheet trong QScrollArea -> Dialog) khi nhan status an doi trang thai/chieu cao."""
    seen = visited if visited is not None else set()
    cur = widget
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        lay = cur.layout()
        if lay is not None:
            lay.invalidate()
        cur.updateGeometry()
        if cur is stop_at:
            break
        cur = cur.parentWidget()


def _sync_label_polished_height(label: QLabel) -> bool:
    """Bao dam nhan da polish QSS va chot dung chieu cao 1 dong; tra True neu doi."""
    label.ensurePolished()
    target_h = _status_line_height(label)
    if label.minimumHeight() != target_h or label.maximumHeight() != target_h:
        label.setFixedHeight(target_h)
        return True
    return False


def set_status_label_retain_slot(label: QLabel, retain: bool) -> None:
    """Bat/tat giu cho co dinh khi nhan an (retain=True -> hien/an loi 0px giat doc)."""
    sp = label.sizePolicy()
    want = bool(retain)
    if sp.retainSizeWhenHidden() != want:
        sp.setRetainSizeWhenHidden(want)
        label.setSizePolicy(sp)
        if want:
            _sync_label_polished_height(label)
        label.updateGeometry()
        _invalidate_ancestor_layouts(label.parentWidget(), stop_at=label.window())


def _screen_available_bounds(anchor: Optional[QWidget], global_pos: QPoint) -> QRect:
    """Vung kha dung cua man hinh chua `anchor`/`global_pos` (khong phu thuoc gui.dlg)."""
    app = QApplication.instance()
    screen = None
    if app is not None:
        try:
            screen = app.screenAt(global_pos)
        except Exception:
            screen = None
    if screen is None and anchor is not None:
        try:
            screen = anchor.screen()
        except Exception:
            screen = None
    if screen is None and app is not None:
        screen = app.primaryScreen()
    if screen is not None:
        geom = screen.availableGeometry()
        if geom.isValid() and geom.width() > 0 and geom.height() > 0:
            return QRect(geom)
    return QRect(0, 0, 1280, 800)


def _repolish_status_prop(widget: QWidget, status_qss: str) -> None:
    if widget.property("status") != status_qss:
        widget.setProperty("status", status_qss)
        widget.style().unpolish(widget)
        widget.style().polish(widget)


def _detail_header_title(label: QLabel, status_qss: str) -> str:
    """Tieu de ngan cho popover chi tiet loi/canh bao, kem ten truong neu co."""
    if status_qss == "warning":
        base = tr("formula.detail_title_warning", "Warning details")
    else:
        base = tr("formula.detail_title", "Error details")
    fld = getattr(label, "_field", None)
    fld_name = _find_human_field_label(fld) if fld is not None else ""
    if fld_name:
        return f"{base} — {fld_name}"
    return base


class _StatusDetailPopover(QWidget):
    """Popover noi khong chan thao tac (Popup) hien toan bo thong bao loi/canh bao.

    - Tu dong khi bam ra ngoai hoac nhan Esc.
    - Cho phep boi den copy chu (TextSelectableByMouse).
    - Tu kep trong man hinh & lat len tren neu sat mep duoi.
    - Style 100% trong resources/style/dialog.qss (#formulaDetailPopover*).
    """

    _SHADOW_MARGIN = 6

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(
            parent,
            Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setObjectName("formulaDetailPopoverHost")

        outer = QVBoxLayout(self)
        m = self._SHADOW_MARGIN
        outer.setContentsMargins(m, m, m, m)
        outer.setSpacing(0)

        self._card = QFrame(self)
        self._card.setObjectName("formulaDetailPopover")
        self._card.setProperty("status", "invalid")
        outer.addWidget(self._card)

        shadow = QGraphicsDropShadowEffect(self._card)
        shadow.setBlurRadius(14)
        shadow.setColor(QColor(15, 23, 42, 60))
        shadow.setOffset(0, 3)
        self._card.setGraphicsEffect(shadow)

        card_lay = QVBoxLayout(self._card)
        card_lay.setContentsMargins(12, 9, 8, 10)
        card_lay.setSpacing(6)

        hdr = QHBoxLayout()
        hdr.setContentsMargins(0, 0, 0, 0)
        hdr.setSpacing(8)
        self.header_label = QLabel("", self._card)
        self.header_label.setObjectName("formulaDetailHeader")
        self.header_label.setProperty("status", "invalid")
        self.header_label.setWordWrap(False)
        hdr.addWidget(self.header_label, 1)

        self.close_button = QToolButton(self._card)
        self.close_button.setObjectName("formulaDetailCloseBtn")
        self.close_button.setText("\u00d7")
        self.close_button.setAutoRaise(True)
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.close_button.clicked.connect(self.close)
        hdr.addWidget(self.close_button, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        card_lay.addLayout(hdr)

        self._scroll = QScrollArea(self._card)
        self._scroll.setObjectName("formulaDetailScroll")
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.body_label = QLabel("", self._scroll)
        self.body_label.setObjectName("formulaDetailBody")
        self.body_label.setWordWrap(True)
        self.body_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.body_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self._scroll.setWidget(self.body_label)
        card_lay.addWidget(self._scroll)

    def status_text(self) -> str:
        return self.body_label.text()

    def show_for(
        self,
        anchor_label: QWidget,
        title: str,
        full_text: str,
        status_qss: str,
    ) -> None:
        tone = status_qss if status_qss in ("invalid", "warning") else "invalid"
        _repolish_status_prop(self._card, tone)
        _repolish_status_prop(self.header_label, tone)

        body_text = full_text[2:].strip() if full_text.startswith("\u26a0 ") else full_text.strip()
        if not body_text:
            body_text = full_text

        self.header_label.setText(f"\u26a0 {title}")
        self.body_label.setText(body_text)

        g_bl = anchor_label.mapToGlobal(QPoint(0, anchor_label.height()))
        g_tl = anchor_label.mapToGlobal(QPoint(0, 0))
        avail = _screen_available_bounds(anchor_label, g_bl)

        max_card_w = min(380, max(240, avail.width() - 32))
        min_card_w = min(240, max_card_w)
        hdr_w = self.header_label.fontMetrics().horizontalAdvance(self.header_label.text()) + 48
        body_one_line_w = self.body_label.fontMetrics().horizontalAdvance(body_text) + 32
        card_w = max(min_card_w, min(max_card_w, max(hdr_w, body_one_line_w)))
        text_w = max(160, card_w - 24)

        self.body_label.setFixedWidth(text_w)
        body_h = self.body_label.heightForWidth(text_w)
        if body_h <= 0:
            body_h = self.body_label.sizeHint().height()
        body_h = max(18, body_h + 4)

        max_body_h = min(220, max(100, avail.height() - 120))
        if body_h > max_body_h:
            self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            self.body_label.setFixedWidth(max(140, text_w - 14))
            self._scroll.setFixedHeight(max_body_h)
        else:
            self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self._scroll.setFixedHeight(body_h)

        self._card.setFixedWidth(card_w)
        self.adjustSize()

        m = self._SHADOW_MARGIN
        pop_w = self.width()
        pop_h = self.height()

        px = g_tl.x() - m
        min_x = avail.left() + 4 - m
        max_x = avail.right() - pop_w + m - 4
        if max_x >= min_x:
            px = max(min_x, min(px, max_x))

        py = g_bl.y() + 2 - m
        if py + pop_h - m > avail.bottom() - 6:
            py = g_tl.y() - pop_h + m - 2
            min_y = avail.top() + 4 - m
            if py < min_y:
                py = min_y

        self.move(px, py)
        host_win = anchor_label.window()
        if host_win is not None and host_win.testAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen):
            self.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        self.show()
        self.raise_()


class _StatusFeedbackLabel(QLabel):
    """Nhan 1 dong co dinh cho thong bao loi/canh bao, kem nut 'Chi tiet' thong minh.

    - Giu khe 1 dong co dinh (0px giat doc & ngang khi loi hien/an).
    - Khi cau thong bao VUA du chieu rong: hien du cau, KHONG hien nut 'Chi tiet'.
    - Khi cau thong bao VUOT chieu rong (bi cat '...'): tu hien nut 'Chi tiet'
      (bam nut hoac bam dong loi de mo popover khong chan thao tac, copy duoc chu).
    """

    def __init__(self, parent: Optional[QWidget] = None, *, retain_slot: bool = True):
        super().__init__("", parent)
        self.setObjectName("formulaStatusLabel")
        self.setProperty("status", "neutral")
        self.setWordWrap(False)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.setMinimumWidth(0)
        self.setFixedHeight(_status_line_height(self))
        sp = QSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        sp.setRetainSizeWhenHidden(bool(retain_slot))
        self.setSizePolicy(sp)

        self._full_status_text: str = ""
        self._status_qss: str = "neutral"
        self._is_truncated: bool = False
        self._popover: Optional[_StatusDetailPopover] = None

        self._btn_details = QToolButton(self)
        self._btn_details.setObjectName("formulaStatusDetailsBtn")
        self._btn_details.setProperty("status", "neutral")
        self._btn_details.setText(tr("formula.btn_details", "Details"))
        self._btn_details.setAutoRaise(True)
        self._btn_details.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_details.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._btn_details.hide()
        self._btn_details.clicked.connect(self.open_details)

    def is_truncated(self) -> bool:
        return self._is_truncated

    def full_status_text(self) -> str:
        return self._full_status_text

    def close_details(self) -> None:
        if self._popover is not None:
            try:
                if self._popover.isVisible():
                    self._popover.close()
            except RuntimeError:
                self._popover = None

    def set_status_content(self, full_text: str, status_qss: str = "neutral") -> None:
        tone = status_qss or "neutral"
        _repolish_status_prop(self, tone)
        _repolish_status_prop(self._btn_details, tone)
        self._full_status_text = full_text or ""
        self._status_qss = tone
        self.setToolTip(self._full_status_text)
        if not self._full_status_text:
            self.close_details()
        self._sync_elide_and_details()

    def _sync_elide_and_details(self) -> None:
        full = self._full_status_text
        if not full:
            self._is_truncated = False
            self._btn_details.hide()
            self.unsetCursor()
            if self.text():
                self.setText("")
            return

        w = self.width()
        # Headless / chua duoc layout chia chieu rong -> giu nguyen cau day du.
        if w <= 60:
            self._is_truncated = False
            self._btn_details.hide()
            self.unsetCursor()
            if self.text() != full:
                self.setText(full)
            return

        fm = self.fontMetrics()
        if fm.horizontalAdvance(full) <= w - 2:
            self._is_truncated = False
            self._btn_details.hide()
            self.unsetCursor()
            if self.text() != full:
                self.setText(full)
            return

        # Noi dung vuot qua chieu rong hien tai -> elide + dat nut 'Chi tiet' ngay sau dau '...'
        self._is_truncated = True
        btn_text = tr("formula.btn_details", "Details")
        if self._btn_details.text() != btn_text:
            self._btn_details.setText(btn_text)
        btn_fm = self._btn_details.fontMetrics()
        btn_w = max(self._btn_details.sizeHint().width(), btn_fm.horizontalAdvance(btn_text) + 10)
        gap = 4
        text_avail = max(24, w - btn_w - gap - 2)
        elided = fm.elidedText(full, Qt.TextElideMode.ElideRight, text_avail)
        if self.text() != elided:
            self.setText(elided)
        elided_w = fm.horizontalAdvance(elided)
        bx = min(elided_w + gap, max(0, w - btn_w))
        self._btn_details.setGeometry(bx, 0, btn_w, self.height())
        self._btn_details.show()
        self._btn_details.raise_()
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def open_details(self) -> None:
        if not self._full_status_text:
            return
        if self._popover is None:
            self._popover = _StatusDetailPopover(self)
        title = _detail_header_title(self, self._status_qss)
        self._popover.show_for(self, title, self._full_status_text, self._status_qss)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_elide_and_details()

    def showEvent(self, event):
        super().showEvent(event)
        self._sync_elide_and_details()

    def hideEvent(self, event):
        self.close_details()
        super().hideEvent(event)

    def changeEvent(self, event):
        super().changeEvent(event)
        et = event.type()
        if et in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            new_h = _status_line_height(self)
            if self.minimumHeight() != new_h or self.maximumHeight() != new_h:
                self.setFixedHeight(new_h)
                _invalidate_ancestor_layouts(self.parentWidget(), stop_at=self.window())
            self._sync_elide_and_details()
        elif et == QEvent.Type.LanguageChange:
            self._sync_elide_and_details()

    def mousePressEvent(self, event):
        if (
            event.button() == Qt.MouseButton.LeftButton
            and self._is_truncated
            and self._full_status_text
        ):
            self.open_details()
            event.accept()
            return
        super().mousePressEvent(event)


def create_status_label(parent: Optional[QWidget] = None, *, retain_slot: bool = True) -> QLabel:
    """Tao nhan thong bao trang thai dat ben duoi o nhap (style tap trung QSS).

    Giu khe co dinh 1 dong (retainSizeWhenHidden=True), tu elide va tu dong
    hien nut 'Chi tiet' kem popover khong chan thao tac khi thong bao bi cat.
    """
    return _StatusFeedbackLabel(parent, retain_slot=retain_slot)


# ---------- Noi dung nhan theo trang thai ----------

# Map severity nội bộ ('ok'|'warn'|'block') → khea 'status' QSS (matching
# FormulaLineEdit._update_appearance va dialog.qss).
_SEVERITY_TO_QSS = {"ok": "valid", "warn": "warning", "block": "invalid"}


class _EnabledChangeFilter(QObject):
    """EventFilter: an/hidden label va bo giu khe khi field bi disable/an (vd polar box)."""

    def __init__(self, label: QLabel, field: QWidget):
        super().__init__(field)
        self._label = label
        self._field = field

    def eventFilter(self, obj, event):
        et = event.type()
        if et in (QEvent.Type.EnabledChange, QEvent.Type.Hide, QEvent.Type.Show):
            active = self._field.isEnabled() and not self._field.isHidden()
            set_status_label_retain_slot(self._label, active)
            if not active:
                self._label.setVisible(False)
            elif et == QEvent.Type.EnabledChange:
                runner = getattr(self._field, "_run_validation", None)
                if callable(runner):
                    runner()
                else:
                    _render_status(self._label, _safe_valid(self._field),
                                   _current_message(self._field),
                                   _field_severity(self._field))
        return super().eventFilter(obj, event)


def _render_status(label: QLabel, is_valid: bool, message: str, severity: str):
    """Cap nhat text + mau nhan theo severity.

    Chinh sach 0.7.6+:
    - 'block' / 'warn': chi hien khi field da duoc arm (roi o / bam OK) -> '⚠ ...'
      trong dung khe 1 dong co dinh da danh san (0px giat doc & ngang, tooltip +
      nut 'Chi tiet' mo popover neu bi cat).
    - 'ok': an nhan (giu nguyen khe co dinh neu field dang bat), ve neutral.
    """
    fld = getattr(label, "_field", None)
    if fld is not None and (not fld.isEnabled() or fld.isHidden()):
        set_status_label_retain_slot(label, False)
        if hasattr(label, "set_status_content"):
            label.set_status_content("", "neutral")
        else:
            label._full_status_text = ""
            label.setText("")
            label.setToolTip("")
        label.setVisible(False)
        return

    show = severity in ("block", "warn") and (
        fld is None or _errors_are_visible(fld))
    text = (f"\u26a0 {message}" if message else "") if show else ""
    qss = _SEVERITY_TO_QSS.get(severity, "neutral") if show else "neutral"

    if hasattr(label, "set_status_content"):
        label.set_status_content(text, qss)
    else:
        _repolish_status_prop(label, qss)
        label._full_status_text = text
        label.setToolTip(text)
        label.setText(_elide_status_text(label, text))
    label.setVisible(bool(text))


def _fix_label_height(label: QLabel):
    """Giu lai ham tuong thich; chieu cao 1 dong co dinh da do _status_line_height quan ly."""
    try:
        if label:
            label.setFixedHeight(_status_line_height(label))
    except RuntimeError:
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
    modified_parents: List[QWidget] = []
    for field in root.findChildren(QLineEdit):
        if not _has_validation_contract(field):
            continue
        if getattr(field, "_feedback_installed", False):
            continue
        if getattr(field, "status_label", None) is not None:
            # Da co nhan handcrafted (vd 3 dialog PM) → _update_appearance tu lo.
            continue
        label = create_status_label(root, retain_slot=(field.isEnabled() and not field.isHidden()))
        label._field = field
        if not _insert_label_below(field, label):
            label.setParent(None)
            label.deleteLater()
            continue
        # Polish ca o nhap lan nhan ngay khi con chua an (truoc _render_status ->
        # setVisible(False)) de QSS chot dung min-height/font ngay tu khung dau,
        # tranh bi Qt 6.11+ hoan polish widget an toi lan bao loi dau tien.
        field.ensurePolished()
        _sync_label_polished_height(label)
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
        pw = field.parentWidget()
        if pw is not None:
            modified_parents.append(pw)
    if modified_parents:
        # Pha cache layout tren toan bo chuoi cha (QGridLayout -> QGroupBox ->
        # QStackedWidget -> Sheet trong QScrollArea -> Dialog): nhan status moi chen
        # dang o trang thai an truoc khi showEvent hoan tat nen Qt6 khong tu lan
        # updateGeometry() len cap cha, gay giat doc khi lan dau hien loi.
        visited = set()
        for start in modified_parents:
            _invalidate_ancestor_layouts(start, stop_at=root, visited=visited)
    return installed


def sync_validation_feedback_layout(root: Optional[QWidget]) -> None:
    """Dong bo polish QSS + chieu cao khe 1 dong + pha cache layout cho moi
    `_StatusFeedbackLabel` trong `root` va cac o nhap tuong ung.

    Goi sau `super().showEvent(event)` / khi doi trang `QStackedWidget` / khi
    gan tab lazy vao `QScrollArea` de bao dam 0px giat doc tren moi phien ban
    Qt 6.x (ke ca Qt 6.11 / Windows 11).
    """
    if root is None:
        return
    parents: List[QWidget] = []
    for lbl in root.findChildren(_StatusFeedbackLabel):
        fld = getattr(lbl, "_field", None)
        if fld is not None:
            fld.ensurePolished()
            active = fld.isEnabled() and not fld.isHidden()
            sp = lbl.sizePolicy()
            if sp.retainSizeWhenHidden() != active:
                sp.setRetainSizeWhenHidden(active)
                lbl.setSizePolicy(sp)
        _sync_label_polished_height(lbl)
        pw = lbl.parentWidget()
        if pw is not None:
            parents.append(pw)
    if not parents:
        return
    stop = root.window() or root
    polished: set = set()
    for start in parents:
        cur = start
        while cur is not None and id(cur) not in polished:
            polished.add(id(cur))
            cur.ensurePolished()
            if cur is stop:
                break
            cur = cur.parentWidget()
    invalidated: set = set()
    for start in parents:
        _invalidate_ancestor_layouts(start, stop_at=stop, visited=invalidated)
    activated: set = set()
    for start in parents:
        chain: List[QWidget] = []
        cur = start
        while cur is not None:
            chain.append(cur)
            if cur is root:
                break
            cur = cur.parentWidget()
        for w in reversed(chain):
            if id(w) in activated:
                continue
            activated.add(id(w))
            if w.isVisible():
                lay = w.layout()
                if lay is not None:
                    lay.activate()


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


def _find_human_field_label(field: QWidget) -> str:
    """Tim nhan hien thi cho nguoi dung cua `field` (tra ve '' neu khong co)."""
    if field is None:
        return ""
    text = getattr(field, "_field_label_text", None)
    if text:
        return text.strip()
    layout = _containing_layout(field)
    if isinstance(layout, QFormLayout):
        row = _form_row_of(layout, field)
        if row is not None:
            lab_item = layout.itemAt(row, QFormLayout.ItemRole.LabelRole)
            if lab_item and lab_item.widget() and hasattr(lab_item.widget(), "text") and lab_item.widget().text():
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
    return ""


def field_display_label(field: QWidget) -> str:
    """Nhan goi y cua field (text cua QLabel cung hang trong layout) phuc vu
    thong bao tong hop. fallback ten doi tuong."""
    human = _find_human_field_label(field)
    if human:
        return human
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
