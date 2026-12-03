# -*- coding: utf-8 -*-
"""Kiểm thử thống nhất tab Geometry (pos_source) và chuẩn hóa Anchor.

Xác nhận toàn bộ hợp đồng mới:
1. Mọi widget animation chỉ có DUY NHẤT 1 tab Geometry (không còn tab P1/P2/P3/Points rời).
2. Hình vẽ mới mặc định mở ở chế độ Đa điểm (P1/P2) theo lối tư duy PAKMA; file/model
   cũ có công thức xterm/yterm tự động mở ở chế độ 1 điểm & Kích thước (JPAKMA).
3. PointPickerWidget chuyển qua lại giữa P1/P2/P3 ngay trong tab Geometry.
4. Nguồn điều khiển duy nhất (ATTR_POS_SOURCE): runtime apply_simulation_step chỉ chạy
   ĐÚNG 1 nguồn (location HOẶC points), không bao giờ xung đột hay ghi đè lẫn nhau.
5. Anchor chuẩn dấu toán học thống nhất toàn hệ thống (Widget._apply_anchor_position,
   OrtSheet, WidgetWrapper.moveCenterTo, pms_script_generator): chọn 'bottom' + Y=0
   đặt đúng cạnh đáy lên Y=0.
6. Click Anchor trên số tĩnh giữ vật đứng yên và cập nhật X/Y; trên công thức giữ
   nguyên công thức và dịch điểm neo mới bám đúng công thức.
7. Mục Advanced (Delta + Shear) & Rotation vẫn hoạt động đầy đủ; i18n đồng bộ 3 ngôn ngữ
   và không có inline setStyleSheet trong ort_sheet.py / point_picker_widget.py.
"""
import json
from pathlib import Path

import pytest
from PyQt6.QtCore import QPointF

from conftest import put_on_scene
from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.point_binding_sheet import PointBindingSheet
from gui.dlg.polygon_points_sheet import PolygonPointsSheet
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.bar_widget import BarWidget
from gui.widget.button_widget import ButtonWidget
from gui.widget.circle_widget import CircleWidget
from gui.widget.clock_widget import ClockWidget
from gui.widget.line_widget import LineWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.scale_widget import ScaleWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.text_widget import TextWidget
from gui.widget.triangle_widget import TriangleWidget
from pme.script.widget_wrapper import WidgetWrapper
from util.constants import (
    ATTR_HEIGHT, ATTR_POS_SOURCE, ATTR_SELF_ANCHOR, ATTR_SHEAR_ANGLE,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_WIDTH, ATTR_X, ATTR_Y,
    POS_SOURCE_LOCATION, POS_SOURCE_POINTS,
)
from util.point_binding import MODE_ABSOLUTE, PointBinding, write_binding


def test_single_geometry_tab_no_duplicate_p1p2_tabs(qtbot):
    """Không còn tab P1/P2/P3/Points rời ở bất kỳ widget animation nào."""
    widgets = [
        RectWidget("r1"), OvalWidget("o1"), ClockWidget("cl1"),
        ScaleWidget("sc1"), TriangleWidget("tr1"), PolygonWidget("po1"),
        TextWidget("tx1"), ArrowWidget("ar1"), BarWidget("ba1"),
        LineWidget("ln1"), SpringWidget("sp1"), CircleWidget("ci1"),
    ]
    put_on_scene(*widgets)
    for w in widgets:
        dlg = w.create_property_dialog(parent=None)
        qtbot.addWidget(dlg)
        assert not any(isinstance(s, (PointBindingSheet, PolygonPointsSheet)) for s in dlg.sheets), (
            f"{type(w).__name__} không được có tab P1/P2/Points rời"
        )
        orts = [s for s in dlg.sheets if isinstance(s, OrtSheet)]
        assert len(orts) == 1, f"{type(w).__name__} phải có đúng 1 tab Geometry"


