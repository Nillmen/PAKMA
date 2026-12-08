# -*- coding: utf-8 -*-
"""Bộ test bao phủ toàn diện 3 trụ cột mới (0.11.3):
  1. Trang Formula 2 điểm mút cho toàn bộ 7 widget 2 đầu (Arrow, Vector, Bar,
     Line, Spring, ResistorChain, Circle) — chế độ kép Points (P1/P2) | Formula.
  2. Ràng buộc kéo thông minh 3 lựa chọn (Update offset / Detach / Cancel) +
     nhận diện kéo nhóm cứng (rigid-group) cho hệ Point P1/P2 (body drag,
     kéo 1 đầu mút, co giãn góc).
  3. Điểm neo Animation trực tiếp (Center/Top/Bottom/Left/Right) trong Relative
     & Null point, và tham chiếu trực tiếp thuộc tính `<Obj>.prop` trong dropdown
     trục của PointBindingSheet & PolygonPointsSheet (kèm cascade, Play, cycle
     guard và rename propagation).
"""
import math
import pytest
from PyQt6.QtCore import QPointF

from conftest import FakeOwner, put_on_scene
from gui.control.widget_design_control import WidgetDesignControl
from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.point_binding_sheet import PointBindingSheet
from gui.dlg.polygon_points_sheet import PolygonPointsSheet
from gui.dlg.property_dialog import PropertyDialog
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.bar_widget import BarWidget
from gui.widget.circle_widget import CircleWidget
from gui.widget.line_widget import LineWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.resistor_chain_widget import ResistorChainWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.widget import Widget
from pme.pme_engine import PMEEngine
from util.constants import (
    ATTR_END_X_TERM, ATTR_END_Y_TERM, ATTR_IS_POLAR,
    ATTR_NULL_MODE, ATTR_NULL_POINT, ATTR_NULL_TARGET,
    ATTR_POS_SOURCE, ATTR_START_X_TERM, ATTR_START_Y_TERM,
    ATTR_TERM_ANGLE, ATTR_TERM_LENGTH, ATTR_TERM_X, ATTR_TERM_Y,
    HOTSPOT_FROM, HOTSPOT_TO, POS_SOURCE_LOCATION, POS_SOURCE_POINTS,
)
from gui.widget.resize_handle import HandlePosition
from util.point_binding import (
    MODE_ABSOLUTE, MODE_FIXED, MODE_RELATIVE, MODE_RELTO,
    NULL_MODE_RELATIVE, PointBinding,
    detach_point_bindings_to_fixed, find_broken_point_links,
    point_attr, read_binding, update_point_binding_offsets, write_binding,
)


# ============================================================================
# TRỤ CỘT 1: Chế độ kép Points (P1/P2) | Formula cho 7 đối tượng 2 điểm mút
# ============================================================================

@pytest.mark.parametrize("widget_cls", [
    ArrowWidget, VectorWidget, BarWidget, LineWidget,
    SpringWidget, ResistorChainWidget, CircleWidget,
])
def test_all_7_fromto_widgets_have_dual_mode_formula(widget_cls):
    w = widget_cls(name="ft1")
    put_on_scene(w)
    dlg = w.create_property_dialog()
    assert dlg is not None
    ort = next((s for s in dlg.sheets if isinstance(s, OrtSheet)), None)
    assert ort is not None
    assert ort._dual_mode is True
    assert ort._is_fromto is True
    assert ort.is_points_only is False
    # Mặc định widget mới mở ở Points (P1/P2), có thể chuyển sang Formula
    assert ort.current_pos_source() == POS_SOURCE_POINTS
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    assert ort.current_pos_source() == POS_SOURCE_LOCATION
    assert ort.edit_start_x is not None and ort.edit_end_x is not None
    assert ort.edit_length is not None and ort.edit_end_angle is not None


def test_spring_formula_cartesian_save_cascade_and_play():
    ball = OvalWidget(name="Ball")
    spring = SpringWidget(name="Spring1")
    put_on_scene(ball, spring)
    ball.setPos(220.0, 140.0)
    spring.set_endpoints(QPointF(100.0, 100.0), QPointF(180.0, 100.0))

    dlg = spring.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    ort.rb_fromto_cart.setChecked(True)
    ort.edit_start_x.setText("50")
    ort.edit_start_y.setText("-80")
    ort.edit_end_x.setText("<Ball>.centerx")
    ort.edit_end_y.setText("<Ball>.centery")
    ok, _w, msg = ort.validate_all_inputs()
    assert ok, msg
    ort.save_properties(spring.model)
    spring.update_from_model()

    assert spring.model.get_string(ATTR_POS_SOURCE) == POS_SOURCE_LOCATION
    assert spring.model.get_string(ATTR_END_X_TERM) == "<Ball>.centerx"
    assert spring.model.get_int(ATTR_IS_POLAR, 0) == 0

    p1 = spring.mapToScene(spring.p_from)
    p2 = spring.mapToScene(spring.p_to)
    assert (p1.x(), p1.y()) == pytest.approx((50.0, 80.0), abs=1e-3)
    assert (p2.x(), p2.y()) == pytest.approx((220.0, 140.0), abs=1e-3)

    # Kéo Ball -> Spring1 bám theo qua cascade_formula_updates
    ball.setPos(310.0, 190.0)
    Widget.cascade_formula_updates(ball)
    p2_after = spring.mapToScene(spring.p_to)
    assert (p2_after.x(), p2_after.y()) == pytest.approx((310.0, 190.0), abs=1e-3)

    # Chạy 1 bước simulation -> Spring1 tiếp tục bám sống theo Ball
    ball.setPos(400.0, 210.0)
    spring.apply_simulation_step(0.1, {})
    p2_sim = spring.mapToScene(spring.p_to)
    assert (p2_sim.x(), p2_sim.y()) == pytest.approx((400.0, 210.0), abs=1e-3)


