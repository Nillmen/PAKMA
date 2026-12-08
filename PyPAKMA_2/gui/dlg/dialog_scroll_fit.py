"""
Tien ich dung chung cho cac Hop thoai Thuoc tinh (Properties Dialogs):

  1. `make_vscroll_container(content)` : boc vung noi dung trong mot QScrollArea
     cuon DOC, de header va hang nut OK/Cancel co dinh ben ngoai (khong bi day
     ra khoi view khi nhieu tham so vuot chieu cao man hinh).

  2. `DialogWidthAutoFitMixin` : tu NONG chieu ngang dialog vua khop noi dung
     lon nhat cua cac container dang ky (mac dinh khong bao gio thu he - chi
     nong khi can, chan 90% be rong man hinh; bat allow_shrink thi thu hep duoc).

  3. `install_group_title_clearance(app)` : tu do le phia tren cua QGroupBox
     theo co chu that (QSS chi nhan px co dinh nen khong no theo chu), roi keo
     hop thoai cao ra dung so px vua nong - de ten khung khong de len noi va
     khong hang nao bi nen khi user tang co chu trong hop Cai dat.

Ly do (JPAKMA parity): AbstractDialog.java (Windows) dua dialog theo
preferred-size cua noi dung (pack + setResizable(false)) -> chieu ngang LUON
vua khop. QScrollArea voi horizontal scrollbar AlwaysOff KHONG lan chieu rong
cua widget con len sizeHint cua dialog, nen phai tu do va nong dialog. Noi dung
co the bien thien SAU khi mo (hot-switch ngon ngu, hien/an field dong theo
combo/radio, nhan validation dai...) -> bat LayoutRequest cua container de do
lai, co debounce.
"""
from contextlib import contextmanager

from PyQt6.QtWidgets import (QScrollArea, QFrame, QApplication, QStyle,
                             QGroupBox, QStyleOptionGroupBox, QDialog,
                             QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit)
from PyQt6.QtCore import Qt, QEvent, QTimer, QObject, QPoint, QRect, QSize


@contextmanager
def _programmatic_guard(widget, attr: str):
    """Tam bat co `attr` khi autofit/dat vi tri de khong tinh la thao tac tay cua user."""
    had = hasattr(widget, attr)
    prev = getattr(widget, attr, False)
    setattr(widget, attr, True)
    try:
        yield
    finally:
        if had:
            setattr(widget, attr, prev)
        elif hasattr(widget, attr):
            delattr(widget, attr)


class _StableVScrollBarGutter(QObject):
    """Giu khe co dinh ben phai noi dung QScrollArea bang dung be rong thanh cuon doc
    khi thanh cuon dang an -> khi thanh cuon hien/an (mo Advanced, bao loi...)
    toan bo o nhap/Anchor dung yen 0px thay vi nhay -10px sang trai."""

    def __init__(self, scroll: QScrollArea):
        super().__init__(scroll)
        self._scroll = scroll
        sb = scroll.verticalScrollBar()
        if sb is not None:
            sb.installEventFilter(self)
        scroll.installEventFilter(self)
        self.sync()

    def sync(self) -> None:
        try:
            inner = self._scroll.widget()
            sb = self._scroll.verticalScrollBar()
        except RuntimeError:
            return
        if inner is None or sb is None:
            return
        m = inner.contentsMargins()
        base_r = getattr(inner, "_vscroll_gutter_base_r", None)
        if base_r is None:
            base_r = m.right()
            inner._vscroll_gutter_base_r = base_r
        sb_w = max(10, sb.width() if (sb.isVisible() and sb.width() > 0) else sb.sizeHint().width())
        target_r = base_r if sb.isVisible() else (base_r + sb_w)
        if m.right() != target_r:
            inner.setContentsMargins(m.left(), m.top(), target_r, m.bottom())

    def eventFilter(self, obj, event):
        if event.type() in (
            QEvent.Type.Show,
            QEvent.Type.Hide,
            QEvent.Type.Resize,
            QEvent.Type.LayoutRequest,
        ):
            self.sync()
        return False


def install_stable_vscrollbar_gutter(scroll: QScrollArea) -> _StableVScrollBarGutter:
    """Gan bo giu khe thanh cuon doc co dinh cho QScrollArea (idempotent)."""
    existing = getattr(scroll, "_stable_vscroll_gutter", None)
    if isinstance(existing, _StableVScrollBarGutter):
        existing.sync()
        return existing
    gutter = _StableVScrollBarGutter(scroll)
    scroll._stable_vscroll_gutter = gutter
    return gutter