def test_default_pos_source_pakma_new_vs_jpakma_legacy(qtbot):
    """Hình vẽ mới mặc định là 'points' (PAKMA); model có xterm/yterm tự mở ở 'location' (JPAKMA);
    control UI (Button) luôn là 'location'."""
    r_new = RectWidget("r_new")
    r_old = RectWidget("r_old")
    btn = ButtonWidget("btn1")
    put_on_scene(r_new, r_old, btn)
    r_old.model.put(ATTR_TERM_X, "100 + 10*t")

    dlg_new = r_new.create_property_dialog(parent=None)
    dlg_old = r_old.create_property_dialog(parent=None)
    dlg_btn = btn.create_property_dialog(parent=None)
    for d in (dlg_new, dlg_old, dlg_btn):
        qtbot.addWidget(d)

    ort_new = next(s for s in dlg_new.sheets if isinstance(s, OrtSheet))
    ort_old = next(s for s in dlg_old.sheets if isinstance(s, OrtSheet))
    ort_btn = next(s for s in dlg_btn.sheets if isinstance(s, OrtSheet))

    assert ort_new.current_pos_source() == POS_SOURCE_POINTS
    assert ort_old.current_pos_source() == POS_SOURCE_LOCATION
    assert ort_btn.current_pos_source() == POS_SOURCE_LOCATION
    assert ort_btn.btn_source_points is None  # Control UI không hiện nút chuyển sang P1/P2


def test_point_picker_switches_active_point_in_geometry(qtbot):
    """PointPickerWidget chuyển nhanh P1 <-> P2 (Rect/Circle) và P1/P2/P3 (Triangle)."""
    rect = RectWidget("r_pick")
    tri = TriangleWidget("t_pick")
    put_on_scene(rect, tri)

    dlg_r = rect.create_property_dialog(parent=None)
    qtbot.addWidget(dlg_r)
    ort_r = next(s for s in dlg_r.sheets if isinstance(s, OrtSheet))
    assert ort_r.point_picker is not None
    assert set(ort_r.point_picker.buttons.keys()) == {"P1", "P2"}
    assert ort_r._point_stack.currentWidget() is ort_r.point_sheets["P1"]

    ort_r.point_picker.buttons["P2"].click()
    assert ort_r._point_stack.currentWidget() is ort_r.point_sheets["P2"]

    dlg_t = tri.create_property_dialog(parent=None)
    qtbot.addWidget(dlg_t)
    ort_t = next(s for s in dlg_t.sheets if isinstance(s, OrtSheet))
    assert set(ort_t.point_picker.buttons.keys()) == {"P1", "P2", "P3"}
    ort_t.point_picker.buttons["P3"].click()
    assert ort_t._point_stack.currentWidget() is ort_t.point_sheets["P3"]


def test_pos_source_mutual_exclusivity_at_runtime(qtbot):
    """Runtime apply_simulation_step chỉ chạy ĐÚNG nguồn pos_source đã chọn, không xung đột."""
    rect = RectWidget("r_excl")
    put_on_scene(rect)
    rect.model.put(ATTR_X, 0)
    rect.model.put(ATTR_Y, 0)
    rect.model.put(ATTR_WIDTH, 40)
    rect.model.put(ATTR_HEIGHT, 40)
    # Gài đồng thời cả công thức Location lẫn biến P1/P2 để kiểm chứng không đá nhau:
    rect.model.put(ATTR_TERM_X, "500")
    rect.model.put(ATTR_TERM_Y, "0")
    write_binding(rect.model, "P1", PointBinding(mode=MODE_ABSOLUTE, var_x="vx", factor_x=10.0, y=0.0))
    write_binding(rect.model, "P2", PointBinding(mode=MODE_ABSOLUTE, x=140.0, y=40.0))
    rect.update_from_model()

    # 1. Chọn 'location' -> chỉ xterm=500 chạy (tâm X=500), P1 var_x=10*5=50 bị bỏ qua.
    rect.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    rect.apply_simulation_step(1.0, {"t": 1.0, "vx": 5.0})
    assert rect.pos().x() == pytest.approx(500.0, abs=1e-4)

    # 2. Chuyển sang 'points' -> chỉ P1/P2 chạy (P1.x=50, P2.x=140 -> tâm=95), xterm=500 bị bỏ qua.
    rect.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    rect.apply_simulation_step(1.0, {"t": 1.0, "vx": 5.0})
    assert rect.pos().x() == pytest.approx(95.0, abs=1e-4)