def test_circle_and_spring_formula_polar_degrees_and_play():
    circle = CircleWidget(name="Circ1")
    put_on_scene(circle)
    circle.set_endpoints(QPointF(100.0, 200.0), QPointF(140.0, 200.0))

    dlg = circle.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    ort.rb_fromto_polar.setChecked(True)
    ort.rb_fromto_deg.setChecked(True)
    ort.edit_start_x.setText("150")
    ort.edit_start_y.setText("-200")
    ort.edit_length.setText("80")
    ort.edit_end_angle.setText("90")
    ok, _w, msg = ort.validate_all_inputs()
    assert ok, msg
    ort.save_properties(circle.model)
    circle.update_from_model()

    assert circle.model.get_int(ATTR_IS_POLAR, 0) == 1
    assert circle.radius() == pytest.approx(80.0, abs=1e-3)
    # 90 độ hướng LÊN trên hệ Y-lên -> scene y = 200 - 80 = 120
    p2 = circle.mapToScene(circle.p_to)
    assert (p2.x(), p2.y()) == pytest.approx((150.0, 120.0), abs=1e-2)

    # Chạy simulation với biểu thức bán kính động
    circle.model.put(ATTR_TERM_LENGTH, "r_dyn")
    circle.apply_simulation_step(0.1, {"r_dyn": 60.0})
    assert circle.radius() == pytest.approx(60.0, abs=1e-2)


def test_legacy_fromto_pap_model_auto_detects_formula_mode_and_mutual_exclusion():
    ball = OvalWidget(name="Ball")
    spring = SpringWidget(name="SpringLegacy")
    put_on_scene(ball, spring)
    ball.setPos(300.0, 180.0)
    spring.set_endpoints(QPointF(100.0, 100.0), QPointF(200.0, 100.0))
    # Mô phỏng file .pap cũ: có ATTR_END_X_TERM nhưng KHÔNG có ATTR_POS_SOURCE
    spring.model.put(ATTR_END_X_TERM, "<Ball>.centerx")
    spring.model.put(ATTR_END_Y_TERM, "<Ball>.centery")
    assert spring.effective_pos_source() == POS_SOURCE_LOCATION

    dlg = spring.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    assert ort.current_pos_source() == POS_SOURCE_LOCATION
    assert ort.edit_end_x.text().strip() == "<Ball>.centerx"

    # Chuyển sang Points (P1/P2): mutual exclusion -> apply_simulation_step KHÔNG dùng term Formula cũ
    write_binding(spring.model, "P1", PointBinding(mode=MODE_FIXED))
    write_binding(spring.model, "P2", PointBinding(mode=MODE_FIXED))
    spring.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    spring.set_endpoints(QPointF(100.0, 100.0), QPointF(150.0, 120.0))
    ball.setPos(500.0, 400.0)
    spring.apply_simulation_step(0.1, {})
    p2 = spring.mapToScene(spring.p_to)
    assert (p2.x(), p2.y()) == pytest.approx((150.0, 120.0), abs=1e-3)


def test_fromto_formula_live_preview_does_not_dirty_model_and_cycle_guard():
    s1 = SpringWidget(name="S1")
    s2 = SpringWidget(name="S2")
    put_on_scene(s1, s2)
    s1.set_endpoints(QPointF(50.0, 50.0), QPointF(150.0, 50.0))
    s2.set_endpoints(QPointF(150.0, 50.0), QPointF(250.0, 50.0))
    s2.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    s2.model.put(ATTR_START_X_TERM, "<S1>.endx")

    dlg = s1.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)

    # Live preview di chuyển hình trên canvas nhưng KHÔNG ghi model
    old_to = s1.model.get_point("to")
    ort.edit_end_x.setText("210")
    ort._live_preview_fromto()
    assert s1.mapToScene(s1.p_to).x() == pytest.approx(210.0, abs=1e-3)
    assert s1.model.get_point("to") == old_to

    # Vòng tham chiếu S1 <-> S2 bị Save Guard chặn
    ort.edit_end_x.setText("<S2>.startx")
    ok, _w, msg = ort.validate_all_inputs()
    assert not ok
    assert "S1" in msg.upper() or "s1" in msg.lower()


# ============================================================================
# TRỤ CỘT 2: Ràng buộc kéo thông minh 3 lựa chọn & Rigid-Group cho Point P1/P2
# ============================================================================

def _setup_relative_pair():
    a = RectWidget(name="RectA")
    b = RectWidget(name="RectB")
    put_on_scene(a, b)
    a.setPos(150.0, 150.0)   # w=100, h=60 -> P1=(100, 120)
    b.setPos(300.0, 150.0)   # P1=(250, 120), P2=(350, 180)
    a.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    b.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(b.model, "P1", PointBinding(
        mode=MODE_RELATIVE, target="RectA", ref_point="P1", dx=150.0, dy=0.0,
    ))
    write_binding(b.model, "P2", PointBinding(
        mode=MODE_RELTO, ref_point="P1", dx=100.0, dy=60.0,
    ))
    b._apply_point_binding_design()
    return a, b


