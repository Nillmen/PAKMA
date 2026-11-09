# -*- coding: utf-8 -*-
"""TC7-77..TC7-92: tab Geometry có HAI cách nhập vị trí (0.7.17).

  - "Đơn giản": chọn vật bám theo + điểm neo + khoảng dời; giao diện tự sinh
    chuỗi công thức.
  - "Công thức": gõ tay như bản JPAKMA.

Cả hai cách ghi vào CÙNG cặp thuộc tính ``xterm``/``yterm`` của model, nên các
test dưới đây kiểm tra: bộ chuyển đổi thuần Python (util/location_term), panel
nhập, và việc hộp thoại chọn chế độ / sinh / giữ nguyên công thức.
"""
import pytest
from PyQt6.QtCore import Qt

from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.simple_location_panel import SimpleLocationPanel
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.rect_widget import RectWidget
from util.constants import (
    ATTR_HEIGHT, ATTR_TERM_X, ATTR_TERM_Y, ATTR_Y,
    LOCATION_MODE_FORMULA, LOCATION_MODE_SIMPLE,
)
from util.location_term import AxisTerm, build_axis_term, parse_axis_term

from conftest import put_on_scene


# --------------------------------------------------------------- helpers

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
    "sin(t)*10 + 5",          # hàm: không phải dạng đơn giản
    "<Cau>.centerx*2",        # nhân: ngoài phạm vi
    "<Cau>.startx",           # token của vật 2 điểm mút
    "<Cau>.width",            # thuộc tính không phải toạ độ neo
    "<KhongCo>.centerx",      # vật không còn trong scene
])
def test_tc7_80_tu_choi_cong_thuc_khong_rut_gon_duoc(text):
    """Mọi thứ ngoài hai dạng trên trả None để giao diện giữ chế độ Công thức."""
    assert parse_axis_term(text, NAMES) is None


def test_tc7_81_round_trip_sinh_roi_doc_lai():
    """build -> parse -> build trả lại đúng chuỗi ban đầu (cả hai trục)."""
    for term in (AxisTerm(None, "", 42), AxisTerm(None, "", -0.5),
                 AxisTerm("Cau", "rightx", 0), AxisTerm("Ban", "topy", 7.25),
                 AxisTerm("Cau", "centery", -3)):
        text = build_axis_term(term)
        assert build_axis_term(parse_axis_term(text, NAMES)) == text


# --------------------------------------------------- panel nhập Đơn giản

def test_tc7_82_panel_nap_va_tai_tao_chuoi(qtbot):
    """set_terms điền đúng combo/ô dời và term_x/term_y sinh lại đúng chuỗi."""
    panel = SimpleLocationPanel()
    qtbot.addWidget(panel)
    panel.set_objects(NAMES)

    assert panel.set_terms("<Cau>.leftx + 5", "80", NAMES)
    assert panel.term_x() == "<Cau>.leftx + 5"
    assert panel.term_y() == "80"
    assert panel.row_x.object_name() == "Cau"
    assert panel.lbl_preview.text().startswith("= <Cau>.leftx + 5")

    # Trục không bám vật nào -> combo "không" + ô dời là toạ độ tuyệt đối.
    assert not panel.row_y.has_reference()
    assert not panel.row_y.combo_anchor.isEnabled()


def test_tc7_83_panel_tu_choi_khi_chi_mot_truc_hop_le(qtbot):
    """Một trục không rút gọn được -> giữ nguyên cả hai trục (không nửa vời)."""
    panel = SimpleLocationPanel()
    qtbot.addWidget(panel)
    panel.set_objects(NAMES)
    assert panel.set_terms("10", "20", NAMES)

    assert not panel.set_terms("<Cau>.centerx", "sin(t)", NAMES)
    assert panel.term_x() == "10" and panel.term_y() == "20"

    # Token không thuộc trục Y (topy là của trục Y nhưng đặt vào ô X) -> từ chối.
    assert not panel.set_terms("<Cau>.topy", "20", NAMES)
    assert panel.term_x() == "10"


# ------------------------------------------- hộp thoại: chọn chế độ hiển thị

def test_tc7_84_mo_hop_thoai_bieu_thuc_rut_gon_duoc_vao_don_gian(qtbot):
    """xterm/yterm đều là dạng đơn giản -> mở thẳng ở chế độ Đơn giản."""
    _rect1, _dlg, sheet = _dialog(qtbot, "<rect2>.centerx + 10", "50")
    assert sheet.current_input_mode() == LOCATION_MODE_SIMPLE
    assert sheet._simple_page.row_x.object_name() == "rect2"
    assert sheet._simple_page.term_x() == "<rect2>.centerx + 10"
    assert sheet.lbl_mode_hint.text() == ""


def test_tc7_85_mo_hop_thoai_cong_thuc_phuc_tap_giu_cong_thuc(qtbot):
    """Công thức phức tạp -> chế độ Công thức, KHÔNG hiện dòng nhắc."""
    _rect1, _dlg, sheet = _dialog(qtbot, "sin(t)*10 + <rect2>.centerx", "50")
    assert sheet.current_input_mode() == LOCATION_MODE_FORMULA
    assert sheet.edit_x.text() == "sin(t)*10 + <rect2>.centerx"
    assert sheet.lbl_mode_hint.text() == ""


