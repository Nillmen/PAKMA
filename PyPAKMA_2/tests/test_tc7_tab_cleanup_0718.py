# -*- coding: utf-8 -*-
"""TC7-93..TC7-96: dọn tab Properties sau rà soát 3 bản (0.7.18).

  TC7-93  Đồng hồ số: tab định dạng số tên "Digits", KHÔNG còn trùng "Display".
  TC7-94  Pin: thứ tự tab Geometry > Display > Coordinate system > Image > Pin.
  TC7-95  Lò xo: tab dùng tiêu đề chuẩn "Spring"/"Vector tip" và dịch được ở vi/de.
  TC7-96  Lớp chết WinkelSheet đã xoá, không còn được export.
"""
import importlib

import pytest

from gui.widget.gauges.digit_gauge import DigitGaugeWidget
from gui.widget.pin_widget import PinWidget
from gui.widget.spring_widget import SpringWidget
from util.i18n import I18nManager


def _titles(widget, qtbot):
    dialog = widget.create_property_dialog()
    qtbot.addWidget(dialog)
    tabs = dialog.tab_widget
    return [tabs.tabText(i) for i in range(tabs.count())]


@pytest.fixture
def doi_ngon_ngu():
    mgr = I18nManager.get_instance()
    cu = mgr.get_language()
    yield mgr
    mgr.set_language(cu)


def test_tc7_93_digit_gauge_tab_khong_trung_display(qtbot):
    """Tab định dạng số là "Digits"; mỗi tiêu đề tab chỉ xuất hiện 1 lần."""
    widget = DigitGaugeWidget("hienThiSo1")
    titles = _titles(widget, qtbot)

    assert titles[0] == "Digits"
    assert "Display" in titles
    assert len(titles) == len(set(titles)), f"trùng tiêu đề tab: {titles}"


def test_tc7_94_pin_image_dat_cuoi(qtbot):
    """Pin: Coordinate system đứng trước Image, Pin luôn ở đầu."""
    widget = PinWidget("diemNeo1")
    titles = _titles(widget, qtbot)

    assert titles == ["Pin", "Geometry", "Display", "Coordinate system", "Image"]


def test_tc7_95_spring_dung_tieu_de_chuan(qtbot, doi_ngon_ngu):
    """Lò xo dùng TAB_SPRING/TAB_VECTOR_TIP nên dịch được, không còn chuỗi cứng."""
    widget = SpringWidget("loXo1")
    assert _titles(widget, qtbot) == ["Spring", "Vector tip", "P1", "P2",
                                      "Display", "Coordinate system"]

    doi_ngon_ngu.set_language("vi")
    assert _titles(widget, qtbot)[:2] == ["Lò xo", "Đầu mũi tên"]

    doi_ngon_ngu.set_language("de")
    assert _titles(widget, qtbot)[:2] == ["Feder", "Endpunkt"]


def test_tc7_96_winkel_sheet_da_xoa():
    """Module chết winkel_sheet không còn import được và không nằm trong __all__."""
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("gui.dlg.winkel_sheet")

    import gui.dlg as goi_dlg

    assert "WinkelSheet" not in goi_dlg.__all__