def test_find_broken_point_links_skips_safe_modes_and_rigid_group():
    a, b = _setup_relative_pair()
    # 1. Kéo nhóm cứng (cả A và B cùng dịch +40, +20) -> 0 liên kết bị phá
    deltas_rigid = {"recta": (40.0, 20.0), "rectb": (40.0, 20.0)}
    assert find_broken_point_links(
        b.model, ("P1", "P2"), ("P1", "P2"), deltas_rigid, "RectB",
        own_delta=(40.0, 20.0), geometry=b.point_adapter(),
    ) == []

    # 2. Kéo riêng B (A đứng yên) -> P1 bị phá, P2 (Rel. to P1) KHÔNG bị phá
    deltas_alone = {"recta": (0.0, 0.0), "rectb": (30.0, -15.0)}
    broken = find_broken_point_links(
        b.model, ("P1", "P2"), ("P1", "P2"), deltas_alone, "RectB",
        own_delta=(30.0, -15.0), geometry=b.point_adapter(),
    )
    assert len(broken) == 1
    assert broken[0]["point"] == "P1"
    assert broken[0]["kind"] == "relative"
    assert broken[0]["can_update_offset"] is True
    assert broken[0]["rel_shift"] == pytest.approx((30.0, -15.0))

    # 3. Fixed / Absolute thuần biến Model -> không cảnh báo
    c = RectWidget(name="RectC")
    put_on_scene(c)
    write_binding(c.model, "P1", PointBinding(mode=MODE_FIXED))
    write_binding(c.model, "P2", PointBinding(mode=MODE_ABSOLUTE, var_x="x_model"))
    assert find_broken_point_links(
        c.model, ("P1", "P2"), ("P1", "P2"), {"rectc": (50.0, 50.0)}, "RectC",
        own_delta=(50.0, 50.0), geometry=c.point_adapter(),
    ) == []


def test_body_drag_point_link_guard_cancel_update_offset_and_detach(monkeypatch):
    # --- (a) Cancel: khôi phục vị trí + giữ nguyên dx/dy ---
    a, b = _setup_relative_pair()
    ctrl = WidgetDesignControl(panel=a.scene())
    old_b_pos = QPointF(b.scenePos())
    ctrl.is_dragging = True
    ctrl.start_positions = {b: old_b_pos}
    ctrl._press_positions = {a: QPointF(a.scenePos()), b: old_b_pos}
    ctrl._move_model_snapshots = {b: dict(b.model.data)}
    b.setPos(old_b_pos + QPointF(45.0, 25.0))
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, _aff: "cancel"))
    ctrl.mouse_release(None)
    assert b.scenePos() == pytest.approx(old_b_pos)
    assert read_binding(b.model, "P1", b.point_adapter()).dx == pytest.approx(150.0)

    # --- (b) Update offset: giữ Relative, cập nhật dx += 45, dy += 25 ---
    ctrl.is_dragging = True
    ctrl.start_positions = {b: old_b_pos}
    ctrl._press_positions = {a: QPointF(a.scenePos()), b: old_b_pos}
    ctrl._move_model_snapshots = {b: dict(b.model.data)}
    b.setPos(old_b_pos + QPointF(45.0, 25.0))
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, _aff: "update_offset"))
    ctrl.mouse_release(None)
    bnd = read_binding(b.model, "P1", b.point_adapter())
    assert bnd.mode == MODE_RELATIVE
    assert bnd.target == "RectA"
    assert (bnd.dx, bnd.dy) == pytest.approx((195.0, 25.0))
    # Kéo RectA sau đó -> RectB vẫn bám theo với độ lệch mới (195, 25)
    a.setPos(a.scenePos() + QPointF(10.0, 0.0))
    Widget.cascade_formula_updates(a)
    assert b.point_adapter().read_point(b.model, "P1") == pytest.approx((305.0, 145.0))

    # --- (c) Detach: chuyển sang Fixed, RectA kéo không còn kéo RectB ---
    cur_b = QPointF(b.scenePos())
    ctrl.is_dragging = True
    ctrl.start_positions = {b: cur_b}
    ctrl._press_positions = {a: QPointF(a.scenePos()), b: cur_b}
    ctrl._move_model_snapshots = {b: dict(b.model.data)}
    b.setPos(cur_b + QPointF(20.0, 10.0))
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, _aff: "detach"))
    ctrl.mouse_release(None)
    bnd2 = read_binding(b.model, "P1", b.point_adapter())
    assert bnd2.mode == MODE_FIXED
    assert bnd2.target == ""
    pos_after_detach = QPointF(b.scenePos())
    a.setPos(a.scenePos() + QPointF(100.0, 0.0))
    Widget.cascade_formula_updates(a)
    assert b.scenePos() == pytest.approx(pos_after_detach)


