# -*- coding: utf-8 -*-
"""Kiểm chứng Live Preview toàn diện (0.11.3):
  - PointBindingSheet (Points P1/P2: Relative, Anchor Top/Center, Absolute <Obj>.prop)
  - PolygonPointsSheet (Polygon P1..PN với <Obj>.prop)
  - OrtSheet Formula (Location, Width, Height, Rotation °/rad, Shear)
  - Chuyển chế độ Points <-> Formula đồng bộ preview tức thì
  - Không làm bẩn model.data và Cancel (PropertyDialog.reject) khôi phục 100%.
"""
import pytest
from PyQt6.QtCore import QPointF

from conftest import put_on_scene
from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.property_dialog import PropertyDialog
from gui.widget.circle_widget import CircleWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.spring_widget import SpringWidget
from util.constants import (
    ATTR_POS_SOURCE, POS_SOURCE_LOCATION, POS_SOURCE_POINTS,
)
from util.point_binding import (
    MODE_ABSOLUTE, MODE_FIXED, MODE_RELATIVE, PointBinding, write_binding,
)


def test_point_binding_live_preview_spring_and_cancel_restores_cleanly():
    circle = CircleWidget(name="circle1")
    spring = SpringWidget(name="spring1")
    put_on_scene(circle, spring)
    circle.set_endpoints(QPointF(150.0, 300.0), QPointF(190.0, 300.0))  # R=40, Top=(150, 260)
    spring.set_endpoints(QPointF(150.0, 120.0), QPointF(240.0, 220.0))
    write_binding(spring.model, "P1", PointBinding(mode=MODE_FIXED))
    write_binding(spring.model, "P2", PointBinding(mode=MODE_FIXED))
    spring.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)

    orig_model = dict(spring.model.data)
    dlg = spring.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    # Mở dialog không làm dịch hình
    assert (spring.mapToScene(spring.p_to).x(), spring.mapToScene(spring.p_to).y()) == pytest.approx((240.0, 220.0))

    # Chọn P2 -> Relative -> circle1.P1 => tự giữ khoảng lệch hiện tại (không nhảy bất ngờ)
    ort.select_point("P2")
    ps2 = ort.point_sheets["P2"]
    ps2._mode_buttons[MODE_RELATIVE].click()
    ps2.combo_object.setCurrentIndex(ps2.combo_object.findData("circle1"))
    ps2.combo_point.setCurrentIndex(ps2.combo_point.findData("P1"))
    assert (spring.mapToScene(spring.p_to).x(), spring.mapToScene(spring.p_to).y()) == pytest.approx((240.0, 220.0), abs=1e-2)

    # Bấm Snap (0, 0) => lò xo nhảy ngay tới tâm circle1 (150, 300) TRƯỚC KHI bấm OK
    ps2.btn_ref_snap_zero.click()
    p2_live = spring.mapToScene(spring.p_to)
    assert (p2_live.x(), p2_live.y()) == pytest.approx((150.0, 300.0), abs=1e-2)
    assert dict(spring.model.data) == orig_model  # KHÔNG ghi bẩn model!

    # Đổi điểm neo sang Top (vẫn giữ Snap 0) => nhảy ngay lên đỉnh vành (150, 260)
    ps2.combo_point.setCurrentIndex(ps2.combo_point.findData("Top"))
    p2_top = spring.mapToScene(spring.p_to)
    assert (p2_top.x(), p2_top.y()) == pytest.approx((150.0, 260.0), abs=1e-2)

    # Đổi sang Absolute -> x = <circle1>.centerx => thẳng hàng X=150, giữ Y=220
    ps2._mode_buttons[MODE_ABSOLUTE].click()
    ps2.combo_abs_var_x.setCurrentIndex(ps2.combo_abs_var_x.findData("<circle1>.centerx"))
    p2_abs = spring.mapToScene(spring.p_to)
    assert (p2_abs.x(), p2_abs.y()) == pytest.approx((150.0, 220.0), abs=1e-2)
    assert dict(spring.model.data) == orig_model

    # Bấm Cancel (reject trực tiếp không qua open_properties_dialog) -> khôi phục nguyên trạng 100%
    dlg.reject()
    p2_restored = spring.mapToScene(spring.p_to)
    assert (p2_restored.x(), p2_restored.y()) == pytest.approx((240.0, 220.0), abs=1e-2)
    assert dict(spring.model.data) == orig_model


