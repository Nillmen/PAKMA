# -*- coding: utf-8 -*-
"""Chuoi neo phai lan XUOT HET tang, ke ca khi ngang qua vat 2 diem mut.

Bo khoc (Phase 58-59) chi lan theo widget KHOI: refresh_formula_dependents bo qua
vat 2 diem mut (de sync_attached_endpoints phu) con sync_attached_endpoints chi
re-resolve mút cua vector/spring/mui ten. Ket qua chuoi A -> vector B -> khoi C
(hoac A -> spring B -> khoi C) dung lai o B: C van dung yen trong khi term cua no
con song -> tren canvas lech, luc Play/mo Properties no nhay ve.

Widget.cascade_formula_updates nut hai duong lai thanh mot BFS theo tham chieu;
test nay khoa hanh vi dung cho moi duong dan goi (keo/lenh undo-redo/resize) va
ca truong hop chuoi VONG (phai ket thuc, khong quay tron).

Phase 61 bo them ba duong dan da do ra van con leo (do bang
`scratch/probe_propagation_gaps.py`): keo diem mut cua vector/spring, undo/redo
ArrowWidgetCommand, undo/redo RotateWidgetCommand.
"""
import time

import pytest
from PyQt6.QtCore import QPointF

from conftest import put_on_scene
from gui.command.arrow_widget_cmd import ArrowWidgetCommand
from gui.command.move_widget_cmd import MoveWidgetCommand
from gui.command.rotate_widget_cmd import RotateWidgetCommand
from gui.input.formula_state_classifier import classify_formula
from gui.widget.rect_widget import RectWidget
from gui.widget.resize_handle import HandlePosition
from gui.widget.spring_widget import SpringWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.widget import Widget
from util.constants import (
    ATTR_END_X_TERM, ATTR_END_Y_TERM, ATTR_START_X_TERM, ATTR_START_Y_TERM,
    ATTR_TERM_X, ATTR_TERM_Y, HOTSPOT_TO,
)


def _put(widget, x, y):
    widget.setPos(x, y)
    return widget


def _set_terms(widget, **attrs):
    for attr, value in attrs.items():
        widget.model.put(attr, value)
    widget.update_from_model()


def _build_block_vector_block():
    """v2 -> v3 (vector neo 4 mut vao v2) -> r4 (khoi neo vao <v3>.startx)."""
    v2 = _put(VectorWidget(name="v2"), 800, 300)
    v3 = _put(VectorWidget(name="v3"), 300, 300)
    r4 = _put(RectWidget(name="r4"), 100, 300)
    put_on_scene(v2, v3, r4)
    v2.set_endpoints(QPointF(800, 300), QPointF(1000, 300))
    v3.set_endpoints(QPointF(300, 300), QPointF(500, 300))
    _set_terms(v3, **{
        ATTR_START_X_TERM: "<v2>.endx - 700", ATTR_START_Y_TERM: "<v2>.endy",
        ATTR_END_X_TERM: "<v2>.endx - 500", ATTR_END_Y_TERM: "<v2>.endy"})
    _set_terms(r4, **{ATTR_TERM_X: "<v3>.startx", ATTR_TERM_Y: "<v3>.starty"})
    # Dinh vi theo term tu goc den ngon de hinh hoc ban dau nhat quan.
    v3.apply_design_location_preview()
    r4.apply_design_location_preview()
    return v2, v3, r4


def _build_block_spring_block():
    """sA -> sp (spring 2 mut deu tro ve sA) -> sB (khoi neo <sp>.endx + 100)."""
    sA = _put(RectWidget(name="sA"), 200, 1300)
    sB = _put(RectWidget(name="sB"), 600, 1300)
    sp = _put(SpringWidget(name="sp"), 200, 1300)
    put_on_scene(sA, sB, sp)
    sp.set_endpoints(QPointF(200, 1300), QPointF(600, 1300))
    _set_terms(sp, **{
        ATTR_START_X_TERM: "<sA>.rightx", ATTR_START_Y_TERM: "<sA>.centery",
        ATTR_END_X_TERM: "<sA>.rightx + 400", ATTR_END_Y_TERM: "<sA>.centery"})
    _set_terms(sB, **{ATTR_TERM_X: "<sp>.endx + 100", ATTR_TERM_Y: "<sp>.endy"})
    sp.apply_design_location_preview()
    sB.apply_design_location_preview()
    return sA, sp, sB


