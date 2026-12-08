# -*- coding: utf-8 -*-
"""Hồi quy bộ chọn 2 bước (Đối tượng -> Thuộc tính), lọc thuộc tính theo ngữ cảnh,
và dọn dẹp khối Null point trên PointBindingSheet & PolygonPointsSheet.
"""
import os
import sys

import pytest
from PyQt6.QtWidgets import QGraphicsScene, QWidget

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from gui.dlg.axis_var_selector import AxisVarSelector, OBJ_DATA_PREFIX
from gui.dlg.point_binding_sheet import PointBindingSheet, collect_anim_ref_entries
from gui.dlg.polygon_points_sheet import PolygonPointsSheet
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.video_widget import VideoWidget
from util.constants import ATTR_NULL_MODE, ATTR_NULL_POINT, ATTR_NULL_TARGET
from util.point_binding import (
    MODE_ABSOLUTE,
    MODE_RELATIVE,
    MODE_RELTO,
    NULL_MODE_ABSOLUTE,
    NULL_MODE_NONE,
    NULL_MODE_RELATIVE,
    PointBinding,
    point_attr,
    write_binding,
)


class _FakeOwner(QWidget):
    def __init__(self, model, widget, exported=()):
        super().__init__()
        self.model = model
        self.widget = widget
        self._exported_vars_cache = list(exported)
        self.sheets = []


def _put_on_scene(*widgets):
    scene = QGraphicsScene()
    for w in widgets:
        scene.addItem(w)
    return scene


def test_two_step_selector_stays_compact_and_exposes_full_widget_catalog(qtbot):
    """Combo 1 chỉ liệt kê tên đối tượng (không phình theo số thuộc tính),
    Combo 2 chỉ hiện khi chọn đối tượng và nạp đủ catalog_for_widget (kể cả Video)."""
    host = RectWidget(name="Host")
    ball = OvalWidget(name="Ball")
    video = VideoWidget(name="Clip1")
    gauge = AnalogGaugeWidget(name="Meter1")
    extra_rects = [RectWidget(name=f"Box{i}") for i in range(10)]
    scene = _put_on_scene(host, ball, video, gauge, *extra_rects)

    owner = _FakeOwner(host.model, host, exported=["t", "vx", "Ball"])
    ps = PointBindingSheet(owner=owner, point_name="P1", geometry=host.point_adapter())
    qtbot.addWidget(ps)
    ps.load_properties(host.model)

    sel_x = ps.combo_abs_var_x
    sel_y = ps.combo_abs_var_y
    assert isinstance(sel_x, AxisVarSelector)

    # Mặc định Fixed number -> Combo 2 ẩn
    assert sel_x.currentData() == ""
    assert sel_x.prop_combo.isHidden()

    # Combo 1 gọn: 1 Fixed + 1 header Model + 3 model vars + 1 header Anim + 13 objects = 19 mục
    # (thay vì 13 * 16 = 200+ mục đổ phẳng!)
    assert sel_x.source_combo.count() == 19
    for i in range(sel_x.source_combo.count()):
        data = sel_x.source_combo.itemData(i)
        if isinstance(data, str) and data.startswith(OBJ_DATA_PREFIX):
            assert "." not in data

    # Tránh đụng tên giữa biến mô hình "Ball" và đối tượng Animation "Ball"
    model_ball_idx = sel_x.findData("Ball")
    obj_ball_idx = sel_x.find_object("Ball")
    assert model_ball_idx > 0
    assert obj_ball_idx > 0
    assert model_ball_idx != obj_ball_idx

    # Chọn biến mô hình "Ball" -> trả "Ball", Combo 2 vẫn ẩn
    sel_x.setCurrentIndex(model_ball_idx)
    assert sel_x.currentData() == "Ball"
    assert sel_x.prop_combo.isHidden()

    # Chọn đối tượng Animation "Ball" trên trục X / Y -> tự gợi ý centerx / centery
    sel_x.setCurrentIndex(obj_ball_idx)
    assert not sel_x.prop_combo.isHidden()
    assert sel_x.currentData() == "<Ball>.centerx"

    sel_y.setCurrentIndex(sel_y.find_object("Ball"))
    assert not sel_y.prop_combo.isHidden()
    assert sel_y.currentData() == "<Ball>.centery"

    # Chọn VideoWidget -> Combo 2 có đủ duration, fps, totalframes, currentframe, KHÔNG có x/y dư
    assert sel_x.select_object("Clip1", "duration")
    assert sel_x.currentData() == "<Clip1>.duration"
    for tok in ("duration", "fps", "totalframes", "currentframe", "startframe", "width", "centerx"):
        assert sel_x.find_prop(tok) >= 0, f"Thiếu thuộc tính Video '{tok}'"
    assert sel_x.find_prop("x") < 0
    assert sel_x.find_prop("y") < 0

    # collect_anim_ref_entries cũng dùng chung catalog_for_widget -> có <Clip1>.duration
    all_refs = collect_anim_ref_entries(host, allow_anchors=True)
    assert "<Clip1>.duration" in all_refs
    assert "<Meter1>.value" in all_refs
    offset_refs = collect_anim_ref_entries(host, allow_anchors=False)
    assert "<Clip1>.duration" in offset_refs
    assert "<Ball>.centerx" not in offset_refs