def test_rigid_group_chain_points_no_warning(monkeypatch):
    """Chuỗi 3 tầng C <- B <- A ở chế độ Points: chọn A + C kéo -> B bám theo -> KHÔNG cảnh báo."""
    a = RectWidget(name="ChainA")
    b = RectWidget(name="ChainB")
    c = RectWidget(name="ChainC")
    put_on_scene(a, b, c)
    a.setPos(100.0, 100.0)
    b.setPos(220.0, 100.0)
    c.setPos(340.0, 100.0)
    for w in (a, b, c):
        w.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(b.model, "P1", PointBinding(mode=MODE_RELATIVE, target="ChainA", ref_point="P1", dx=120.0, dy=0.0))
    write_binding(b.model, "P2", PointBinding(mode=MODE_RELTO, ref_point="P1", dx=100.0, dy=60.0))
    write_binding(c.model, "P1", PointBinding(mode=MODE_RELATIVE, target="ChainB", ref_point="P1", dx=120.0, dy=0.0))
    write_binding(c.model, "P2", PointBinding(mode=MODE_RELTO, ref_point="P1", dx=100.0, dy=60.0))
    b._apply_point_binding_design()
    c._apply_point_binding_design()

    called = []
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, aff: called.append(aff) or "cancel"))

    ctrl = WidgetDesignControl(panel=a.scene())
    press = {w: QPointF(w.scenePos()) for w in (a, b, c)}
    ctrl.is_dragging = True
    ctrl.start_positions = {a: press[a], c: press[c]}
    ctrl._press_positions = dict(press)
    a.setPos(press[a] + QPointF(50.0, 30.0))
    c.setPos(press[c] + QPointF(50.0, 30.0))
    Widget.cascade_formula_updates(a)
    ctrl.mouse_release(None)
    assert called == []


def test_endpoint_drag_and_corner_resize_point_link_guard(monkeypatch):
    # --- 1-endpoint drag trên SpringWidget ---
    ball = OvalWidget(name="Ball1")
    spring = SpringWidget(name="Spr1")
    put_on_scene(ball, spring)
    ball.setPos(250.0, 150.0)
    spring.set_endpoints(QPointF(100.0, 150.0), QPointF(250.0, 150.0))
    spring.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(spring.model, "P1", PointBinding(mode=MODE_FIXED))
    write_binding(spring.model, "P2", PointBinding(
        mode=MODE_RELATIVE, target="Ball1", ref_point="Center", dx=0.0, dy=0.0,
    ))

    # Kéo P1 (Fixed) -> KHÔNG hỏi guard
    asked = []
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, aff: asked.append(aff) or "cancel"))
    spring.start_dragging_endpoint(HOTSPOT_FROM, QPointF(100.0, 150.0))
    spring.continue_dragging_endpoint(HOTSPOT_FROM, QPointF(80.0, 160.0))
    spring.end_dragging_endpoint(HOTSPOT_FROM, QPointF(80.0, 160.0))
    assert asked == []

    # Kéo P2 (Relative -> Ball1.Center) + Cancel -> phục hồi về (250, 150)
    spring.start_dragging_endpoint(HOTSPOT_TO, QPointF(250.0, 150.0))
    spring.continue_dragging_endpoint(HOTSPOT_TO, QPointF(300.0, 190.0))
    spring.end_dragging_endpoint(HOTSPOT_TO, QPointF(300.0, 190.0))
    assert len(asked) == 1
    p2_restored = spring.mapToScene(spring.p_to)
    assert (p2_restored.x(), p2_restored.y()) == pytest.approx((250.0, 150.0), abs=1e-2)

    # Kéo P2 + Update offset -> dx=50, dy=40, giữ Relative
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, _aff: "update_offset"))
    spring.start_dragging_endpoint(HOTSPOT_TO, QPointF(250.0, 150.0))
    spring.continue_dragging_endpoint(HOTSPOT_TO, QPointF(300.0, 190.0))
    spring.end_dragging_endpoint(HOTSPOT_TO, QPointF(300.0, 190.0))
    b_p2 = read_binding(spring.model, "P2", spring.point_adapter())
    assert b_p2.mode == MODE_RELATIVE
    assert (b_p2.dx, b_p2.dy) == pytest.approx((50.0, 40.0), abs=1e-2)

    # --- Corner resize trên RectWidget ---
    a, rect = _setup_relative_pair()
    write_binding(rect.model, "P2", PointBinding(mode=MODE_FIXED))
    asked_r = []
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, aff: asked_r.append(aff) or "cancel"))
    # Kéo BOTTOM_RIGHT (chỉ P2 đổi, P1 đứng yên) -> KHÔNG hỏi guard
    p2_start = rect.mapToScene(rect.rect().bottomRight())
    rect.start_resizing(HandlePosition.BOTTOM_RIGHT, p2_start)
    rect.continue_resizing(HandlePosition.BOTTOM_RIGHT, p2_start + QPointF(20.0, 15.0))
    rect.end_resizing()
    assert asked_r == []

    # Kéo TOP_LEFT (P1 đổi) + Cancel -> hỏi guard và phục hồi
    p1_start = rect.mapToScene(rect.rect().topLeft())
    old_rect = rect.rect()
    rect.start_resizing(HandlePosition.TOP_LEFT, p1_start)
    rect.continue_resizing(HandlePosition.TOP_LEFT, p1_start + QPointF(-20.0, -10.0))
    rect.end_resizing()
    assert len(asked_r) == 1
    assert rect.rect().width() == pytest.approx(old_rect.width(), abs=1e-2)


# ============================================================================
# TRỤ CỘT 3: Điểm neo trực tiếp (Center/Top/Bottom/Left/Right) & trục <Obj>.prop
# ============================================================================