def test_tc7_86_bam_don_gian_that_bai_bao_nhac_va_khong_sua_cong_thuc(qtbot):
    """Chuyển sang Đơn giản khi không rút gọn được: giữ Công thức + một dòng nhắc."""
    _rect1, _dlg, sheet = _dialog(qtbot, "sin(t)*10", "50")
    before = sheet.edit_x.text()

    qtbot.mouseClick(sheet.btn_mode_simple, Qt.MouseButton.LeftButton)

    assert sheet.current_input_mode() == LOCATION_MODE_FORMULA
    assert sheet.edit_x.text() == before
    assert sheet.lbl_mode_hint.text() != ""


def test_tc7_87_don_gian_doi_vat_neo_khoang_doi_sinh_lai_cong_thuc(qtbot):
    """Đổi vật / điểm neo / khoảng dời -> ô công thức cập nhật ngay."""
    _rect1, _dlg, sheet = _dialog(qtbot, "<rect2>.centerx", "50")
    row = sheet._simple_page.row_x

    row.combo_object.setCurrentIndex(row.combo_object.findData("rect2"))
    row.combo_anchor.setCurrentIndex(row.combo_anchor.findData("rightx"))
    assert sheet.edit_x.text() == "<rect2>.rightx"

    row.edit_offset.clear()
    qtbot.keyClicks(row.edit_offset, "15")
    assert sheet.edit_x.text() == "<rect2>.rightx + 15"
    assert "<rect2>.rightx + 15" in sheet._simple_page.lbl_preview.text()

    # Bỏ bám vật: khoảng dời trở thành toạ độ tuyệt đối.
    row.combo_object.setCurrentIndex(0)
    assert sheet.edit_x.text() == "15"


def test_tc7_88_chuyen_sang_cong_thuc_giu_nguyen_chuoi_va_luu_dung(qtbot):
    """Đổi qua lại chỉ đổi cách hiển thị; lưu model vẫn ra đúng một term."""
    rect1, _dlg, sheet = _dialog(qtbot, "<rect2>.centerx", "50")
    row = sheet._simple_page.row_x
    row.edit_offset.clear()
    qtbot.keyClicks(row.edit_offset, "12.5")

    qtbot.mouseClick(sheet.btn_mode_formula, Qt.MouseButton.LeftButton)
    assert sheet.current_input_mode() == LOCATION_MODE_FORMULA
    assert sheet.edit_x.text() == "<rect2>.centerx + 12.5"

    sheet.save_properties(rect1.model)
    assert rect1.model.get_string(ATTR_TERM_X) == "<rect2>.centerx + 12.5"
    # Y là số thuần (50 theo hệ Y-hướng-lên -> scene -50) -> lưu thành toạ độ, không sinh term thừa.
    assert rect1.model.get_string(ATTR_TERM_Y) == ""
    h = float(rect1.model.get(ATTR_HEIGHT))
    assert float(rect1.model.get(ATTR_Y)) == pytest.approx(-50.0 - h / 2)


def test_tc7_89_vat_hai_diem_mut_khong_chon_duoc_de_bam_theo(qtbot):
    """Mũi tên (2 điểm mút) không định vị bằng OrtSheet -> không có trong danh sách."""
    _rect1, _dlg, sheet = _dialog(qtbot, "10", "20", extra=(ArrowWidget("arrow1"),))
    names = sheet._object_names()
    assert "rect2" in names
    assert "arrow1" not in names
    assert "rect1" not in names  # không tự bám chính nó


def test_tc7_90_so_tuyet_doi_mo_o_don_gian_khong_bam_vat(qtbot):
    """X/Y là số -> chế độ Đơn giản với dòng '(không — tuyệt đối)'.

    Toàn bộ yterm và ô nhập đều thống nhất theo hệ Y-hướng-lên -> yterm "80"
    hiển thị nguyên văn là "80".
    """
    _rect1, _dlg, sheet = _dialog(qtbot, "120", "80")
    assert sheet.current_input_mode() == LOCATION_MODE_SIMPLE
    assert not sheet._simple_page.row_x.has_reference()
    assert sheet._simple_page.term_x() == "120"
    assert sheet._simple_page.term_y() == "80"


def test_tc7_91_token_sai_truc_giu_che_do_cong_thuc(qtbot):
    """X bám '<rect2>.topy' không biểu diễn được bằng combo X -> giữ Công thức."""
    _rect1, _dlg, sheet = _dialog(qtbot, "<rect2>.topy", "50")
    assert sheet.current_input_mode() == LOCATION_MODE_FORMULA
    assert sheet.edit_x.text() == "<rect2>.topy"


def test_tc7_92_mo_lai_hop_thoai_van_chon_dung_che_do(qtbot):
    """Lưu ở chế độ Đơn giản -> mở lại hộp thoại vẫn nhận ra dạng đơn giản."""
    rect1, dlg, sheet = _dialog(qtbot, "<rect2>.centerx + 4", "90")
    sheet.save_properties(rect1.model)

    dlg2 = rect1.create_property_dialog(parent=None)
    qtbot.addWidget(dlg2)
    sheet2 = _sheet(dlg2)
    assert sheet2.current_input_mode() == LOCATION_MODE_SIMPLE
    assert sheet2._simple_page.term_x() == "<rect2>.centerx + 4"
