# -*- coding: utf-8 -*-
"""
Kiểm thử cho gói 0.8.11 — quy ước hiển thị Y hướng LÊN ở lớp nhập liệu.

Bất biến cốt lõi: model/file .pap và engine VẪN theo JPAKMA (gốc trên-trái,
Y hướng xuống); chỉ hộp thoại Position + badge tọa độ chuột hiển thị theo
quy ước vật lý (số dương = đi lên). Mọi phép lật đi qua util.coord_convention
(một nguồn duy nhất), công thức yterm không bị lật.

  TC7-121  Ô Y số thuần: nạp model y-scene 250 -> hiện -250; nhập 50 -> lưu
           tọa độ scene -100 (vật lên trên); mở lại vẫn hiện 50 (round-trip).
  TC7-122  Chế độ Δ: Y₀=150 + dời 50 (user) -> model base -150, anchor -200,
           top-left -250; mở lại hiện đúng 150 / 50.
  TC7-123  Công thức Y (kèm <vat>.centery ...) lưu NGUYÊN VĂN, không đổi dấu.
  TC7-124  Badge tọa độ và ô nhập dùng chung helper (to_user_coords == -y_scene).
  TC7-125  Panel Đơn giản: dời +50 bám vật trên trục Y sinh "<A>.centery - 50"
           (cộng = xuống theo scene), trục X không đổi; đọc ngược hiện +50.
"""
from PyQt6.QtCore import QPointF

from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.simple_location_panel import SimpleLocationPanel
from gui.widget.rect_widget import RectWidget
from gui.widget.widget_view import WidgetView
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_BASE_Y, ATTR_HEIGHT, ATTR_POS_RELATIVE, ATTR_TERM_Y, ATTR_WIDTH,
    ATTR_X, ATTR_Y,
)
from util.coord_convention import y_scene_to_user, y_user_to_scene

from conftest import FakeOwner


# ---------------------------------------------------------------- helpers

def _sheet_for(qtbot, model):
    """OrtSheet thật gắn trên RectWidget đã có model chỉ định sẵn (ở chế độ Location)."""
    from util.constants import POS_SOURCE_LOCATION
    widget = RectWidget("Rechteck1")
    widget.model = model
    sheet = OrtSheet(owner=FakeOwner(model=model, widget=widget))
    qtbot.addWidget(sheet)
    sheet.load_properties(model)
    sheet.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    return widget, sheet


def _model_at(x, y, w=100, h=100):
    m = WidgetModel("Rechteck1")
    m.put(ATTR_X, x)
    m.put(ATTR_Y, y)
    m.put(ATTR_WIDTH, w)
    m.put(ATTR_HEIGHT, h)
    return m


# ------------------------------------------------------------------ test

def test_tc7_121_absolute_y_round_trip_sign_flip(qtbot):
    """Neo center của rect 100x100 tại scene y=250 -> hiện -250; nhập 50 -> -100."""
    _widget, sheet = _sheet_for(qtbot, _model_at(200, 200))
    assert sheet.edit_y.text() == "-250"          # 250 scene = 250 px DƯỚI gốc -> âm

    sheet.chk_delta.setChecked(False)
    sheet.edit_y.setText("50")                    # 50 px phía TRÊN gốc (vật lý)
    sheet.save_properties(sheet.get_owner().model)
    model = sheet.get_owner().model
    # anchor scene = -50 ; top-left = anchor - v*h = -50 - 50 = -100
    assert model.get(ATTR_Y) == -100
    assert model.get(ATTR_X) == 200               # trục X không bị động chạm

    sheet.load_properties(model)                  # mở lại -> vẫn thấy dấu hệ user
    assert sheet.edit_y.text() == "50"


def test_tc7_122_delta_mode_bases_are_user_convention(qtbot):
    """Δ: Y₀=150 + dời 50 (hệ user) -> scene base -150, anchor -200, top-left -250."""
    _widget, sheet = _sheet_for(qtbot, _model_at(200, 200))
    sheet.chk_delta.setChecked(True)
    sheet.edit_x0.setText("200")
    sheet.edit_y0.setText("150")
    sheet.edit_y.setText("50")
    sheet.save_properties(sheet.get_owner().model)
    model = sheet.get_owner().model
    assert model.get_int(ATTR_POS_RELATIVE, 0) == 1
    assert model.get(ATTR_BASE_Y) == -150
    assert model.get(ATTR_Y) == -250              # -200 anchor - 50 (v/2*h)

    sheet.load_properties(model)
    assert sheet.edit_y0.text() == "150"
    assert sheet.edit_y.text() == "50"            # độ dời dương = đi lên


def test_tc7_123_y_formula_stays_scene_convention(qtbot):
    """Công thức Y không bị lật dấu khi lưu hay khi nạp lại."""
    _widget, sheet = _sheet_for(qtbot, _model_at(200, 200))
    sheet.chk_delta.setChecked(False)
    formula = "<A>.centery - 50"
    sheet.edit_y.setText(formula)
    sheet.save_properties(sheet.get_owner().model)
    assert sheet.get_owner().model.get_string(ATTR_TERM_Y, "") == formula

    sheet.load_properties(sheet.get_owner().model)
    assert sheet.edit_y.text() == formula


def test_tc7_124_badge_and_dialog_share_one_helper():
    """to_user_coords (badge chuột) và ô nhập Position phải cùng một nguồn lật."""
    assert y_scene_to_user(300.0) == -300.0
    assert y_user_to_scene(300.0) == -300.0
    x, y = WidgetView.to_user_coords(QPointF(10.0, 300.0))
    assert (x, y) == (10.0, y_scene_to_user(300.0))


def test_tc7_125_simple_follow_offset_keeps_sign_in_user_space(qtbot):
    """Panel Đơn giản bám vật: +50 trên trục Y sinh '+ 50' vì cả centery và offset đều theo hệ Y hướng lên."""
    panel = SimpleLocationPanel()
    qtbot.addWidget(panel)
    panel.set_objects(["A"])
    panel.row_x.combo_object.setCurrentIndex(1)
    panel.row_y.combo_object.setCurrentIndex(1)
    panel.row_x.combo_anchor.setCurrentIndex(panel.row_x.combo_anchor.findData("centerx"))
    panel.row_y.combo_anchor.setCurrentIndex(panel.row_y.combo_anchor.findData("centery"))
    panel.row_x.edit_offset.setText("50")
    panel.row_y.edit_offset.setText("50")
    assert panel.term_x() == "<A>.centerx + 50"
    assert panel.term_y() == "<A>.centery + 50"

    # Đọc ngược đúng công thức đã lưu -> ô dời hiện lại dấu theo hệ user.
    ok = panel.set_terms("<A>.centerx + 50", "<A>.centery + 50", ["A"])
    assert ok
    assert panel.row_x.edit_offset.text() == "50"
    assert panel.row_y.edit_offset.text() == "50"