def test_anchor_sign_matches_widget_wrapper_and_bottom_sits_on_zero(qtbot):
    """Chọn neo 'bottom' + Y=0: cạnh đáy nằm ĐÚNG trên đường Y=0; khớp 100% với WidgetWrapper."""
    rect = RectWidget("r_bot")
    put_on_scene(rect)
    rect.model.put(ATTR_X, 100)
    rect.model.put(ATTR_Y, 100)
    rect.model.put(ATTR_WIDTH, 80)
    rect.model.put(ATTR_HEIGHT, 60)
    rect.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    rect.update_from_model()

    dlg = rect.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    assert ort.current_pos_source() == POS_SOURCE_LOCATION

    # Chọn neo 'bottom' khi đang tĩnh -> vật đứng yên, Y hiển thị cạnh đáy (-160)
    pos_before = QPointF(rect.pos())
    ort._anchor_buttons["bottom"].click()
    assert rect.pos() == pos_before
    assert float(ort.edit_y.text()) == pytest.approx(-160.0)

    # Nhập Y=0 -> cạnh đáy phải đáp xuống Y=0 (tâm nằm phía trên tại scene Y = -30, top-left Y = -60)
    ort.edit_y.setText("0")
    dlg.save_properties()
    rect.update_from_model()
    assert rect.model.get_string(ATTR_SELF_ANCHOR) == "bottom"
    assert float(rect.model.get(ATTR_Y)) == pytest.approx(-60.0)
    bottom_scene = rect.mapToScene(rect.self_anchor_local_point("bottom"))
    assert bottom_scene.y() == pytest.approx(0.0, abs=1e-4)

    # WidgetWrapper.moveCenterTo(140, 0) phải đặt đáy ở ĐÚNG cùng tọa độ scene Y=0!
    wrapper = WidgetWrapper(rect, rect.scene(), None)
    wrapper.moveCenterTo(140.0, 0.0)
    assert float(rect.model.get(ATTR_Y)) == pytest.approx(-60.0)


def test_anchor_click_on_formula_snaps_new_anchor_without_losing_formula(qtbot):
    """Khi X/Y là công thức, click đổi Anchor giữ nguyên công thức và dời điểm neo mới tới giá trị công thức."""
    rect = RectWidget("r_form")
    put_on_scene(rect)
    rect.model.put(ATTR_X, 100)
    rect.model.put(ATTR_Y, 100)
    rect.model.put(ATTR_WIDTH, 80)
    rect.model.put(ATTR_HEIGHT, 60)
    rect.model.put(ATTR_TERM_X, "200 + 0")
    rect.model.put(ATTR_TERM_Y, "0 + 0")
    rect.update_from_model()

    dlg = rect.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    assert ort.current_pos_source() == POS_SOURCE_LOCATION

    ort._anchor_buttons["bottom"].click()
    assert ort.edit_x.text() == "200 + 0"
    assert ort.edit_y.text() == "0 + 0"
    bottom_scene = rect.mapToScene(rect.self_anchor_local_point("bottom"))
    assert bottom_scene.x() == pytest.approx(200.0, abs=1e-3)
    assert bottom_scene.y() == pytest.approx(0.0, abs=1e-3)


def test_advanced_shear_still_works_in_points_mode(qtbot):
    """Mục Advanced (Shear) vẫn mở và lưu được kể cả khi đang ở chế độ Đa điểm (P1/P2)."""
    rect = RectWidget("r_shear")
    put_on_scene(rect)
    dlg = rect.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    assert ort.current_pos_source() == POS_SOURCE_POINTS
    assert ort.btn_advanced.isHidden() is False
    assert ort._rel_row.isHidden() is True

    ort.reveal_advanced()
    ort.angles.edit_shear.setText("15")
    dlg.save_properties()
    assert float(rect.model.get(ATTR_SHEAR_ANGLE)) == pytest.approx(15.0)


def test_i18n_parity_and_no_inline_qss():
    """Đảm bảo 100% đồng bộ khóa i18n mới (en/vi/de) và không còn inline setStyleSheet."""
    root = Path(__file__).resolve().parents[1]
    en = json.loads((root / "resources" / "i18n" / "en.json").read_text(encoding="utf-8"))["dialog"]
    vi = json.loads((root / "resources" / "i18n" / "vi.json").read_text(encoding="utf-8"))["dialog"]
    de = json.loads((root / "resources" / "i18n" / "de.json").read_text(encoding="utf-8"))["dialog"]

    required_keys = [
        "pos_source_label", "pos_source_points", "pos_source_points_tri",
        "pos_source_points_poly", "pos_source_point_single", "pos_source_location",
        "select_point", "self_anchor_topleft", "self_anchor_top",
        "self_anchor_topright", "self_anchor_left", "self_anchor_center",
        "self_anchor_right", "self_anchor_bottomleft", "self_anchor_bottom",
        "self_anchor_bottomright", "self_anchor_apex", "self_anchor_p0",
        "self_anchor_p1", "self_anchor_p2",
    ]
    for k in required_keys:
        assert k in en and en[k], f"Missing en.json dialog.{k}"
        assert k in vi and vi[k], f"Missing vi.json dialog.{k}"
        assert k in de and de[k], f"Missing de.json dialog.{k}"

    import re
    for rel in (
        "gui/dlg/ort_sheet.py",
        "gui/dlg/point_picker_widget.py",
        "gui/dlg/point_binding_sheet.py",
        "gui/dlg/polygon_points_sheet.py",
        "gui/dlg/polygon_vertex_picker.py",
        "gui/dlg/polygon_formula_vertices_panel.py",
        "gui/widget/element_name_tag.py",
    ):
        src = (root / rel).read_text(encoding="utf-8")
        assert "setStyleSheet(" not in src, f"Inline setStyleSheet found in {rel}"
        assert not re.findall(r"#[0-9A-Fa-f]{6}", src), f"Hardcoded hex color found in {rel}"