def _build_cycle():
    """cA -> spc -> cB -> spc: vong lap that (term cua cB tro lai spc)."""
    cA = _put(RectWidget(name="cA"), 200, 1500)
    cB = _put(RectWidget(name="cB"), 600, 1500)
    spc = _put(SpringWidget(name="spc"), 200, 1500)
    put_on_scene(cA, cB, spc)
    spc.set_endpoints(QPointF(200, 1500), QPointF(600, 1500))
    _set_terms(spc, **{
        ATTR_START_X_TERM: "<cA>.rightx", ATTR_START_Y_TERM: "<cA>.centery",
        ATTR_END_X_TERM: "<cB>.leftx", ATTR_END_Y_TERM: "<cB>.centery"})
    _set_terms(cB, **{ATTR_TERM_X: "<spc>.endx + 100", ATTR_TERM_Y: "<spc>.endy"})
    spc.apply_design_location_preview()
    cB.apply_design_location_preview()
    return cA, spc, cB


def test_cascade_lan_qua_vector_den_khoi_cuoi_chuoi():
    """Keo v2: v3 (vector) va r4 (khoi nam SAU v3) cung phai dich dung delta."""
    v2, v3, r4 = _build_block_vector_block()
    v3_p0, r4_p0 = QPointF(v3.scenePos()), QPointF(r4.scenePos())

    v2.setPos(v2.scenePos() + QPointF(50, 0))
    Widget.cascade_formula_updates(v2)

    assert v3.scenePos().x() - v3_p0.x() == pytest.approx(50.0, abs=1.5)
    assert r4.scenePos().x() - r4_p0.x() == pytest.approx(50.0, abs=1.5)


def test_cascade_lan_qua_spring_den_khoi_cuoi_chuoi():
    """Keo sA: sB neo qua spring cung phai bam theo (khong dung yen o tang B)."""
    sA, _sp, sB = _build_block_spring_block()
    sB_p0 = QPointF(sB.scenePos())

    sA.setPos(sA.scenePos() + QPointF(60, 0))
    Widget.cascade_formula_updates(sA)

    assert sB.scenePos().x() - sB_p0.x() == pytest.approx(60.0, abs=1.5)


def test_move_command_undo_redo_lan_ca_chuoi():
    """Undo/redo MoveWidgetCommand cung phai ke ca tang cuoi cua chuoi neo."""
    v2, _v3, r4 = _build_block_vector_block()
    old = QPointF(v2.scenePos())
    new = QPointF(old.x() + 70, old.y())
    cmd = MoveWidgetCommand(v2, old, new)
    r4_p0 = QPointF(r4.scenePos())

    assert cmd.do_it() is True
    assert r4.scenePos().x() - r4_p0.x() == pytest.approx(70.0, abs=1.5)

    assert cmd.undo_it() is True
    assert r4.scenePos().x() - r4_p0.x() == pytest.approx(0.0, abs=1.5)


def test_resize_khoi_keo_mut_vector_neo_vao_canh():
    """Resize rs +50 qua handle RIGHT: <rs>.rightx dich +50 nen mut rv phai +50."""
    rs = _put(RectWidget(name="rs"), 300, 2150)
    rv = _put(VectorWidget(name="rv"), 500, 2150)
    put_on_scene(rs, rv)
    rv.set_endpoints(QPointF(500, 2150), QPointF(700, 2150))
    _set_terms(rv, **{
        ATTR_START_X_TERM: "<rs>.rightx", ATTR_START_Y_TERM: "<rs>.centery",
        ATTR_END_X_TERM: "<rs>.rightx + 200", ATTR_END_Y_TERM: "<rs>.centery"})
    rv.apply_design_location_preview()

    start_pt = QPointF(rv.mapToScene(rv.p_from))
    rs.start_resizing(HandlePosition.RIGHT, QPointF(rs.scenePos()))
    rs.continue_resizing(HandlePosition.RIGHT,
                         QPointF(rs.scenePos().x() + 50, rs.scenePos().y()))
    rs.end_resizing()

    follow = rv.mapToScene(rv.p_from) - start_pt
    assert follow.x() == pytest.approx(50.0, abs=1.5)
    # Khong duoc lech so voi chinh cong thuc (term-la-chuan).
    _state, value = classify_formula(
        "<rs>.rightx", doc=getattr(rv.model, "doc", None),
        scene=rv.scene(), widget=rv)
    assert rv.mapToScene(rv.p_from).x() == pytest.approx(float(value), abs=1.5)


def test_chuoi_vong_khong_treo_va_giu_du_term():
    """Vong lap A -> spring -> B -> spring: BFS (seen) phai dung, khong quay tron."""
    cA, spc, cB = _build_cycle()
    terms_before = (
        spc.model.get_string(ATTR_START_X_TERM, ""),
        cB.model.get_string(ATTR_TERM_X, ""),
    )

    t0 = time.monotonic()
    cA.setPos(cA.scenePos() + QPointF(40, 0))
    Widget.cascade_formula_updates(cA)
    elapsed = time.monotonic() - t0

    assert elapsed < 5.0, f"cascade vong lap keo dai {elapsed:.1f}s (nghi quay tron)"
    assert (spc.model.get_string(ATTR_START_X_TERM, ""),
            cB.model.get_string(ATTR_TERM_X, "")) == terms_before