def test_context_filtering_excludes_anchors_on_offset_modes_and_preserves_legacy(qtbot):
    """Absolute+Constant cho chọn cả anchor; Relative / Rel. to / Displace / Polar
    lọc bỏ anchor để tránh cộng kép toạ độ, nhưng vẫn giữ nguyên file .pap cũ."""
    host = RectWidget(name="Host")
    ball = OvalWidget(name="Ball")
    spring = SpringWidget(name="Spring1")
    scene = _put_on_scene(host, ball, spring)

    owner = _FakeOwner(host.model, host, exported=["t"])
    ps = PointBindingSheet(owner=owner, point_name="P1", geometry=host.point_adapter())
    qtbot.addWidget(ps)
    ps.load_properties(host.model)

    # 1. Absolute + Cartesian + Constant -> CÓ anchor (centerx) và size (radius, width)
    ps._set_mode(MODE_ABSOLUTE)
    ps.r_abs_cartesian.setChecked(True)
    ps.combo_abs_kind.setCurrentIndex(ps.combo_abs_kind.findData("const"))
    ps.combo_abs_var_x.setCurrentIndex(ps.combo_abs_var_x.find_object("Ball"))
    assert ps.combo_abs_var_x.find_prop("centerx") >= 0
    assert ps.combo_abs_var_x.find_prop("topy") >= 0
    assert ps.combo_abs_var_x.find_prop("radius") >= 0
    assert ps.combo_abs_var_x.find_prop("width") >= 0

    # Đặt lại về Fixed rồi chuyển sang Displace -> mở Ball không còn anchor
    ps.combo_abs_var_x.setCurrentIndex(0)
    ps.combo_abs_kind.setCurrentIndex(ps.combo_abs_kind.findData("versatz"))
    ps.combo_abs_var_x.setCurrentIndex(ps.combo_abs_var_x.find_object("Ball"))
    assert ps.combo_abs_var_x.find_prop("centerx") < 0
    assert ps.combo_abs_var_x.find_prop("topy") < 0
    assert ps.combo_abs_var_x.find_prop("width") >= 0
    assert ps.combo_abs_var_x.find_prop("radius") >= 0

    # Polar cũng lọc bỏ anchor
    ps.combo_abs_var_x.setCurrentIndex(0)
    ps.r_abs_polar.setChecked(True)
    ps.combo_abs_var_x.setCurrentIndex(ps.combo_abs_var_x.find_object("Spring1"))
    assert ps.combo_abs_var_x.find_prop("startx") < 0
    assert ps.combo_abs_var_x.find_prop("length") >= 0
    assert ps.combo_abs_var_x.find_prop("coils") >= 0

    # 2. Relative & Rel. to -> lọc bỏ anchor
    ps._set_mode(MODE_RELATIVE)
    ps.combo_object.setCurrentIndex(ps.combo_object.findData("Ball"))
    ps.combo_ref_var_x.setCurrentIndex(ps.combo_ref_var_x.find_object("Ball"))
    assert ps.combo_ref_var_x.find_prop("centerx") < 0
    assert ps.combo_ref_var_x.find_prop("radius") >= 0
    assert not ps.combo_ref_var_x.prop_combo.isHidden()

    # Bấm Snap (0, 0) -> trả về Fixed number và ẩn Combo 2
    ps.btn_ref_snap_zero.click()
    assert ps.combo_ref_var_x.currentData() == ""
    assert ps.combo_ref_var_x.prop_combo.isHidden()

    ps._set_mode(MODE_RELTO)
    ps.combo_relto_var_x.setCurrentIndex(ps.combo_relto_var_x.find_object("Ball"))
    assert ps.combo_relto_var_x.find_prop("centerx") < 0
    assert ps.combo_relto_var_x.find_prop("width") >= 0

    # 3. Tương thích ngược: mở file .pap cũ có Relative + var_x="<Ball>.centerx" vẫn giữ nguyên
    write_binding(
        host.model,
        "P1",
        PointBinding(mode=MODE_RELATIVE, target="Ball", ref_point="P1", var_x="<Ball>.centerx"),
    )
    ps.load_properties(host.model)
    assert ps.combo_ref_var_x.currentData() == "<Ball>.centerx"
    assert not ps.combo_ref_var_x.prop_combo.isHidden()