def test_point_binding_value_fields_readonly_and_factor_editable(qtbot):
    """Trong Points (P1/P2), mọi ô Value (Fixed number) đều read-only;
    khi chọn biến Model thì ô Factor/Phi0 vẫn cho phép chỉnh sửa bình thường."""
    rect = RectWidget("rect1")
    put_on_scene(rect)
    dlg = rect.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)

    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    assert "&" not in ort.btn_source_location.text()
    p1 = ort.point_sheets["P1"]

    for ed in (p1.edit_x, p1.edit_y, p1.edit_dx, p1.edit_dy,
               p1.edit_relto_x, p1.edit_relto_y):
        assert ed.isReadOnly() is True

    for fac in (p1.edit_abs_factor_x, p1.edit_abs_factor_y,
                p1.edit_ref_factor_x, p1.edit_ref_factor_y,
                p1.edit_relto_factor_x, p1.edit_relto_factor_y,
                p1.edit_abs_phi0, p1.edit_ref_phi0, p1.edit_relto_phi0):
        assert fac.isReadOnly() is False


def test_polygon_points_sheet_readonly_when_fixed_editable_when_var(qtbot):
    """PolygonPointsSheet: cột X/Y read-only khi Fixed number, mở chỉnh Factor khi chọn biến."""
    from gui.widget.polygon_widget import PolygonWidget
    poly = PolygonWidget("poly1")
    put_on_scene(poly)
    dlg = poly.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ps = ort.polygon_points_sheet
    assert ps is not None and len(ps._rows) >= 3
    _, _, _, x_edit, y_edit = ps._rows[0]
    var_x_cb, var_y_cb = ps._var_rows[0]
    assert x_edit.isReadOnly() is True
    assert y_edit.isReadOnly() is True
    var_x_cb.addItem("t_var", "t_var")
    var_x_cb.setCurrentIndex(var_x_cb.findData("t_var"))
    assert x_edit.isReadOnly() is False


def test_relative_mode_prefills_actual_offset_when_target_chosen(qtbot):
    """Relative: khi ô Value read-only và đang là 0, chọn vật đích tự điền
    khoảng lệch thực tế giữa hai điểm để không làm vật nhảy dính về (0, 0)."""
    from util.constants import ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT
    from util.point_binding import MODE_RELATIVE

    leader = RectWidget("leader")
    leader.model.put(ATTR_X, 50)
    leader.model.put(ATTR_Y, 100)
    leader.model.put(ATTR_WIDTH, 40)
    leader.model.put(ATTR_HEIGHT, 40)
    leader.update_from_model()

    follower = RectWidget("follower")
    follower.model.put(ATTR_X, 200)
    follower.model.put(ATTR_Y, 60)
    follower.model.put(ATTR_WIDTH, 40)
    follower.model.put(ATTR_HEIGHT, 40)
    follower.update_from_model()

    put_on_scene(leader, follower)

    dlg = follower.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    p1 = ort.point_sheets["P1"]

    p1._mode_buttons[MODE_RELATIVE].click()
    idx = p1.combo_object.findData("leader")
    assert idx > 0
    p1.combo_object.setCurrentIndex(idx)

    # P1(follower)=(200, 60), P1(leader)=(50, 100) -> dx = +150, dy_scene = -40 -> dy_user = +40
    assert float(p1.edit_dx.text()) == pytest.approx(150.0)
    assert float(p1.edit_dy.text()) == pytest.approx(40.0)

    dlg.save_properties()
    follower.update_from_model()
    assert float(follower.model.get(ATTR_X)) == pytest.approx(200.0)
    assert float(follower.model.get(ATTR_Y)) == pytest.approx(60.0)