def _build_vector_with_block_dependent(tag, y_base):
    """Vector thuan hinh hoc (khong term mut) + khoi `d<tag>` neo `<v>.endx + 60`."""
    v = _put(VectorWidget(name=f"v{tag}"), 200, y_base)
    dep = _put(RectWidget(name=f"d{tag}"), 0, 0)
    scene = put_on_scene(v, dep)
    v.set_endpoints(QPointF(200, y_base), QPointF(400, y_base))
    _set_terms(dep, **{ATTR_TERM_X: f"<v{tag}>.endx + 60",
                       ATTR_TERM_Y: f"<v{tag}>.endy"})
    dep.apply_design_location_preview()
    return scene, v, dep


def _where_term_wants(scene, widget):
    """Vi tri ma term dinh vi cua `widget` dang khao (do bang vat do lang)."""
    probe = RectWidget(name="probe_" + widget.name)
    scene.addItem(probe)
    _set_terms(probe, **{
        ATTR_TERM_X: widget.model.get_string(ATTR_TERM_X, ""),
        ATTR_TERM_Y: widget.model.get_string(ATTR_TERM_Y, "")})
    probe.apply_design_location_preview()
    want = (probe.x(), probe.y())
    scene.removeItem(probe)
    return want


def _xy(widget):
    return (widget.x(), widget.y())


def test_keo_diem_mut_keo_ca_khoi_neo_vao_mut(monkeypatch):
    """Phase 61: keo mut vector -> khoi neo `<v>.endx` phai theo ca frame live lan luc tha."""
    # end_dragging_endpoint ket thuc guard cong thuc -> chan popup khong can do.
    monkeypatch.setattr(Widget, "_ask_formula_overwrite", lambda self, *a, **k: True)
    scene, v, dep = _build_vector_with_block_dependent("e", 2450)
    p0 = QPointF(dep.scenePos())

    v.start_dragging_endpoint(HOTSPOT_TO, QPointF(400, 2450))
    v.continue_dragging_endpoint(HOTSPOT_TO, QPointF(450, 2450))
    assert dep.scenePos().x() - p0.x() == pytest.approx(50.0, abs=1.5)

    v.continue_dragging_endpoint(HOTSPOT_TO, QPointF(500, 2450))
    v.end_dragging_endpoint(HOTSPOT_TO, QPointF(500, 2450))
    assert dep.scenePos().x() - p0.x() == pytest.approx(100.0, abs=1.5)
    assert _xy(dep) == pytest.approx(_where_term_wants(scene, dep), abs=1.5)


def test_arrow_command_undo_redo_truyen_diem_mut():
    """Phase 61: undo/redo ArrowWidgetCommand phai ke ca khoi neo vao diem mut."""
    scene, v, dep = _build_vector_with_block_dependent("f", 2600)
    p0 = QPointF(dep.scenePos())
    cmd = ArrowWidgetCommand(v, QPointF(200, 2600), QPointF(400, 2600),
                             QPointF(200, 2600), QPointF(500, 2600))

    assert cmd.do_it() is True
    assert dep.scenePos().x() - p0.x() == pytest.approx(100.0, abs=1.5)
    assert _xy(dep) == pytest.approx(_where_term_wants(scene, dep), abs=1.5)

    assert cmd.undo_it() is True
    assert dep.scenePos().x() - p0.x() == pytest.approx(0.0, abs=1.5)
    assert _xy(dep) == pytest.approx(_where_term_wants(scene, dep), abs=1.5)


def test_rotate_command_undo_redo_truyen_khoi_neo_vao_canh():
    """Phase 61: xoay 90 do lam `<o>.rightx` doi -> khoi neo phai theo, undo thi ve."""
    o = _put(RectWidget(name="oq"), 300, 2800)
    dep = _put(RectWidget(name="dq"), 0, 0)
    scene = put_on_scene(o, dep)
    _set_terms(o, **{ATTR_TERM_X: "300", ATTR_TERM_Y: "2800"})
    _set_terms(dep, **{ATTR_TERM_X: "<oq>.rightx + 20", ATTR_TERM_Y: "<oq>.centery"})
    o.apply_design_location_preview()
    dep.apply_design_location_preview()
    p0 = QPointF(dep.scenePos())

    cmd = RotateWidgetCommand(o, 0.0, 1.5707963267948966)
    assert cmd.do_it() is True
    assert _xy(dep) != pytest.approx((p0.x(), p0.y()), abs=1.5)
    assert _xy(dep) == pytest.approx(_where_term_wants(scene, dep), abs=1.5)

    assert cmd.undo_it() is True
    assert dep.scenePos().x() - p0.x() == pytest.approx(0.0, abs=1.5)
    assert _xy(dep) == pytest.approx(_where_term_wants(scene, dep), abs=1.5)