def test_absolute_null_box_hides_when_unused_and_omits_redundant_relative_null(qtbot):
    """Absolute: ẩn null_box khi Cartesian + Constant + Fixed number; hiện lại khi
    Displace / Polar / gắn biến; bỏ 'Relative null point' khỏi mặc định nhưng giữ file cũ."""
    host = RectWidget(name="Host")
    ball = OvalWidget(name="Ball")
    scene = _put_on_scene(host, ball)

    owner = _FakeOwner(host.model, host, exported=["x_var"])
    ps = PointBindingSheet(owner=owner, point_name="P1", geometry=host.point_adapter())
    qtbot.addWidget(ps)
    ps.load_properties(host.model)

    # Mặc định Absolute + Cartesian + Constant + Fixed number -> null_box ẨN
    ps._set_mode(MODE_ABSOLUTE)
    assert ps.null_box.isHidden()
    assert ps.combo_null_mode.findData(NULL_MODE_NONE) >= 0
    assert ps.combo_null_mode.findData(NULL_MODE_ABSOLUTE) >= 0
    assert ps.combo_null_mode.findData(NULL_MODE_RELATIVE) < 0

    # Đổi sang Displace -> null_box HIỆN
    ps.combo_abs_kind.setCurrentIndex(ps.combo_abs_kind.findData("versatz"))
    assert not ps.null_box.isHidden()

    # Quay về Constant -> null_box ẨN
    ps.combo_abs_kind.setCurrentIndex(ps.combo_abs_kind.findData("const"))
    assert ps.null_box.isHidden()

    # Đổi sang Polar -> null_box HIỆN
    ps.r_abs_polar.setChecked(True)
    assert not ps.null_box.isHidden()

    # Quay về Cartesian + Constant -> null_box ẨN
    ps.r_abs_cartesian.setChecked(True)
    assert ps.null_box.isHidden()

    # Gắn biến mô hình hoặc thuộc tính vật vào 1 trục -> null_box HIỆN
    ps.combo_abs_var_x.setCurrentIndex(ps.combo_abs_var_x.findData("x_var"))
    assert not ps.null_box.isHidden()
    ps.combo_abs_var_x.setCurrentIndex(0)
    assert ps.null_box.isHidden()

    assert ps.combo_abs_var_x.select_object("Ball", "centerx")
    assert not ps.null_box.isHidden()
    ps.combo_abs_var_x.setCurrentIndex(0)
    assert ps.null_box.isHidden()

    # Nạp file .pap cũ có p1_null_mode="relative" -> tự chèn lại mục legacy, đổi sang None thì gỡ bỏ
    host.model.put(point_attr("P1", "mode"), MODE_ABSOLUTE)
    host.model.put(point_attr("P1", "displace"), 1)
    host.model.put(point_attr("P1", ATTR_NULL_MODE), NULL_MODE_RELATIVE)
    host.model.put(point_attr("P1", ATTR_NULL_TARGET), "Ball")
    host.model.put(point_attr("P1", ATTR_NULL_POINT), "P1")
    ps.load_properties(host.model)
    assert not ps.null_box.isHidden()
    assert ps.combo_null_mode.currentData() == NULL_MODE_RELATIVE
    assert not ps.null_rel_row.isHidden()

    # Người dùng chủ động chuyển sang None -> mục legacy tự dọn sạch
    ps.combo_null_mode.setCurrentIndex(ps.combo_null_mode.findData(NULL_MODE_NONE))
    assert ps.combo_null_mode.findData(NULL_MODE_RELATIVE) < 0
    assert ps.null_rel_row.isHidden()


