# -*- coding: utf-8 -*-
"""TC7-97..TC7-101: tab Clock và tab Triangle (0.7.19).

  TC7-97   Đồng hồ: tab đầu là "Clock" (PAKMA 2002: tsUhr), giữ Geometry/Display.
  TC7-98   Tab Clock lưu/nạp đúng: Linked to, Full circle, kim giây, giờ cố định.
  TC7-99   Có biến "Linked to" thì kim quay theo biến; bỏ biến thì về chế độ giờ.
  TC7-100  Tam giác: tab "Triangle" + 4 hướng đỉnh; giá trị lạ quay về "up".
  TC7-101  Tam giác: hướng mặc định "up" không ghi vào model (file .pap không đổi).
"""
import pytest

from gui.dlg.clock_sheet import ClockSheet
from gui.dlg.property_dialog_sheet import TITLE_KEYS
from gui.dlg.triangle_sheet import TriangleSheet
from gui.widget.clock_widget import ClockWidget
from gui.widget.triangle_widget import TriangleWidget
from util.i18n import I18nManager


def _titles(dialog):
    tabs = dialog.tab_widget
    return [tabs.tabText(i) for i in range(tabs.count())]


@pytest.fixture
def doi_ngon_ngu():
    mgr = I18nManager.get_instance()
    cu = mgr.get_language()
    yield mgr
    mgr.set_language(cu)


def test_tc7_97_dong_ho_co_tab_clock(qtbot, doi_ngon_ngu):
    """Tab "Clock" đứng đầu; dịch được ở cả 3 ngôn ngữ."""
    def _dialog():
        d = ClockWidget("dongHo1").create_property_dialog()
        qtbot.addWidget(d)
        return d

    dialog = _dialog()
    assert isinstance(dialog.sheets[0], ClockSheet)
    assert _titles(dialog) == ["Clock", "Geometry", "P1", "P2", "Display"]

    # Tiêu đề tab chốt lúc tạo hộp thoại -> tạo lại sau khi đổi ngôn ngữ.
    doi_ngon_ngu.set_language("vi")
    assert _titles(_dialog())[0] == "Đồng hồ"
    doi_ngon_ngu.set_language("de")
    assert _titles(_dialog())[0] == "Uhr"

    assert TITLE_KEYS["Clock"] == "tab.clock"


def test_tc7_98_tab_clock_luu_va_nap(qtbot):
    """Linked to / Full circle / kim giây / giờ - phút đi đúng vào model."""
    widget = ClockWidget("dongHo1")
    dialog = widget.create_property_dialog()
    qtbot.addWidget(dialog)
    sheet = dialog.sheets[0]
    sheet.load_properties(widget.model)

    sheet.edit_link.setText("2*t")
    sheet.edit_full.setText("100")
    sheet.chk_seconds.setChecked(False)
    sheet.edit_hour.setText("9")
    sheet.edit_minute.setText("30")
    dialog.save_properties()

    assert widget.model.get_string("valueterm", "") == "2*t"
    assert widget.model.get_double("fullcircle", 0.0) == 100.0
    assert widget.model.get_int("showseconds", 1) == 0
    assert widget.model.get_int("hour", -1) == 9
    assert widget.model.get_int("minute", -1) == 30

    # Nạp lại vào tab: đúng giá trị vừa lưu.
    dialog2 = widget.create_property_dialog()
    qtbot.addWidget(dialog2)
    sheet2 = dialog2.sheets[0]
    sheet2.load_properties(widget.model)
    assert sheet2.edit_link.text() == "2*t"
    assert sheet2.edit_hour.text() == "9"
    assert sheet2.chk_seconds.isChecked() is False

    # Bỏ trống -> xoá khoá khỏi model (trở lại giờ hệ thống).
    sheet2.edit_link.setText("")
    sheet2.edit_hour.setText("")
    sheet2.edit_minute.setText("")
    dialog2.save_properties()
    assert not widget.model.contains("valueterm")
    assert not widget.model.contains("hour")
    assert not widget.model.contains("minute")


def test_tc7_99_dong_ho_kim_quay_theo_bien(qtbot):
    """model có valueterm -> set_value() đổi kim; bỏ valueterm -> về chế độ giờ."""
    widget = ClockWidget("dongHo1")
    widget.model.put("valueterm", "t")
    widget.model.put("fullcircle", 120.0)
    widget.update_from_model()
    assert widget.full_circle == 120.0

    widget.set_value(30.0)
    assert widget._var_value == 30.0

    widget.model.remove("valueterm")
    widget.update_from_model()
    assert widget._var_value is None


def test_tc7_100_tam_giac_co_tab_va_4_huong(qtbot):
    """Tab "Triangle" + đỉnh quay theo orientation; giá trị lạ = "up"."""
    widget = TriangleWidget("tamGiac1")
    dialog = widget.create_property_dialog()
    qtbot.addWidget(dialog)

    assert any(isinstance(s, TriangleSheet) for s in dialog.sheets)
    # P1/P2/P3 chen truoc Display; Triangle (orientation) dat cuoi.
    assert _titles(dialog) == ["Geometry", "P1", "P2", "P3", "Display",
                               "Coordinate system", "Triangle"]

    r = widget.rect()
    up = widget.polygon()
    assert (up[0].x(), up[0].y()) == pytest.approx((r.center().x(), r.top()))

    widget.model.put("orientation", "down")
    down = widget.polygon()
    assert (down[2].x(), down[2].y()) == pytest.approx((r.center().x(), r.bottom()))

    widget.model.put("orientation", "left")
    left = widget.polygon()
    assert (left[0].x(), left[0].y()) == pytest.approx((r.left(), r.center().y()))

    widget.model.put("orientation", "right")
    right = widget.polygon()
    assert (right[0].x(), right[0].y()) == pytest.approx((r.right(), r.center().y()))

    widget.model.put("orientation", "khong-hop-le")
    lai = widget.polygon()
    assert (lai[0].x(), lai[0].y()) == pytest.approx((r.center().x(), r.top()))


def test_tc7_101_tam_giac_mac_dinh_khong_ghi_model(qtbot):
    """Hướng "up" (mặc định) không sinh khoá mới -> file .pap cũ giữ nguyên."""
    widget = TriangleWidget("tamGiac1")
    dialog = widget.create_property_dialog()
    qtbot.addWidget(dialog)
    sheet = next(s for s in dialog.sheets if isinstance(s, TriangleSheet))
    sheet.load_properties(widget.model)

    dialog.save_properties()
    assert not widget.model.contains("orientation")

    sheet.radios["down"].setChecked(True)
    dialog.save_properties()
    assert widget.model.get_string("orientation", "") == "down"


def test_clock_has_four_corner_handles(qtbot):
    """Đồng hồ có đúng 4 điểm kéo ở 4 góc để co giãn giữ tỉ lệ hình tròn."""
    from gui.widget.resize_handle import HandlePosition
    w = ClockWidget("clock_handles")
    assert len(w.handles) == 4
    positions = {h.position for h in w.handles}
    assert positions == {
        HandlePosition.TOP_LEFT,
        HandlePosition.TOP_RIGHT,
        HandlePosition.BOTTOM_RIGHT,
        HandlePosition.BOTTOM_LEFT,
    }

