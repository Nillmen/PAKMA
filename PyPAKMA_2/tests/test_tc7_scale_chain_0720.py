# -*- coding: utf-8 -*-
"""TC7-102..TC7-108: thang chia độ kiểu tsSkala + dãy điện trở kiểu TWiderstandkette (0.7.20).

  TC7-102  Tab "Scale" có đủ 10 mục của PAKMA 2002 (tsSkala).
  TC7-103  Tab "Scale" nạp/lưu đúng và chỉ ghi thuộc tính khi khác mặc định.
  TC7-104  util/scale_ticks: bước chia đẹp 1/2/5/10 x 10^n + số mũ + nhãn.
  TC7-105  Có phần tử tham chiếu -> 2 đầu thang lấy theo hệ toạ độ (ngang/dọc).
  TC7-106  Chưa bật tuỳ chọn nào -> giữ cách vẽ cũ (thang trong .pap không đổi).
  TC7-107  Dãy điện trở: f_l đổi chiều dài ô, bề rộng/nét 0 = tự động.
  TC7-108  Tab "Rectangle" của dãy điện trở: Factor of rectangle length + Line width.
"""
import pytest

from conftest import FakeOwner, put_on_scene
from gui.dlg.resistor_chain_sheet import ResistorChainSheet
from gui.dlg.scale_sheet import ScaleSheet
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.resistor_chain_widget import ResistorChainWidget
from gui.widget.scale_widget import ScaleWidget
from util import scale_ticks
from util.constants import (
    ATTR_BREADTH, ATTR_BORDER, ATTR_CHAIN_FACTOR_LENGTH,
    ATTR_SCALE_MIN, ATTR_SCALE_MAX, ATTR_SCALE_REFERENCE, ATTR_SCALE_SHOW_NAME,
    ATTR_SCALE_SPACING, ATTR_SCALE_AUTO_DIVISION, ATTR_SCALE_UNIT,
    ATTR_SCALE_UNIT_POS, ATTR_SCALE_KEEP_ZERO, ATTR_SCALE_EXTRA_DIV,
    ATTR_SCALE_VERTICAL, SCALE_UNIT_POS_UNDER_RIGHT,
)


def _titles(dialog):
    tabs = dialog.tab_widget
    return [tabs.tabText(i) for i in range(tabs.count())]


def make_scale_sheet(qtbot, widget):
    owner = FakeOwner(widget=widget)
    qtbot.addWidget(owner)
    sheet = ScaleSheet(owner)
    qtbot.addWidget(sheet)
    return sheet


# ----------------------------------------------------------------------------
# TC7-102 — tab Scale có đủ 10 mục
# ----------------------------------------------------------------------------
def test_tc7_102_scale_tab_has_pakma_fields(qtbot):
    scale = ScaleWidget("thang1")
    dialog = scale.create_property_dialog()
    qtbot.addWidget(dialog)

    assert _titles(dialog) == ["Geometry", "Display", "Scale", "Coordinate system"]
    sheet = next(s for s in dialog.sheets if isinstance(s, ScaleSheet))
    assert isinstance(sheet, ScaleSheet)

    # 3 mục nhóm "Reference element" của tsSkala
    assert sheet.combo_ref.currentData() == ""
    assert sheet.combo_point.count() == 2
    assert sheet.chk_show_name is not None
    # Dải giá trị + hướng trục
    assert sheet.edit_min is not None and sheet.edit_max is not None
    assert sheet.edit_ticks is not None
    assert sheet.rad_x.isChecked() and not sheet.rad_y.isChecked()
    # StrichAbstand / automatic / unit / unit position
    assert sheet.edit_spacing is not None
    assert sheet.chk_auto_division is not None
    assert sheet.edit_unit is not None
    assert sheet.combo_unit_pos.count() == 2
    # "While the project runs"
    assert sheet.chk_keep_zero is not None
    assert sheet.chk_extra_div is not None


