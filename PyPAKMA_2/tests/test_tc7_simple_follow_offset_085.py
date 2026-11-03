# -*- coding: utf-8 -*-
"""TC7-93: mode Đơn giản — chọn vật bám KHÔNG được biến thành offset khổng lồ.

Bug (báo cáo người dùng): rect absolute X=620, bấm [Đơn giản] rồi chọn
`oval1` ở hàng X -> ô khoảng dời VẪN giữ 620, nay 620 mang nghĩa "cách điểm
neo 620 px" -> term `<oval1>.centerx + 620` -> rect bay ra khỏi màn hình,
không một lời cảnh báo.

Sửa (0.8.5): chuyển tuyệt đối -> bám vật tự xoá khoảng dời về 0 (rect nằm
ngay điểm neo, nhìn thấy được). Các chuyển đổi khác giữ nguyên khoảng dời:
đổi vật khi đang bám, đổi điểm neo, nạp lại term bám từ dialog (syncing).
"""
from gui.dlg.simple_location_panel import SimpleAxisRow
from util.location_term import parse_axis_term

NAMES = ["Cau", "Ban"]


def _row_x() -> SimpleAxisRow:
    row = SimpleAxisRow("x")
    row.set_objects(NAMES)
    return row


def test_tc7_93_chuyen_tuyet_doi_sang_bam_vat_xoa_khoang_doi_cu(qtbot):
    """620 tuyệt đối + chọn Cau -> '<Cau>.centerx' (KHÔNG phải '+ 620')."""
    row = _row_x()
    qtbot.addWidget(row)
    assert row.set_term(parse_axis_term("620", NAMES))
    assert row.term() == "620"

    row.combo_object.setCurrentIndex(row.combo_object.findData("Cau"))
    assert row.edit_offset.text() == ""
    assert row.term() == "<Cau>.centerx"


def test_doi_vat_khi_dang_bam_giu_khoang_doi(qtbot):
    """Cau -> Ban (đã bám sẵn): khoảng dời 10 là tương đối, phải giữ nguyên."""
    row = _row_x()
    qtbot.addWidget(row)
    assert row.set_term(parse_axis_term("<Cau>.centerx + 10", NAMES))

    row.combo_object.setCurrentIndex(row.combo_object.findData("Ban"))
    assert row.term() == "<Ban>.centerx + 10"


def test_doi_diem_neo_giu_khoang_doi(qtbot):
    row = _row_x()
    qtbot.addWidget(row)
    assert row.set_term(parse_axis_term("<Cau>.centerx + 10", NAMES))

    row.combo_anchor.setCurrentIndex(row.combo_anchor.findData("rightx"))
    assert row.term() == "<Cau>.rightx + 10"


def test_nap_term_bam_tu_dialog_khong_bi_xoa_offset(qtbot):
    """Đàm thoại mở lại term '<Cau>.centerx + 25' (syncing) -> giữ 25."""
    row = _row_x()
    qtbot.addWidget(row)
    assert row.set_term(parse_axis_term("<Cau>.centerx + 25", NAMES))
    assert row.term() == "<Cau>.centerx + 25"


def test_quay_lai_tuyet_doi_khong_xoa_gia_tri(qtbot):
    """Bám -> '(không — tuyệt đối)': người dùng chủ động, giá trị được giữ."""
    row = _row_x()
    qtbot.addWidget(row)
    assert row.set_term(parse_axis_term("<Cau>.centerx + 10", NAMES))

    row.combo_object.setCurrentIndex(0)
    assert row.edit_offset.text() == "10"
    assert row.term() == "10"