def test_ort_formula_live_preview_size_angle_shear_and_cancel():
    rect = RectWidget(name="rect1")
    put_on_scene(rect)
    rect.setPos(200.0, 180.0)
    orig_w, orig_h = rect.rect().width(), rect.rect().height()
    orig_rot = rect.rotation()
    orig_shear = getattr(rect, "_shear_deg", 0.0)
    orig_model = dict(rect.model.data)

    dlg = rect.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    # Khi đang ở Points, _preview_location phải bị chặn không được dời vật
    assert ort.current_pos_source() == POS_SOURCE_POINTS
    ort.edit_x.setText("400")
    ort._preview_location(force=True)
    assert rect.pos().x() == pytest.approx(200.0, abs=1e-2)

    # Chuyển sang Formula -> preview Size (Width/Height), Rotation, Shear mà không ghi model
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=True)
    ort.edit_w.setText("160")
    ort.edit_h.setText("90")
    ort._live_preview_size()
    assert rect.rect().width() == pytest.approx(160.0, abs=1e-2)
    assert rect.rect().height() == pytest.approx(90.0, abs=1e-2)

    ort.angles.edit_angle.setText("30")
    ort._live_preview_angle()
    assert rect.rotation() == pytest.approx(30.0, abs=1e-2)

    ort.angles.edit_shear.setText("15")
    ort._live_preview_shear()
    assert getattr(rect, "_shear_deg", 0.0) == pytest.approx(15.0, abs=1e-2)
    assert dict(rect.model.data) == orig_model

    # Cancel -> trả toàn bộ Width, Height, Rotation, Shear và model về ban đầu
    dlg.reject()
    assert rect.rect().width() == pytest.approx(orig_w, abs=1e-2)
    assert rect.rect().height() == pytest.approx(orig_h, abs=1e-2)
    assert rect.rotation() == pytest.approx(orig_rot, abs=1e-2)
    assert getattr(rect, "_shear_deg", 0.0) == pytest.approx(orig_shear, abs=1e-2)
    assert dict(rect.model.data) == orig_model


def test_mode_switch_points_to_formula_and_back_syncs_live_preview():
    spring = SpringWidget(name="spr_sw")
    put_on_scene(spring)
    spring.set_endpoints(QPointF(100.0, 100.0), QPointF(200.0, 100.0))
    write_binding(spring.model, "P1", PointBinding(mode=MODE_FIXED))
    write_binding(spring.model, "P2", PointBinding(mode=MODE_FIXED))
    spring.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    orig_model = dict(spring.model.data)

    dlg = spring.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    # Chuyển sang Formula và sửa X2 = 320 -> preview di chuyển sang 320
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=True)
    ort.edit_end_x.setText("320")
    ort._live_preview_fromto()
    assert spring.mapToScene(spring.p_to).x() == pytest.approx(320.0, abs=1e-2)

    # Bấm quay lại Points (P1/P2) -> preview trả ngay về (200, 100) theo cấu hình Points
    ort.set_pos_source(POS_SOURCE_POINTS, sync_refit=True)
    assert spring.mapToScene(spring.p_to).x() == pytest.approx(200.0, abs=1e-2)
    assert dict(spring.model.data) == orig_model
    dlg.reject()


def test_polygon_points_sheet_live_preview_and_cancel():
    circle = CircleWidget(name="circ_poly")
    poly = PolygonWidget(name="poly_lp")
    put_on_scene(circle, poly)
    circle.set_endpoints(QPointF(310.0, 190.0), QPointF(340.0, 190.0))
    orig_model = dict(poly.model.data)

    dlg = poly.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ps = ort.polygon_points_sheet
    assert ps is not None
    _pt, mode_cb, _ref_cb, _xe, _ye = ps._rows[0]
    vx_cb, vy_cb = ps._var_rows[0]
    mode_cb.setCurrentIndex(mode_cb.findData(MODE_ABSOLUTE))
    vx_cb.setCurrentIndex(vx_cb.findData("<circ_poly>.centerx"))
    vy_cb.setCurrentIndex(vy_cb.findData("<circ_poly>.centery"))

    # Đỉnh P1 preview nhảy tới (310, 190) nhưng model không bị ghi bẩn
    assert getattr(poly, "_preview_points", None) is not None
    p1_scene = poly.mapToScene(poly._preview_points[0])
    assert (p1_scene.x(), p1_scene.y()) == pytest.approx((310.0, 190.0), abs=1e-2)
    assert dict(poly.model.data) == orig_model

    # Cancel -> xóa _preview_points và giữ nguyên model
    dlg.reject()
    assert getattr(poly, "_preview_points", None) is None
    assert dict(poly.model.data) == orig_model
