"""
Tien ich dung chung cho cac Hop thoai Thuoc tinh (Properties Dialogs):

  1. `make_vscroll_container(content)` : boc vung noi dung trong mot QScrollArea
     cuon DOC, de header va hang nut OK/Cancel co dinh ben ngoai (khong bi day
     ra khoi view khi nhieu tham so vuot chieu cao man hinh).

  2. `DialogWidthAutoFitMixin` : tu NONG chieu ngang dialog vua khop noi dung
     lon nhat cua cac container dang ky (mac dinh khong bao gio thu he - chi
     nong khi can, chan 90% be rong man hinh; bat allow_shrink thi thu hep duoc).

Ly do (JPAKMA parity): AbstractDialog.java (Windows) dua dialog theo
preferred-size cua noi dung (pack + setResizable(false)) -> chieu ngang LUON
vua khop. QScrollArea voi horizontal scrollbar AlwaysOff KHONG lan chieu rong
cua widget con len sizeHint cua dialog, nen phai tu do va nong dialog. Noi dung
co the bien thien SAU khi mo (hot-switch ngon ngu, hien/an field dong theo
combo/radio, nhan validation dai...) -> bat LayoutRequest cua container de do
lai, co debounce.
"""
from PyQt6.QtWidgets import QScrollArea, QFrame, QApplication, QStyle
from PyQt6.QtCore import Qt, QEvent, QTimer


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
    return scroll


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
        for c in self._autofit_containers:
            c.installEventFilter(self)
        self._autofit_width_to_content()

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
                w = max(c.sizeHint().width(),
                        c.minimumSizeHint().width()) + chrome_w + sb_w + 4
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

    def _autofit_width_to_content(self):
        """Nong chieu ngang dialog vua khop noi dung (toi thieu = _autofit_min_width,
        chan 90% man hinh de khong bao gio vo ly). Thu nho chi khi allow_shrink."""
        needed = self._content_needed_width()
        min_w = getattr(self, "_autofit_min_width", None)
        if min_w:
            needed = max(needed, min_w)
        if needed <= 0:
            return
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
        if getattr(self, "_autofit_allow_shrink", False):
            # Thu hep duoc: noi dung ngan di thi dialog theo, sai lech 2 px bo qua
            # de tranh resize vo ich khi layout dao dong.
            if abs(needed - self.width()) >= 2:
                self.resize(needed, self.height())
        elif needed > self.width():
            self.resize(needed, self.height())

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

    def _autofit_height_to_content(self):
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
            return
        needed += chrome_h + getattr(self, "_height_fit_extra", 0)
        needed = max(needed, getattr(self, "_height_fit_min", 0))
        screen_h = 1024
        app = QApplication.instance()
        if app is not None and app.primaryScreen() is not None:
            screen_h = app.primaryScreen().availableGeometry().height()
        needed = min(needed, int(screen_h * 0.9))
        if needed > self.height():
            self.resize(self.width(), needed)

    def eventFilter(self, obj, event):
        containers = getattr(self, "_autofit_containers", None)
        if (containers and obj in containers
                and event.type() == QEvent.Type.LayoutRequest
                and not getattr(self, "_width_fit_pending", True)):
            # Debounce: nhieu LayoutRequest lien tiep trong 1 lan bien thien
            # layout -> chi do dung 1 lan o cuoi vong su kien.
            self._width_fit_pending = True
            QTimer.singleShot(0, self._refit_width_to_content)
        return super().eventFilter(obj, event)

    def _refit_width_to_content(self):
        self._width_fit_pending = False
        self._autofit_width_to_content()
        # Chieu cao cung do lai theo LayoutRequest (sizeHint chi chinh xac sau
        # khi layout son lan dau luc show).
        if getattr(self, "_height_fit_enabled", False):
            self._autofit_height_to_content()
