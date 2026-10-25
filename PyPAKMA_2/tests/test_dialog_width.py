"""Hop thoai thuoc tinh phai du rong de hien DU ten tab.

Loi truoc day: chieu ngang dialog chi tinh theo noi dung sheet dang hien, khong
tinh thanh tab -> mo Properties cua 1 vat la thay tab cuoi bi cat ("Coordinate
s...") va hien nut cuon < > tren thanh tab.
"""
from PyQt6.QtWidgets import QDialog, QLabel, QTabWidget, QVBoxLayout, QWidget

from gui.dlg.dialog_scroll_fit import DialogWidthAutoFitMixin

TITLES = ["Vector Properties", "Vector tip", "Display", "Coordinate system"]


class _TabDialog(DialogWidthAutoFitMixin, QDialog):
    """Dialog toi gian: chi co thanh tab, noi dung rat hep."""

    def __init__(self, titles):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        self.tab_widget = QTabWidget(self)
        lay.addWidget(self.tab_widget)
        for t in titles:
            page = QWidget()
            QLabel("x", page)
            self.tab_widget.addTab(page, t)
        self._register_autofit_containers([], min_width=0, allow_shrink=True)


def _shown(qtbot):
    dlg = _TabDialog(TITLES)
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(20)
    dlg._refit_width_to_content()
    return dlg, dlg.tab_widget.tabBar()


def test_width_covers_tabbar(qtbot):
    dlg, bar = _shown(qtbot)
    assert dlg.width() >= bar.sizeHint().width() + 24


def test_minimum_width_never_below_tabbar(qtbot):
    """Khong the keo hep dialog lam cat ten tab."""
    dlg, bar = _shown(qtbot)
    assert dlg.minimumWidth() >= bar.sizeHint().width() + 24


def test_narrow_content_still_fits_tabs(qtbot):
    """Noi dung hep hon thanh tab -> dialog van rong theo thanh tab."""
    dlg, bar = _shown(qtbot)
    assert dlg._content_needed_width() >= bar.sizeHint().width()