def test_extended_anchor_ref_points_in_relative_and_null_point():
    ball = OvalWidget(name="Ball")
    spring = SpringWidget(name="Spr")
    box = RectWidget(name="Box")
    put_on_scene(ball, spring, box)
    ball.setPos(200.0, 160.0)   # w=100, h=60 -> Bottom = (200, 190)
    spring.set_endpoints(QPointF(100.0, 100.0), QPointF(200.0, 160.0))  # Mid = (150, 130)
    box.setPos(400.0, 300.0)

    owner = FakeOwner(model=box.model, widget=box)
    ps = PointBindingSheet(owner=owner, point_name="P1", geometry=box.point_adapter())
    ps.load_properties(box.model)

    # Chọn target Ball -> dropdown có P1, P2, Center, Top, Bottom, Left, Right
    idx_ball = ps.combo_object.findData("Ball")
    assert idx_ball >= 0
    ps.combo_object.setCurrentIndex(idx_ball)
    ball_pts = [ps.combo_point.itemData(i) for i in range(ps.combo_point.count())]
    for expected in ("P1", "P2", "Center", "Top", "Bottom", "Left", "Right"):
        assert expected in ball_pts

    # Chọn target Spr (1D arrow) -> dropdown có P1, P2, Center
    idx_spr = ps.combo_object.findData("Spr")
    ps.combo_object.setCurrentIndex(idx_spr)
    spr_pts = [ps.combo_point.itemData(i) for i in range(ps.combo_point.count())]
    assert "P1" in spr_pts and "P2" in spr_pts and "Center" in spr_pts
    assert "Left" not in spr_pts

    # Gắn Box.P1 Relative -> Ball.Bottom (bấm Snap 0 để gắn sát điểm neo) và Box.P2 Rel. to P1 (60, 40)
    ps._set_mode(MODE_RELATIVE)
    ps.combo_object.setCurrentIndex(ps.combo_object.findData("Ball"))
    ps.combo_point.setCurrentIndex(ps.combo_point.findData("Bottom"))
    ps.btn_ref_snap_zero.click()
    write_binding(box.model, "P2", PointBinding(mode=MODE_RELTO, ref_point="P1", dx=60.0, dy=40.0))
    ps.save_properties(box.model, force=True)
    box.update_from_model()

    p1 = box.point_adapter().read_point(box.model, "P1")
    assert p1 == pytest.approx((200.0, 190.0), abs=1e-2)

    # Kéo Ball -> Box bám theo Ball.Bottom
    ball.setPos(260.0, 210.0)
    Widget.cascade_formula_updates(ball)
    assert box.point_adapter().read_point(box.model, "P1") == pytest.approx((260.0, 240.0), abs=1e-2)

    # Chạy Play khi Ball di chuyển bằng công thức -> Box vẫn bám Ball.Bottom sống
    ball.model.put(ATTR_TERM_X, "320")
    ball.model.put(ATTR_TERM_Y, "-250")
    ball.apply_simulation_step(0.1, {})
    box.apply_simulation_step(0.1, {})
    p1_live = box.read_point_live("P1")
    assert p1_live == pytest.approx((320.0, 280.0), abs=1e-2)


def test_direct_anim_ref_axis_projection_cascade_play_cycle_and_rename():
    ball = OvalWidget(name="Ball")
    shadow = RectWidget(name="Shadow")
    put_on_scene(ball, shadow)
    ball.setPos(240.0, 130.0)
    shadow.setPos(100.0, 320.0)

    # Cấu hình Shadow.P2 Rel. to P1 (40, 20)
    write_binding(shadow.model, "P2", PointBinding(mode=MODE_RELTO, ref_point="P1", dx=40.0, dy=20.0))

    owner = FakeOwner(model=shadow.model, widget=shadow)
    ps = PointBindingSheet(owner=owner, point_name="P1", geometry=shadow.point_adapter())
    ps.load_properties(shadow.model)

    # Kiểm tra bộ chọn 2 bước: Combo 1 chỉ liệt kê tên đối tượng 'Ball' (không đổ phẳng),
    # chọn 'Ball' thì Combo 2 mới hiện và có 'centerx', 'centery'.
    assert ps.combo_abs_var_x.find_object("Ball") >= 0
    assert ps.combo_abs_var_x.findData("<Ball>.centerx") < 0
    assert ps.combo_abs_var_x.prop_combo.isHidden()

    # Chiếu 1 trục: X = <Ball>.centerx, Y = số cố định (y_scene = 300 -> y_user = -300)
    ps._set_mode(MODE_ABSOLUTE)
    assert ps.combo_abs_var_x.select_object("Ball", "centerx")
    assert not ps.combo_abs_var_x.prop_combo.isHidden()
    assert ps.combo_abs_var_x.find_prop("centery") >= 0
    assert ps.combo_abs_var_x.currentData() == "<Ball>.centerx"
    ps.combo_abs_var_y.setCurrentIndex(0)
    ps.edit_y.setText("-300")
    ps.save_properties(shadow.model, force=True)
    shadow.update_from_model()

    # Ngay lúc bấm OK: Shadow.P1.x nhảy tới 240 (Ball.centerx), Y giữ nguyên 300
    assert shadow.point_adapter().read_point(shadow.model, "P1") == pytest.approx((240.0, 300.0), abs=1e-2)

    # Kéo Ball chéo tới (380, 90) -> Shadow chỉ trượt ngang tới X=380, Y vẫn 300!
    ball.setPos(380.0, 90.0)
    Widget.cascade_formula_updates(ball)
    assert shadow.point_adapter().read_point(shadow.model, "P1") == pytest.approx((380.0, 300.0), abs=1e-2)

    # PMEEngine._has_object_ref_terms nhận diện <Ball>.centerx trong p1_var_x để chạy 3-pass fixpoint
    assert PMEEngine._has_object_ref_terms(shadow) is True

    # Chạy Play: Ball chạy theo biến ODE, Shadow chiếu X sống theo Ball
    ball.model.put(ATTR_TERM_X, "x_ode")
    ball.model.put(ATTR_TERM_Y, "-150")
    ball.apply_simulation_step(0.1, {"x_ode": 460.0})
    shadow.apply_simulation_step(0.1, {"x_ode": 460.0})
    assert shadow.read_point_live("P1") == pytest.approx((460.0, 300.0), abs=1e-2)

    # Kiểm tra đúng dấu trục Y: gắn var_y = <Ball>.centery -> Y = 150 (KHÔNG bị lật dấu sang -150)
    write_binding(shadow.model, "P1", PointBinding(
        mode=MODE_ABSOLUTE, var_x="<Ball>.centerx", var_y="<Ball>.centery",
    ))
    shadow.apply_simulation_step(0.2, {"x_ode": 460.0})
    assert shadow.read_point_live("P1") == pytest.approx((460.0, 150.0), abs=1e-2)

    # Chặn vòng tham chiếu qua <Obj>.prop: Ball.P1.var_x = <Shadow>.centerx -> bị chặn!
    ball.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    ball_owner = FakeOwner(model=ball.model, widget=ball)
    ps_ball = PointBindingSheet(owner=ball_owner, point_name="P1", geometry=ball.point_adapter())
    ps_ball.load_properties(ball.model)
    ps_ball._set_mode(MODE_ABSOLUTE)
    assert ps_ball.combo_abs_var_x.select_object("Shadow", "centerx")
    ok, _w, msg = ps_ball.validate_all_inputs()
    assert not ok
    assert "ball" in msg.lower() or "shadow" in msg.lower()

    # Đổi tên Ball -> Sphere: tự động cập nhật p1_var_x / p1_var_y của Shadow
    pd = PropertyDialog(ball.model, widget=ball)
    pd._rewrite_scene_references("Ball", "Sphere")
    assert shadow.model.get_string(point_attr("P1", "var_x")) == "<Sphere>.centerx"
    assert shadow.model.get_string(point_attr("P1", "var_y")) == "<Sphere>.centery"