# ----------------------------------------------------------------------------
# TC7-103 — nạp / lưu
# ----------------------------------------------------------------------------
def test_tc7_103_scale_sheet_saves_and_clears(qtbot):
    scale = ScaleWidget("thang1")
    sheet = make_scale_sheet(qtbot, scale)

    model = scale.model
    model.put(ATTR_SCALE_REFERENCE, "truc1")
    model.put(ATTR_SCALE_SHOW_NAME, 1)
    model.put(ATTR_SCALE_SPACING, 2.5)
    model.put(ATTR_SCALE_AUTO_DIVISION, 1)
    model.put(ATTR_SCALE_UNIT, "V")
    model.put(ATTR_SCALE_UNIT_POS, SCALE_UNIT_POS_UNDER_RIGHT)
    model.put(ATTR_SCALE_KEEP_ZERO, 1)
    model.put(ATTR_SCALE_EXTRA_DIV, 1)
    model.put(ATTR_SCALE_VERTICAL, 1)

    sheet.load_properties(model)
    assert sheet.combo_ref.currentData() == "truc1"
    assert sheet.chk_show_name.isChecked()
    assert sheet.edit_spacing.text() == "2.5"
    assert sheet.chk_auto_division.isChecked()
    assert sheet.edit_unit.text() == "V"
    assert sheet.combo_unit_pos.currentData() == SCALE_UNIT_POS_UNDER_RIGHT
    assert sheet.chk_keep_zero.isChecked() and sheet.chk_extra_div.isChecked()
    assert sheet.rad_y.isChecked()
    # Có phần tử tham chiếu -> 2 đầu thang do hệ toạ độ quyết định
    assert not sheet.edit_min.isEnabled()

    # Đưa tất cả về mặc định: các khoá phải được xoá khỏi model.
    sheet.combo_ref.setCurrentIndex(0)
    sheet.chk_show_name.setChecked(False)
    sheet.edit_spacing.setText("")
    sheet.chk_auto_division.setChecked(False)
    sheet.edit_unit.setText("")
    sheet.combo_unit_pos.setCurrentIndex(0)
    sheet.chk_keep_zero.setChecked(False)
    sheet.chk_extra_div.setChecked(False)
    sheet.rad_x.setChecked(True)
    sheet.save_properties(model)

    for attr in (ATTR_SCALE_REFERENCE, ATTR_SCALE_SHOW_NAME, ATTR_SCALE_SPACING,
                 ATTR_SCALE_AUTO_DIVISION, ATTR_SCALE_UNIT, ATTR_SCALE_UNIT_POS,
                 ATTR_SCALE_KEEP_ZERO, ATTR_SCALE_EXTRA_DIV):
        assert attr not in model.data, attr
    assert model.get_int(ATTR_SCALE_VERTICAL, 0) == 0
    # Dải giá trị tường minh vẫn còn làm dự phòng
    assert model.contains(ATTR_SCALE_MIN) and model.contains(ATTR_SCALE_MAX)


# ----------------------------------------------------------------------------
# TC7-104 — tính vạch chia
# ----------------------------------------------------------------------------
def test_tc7_104_nice_steps_and_labels():
    assert scale_ticks.nice_step(0.4) == pytest.approx(0.5)
    assert scale_ticks.nice_step(2.22) == pytest.approx(2.0)
    assert scale_ticks.nice_step(7.0) == pytest.approx(10.0)
    assert scale_ticks.nice_step(0) == pytest.approx(1.0)
    assert scale_ticks.nice_step("x") == pytest.approx(1.0)

    # 10 đơn vị trên 180 px, mỗi vạch cách >= 40 px -> bước 2 (36 px)
    assert scale_ticks.auto_step(0, 10, 180, 40) == pytest.approx(2.0)
    assert scale_ticks.tick_values(0, 10, 2) == [0, 2, 4, 6, 8, 10]
    assert scale_ticks.tick_values(3, 9, 4) == [4.0, 8.0]
    assert scale_ticks.tick_values(10, 0, 2) == []

    # Nhãn: dải lớn dùng số mũ bội số 3, dải thường giữ nguyên
    assert scale_ticks.exponent_for(0, 2500) == 0
    assert scale_ticks.exponent_for(0, 2.5e6) == 6
    assert scale_ticks.exponent_for(0, 2.5e-4) == -6
    assert scale_ticks.exponent_for(0, 0) == 0
    assert scale_ticks.format_tick_label(2.5e6, 6) == "2.5"
    assert scale_ticks.format_tick_label(-0.0, 0) == "0"


# ----------------------------------------------------------------------------
# TC7-105 — 2 đầu thang lấy theo hệ toạ độ của phần tử tham chiếu
# ----------------------------------------------------------------------------
def test_tc7_105_reference_element_range(qtbot):
    axes = CoordinateWidget("truc1")
    scale = ScaleWidget("thang1")
    put_on_scene(axes, scale)
    axes.setPos(300.0, 300.0)
    scale.setPos(300.0, 300.0)

    # Không tham chiếu -> dùng scalemin / scalemax
    scale.model.put(ATTR_SCALE_MIN, 0.0)
    scale.model.put(ATTR_SCALE_MAX, 10.0)
    assert scale.value_range() == pytest.approx((0.0, 10.0))

    # Tham chiếu -> đọc toạ độ vật lý của 2 đầu thang qua to_world
    scale.model.put(ATTR_SCALE_REFERENCE, "truc1")
    p0, p1 = scale._geometry()
    s0 = scale.mapToScene(p0)
    s1 = scale.mapToScene(p1)
    w0 = axes.to_world(s0.x(), s0.y())
    w1 = axes.to_world(s1.x(), s1.y())
    vmin, vmax = scale.value_range()
    assert vmin == pytest.approx(min(w0[0], w1[0]))
    assert vmax == pytest.approx(max(w0[0], w1[0]))
    assert vmin < 0 < vmax          # thang nằm giữa trục -> có cả âm lẫn dương

    # Đổi sang thang đứng -> đọc trục y
    scale.model.put(ATTR_SCALE_VERTICAL, 1)
    p0, p1 = scale._geometry()
    s0 = scale.mapToScene(p0)
    s1 = scale.mapToScene(p1)
    w0 = axes.to_world(s0.x(), s0.y())
    w1 = axes.to_world(s1.x(), s1.y())
    vmin_v, vmax_v = scale.value_range()
    assert vmin_v == pytest.approx(min(w0[1], w1[1]))
    assert vmax_v == pytest.approx(max(w0[1], w1[1]))

    # Bỏ tham chiếu + "luôn giữ 0" -> kéo dải cho chứa 0
    scale.model.remove(ATTR_SCALE_REFERENCE)
    scale.model.put(ATTR_SCALE_MIN, 5.0)
    scale.model.put(ATTR_SCALE_MAX, 10.0)
    scale.model.put(ATTR_SCALE_KEEP_ZERO, 1)
    assert scale.value_range() == pytest.approx((0.0, 10.0))