def test_polygon_points_sheet_two_step_selector_and_context_filter(qtbot):
    """PolygonPointsSheet: dùng bộ chọn 2 bước và lọc anchor theo mode từng đỉnh."""
    poly = PolygonWidget(name="Poly1")
    ball = OvalWidget(name="Ball1")
    clip = VideoWidget(name="Clip1")
    scene = _put_on_scene(poly, ball, clip)

    owner = _FakeOwner(poly.model, poly, exported=["vx"])
    sheet = PolygonPointsSheet(owner=owner)
    qtbot.addWidget(sheet)
    sheet.load_properties(poly.model)

    _pt, mode_cb, _ref_cb, _xe, _ye = sheet._rows[0]
    vx_sel, vy_sel = sheet._var_rows[0]
    assert isinstance(vx_sel, AxisVarSelector)
    assert vx_sel.prop_combo.isHidden()

    # Mode Absolute -> cho chọn cả anchor (centerx) lẫn thuộc tính Video (duration)
    mode_cb.setCurrentIndex(mode_cb.findData(MODE_ABSOLUTE))
    assert vx_sel.select_object("Ball1", "centerx")
    assert vx_sel.currentData() == "<Ball1>.centerx"
    assert not vx_sel.prop_combo.isHidden()
    assert vy_sel.select_object("Clip1", "duration")
    assert vy_sel.currentData() == "<Clip1>.duration"

    # Chuyển về Fixed number rồi đổi sang Relative -> lọc bỏ anchor, giữ width/radius/duration
    vx_sel.setCurrentIndex(0)
    vy_sel.setCurrentIndex(0)
    mode_cb.setCurrentIndex(mode_cb.findData(MODE_RELATIVE))
    obj_cb, _pt_cb, btn_snap, *_rest = sheet._target_rows[0]
    obj_cb.setCurrentIndex(obj_cb.findData("Ball1"))

    vx_sel.setCurrentIndex(vx_sel.find_object("Ball1"))
    assert vx_sel.find_prop("centerx") < 0
    assert vx_sel.find_prop("radius") >= 0
    assert not vx_sel.prop_combo.isHidden()

    # Snap (0, 0) ẩn Combo 2 và trả về Fixed number
    btn_snap.click()
    assert vx_sel.currentData() == ""
    assert vx_sel.prop_combo.isHidden()