def test_polygon_points_sheet_supports_anim_ref_and_cycle_guard():
    ball = OvalWidget(name="BallP")
    poly = PolygonWidget(name="Poly1")
    put_on_scene(ball, poly)
    ball.setPos(330.0, 175.0)

    owner = FakeOwner(model=poly.model, widget=poly)
    sheet = PolygonPointsSheet(owner=owner)
    sheet.load_properties(poly.model)

    var_x_cb, var_y_cb = sheet._var_rows[0]
    assert var_x_cb.find_object("BallP") >= 0
    assert var_y_cb.find_object("BallP") >= 0

    # Chọn đỉnh P1 = (<BallP>.centerx, <BallP>.centery) -> lưu và kiểm tra đỉnh P1 nhảy đúng
    _pt, mode_cb, _ref_cb, _xe, _ye = sheet._rows[0]
    mode_cb.setCurrentIndex(mode_cb.findData(MODE_ABSOLUTE))
    assert var_x_cb.select_object("BallP", "centerx")
    assert var_y_cb.select_object("BallP", "centery")
    ok, _w, msg = sheet.validate_all_inputs()
    assert ok, msg
    sheet.save_properties(poly.model, force=True)
    assert poly.point_adapter().read_point(poly.model, "P1") == pytest.approx((330.0, 175.0), abs=1e-2)

    # Tạo vòng BallP -> Poly1 -> BallP -> Save Guard chặn
    ball.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(ball.model, "P1", PointBinding(mode=MODE_ABSOLUTE, var_x="<Poly1>.centerx"))
    ok2, _w2, msg2 = sheet.validate_all_inputs()
    assert not ok2
    assert "poly1" in msg2.lower() or "ballp" in msg2.lower()


@pytest.mark.parametrize("widget_cls", [RectWidget, SpringWidget, CircleWidget])
def test_property_dialog_on_ok_with_lazy_p2_does_not_raise_dict_changed_error(widget_cls):
    """Mở Properties (chỉ dựng P1 lazy, chưa bấm sang P2) rồi bấm OK ngay không được lỗi RuntimeError."""
    w = widget_cls(name="ObjLazy")
    put_on_scene(w)
    dlg = w.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    # Xác nhận P2 chưa bị dựng sẵn trước khi bấm OK
    assert len(ort._built_point_sheets()) == 1
    dlg._on_ok()
    assert dlg.result() == PropertyDialog.DialogCode.Accepted
    assert len(ort._built_point_sheets()) == 1


