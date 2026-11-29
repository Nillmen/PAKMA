# -*- coding: utf-8 -*-
"""Kiểm thử bộ chuyển đổi thuần Python (util/location_term) và trang Formula
trực tiếp trong OrtSheet (sau khi bỏ chế độ Simple trùng lặp với Points P1/P2).
"""
import pytest

from gui.dlg.ort_sheet import OrtSheet
from gui.widget.rect_widget import RectWidget
from util.constants import (
    ATTR_HEIGHT, ATTR_TERM_X, ATTR_TERM_Y, ATTR_Y, POS_SOURCE_LOCATION,
)
from util.location_term import AxisTerm, build_axis_term, parse_axis_term

from conftest import put_on_scene


NAMES = ["Ban", "Cau"]


def _sheet(dlg) -> OrtSheet:
    """Tab Geometry trong Properties Dialog của RectWidget."""
    return next(s for s in dlg.sheets if isinstance(s, OrtSheet))


def _dialog(qtbot, xterm="", yterm="", extra=()):
    """Hộp thoại thật của rect1, scene có thêm rect2 (và các vật trong `extra`)."""
    rect1 = RectWidget("rect1")
    rect2 = RectWidget("rect2")
    put_on_scene(rect1, rect2, *extra)
    if xterm:
        rect1.model.put(ATTR_TERM_X, xterm)
    if yterm:
        rect1.model.put(ATTR_TERM_Y, yterm)
    dlg = rect1.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    return rect1, dlg, _sheet(dlg)


# ------------------------------------------- util/location_term (thuần)

def test_tc7_77_sinh_chuoi_tu_mot_truc():
    """Số tuyệt đối -> số gọn; bám vật -> '<Ten>.token' (+ khoảng dời nếu có)."""
    assert build_axis_term(AxisTerm(None, "", 120)) == "120"
    assert build_axis_term(AxisTerm(None, "", -12.5)) == "-12.5"
    assert build_axis_term(AxisTerm("Cau", "centerx", 0)) == "<Cau>.centerx"
    assert build_axis_term(AxisTerm("Cau", "centerx", 10)) == "<Cau>.centerx + 10"
    assert build_axis_term(AxisTerm("Cau", "leftx", -2.5)) == "<Cau>.leftx - 2.5"


def test_tc7_78_doc_so_tuyet_doi():
    """Ô X/Y gõ số thuần (chấm hoặc phẩy thập phân) -> trục tuyệt đối."""
    for text, value in (("100", 100.0), ("-12.5", -12.5), ("0,75", 0.75)):
        term = parse_axis_term(text, NAMES)
        assert term is not None and term.is_absolute
        assert term.offset == pytest.approx(value)


@pytest.mark.parametrize("text, name, prop, offset", [
    ("<Cau>.centerx", "Cau", "centerx", 0.0),
    ("<Cau>.centerx + 10", "Cau", "centerx", 10.0),
    ("Cau.leftx-2.5", "Cau", "leftx", -2.5),
    ("< Ban >.bottomy + 0,5", "Ban", "bottomy", 0.5),
])
def test_tc7_79_doc_tham_chieu_vat(text, name, prop, offset):
    """Đọc được tham chiếu một vật + hằng số cộng/trừ (khoảng trắng tùy ý)."""
    term = parse_axis_term(text, NAMES)
    assert term is not None
    assert (term.object_name, term.prop) == (name, prop)
    assert term.offset == pytest.approx(offset)


@pytest.mark.parametrize("text", [
    "sin(t)*10 + 5",
    "<Cau>.centerx*2",
    "<Cau>.startx",
    "<Cau>.width",
    "<KhongCo>.centerx",
])
def test_tc7_80_tu_choi_cong_thuc_khong_rut_gon_duoc(text):
    """Mọi thứ ngoài hai dạng chuẩn trả None."""
    assert parse_axis_term(text, NAMES) is None


def test_tc7_81_round_trip_sinh_roi_doc_lai():
    """build -> parse -> build trả lại đúng chuỗi ban đầu (cả hai trục)."""
    for term in (AxisTerm(None, "", 42), AxisTerm(None, "", -0.5),
                 AxisTerm("Cau", "rightx", 0), AxisTerm("Ban", "topy", 7.25),
                 AxisTerm("Cau", "centery", -3),
                 AxisTerm("Cau", "topleftx", 10),
                 AxisTerm("Cau", "bottomrighty", 0)):
        text = build_axis_term(term)
        assert build_axis_term(parse_axis_term(text, NAMES)) == text


# ------------------------------------------- OrtSheet Location (Formula trực tiếp)

def test_ort_sheet_has_no_simple_mode_and_loads_formula_directly(qtbot):
    """Trang Location của OrtSheet chỉ còn Formula trực tiếp (không còn Simple)."""
    rect1, _dlg, sheet = _dialog(qtbot, "<rect2>.centerx + 12.5", "50")
    assert not hasattr(sheet, "btn_mode_simple")
    assert not hasattr(sheet, "_simple_page")
    assert sheet.current_pos_source() == POS_SOURCE_LOCATION
    assert sheet.edit_x.text() == "<rect2>.centerx + 12.5"
    assert sheet.edit_y.text() == "50"

    sheet.save_properties(rect1.model)
    assert rect1.model.get_string(ATTR_TERM_X) == "<rect2>.centerx + 12.5"
    # Y là số thuần (50 theo hệ Y-hướng-lên -> scene -50) -> lưu thành toạ độ tĩnh.
    assert rect1.model.get_string(ATTR_TERM_Y) == ""
    h = float(rect1.model.get(ATTR_HEIGHT))
    assert float(rect1.model.get(ATTR_Y)) == pytest.approx(-50.0 - h / 2)