# ----------------------------------------------------------------------------
# TC7-106 — thang cũ trong .pap giữ nguyên cách vẽ
# ----------------------------------------------------------------------------
def test_tc7_106_legacy_mode_untouched(qtbot):
    scale = ScaleWidget("thang1")
    # Không tham chiếu, không bật tuỳ chọn nào -> chế độ cũ
    assert not scale.pakma_mode()
    assert scale.scale_params()[:4] == (0.0, 10.0, 10, False)

    # Bật một tuỳ chọn bất kỳ của tsSkala -> chế độ vạch chia theo giá trị
    scale.model.put(ATTR_SCALE_UNIT, "A")
    assert scale.pakma_mode()
    assert scale.unit_text() == "A"
    scale.model.remove(ATTR_SCALE_UNIT)

    scale.model.put(ATTR_SCALE_AUTO_DIVISION, 1)
    assert scale.pakma_mode()
    assert scale.division_step(0.0, 10.0, 180.0) == pytest.approx(2.0)
    # StrichAbstand > 0 mà không bật tự động -> dùng đúng số đã nhập
    scale.model.put(ATTR_SCALE_SPACING, 0.5)
    assert scale.division_step(0.0, 10.0, 180.0) == pytest.approx(2.0)
    scale.model.remove(ATTR_SCALE_AUTO_DIVISION)
    assert scale.division_step(0.0, 10.0, 180.0) == pytest.approx(0.5)


# ----------------------------------------------------------------------------
# TC7-107 — dãy điện trở: f_l + bề rộng/nét tự động
# ----------------------------------------------------------------------------
def test_tc7_107_resistor_chain_factor_and_auto():
    chain = ResistorChainWidget("day1")
    base_len = chain.box_length()
    base_breadth = chain.chain_breadth()
    assert base_len > 0 and base_breadth > 0

    chain.model.put(ATTR_CHAIN_FACTOR_LENGTH, 1.5)
    assert chain.factor_length() == pytest.approx(1.5)
    assert chain.box_length() == pytest.approx(base_len * 1.5, rel=1e-6)

    # Ngoài khoảng 0..1.5 -> kẹp lại
    chain.model.put(ATTR_CHAIN_FACTOR_LENGTH, 9.0)
    assert chain.factor_length() == pytest.approx(1.5)

    # Bề rộng 0 = tự động = 0.35 * chiều dài ô (tối thiểu 2)
    chain.model.put(ATTR_BREADTH, 0.0)
    assert chain.chain_breadth() == pytest.approx(max(2.0, 0.35 * chain.box_length()))

    # Độ dày nét 0 = tự động = round(0.5 * sqrt(bề rộng)), tối thiểu 1
    chain.model.put(ATTR_BORDER, 0.0)
    width = chain.line_width()
    assert width >= 1.0
    assert width == pytest.approx(max(1.0, round(0.5 * (chain.chain_breadth() ** 0.5))))


# ----------------------------------------------------------------------------
# TC7-108 — tab "Rectangle" của dãy điện trở
# ----------------------------------------------------------------------------
def test_tc7_108_resistor_chain_sheet(qtbot):
    chain = ResistorChainWidget("day1")
    owner = FakeOwner(widget=chain)
    qtbot.addWidget(owner)
    sheet = ResistorChainSheet(owner)
    qtbot.addWidget(sheet)

    sheet.load_properties(chain.model)
    assert sheet.edit_count.text() == "4"
    assert float(sheet.edit_factor.text()) == pytest.approx(1.0)

    sheet.edit_factor.setText("1.2")
    sheet.edit_line_width.setText("0")
    sheet.edit_breadth.setText("30")
    sheet.save_properties(chain.model)
    assert chain.model.get_double(ATTR_CHAIN_FACTOR_LENGTH, 0.0) == pytest.approx(1.2)
    assert chain.model.get_double(ATTR_BORDER, -1.0) == pytest.approx(0.0)
    assert chain.model.get_double(ATTR_BREADTH, -1.0) == pytest.approx(30.0)