def test_spring_p2_absolute_circle_centerx_via_full_property_dialog_aligns_on_ok():
    """Kịch bản thực tế: mở Properties của spring1 -> chọn P2 -> Absolute -> x=<circle1>.centerx -> OK.
    P2 phải lập tức dịch sang thẳng hàng với tâm circle1 mà giữ nguyên cao độ Y (không lật dấu)."""
    circle = CircleWidget(name="circle1")
    spring = SpringWidget(name="spring1")
    put_on_scene(circle, spring)
    circle.set_endpoints(QPointF(120.0, 320.0), QPointF(160.0, 320.0))
    spring.set_endpoints(QPointF(120.0, 320.0), QPointF(180.0, 200.0))
    # Ban đầu P2 đang ở chế độ Fixed (mặc định hay gặp) -> kiểm tra luôn chuyển Fixed -> Absolute
    write_binding(spring.model, "P1", PointBinding(mode=MODE_RELATIVE, target="circle1", ref_point="P1"))
    write_binding(spring.model, "P2", PointBinding(mode=MODE_FIXED))

    dlg = spring.create_property_dialog()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.select_point("P2")
    ps2 = ort.point_sheets["P2"]
    ps2._set_mode(MODE_ABSOLUTE)
    # edit_y phải hiển thị -200 (Y-lên của scene_y=200), không bị ngược dấu thành +200
    assert ps2.edit_y.value(0.0) == pytest.approx(-200.0, abs=1e-2)
    assert ps2.combo_abs_var_x.select_object("circle1", "centerx")

    dlg._on_ok()
    assert dlg.result() == PropertyDialog.DialogCode.Accepted
    spring.update_from_model()
    spring.apply_design_location_preview()

    p1 = spring.mapToScene(spring.p_from)
    p2 = spring.mapToScene(spring.p_to)
    assert (p1.x(), p1.y()) == pytest.approx((120.0, 320.0), abs=1e-2)
    assert (p2.x(), p2.y()) == pytest.approx((120.0, 200.0), abs=1e-2)

    # Kéo circle1 sang phải -> cả P1 (Relative) lẫn P2 (x=<circle1>.centerx) cùng thẳng hàng theo
    circle.set_endpoints(QPointF(260.0, 320.0), QPointF(300.0, 320.0))
    Widget.cascade_formula_updates(circle)
    p1_after = spring.mapToScene(spring.p_from)
    p2_after = spring.mapToScene(spring.p_to)
    assert (p1_after.x(), p1_after.y()) == pytest.approx((260.0, 320.0), abs=1e-2)
    assert (p2_after.x(), p2_after.y()) == pytest.approx((260.0, 200.0), abs=1e-2)


def test_drag_circle_over_selected_spring_follows_immediately_on_first_drag():
    """Hồi quy Z-order split-brain: spring đang được chọn (nằm dưới), circle nằm trên;
    click vùng chồng lấn trên circle và kéo lần đầu tiên phải bám ngay (không tách ra)."""
    from PyQt6.QtCore import Qt
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QApplication
    from gui.widget.widget_panel import WidgetPanel
    from gui.widget.widget_view import WidgetView

    panel = WidgetPanel()
    panel.setSceneRect(-500, -500, 1000, 1000)
    view = WidgetView(panel)
    view.resize(800, 600)
    view.show()
    QTest.qWaitForWindowExposed(view)
    view.centerOn(200, 200)
    QApplication.processEvents()

    # spring thêm trước -> circle có Z-order cao hơn spring
    spring = SpringWidget(name="spring1")
    circle = CircleWidget(name="circle1")
    panel.addItem(spring)
    panel.addItem(circle)
    circle.set_endpoints(QPointF(200.0, 220.0), QPointF(230.0, 220.0))
    spring.set_endpoints(QPointF(200.0, 100.0), QPointF(200.0, 220.0))
    spring.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(spring.model, "P1", PointBinding(mode=MODE_FIXED))
    write_binding(spring.model, "P2", PointBinding(
        mode=MODE_RELATIVE, target="circle1", ref_point="P1", dx=0.0, dy=0.0,
    ))

    # Trạng thái ngay sau khi vừa kéo thử spring và bấm Cancel: spring vẫn đang được chọn
    spring.setSelected(True)
    circle.setSelected(False)

    vp = view.viewport()
    vp1 = view.mapFromScene(QPointF(215.0, 220.0))  # nằm trong cả circle lẫn vùng shape của spring
    vp2 = view.mapFromScene(QPointF(340.0, 220.0))
    QTest.mousePress(vp, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, vp1)
    QApplication.processEvents()
    assert not getattr(spring, "_body_drag_suspend_pin", False)
    QTest.mouseMove(vp, vp2)
    QApplication.processEvents()
    # Ngay trong lúc đang kéo (0-frame lag), spring.P2 đã bám dính tâm circle1
    c_mid = circle.mapToScene(circle.p_from)
    s_mid = spring.mapToScene(spring.p_to)
    assert (s_mid.x(), s_mid.y()) == pytest.approx((c_mid.x(), c_mid.y()), abs=1e-2)
    QTest.mouseRelease(vp, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, vp2)
    QApplication.processEvents()
    c_end = circle.mapToScene(circle.p_from)
    s_end = spring.mapToScene(spring.p_to)
    assert (s_end.x(), s_end.y()) == pytest.approx((c_end.x(), c_end.y()), abs=1e-2)
    assert c_end.x() == pytest.approx(325.0, abs=2.0)
    view.close()