def make_vscroll_container(content_widget, parent=None, horizontal_off=True):
    """Boc `content_widget` trong mot QScrollArea cuon doc. Tra ve QScrollArea
    (da cham soc content_widget, khong giu lai tham chieu ben ngoai).

    mac dinh horizontal_off=True: dung scrollbar NGANG va de DialogWidthAutoFitMixin
    nong dialog thay vao - tranh viec noi dung dai bi cat/cut ngang."""
    scroll = QScrollArea(parent)
    scroll.setObjectName("pmFormScrollArea")
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setHorizontalScrollBarPolicy(
        Qt.ScrollBarPolicy.ScrollBarAlwaysOff if horizontal_off
        else Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    scroll.setWidget(content_widget)
    install_stable_vscrollbar_gutter(scroll)
    return scroll


def fit_fixed_width(widget, design_px: int) -> None:
    """Ep chieu rong co dinh = max(px thiet ke, san khong-cat cua widget).

    Cac o chon/o nhap/nut hay duoc dat setFixedWidth(px) theo thiet ke luc co
    chu 9pt. Tang co chu len thi px co dinh do khong no theo nen bi cat doc chu
    (chang khac loi o % cua thanh Zoom). Lay minimumSizeHint().width() - nguong
    Qt tu tinh de KHONG cat noi dung hien tai - lam chan: o 9pt no <= px thiet
    ke nen gi nguyen nguyen bo dien, chi nong khi co chu lon hon can."""
    need = widget.minimumSizeHint().width()
    widget.setFixedWidth(max(design_px, need))


def fit_minimum_height(widget, design_px: int) -> None:
    """Dat min-height = max(px thiet ke, chieu cao chu can) de mot hang khong bi
    nen lai cat chu DOC khi hop thoai hep chieu cao (vi du nut 'Open' bi ep 24px
    trong khi chu cua no can 27px ngay o co chu mac dinh)."""
    need = widget.sizeHint().height()
    widget.setMinimumHeight(max(design_px, need))


class DialogWidthAutoFitMixin:
    """Mixin cho QDialog: tu nong chieu ngang dialog theo content sizeHint cua
    cac container dang ky. Chi NONG (khong thu), chan 90% man hinh, va do lai
    moi lan layout cua container bien thien (LayoutRequest, debounce)."""

    def _register_autofit_containers(self, containers, min_width=None, allow_shrink=False):
        """Ghi danh cac container can do chieu rong va do lan dau. Goi SAU khi
        da day du widget vao layout cua dialog (thuong cuoi __init__).

        allow_shrink=False (mac dinh) = chi NONG nhu truoc day. Bat len thi
        dialog thu hep lai khi noi dung ngan di (PropertyDialog dung)."""
        self._autofit_containers = [c for c in containers if c is not None]
        self._autofit_min_width = min_width
        self._autofit_allow_shrink = allow_shrink
        self._width_fit_pending = False
        self._user_resized = False
        self._user_moved = False
        self._in_autofit_resize = False
        self._in_autofit_move = False
        self._initial_autofit_settling = False
        self._autofit_settled = False
        self._autofit_show_scheduled = False
        for c in self._autofit_containers:
            c.installEventFilter(self)
        self._autofit_width_to_content()

    def _begin_initial_autofit_settle(self):
        self._initial_autofit_settling = True

    def _end_initial_autofit_settle(self):
        self._initial_autofit_settling = False
        self._autofit_settled = True
        self._user_resized = False
        self._user_moved = False

    def _finish_initial_autofit(self):
        try:
            if self.isVisible() and not getattr(self, "_user_resized", False):
                self._refit_width_to_content()
        except RuntimeError:
            return
        finally:
            self._autofit_settled = True

    def showEvent(self, event):
        super().showEvent(event)
        if hasattr(self, "_autofit_containers") and not getattr(self, "_autofit_show_scheduled", False):
            self._autofit_show_scheduled = True
            QTimer.singleShot(0, self._finish_initial_autofit)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.FontChange and hasattr(self, "_autofit_containers"):
            if self.isVisible() and not getattr(self, "_width_fit_pending", False):
                self._width_fit_pending = True
                QTimer.singleShot(0, self._refit_width_to_content)

    def _apply_autofit_resize(self, width: int, height: int) -> bool:
        if width == self.width() and height == self.height():
            return False
        with _programmatic_guard(self, "_in_autofit_resize"):
            self.resize(width, height)
        return True

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if (
            self.isVisible()
            and event.oldSize().isValid()
            and event.size() != event.oldSize()
            and not getattr(self, "_in_autofit_resize", False)
            and not getattr(self, "_initial_autofit_settling", False)
        ):
            self._user_resized = True

    def moveEvent(self, event):
        super().moveEvent(event)
        if (
            self.isVisible()
            and event.pos() != event.oldPos()
            and not getattr(self, "_in_autofit_move", False)
            and not getattr(self, "_initial_autofit_settling", False)
        ):
            self._user_moved = True

    def _tabbar_needed_width(self):
        """Chieu ngang toi thieu de hien DU ten tab (khong bi cat 'Coordinate s...').

        QTabWidget.sizeHint() chi tinh theo TRANG DANG HIEN, khong lan chieu
        ngang thanh tab -> dialog hep hon thanh tab se hien mui ten cuon va cat
        chu. Do truc tiep thanh tab de bu vao."""
        tab_widget = getattr(self, "tab_widget", None)
        if tab_widget is None or not hasattr(tab_widget, "tabBar"):
            return 0
        try:
            bar = tab_widget.tabBar()
            if bar.count() <= 0:
                return 0
            return bar.sizeHint().width()
        except Exception:
            return 0

    def _content_needed_width(self):
        needed = 0
        lay = self.layout()
        m = lay.contentsMargins() if lay is not None else None
        chrome_w = (m.left() + m.right()) if m is not None else 28
        try:
            sb_w = self.style().pixelMetric(
                QStyle.PixelMetric.PM_ScrollBarExtent)
        except Exception:
            sb_w = 0
        for c in getattr(self, "_autofit_containers", []):
            try:
                c.ensurePolished()
                w = max(c.sizeHint().width(),
                        c.minimumSizeHint().width()) + chrome_w + sb_w + 18
            except Exception:
                w = 0
            needed = max(needed, w)
        if lay is not None:
            needed = max(needed, lay.sizeHint().width() + chrome_w)
        # Thanh tab phai du rong de khong cat ten tab / hien nut cuon (< >).
        tabs_w = self._tabbar_needed_width()
        if tabs_w:
            needed = max(needed, tabs_w + chrome_w + 8)
        return needed

    def _autofit_width_to_content(self) -> bool:
        """Nong chieu ngang dialog vua khop noi dung (toi thieu = _autofit_min_width,
        chan 90% man hinh de khong bao gio vo ly). Thu nho chi khi allow_shrink."""
        needed = self._content_needed_width()
        min_w = getattr(self, "_autofit_min_width", None)
        if min_w:
            needed = max(needed, min_w)
        if needed <= 0:
            return False
        screen_w = 1920
        app = QApplication.instance()
        if app is not None and app.primaryScreen() is not None:
            screen_w = app.primaryScreen().availableGeometry().width()
        needed = min(needed, int(screen_w * 0.9))
        needed = max(needed, self.minimumWidth())
        # Chot san: khong cho keo hep hon thanh tab (tranh cat ten tab / nut cuon).
        tabs_w = self._tabbar_needed_width()
        if tabs_w:
            tabs_min = tabs_w + 32
            if self.minimumWidth() < tabs_min:
                self.setMinimumWidth(tabs_min)
            needed = max(needed, tabs_min)
        if getattr(self, "_user_resized", False):
            return False
        if getattr(self, "_autofit_allow_shrink", False):
            # Thu hep duoc: noi dung ngan di thi dialog theo, sai lech 2 px bo qua
            # de tranh resize vo ich khi layout dao dong.
            if abs(needed - self.width()) >= 2:
                return self._apply_autofit_resize(needed, self.height())
        elif needed > self.width():
            return self._apply_autofit_resize(needed, self.height())
        return False

    def _enable_content_height_fit(self, min_height=0, extra=0):
        """Bat tu nong CHIEU CAO dialog theo noi dung. Can thiet khi noi dung
        duoc boc trong QScrollArea: scroll area KHONG lan sizeHint chieu cao cua
        widget con len dialog -> neu khong tu do, dialog se xep con vai dong.
        Chi NONG (khong thu), chan 90% chieu cao man hinh (noi dung dai hon thi
        cuoc doc). Khong anh huong dialog nao khong goi ham nay."""
        self._height_fit_enabled = True
        self._height_fit_min = min_height
        self._height_fit_extra = extra
        self._autofit_height_to_content()

    def _autofit_height_to_content(self) -> bool:
        if getattr(self, "_user_resized", False):
            return False
        needed = 0
        lay = self.layout()
        m = lay.contentsMargins() if lay is not None else None
        chrome_h = (m.top() + m.bottom()) if m is not None else 28
        for c in getattr(self, "_autofit_containers", []):
            try:
                needed = max(needed, c.sizeHint().height())
            except Exception:
                pass
        if needed <= 0:
            return False
        needed += chrome_h + getattr(self, "_height_fit_extra", 0)
        needed = max(needed, getattr(self, "_height_fit_min", 0))
        screen_h = 1024
        app = QApplication.instance()
        if app is not None and app.primaryScreen() is not None:
            screen_h = app.primaryScreen().availableGeometry().height()
        needed = min(needed, int(screen_h * 0.9))
        if needed > self.height():
            return self._apply_autofit_resize(self.width(), needed)
        return False

    def eventFilter(self, obj, event):
        containers = getattr(self, "_autofit_containers", None)
        if (containers and obj in containers
                and event.type() == QEvent.Type.LayoutRequest
                and not getattr(self, "_autofit_settled", False)
                and not getattr(self, "_width_fit_pending", True)):
            # Chi tu dong do lai o pha mo hop thoai ban dau; sau khi hop thoai da
            # on dinh (_autofit_settled=True), thao tac bam tab/checkbox/combo/bao loi
            # KHONG duoc lam nhay kich thuoc hay day vi tri cua so.
            self._width_fit_pending = True
            QTimer.singleShot(0, self._refit_width_to_content)
        return super().eventFilter(obj, event)

    def _refit_width_to_content(self):
        self._width_fit_pending = False
        changed = bool(self._autofit_width_to_content())
        # Chieu cao cung do lai theo LayoutRequest (sizeHint chi chinh xac sau
        # khi layout son lan dau luc show).
        if getattr(self, "_height_fit_enabled", False):
            changed = bool(self._autofit_height_to_content()) or changed
        # Chi kep lai vao man hinh khi autofit thuc su doi kich thuoc va nguoi
        # dung chua tu keo vi tri hop thoai, tranh tu y doi hop thoai khi chon diem.
        if changed and self.isVisible() and not getattr(self, "_user_moved", False):
            clamp_dialog_to_bounds(self)


# ---------------------------------------------------------------------------
# Le tren cho ten khung (QGroupBox) theo co chu that
# ---------------------------------------------------------------------------

# Khoang cach toi thieu giu chan chu cua ten khung voi con dau tien ben trong.
GROUP_TITLE_GAP = 2


def group_title_clearance(grp: QGroupBox) -> int:
    """So px layout ben trong QGroupBox phai le them phia tren (so voi le cua
    `contentsRect`) de ten khung khong de len con dau tien.

    QSS khong mo duoc cho nay theo co chu: `QGroupBox { margin-top; padding-top }`
    chi nhan don vi px, nen khi tang co chu (7 -> 16pt) cho de ten van 14px trong
    khi chu can 21px -> ten khung de chat len nut/cho o ben duoi. Day la ly do
    hop Cai dat bi choang o 16pt. Do truc tiep vung style de ra cho ten
    (SC_GroupBoxLabel) thay vi doan mo. Tra 0 khi khong can them.
    """
    if not grp.title():
        return 0
    opt = QStyleOptionGroupBox()
    opt.initFrom(grp)
    label = grp.style().subControlRect(
        QStyle.ComplexControl.CC_GroupBox, opt,
        QStyle.SubControl.SC_GroupBoxLabel, grp)
    return max(0, label.bottom() + 1 + GROUP_TITLE_GAP - grp.contentsRect().top())


def apply_group_title_clearance(grp: QGroupBox) -> int:
    """Nong le tren cua layout trong QGroupBox dung bang cho ten khung.

    Chi LON len so voi le ma chinh dialog da dat (luu lai lan dau tien), nen
    o co chu mac dinh khong co gi thay doi; thu nho thi quay ve dung le cu.
    Tra ve so px le vua nong them (0 = khong doi); window se keo cao them dung so do."""
    lay = grp.layout()
    if lay is None:
        return 0
    margins = lay.contentsMargins()
    designed = getattr(grp, "_title_fit_top", None)
    if designed is None:
        designed = margins.top()
        grp._title_fit_top = designed
    top = max(designed, group_title_clearance(grp))
    if margins.top() == top:
        return 0
    lay.setContentsMargins(margins.left(), top, margins.right(),
                           margins.bottom())
    return top - margins.top()


def grow_window_height(win, extra: int) -> None:
    """Keo hop thoai cao them `extra` px - dung bang phan layout phai le them
    cho ten khung, khong lay theo sizeHint.

    Ly do: nhieu hop thoai tu `resize()` nho hon sizeHint mot cach co y (noi
    dung cuon duoc), ep no bang sizeHint la phong to oan. Chan 90% chieu cao
    man hinh de nut OK/Cancel khong bi day ra khoi view."""
    if win is None or extra <= 0 or not win.isVisible() or getattr(win, "_user_resized", False):
        return
    avail = win.screen().availableGeometry().height()
    target = min(win.height() + extra, int(avail * 0.9))
    if target > win.height():
        with _programmatic_guard(win, "_in_autofit_resize"):
            win.resize(win.width(), target)


class GroupTitleClearanceFilter(QObject):
    """Bo loc cap ung dung: bat moi luc QGroupBox xuat hien hoac doi font.

    Do `Polish` (sau khi QSS da duoc giai cho widget) va `FontChange` (doi co
    chu luc hop thoai dang mo) de tinh lai le tren; `Show` phat cho ca cua so
    lan cac con nen bat tiep truong hop mo lai / hien lai.

    Le doi thi phai cho window cao ra dung bang so px vua them: Qt quyet kich
    thuoc hop thoai TRUOC khi phat `Polish` cho QGroupBox ben trong, neu khong
    thi noi dung bi nen (nut/checkbox cat doc o 12-16pt). Len ket cua tung
    khung trong cung mot vong lap su kien roi do mot lan."""

    WATCHED = (QEvent.Type.Polish, QEvent.Type.Show, QEvent.Type.FontChange)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pending = {}   # id(window) -> [window, so px can them]

    def eventFilter(self, obj, event):
        if isinstance(obj, QGroupBox) and event.type() in self.WATCHED:
            extra = apply_group_title_clearance(obj)
            if extra:
                try:
                    win = obj.window()
                except RuntimeError:
                    return False
                # Chi keo cao cua so luc moi mo hoac doi co chu (FontChange); tranh
                # lam nhay chieu cao hop thoai khi user bam mo tab / muc con sau do.
                if event.type() == QEvent.Type.FontChange or not getattr(win, "_autofit_settled", False):
                    self._schedule_height_refit(obj, extra)
        return False

    def _schedule_height_refit(self, grp: QGroupBox, extra: int) -> None:
        """Cong don so px can them vao lich do chieu cao cua window grp.

        Chi ap dung cho QDialog: khung nho trong panel cua cua so chinh nam
        trong layout do user dieu khien, khong duoc tu tay do to cua so chinh."""
        try:
            win = grp.window()
        except RuntimeError:
            return               # C++ object da bi huy luc dang polish
        if not isinstance(win, QDialog):
            return
        entry = self._pending.get(id(win))
        if entry is None:
            self._pending[id(win)] = [win, extra]
            QTimer.singleShot(0, lambda k=id(win): self._do_height_refit(k))
        else:
            entry[1] += extra

    def _do_height_refit(self, key: int) -> None:
        entry = self._pending.pop(key, None)
        if entry is None:
            return
        try:
            grow_window_height(entry[0], entry[1])
        except RuntimeError:
            pass                 # hop thoai da dong truoc khi kip do lai


def install_group_title_clearance(app: QApplication) -> GroupTitleClearanceFilter:
    """Bat tu mo le cho ten khung o MOI hop thoai trong app (khong phai sua tung
    file). Goi mot lan luc khoi dong; tra ve bo loc de noi giu song.
    """
    filt = GroupTitleClearanceFilter(app)
    app.installEventFilter(filt)
    return filt


# ---------------------------------------------------------------------------
# San chieu cao cho o nhap/combo de chu khong bi cat DOC khi co chu lon
# ---------------------------------------------------------------------------

_QWIDGETSIZE_MAX = 16777215
INPUT_WIDGETS = (QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit)


def apply_input_height_fit(w) -> None:
    """Bao dam o nhap/combo cao it nhat bang co chu can, nhung khong thap hon
    thiet ke cua no.

    Cac sheet hay ep `setMinimumHeight(26)` / `setMaximumHeight(28)` bang px co
    dinh cho combo/line edit. O 9pt sizeHint <= cac san do nen khong gi doi;
    tang len 16pt chu can ~36px thi san 26-28px giu chat -> cat dinh/day chu
    (o %, "Screen coordinates", font chu...). Lay sizeHint().height() cua chinh
    widget theo font hien tai lam san: chi NONG, khong bao gio thu xuong; va bo
    ncap maximumHeight neu chan do nam duoi san."""
    if isinstance(w, QLineEdit) and isinstance(w.parentWidget(), (QSpinBox, QDoubleSpinBox, QComboBox)):
        # QLineEdit nội bộ bên trong QSpinBox/QComboBox do widget cha quản lý khung;
        # nếu áp minimumHeight của QLineEdit độc lập sẽ tràn đè mất cạnh dưới của cha.
        return
    need = w.sizeHint().height()
    if need <= 0:
        return
    if w.minimumHeight() < need:
        w.setMinimumHeight(need)
    if 0 < w.maximumHeight() < need:
        w.setMaximumHeight(_QWIDGETSIZE_MAX)


class InputHeightFitFilter(QObject):
    """Bo loc cap ung dung: nong san chieu cao cua moi o nhap/combo trong HOP
    THOAI (QDialog) khi no duoc polish (QSS da giai) hoac doi co chu.

    Chi ap dung cho cua so hoi thoai: cac dieu khien noi tren canvas (thanh Zoom)
    co o % / nut [-]/[+] ep gon co y va chu van vua - khong can (va khong nen)
    do to chung. O co chu mac dinh khong bi cham vi sizeHint <= san cu."""

    WATCHED = (QEvent.Type.Polish, QEvent.Type.FontChange)

    def eventFilter(self, obj, event):
        if isinstance(obj, INPUT_WIDGETS) and event.type() in self.WATCHED:
            try:
                in_dialog = isinstance(obj.window(), QDialog)
            except RuntimeError:
                return False        # C++ object da bi huy luc dang polish
            if in_dialog:
                apply_input_height_fit(obj)
        return False


def install_input_height_fit(app: QApplication) -> InputHeightFitFilter:
    """Bat tu chong cat chieu cao o nhap/combo o MOI hop thoai (khong sua tung
    file). Goi mot lan luc khoi dong cung install_group_title_clearance."""
    filt = InputHeightFitFilter(app)
    app.installEventFilter(filt)
    return filt


# ---------------------------------------------------------------------------
# Gioi han kich thuoc & dat vi tri hop thoai ne doi tuong dang chon
# ---------------------------------------------------------------------------

def dialog_available_bounds(widget_or_dialog=None) -> QRect:
    """Tra ve vung kha dung (availableGeometry) cua man hinh chua `widget_or_dialog`.
    Fallback ve primaryScreen() hoac 1280x800 neu chay headless khong co screen."""
    screen = None
    if widget_or_dialog is not None:
        try:
            screen = widget_or_dialog.screen()
        except Exception:
            screen = None
        if screen is None:
            try:
                parent = widget_or_dialog.parentWidget()
                if parent is not None:
                    screen = parent.screen()
            except Exception:
                screen = None
    if screen is None:
        app = QApplication.instance()
        if app is not None:
            screen = app.primaryScreen()
    if screen is not None:
        geom = screen.availableGeometry()
        if geom.isValid() and geom.width() > 0 and geom.height() > 0:
            return QRect(geom)
    return QRect(0, 0, 1280, 800)


def compute_bounded_dialog_size(
    avail_rect: QRect,
    preferred: tuple[int, int] = (420, 520),
    min_size: tuple[int, int] = (320, 360),
    max_ratio: tuple[float, float] = (0.6, 0.7),
) -> tuple[QSize, QSize]:
    """Tinh cap (initial_size, minimum_size) an toan theo vung kha dung cua man hinh.

    - Khong bao gio vuot qua `max_ratio` cua `avail_rect` (hoac `preferred`).
    - Ha `minimum_size` neu `avail_rect` nho hon de hop thoai khong bi tran o
      cua so / man hinh nho (vd 600x500).
    """
    avail_w = max(1, avail_rect.width())
    avail_h = max(1, avail_rect.height())
    cap_w = max(1, int(avail_w * max_ratio[0]))
    cap_h = max(1, int(avail_h * max_ratio[1]))

    min_w = min(min_size[0], cap_w)
    min_h = min(min_size[1], cap_h)

    init_w = max(min_w, min(preferred[0], cap_w))
    init_h = max(min_h, min(preferred[1], cap_h))
    return QSize(init_w, init_h), QSize(min_w, min_h)


def _clamp_pos_in_bounds(x: int, y: int, dlg_w: int, dlg_h: int, bounds: QRect) -> QPoint:
    max_x = bounds.left() + max(0, bounds.width() - dlg_w)
    max_y = bounds.top() + max(0, bounds.height() - dlg_h)
    cx = max(bounds.left(), min(x, max_x))
    cy = max(bounds.top(), min(y, max_y))
    return QPoint(cx, cy)


def _dialog_outer_size(dialog: QDialog) -> QSize:
    """Kích thước phủ cả khung cửa sổ (title bar + viền) để kẹp gọn không tràn màn hình."""
    fg = dialog.frameGeometry().size()
    sz = dialog.size()
    w = max(1, fg.width(), sz.width())
    h = max(1, fg.height(), sz.height())
    return QSize(w, h)


def clamp_dialog_to_bounds(dialog: QDialog, bounds: QRect | None = None) -> None:
    """Kẹp hộp thoại đang hiển thị nằm gọn 100% trong vùng khả dụng của màn hình."""
    if dialog is None:
        return
    rect = bounds if bounds is not None else dialog_available_bounds(dialog)
    outer = _dialog_outer_size(dialog)
    cur = dialog.frameGeometry().topLeft()
    clamped = _clamp_pos_in_bounds(cur.x(), cur.y(), outer.width(), outer.height(), rect)
    if clamped != cur:
        with _programmatic_guard(dialog, "_in_autofit_move"):
            dialog.move(clamped)


def compute_non_overlapping_pos(
    dlg_size: QSize,
    anchor_rect: QRect,
    bounds_rect: QRect,
    gap: int = 24,
) -> QPoint:
    """Tinh toa do top-left de hop thoai (dlg_size) NE doi tuong (anchor_rect)
    va nam gon trong `bounds_rect`.

    - Uu tien dat mot ben (trai / phai) so voi vat va CHON VUNG TRONG RONG NHAT
      (so sanh khoang trong ben trai va ben phai trong `bounds_rect`; bang nhau
      uu tien ben phai). Theo chieu doc can giua theo tam vat va kep trong man hinh.
    - Chi khi ca hai ben trai/phai deu khong du cho moi thu ben duoi/tren (cung
      chon ben co khoang trong rong hon).
    - Fallback man hinh qua nho: chon mep trong `bounds_rect` it che vat nhat
      (hoa thi chon phia co vung trong lon hon).
    """
    w = max(1, dlg_size.width())
    h = max(1, dlg_size.height())

    right_space = bounds_rect.right() - anchor_rect.right()
    left_space = anchor_rect.left() - bounds_rect.left()
    bottom_space = bounds_rect.bottom() - anchor_rect.bottom()
    top_space = anchor_rect.top() - bounds_rect.top()

    ideal_y = anchor_rect.center().y() - h // 2
    ideal_x = anchor_rect.center().x() - w // 2

    # 1-2. Uu tien dat mot ben (trai/phai) trong vung trong rong nhat
    horiz_order = ("left", "right") if left_space > right_space else ("right", "left")
    for side in horiz_order:
        if side == "right":
            rx = anchor_rect.right() + 1 + gap
            if rx + w - 1 <= bounds_rect.right():
                return _clamp_pos_in_bounds(rx, ideal_y, w, h, bounds_rect)
        else:
            lx = anchor_rect.left() - w - gap
            if lx >= bounds_rect.left():
                return _clamp_pos_in_bounds(lx, ideal_y, w, h, bounds_rect)

    # 3-4. Ca hai ben trai/phai deu hep -> chon ben duoi/tren rong hon
    vert_order = ("top", "bottom") if top_space > bottom_space else ("bottom", "top")
    for side in vert_order:
        if side == "bottom":
            by = anchor_rect.bottom() + 1 + gap
            if by + h - 1 <= bounds_rect.bottom():
                return _clamp_pos_in_bounds(ideal_x, by, w, h, bounds_rect)
        else:
            ty = anchor_rect.top() - h - gap
            if ty >= bounds_rect.top():
                return _clamp_pos_in_bounds(ideal_x, ty, w, h, bounds_rect)

    # 5. Fallback: chon mep trong bounds it che anchor_rect nhat (hoa -> vung trong lon hon)
    candidates = [
        (_clamp_pos_in_bounds(bounds_rect.right() - w + 1, ideal_y, w, h, bounds_rect), right_space),
        (_clamp_pos_in_bounds(bounds_rect.left(), ideal_y, w, h, bounds_rect), left_space),
        (_clamp_pos_in_bounds(ideal_x, bounds_rect.bottom() - h + 1, w, h, bounds_rect), bottom_space),
        (_clamp_pos_in_bounds(ideal_x, bounds_rect.top(), w, h, bounds_rect), top_space),
    ]

    def _score(entry: tuple[QPoint, int]) -> tuple[int, int]:
        pt, space = entry
        inter = QRect(pt, QSize(w, h)).intersected(anchor_rect)
        area = max(0, inter.width()) * max(0, inter.height()) if inter.isValid() else 0
        return (area, -space)

    return min(candidates, key=_score)[0]


def item_global_rect(item, view=None) -> QRect | None:
    """Quy doi sceneBoundingRect cua mot QGraphicsItem sang toa do global tren man hinh."""
    if item is None or not hasattr(item, "sceneBoundingRect"):
        return None
    try:
        scene = item.scene() if hasattr(item, "scene") and callable(item.scene) else None
        if view is None and scene is not None and scene.views():
            view = scene.views()[0]
        if view is None or not hasattr(view, "mapFromScene") or not hasattr(view, "viewport"):
            return None
        vp_rect = view.mapFromScene(item.sceneBoundingRect()).boundingRect()
        tl = view.viewport().mapToGlobal(vp_rect.topLeft())
        br = view.viewport().mapToGlobal(vp_rect.bottomRight())
        rect = QRect(tl, br).normalized()
        return rect if rect.isValid() else None
    except Exception:
        return None


def position_dialog_beside_item(dialog: QDialog, item, gap: int = 24) -> bool:
    """Dat vi tri `dialog` nam mot ben so voi `item` trong vung trong rong nhat
    va luon nam gon trong man hinh may tinh. Tra ve True neu da dat thanh cong."""
    if dialog is None or item is None:
        return False
    anchor = item_global_rect(item)
    if anchor is None:
        return False
    bounds = dialog_available_bounds(dialog)
    outer = _dialog_outer_size(dialog)
    pos = compute_non_overlapping_pos(outer, anchor, bounds, gap=gap)
    with _programmatic_guard(dialog, "_in_autofit_move"):
        dialog.move(pos)
    return True


def fit_table_cell_widget_columns(
    table,
    min_widths: dict[int, int] | None = None,
    max_col_width: int = 180,
    stretch_last_min: int = 140,
    pad: int = 10,
) -> int:
    """Do do rong thuc cua `QTableWidget` co `setCellWidget()` (QComboBox/QLineEdit).

    `QHeaderView.ResizeMode.ResizeToContents` cua Qt BO QUA `cellWidget.sizeHint()`
    va chi do do rong chu tieu de cot -> khien combo bi ep chi con mui ten.
    Ham nay do truc tiep `max(header_width, cell_widget.sizeHint().width())` cho
    tung cot, dat chieu cao hang phu hop, va tra ve tong be rong khuyen nghi.
    """
    col_count = table.columnCount()
    if col_count <= 0:
        return 0
    min_map = min_widths or {}
    fm = table.fontMetrics()
    header = table.horizontalHeader()
    row_h = 30
    total_w = 0

    for col in range(col_count):
        is_last = (col == col_count - 1)
        hdr_item = table.horizontalHeaderItem(col)
        hdr_w = (fm.horizontalAdvance(hdr_item.text()) + 24) if hdr_item is not None else 48
        cell_w = 0
        for row in range(table.rowCount()):
            w = table.cellWidget(row, col)
            if w is not None:
                sh = w.sizeHint()
                if not is_last:
                    cell_w = max(cell_w, sh.width() + pad)
                row_h = max(row_h, sh.height() + 4)

        floor_w = min_map.get(col, stretch_last_min if is_last else 64)
        col_w = max(hdr_w, cell_w, floor_w)
        if not is_last and max_col_width > 0:
            col_w = min(col_w, max_col_width)
        table.setColumnWidth(col, col_w)
        total_w += col_w

    if header is not None:
        header.setMinimumSectionSize(min(min_map.values()) if min_map else 48)
        header.setStretchLastSection(True)
    vheader = table.verticalHeader()
    if vheader is not None:
        vheader.setDefaultSectionSize(row_h)
        for row in range(table.rowCount()):
            table.setRowHeight(row, row_h)
    return total_w