def test_delete_referenced_circle_detaches_spring_bindings_and_undo_restores(monkeypatch):
    """Xóa circle1 tự gỡ liên kết P1/P2 của spring1 trỏ vào circle1 (giữ trục trỏ tới vật còn sống),
    kéo spring1 không bị báo chặn vô lý, và Ctrl+Z (Undo) khôi phục nguyên vẹn cả 2."""
    from gui.command.delete_widget_cmd import DeleteWidgetCommand
    from gui.widget.widget_panel import WidgetPanel

    panel = WidgetPanel()
    circle = CircleWidget(name="circle1")
    rect2 = RectWidget(name="rect2")
    spring = SpringWidget(name="spring1")
    panel.addItem(circle)
    panel.addItem(rect2)
    panel.addItem(spring)
    circle.set_endpoints(QPointF(200.0, 260.0), QPointF(230.0, 260.0))
    rect2.setPos(300.0, 120.0)
    spring.set_endpoints(QPointF(200.0, 120.0), QPointF(200.0, 260.0))
    spring.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(spring.model, "P1", PointBinding(
        mode=MODE_ABSOLUTE, var_x="<circle1>.centerx", var_y="<rect2>.centery",
    ))
    write_binding(spring.model, "P2", PointBinding(
        mode=MODE_RELATIVE, target="circle1", ref_point="P1", dx=0.0, dy=0.0,
    ))

    # 1. Xóa circle1 qua DeleteWidgetCommand
    cmd = DeleteWidgetCommand(panel, [circle])
    cmd.do_it()
    assert circle not in panel.items()

    b1 = read_binding(spring.model, "P1", spring.point_adapter())
    b2 = read_binding(spring.model, "P2", spring.point_adapter())
    assert b1.var_x == ""                    # đã gỡ tham chiếu chết tới circle1
    assert b1.var_y == "<rect2>.centery"     # vẫn giữ nguyên tham chiếu tới rect2 còn sống
    assert b2.mode == MODE_FIXED             # P2 chuyển sang Fixed sạch sẽ
    assert b2.target == ""

    # Xóa luôn rect2 -> kéo spring1 hoàn toàn tự do, KHÔNG hiện hộp thoại chặn
    cmd2 = DeleteWidgetCommand(panel, [rect2])
    cmd2.do_it()
    asked = []
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, aff: asked.append(aff) or "cancel"))
    ctrl = WidgetDesignControl(panel=panel)
    old_pos = QPointF(spring.scenePos())
    ctrl.is_dragging = True
    ctrl.start_positions = {spring: old_pos}
    ctrl._press_positions = {spring: old_pos}
    spring.setPos(old_pos + QPointF(50.0, 20.0))
    ctrl.mouse_release(None)
    assert asked == []

    # 2. Undo (Ctrl+Z) cả 2 lệnh xóa -> khôi phục nguyên vẹn circle1, rect2 và liên kết spring1
    cmd2.undo_it()
    cmd.undo_it()
    assert circle in panel.items()
    b1_u = read_binding(spring.model, "P1", spring.point_adapter())
    b2_u = read_binding(spring.model, "P2", spring.point_adapter())
    assert b1_u.var_x == "<circle1>.centerx"
    assert b1_u.var_y == "<rect2>.centery"
    assert b2_u.mode == MODE_RELATIVE and b2_u.target == "circle1"

    # Kéo circle1 sau Undo -> spring1 lại bám theo như cũ!
    circle.set_endpoints(QPointF(280.0, 260.0), QPointF(310.0, 260.0))
    Widget.cascade_formula_updates(circle)
    assert spring.mapToScene(spring.p_to).x() == pytest.approx(280.0, abs=1e-2)
    assert spring.mapToScene(spring.p_from).x() == pytest.approx(280.0, abs=1e-2)

    # 3. Redo xóa circle1 -> gỡ sạch lại một lần nữa
    cmd.do_it()
    assert read_binding(spring.model, "P2", spring.point_adapter()).mode == MODE_FIXED


def test_dangling_point_link_from_missing_target_never_blocks_drag_and_self_heals(monkeypatch):
    """Lưới an toàn lớp 2: vật có liên kết chết (vd mở file .pap thiếu vật đích) kéo cả thân
    hoặc kéo 1 đầu mút KHÔNG báo chặn và tự dọn sạch liên kết chết."""
    spring = SpringWidget(name="spring_orphan")
    put_on_scene(spring)
    spring.set_endpoints(QPointF(100.0, 100.0), QPointF(100.0, 220.0))
    spring.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(spring.model, "P1", PointBinding(mode=MODE_ABSOLUTE, var_x="<ghost_circle>.centerx"))
    write_binding(spring.model, "P2", PointBinding(mode=MODE_RELATIVE, target="ghost_circle", ref_point="P1"))

    asked = []
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, aff: asked.append(aff) or "cancel"))

    # Kéo thân qua WidgetDesignControl -> không báo chặn và tự dọn liên kết chết
    ctrl = WidgetDesignControl(panel=spring.scene())
    old_pos = QPointF(spring.scenePos())
    ctrl.is_dragging = True
    ctrl.start_positions = {spring: old_pos}
    ctrl._press_positions = {spring: old_pos}
    spring.setPos(old_pos + QPointF(40.0, 0.0))
    ctrl.mouse_release(None)
    assert asked == []
    assert read_binding(spring.model, "P1", spring.point_adapter()).var_x == ""
    assert read_binding(spring.model, "P2", spring.point_adapter()).mode == MODE_FIXED

    # Gắn lại liên kết chết rồi thử kéo riêng đầu mút P2 -> cũng không báo chặn và tự dọn
    write_binding(spring.model, "P2", PointBinding(mode=MODE_RELATIVE, target="ghost_circle", ref_point="P1"))
    p2_start = spring.mapToScene(spring.p_to)
    spring.start_dragging_endpoint(HOTSPOT_TO, p2_start)
    spring.continue_dragging_endpoint(HOTSPOT_TO, p2_start + QPointF(30.0, 10.0))
    spring.end_dragging_endpoint(HOTSPOT_TO, p2_start + QPointF(30.0, 10.0))
    assert asked == []
    assert read_binding(spring.model, "P2", spring.point_adapter()).mode == MODE_FIXED




