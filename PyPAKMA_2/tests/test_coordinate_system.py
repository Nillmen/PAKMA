# -*- coding: utf-8 -*-
"""Kiem thu tab "Coordinate system": danh sach he toa do + tab tren cac vat.

Loi cu (da sua):
  1. Combo luon chi co "Screen coordinates": sheet tim truc trong doc.model.widgets,
     nhung vat ve tren canvas (ke ca truc Axes) nam o doc.animation_elements
     -> khong bao gio thay.
  2. Nhieu vat JPAKMA co tab nay (Rect/Oval/Image/Text/TextArea/Polygon/Graph)
     thi PyPAKMA thieu.
"""
import pytest

from conftest import FakeOwner, put_on_scene
from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.image_widget import ImageWidget, MultiImageWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.text_area_widget import TextAreaWidget
from gui.widget.text_widget import TextWidget
from gui.widget.vector_widget import VectorWidget
from model.document import Document
from util.constants import (
    ATTR_COORDSYS, ATTR_COORDSYS_IDX, ATTR_TERM_X, ATTR_TERM_Y,
    LBL_SCREEN_COORDS, TAB_COORDINATE_SYSTEM,
)

AXES_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.CoordinateWidget"
GRAPH_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.GraphWidget"

def make_sheet(qtbot, widget=None):
    owner = FakeOwner(widget=widget)
    qtbot.addWidget(owner)
    sheet = CoordinateSystemSheet(owner)
    qtbot.addWidget(sheet)
    return sheet


def items_of(sheet):
    return [sheet.cb_coord.itemText(i) for i in range(sheet.cb_coord.count())]


# ---------------- Danh sach he toa do ----------------

def test_tab_title():
    assert CoordinateSystemSheet(None).get_title() == TAB_COORDINATE_SYSTEM


def test_lists_axes_drawn_on_canvas(qtbot):
    """Truc vua ve (chua luu) van phai hien trong combo."""
    axes = CoordinateWidget(name="achsen1")
    vec = VectorWidget(name="v1")
    put_on_scene(axes, vec)

    sheet = make_sheet(qtbot, vec)
    sheet.load_properties(vec.model)

    items = items_of(sheet)
    assert items[0] == LBL_SCREEN_COORDS
    assert "achsen1" in items


def test_lists_graph_scales(qtbot):
    graph = GraphWidget(name="dothi1")
    graph.add_scale()  # -> 2 thang do
    vec = VectorWidget(name="v1")
    put_on_scene(graph, vec)

    sheet = make_sheet(qtbot, vec)
    sheet.load_properties(vec.model)

    items = items_of(sheet)
    assert "dothi1:Scale0" in items
    assert "dothi1:Scale1" in items
    assert "dothi1" not in items


def test_lists_axes_from_saved_file(qtbot):
    """Khong co Scene (hoac truc chi nam trong du lieu file) van phai liet ke."""
    doc = Document()
    doc.animation_elements.append(
        {"name": "achsen2", "__NAME__": "achsen2", "__PID__": "GR", "__CLASS__": AXES_CLASS}
    )
    doc.animation_elements.append(
        {"name": "dothi2", "__CLASS__": GRAPH_CLASS, "numscales": 2}
    )
    vec = VectorWidget(name="v1")
    vec.doc = doc
    vec.model.doc = doc

    sheet = make_sheet(qtbot, vec)

    sheet.load_properties(vec.model)
    items = items_of(sheet)
    assert "achsen2" in items
    assert "dothi2:Scale0" in items
    assert "dothi2:Scale1" in items


def test_same_axes_listed_once(qtbot):
    """Scene + du lieu file cung co 1 truc -> khong nhan doi dong."""
    doc = Document()
    doc.animation_elements.append({"name": "achsen1", "__CLASS__": AXES_CLASS})
    axes = CoordinateWidget(name="achsen1")
    vec = VectorWidget(name="v1")
    vec.doc = doc
    vec.model.doc = doc
    axes.model.doc = doc
    put_on_scene(axes, vec)

    sheet = make_sheet(qtbot, vec)
    sheet.load_properties(vec.model)
    assert items_of(sheet).count("achsen1") == 1


# ---------------- Nap / luu lua chon ----------------

def test_load_selects_saved_axis(qtbot):
    axes = CoordinateWidget(name="achsen1")
    vec = VectorWidget(name="v1")
    put_on_scene(axes, vec)
    vec.model.put(ATTR_COORDSYS, "achsen1")

    sheet = make_sheet(qtbot, vec)
    sheet.load_properties(vec.model)
    assert sheet.cb_coord.currentText() == "achsen1"


def test_load_selects_saved_graph_scale(qtbot):
    graph = GraphWidget(name="dothi1")
    graph.add_scale()
    vec = VectorWidget(name="v1")
    put_on_scene(graph, vec)
    vec.model.put(ATTR_COORDSYS, "dothi1")
    vec.model.put(ATTR_COORDSYS_IDX, 1)

    sheet = make_sheet(qtbot, vec)
    sheet.load_properties(vec.model)
    assert sheet.cb_coord.currentText() == "dothi1:Scale1"


def test_save_graph_scale_writes_name_and_index(qtbot):
    graph = GraphWidget(name="dothi1")
    graph.add_scale()
    vec = VectorWidget(name="v1")
    put_on_scene(graph, vec)
    model = vec.model

    sheet = make_sheet(qtbot, vec)
    sheet.load_properties(model)
    sheet.cb_coord.setCurrentIndex(sheet.cb_coord.findText("dothi1:Scale1"))
    sheet.save_properties(model)

    assert model.get_string(ATTR_COORDSYS) == "dothi1"
    assert int(model.get(ATTR_COORDSYS_IDX)) == 1


def test_save_screen_removes_keys(qtbot):
    axes = CoordinateWidget(name="achsen1")
    vec = VectorWidget(name="v1")
    put_on_scene(axes, vec)
    vec.model.put(ATTR_COORDSYS, "achsen1")

    sheet = make_sheet(qtbot, vec)
    sheet.load_properties(vec.model)
    sheet.cb_coord.setCurrentIndex(0)
    sheet.save_properties(vec.model)

    assert not vec.model.contains(ATTR_COORDSYS)
    assert not vec.model.contains(ATTR_COORDSYS_IDX)


# ---------------- Tab co mat tren cac vat (giong JPAKMA) ----------------

WIDGETS = [
    ("rect", RectWidget),
    ("oval", OvalWidget),
    ("image", ImageWidget),
    ("multiimage", MultiImageWidget),
    ("text", TextWidget),
    ("textarea", TextAreaWidget),
    ("polygon", PolygonWidget),
    ("graph", GraphWidget),
]


@pytest.mark.parametrize("label,factory", WIDGETS, ids=[w[0] for w in WIDGETS])
def test_widget_dialog_has_coordinate_system_tab(qtbot, label, factory):
    w = factory()
    dlg = w.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    titles = [dlg.tab_widget.tabText(i) for i in range(dlg.tab_widget.count())]
    assert TAB_COORDINATE_SYSTEM in titles


# ---------------- Chay mo phong: chon thang do nao thi dung thang do do ----------------

def test_graph_scale_index_is_used_at_runtime(qtbot):
    graph = GraphWidget(name="dothi1")
    graph.add_scale()
    graph.scales[1].x_min, graph.scales[1].x_max = -100.0, 100.0
    graph.scales[1].y_min, graph.scales[1].y_max = -100.0, 100.0

    r0 = RectWidget(name="r0")
    r1 = RectWidget(name="r1")
    for rect, idx in ((r0, 0), (r1, 1)):
        rect.model.put(ATTR_COORDSYS, "dothi1")
        rect.model.put(ATTR_COORDSYS_IDX, idx)
        rect.model.put(ATTR_TERM_X, "5")
        rect.model.put(ATTR_TERM_Y, "5")
    put_on_scene(graph, r0, r1)

    r0.apply_simulation_step(0.0, {})
    r1.apply_simulation_step(0.0, {})

    exp0 = graph.to_screen(5.0, 5.0, 0)
    exp1 = graph.to_screen(5.0, 5.0, 1)
    got0 = r0.mapToScene(r0.rect().center())
    got1 = r1.mapToScene(r1.rect().center())
    assert abs(got0.x() - exp0[0]) < 1e-6 and abs(got0.y() - exp0[1]) < 1e-6
    assert abs(got1.x() - exp1[0]) < 1e-6 and abs(got1.y() - exp1[1]) < 1e-6
    assert abs(got0.x() - got1.x()) > 1.0


# ---------------- Giai doan 1: CoordFrame, CoordinateWidget, GraphWidget ----------------

def test_coord_frame_screen_and_from_axes_roundtrip():
    import math
    from util.coord_convention import CoordFrame

    sf = CoordFrame.screen()
    assert sf.is_screen is True
    assert sf.to_scene(10.0, 20.0) == pytest.approx((10.0, -20.0))
    assert sf.from_scene(10.0, -20.0) == pytest.approx((10.0, 20.0))
    assert sf.size_to_scene(30.0, 40.0) == pytest.approx((30.0, 40.0))

    # 4 to hop (xdir, ydir) + ti le bat dang huong
    for xdir in (0, 1):
        for ydir in (0, 1):
            f = CoordFrame.from_axes(100.0, 200.0, 50.0, 80.0, 25.0, 10.0, xdir, ydir, label="ax")
            assert f.is_screen is False
            sx, sy = f.to_scene(5.0, -2.5)
            assert f.from_scene(sx, sy) == pytest.approx((5.0, -2.5))
            dsx, dsy = f.delta_to_scene(4.0, 3.0)
            assert (dsx > 0) == (xdir == 1)
            assert (dsy > 0) == (ydir == 1)
            assert f.delta_from_scene(dsx, dsy) == pytest.approx((4.0, 3.0))
            sw, sh = f.size_to_scene(4.0, 3.0)
            assert sw > 0 and sh > 0
            assert f.size_from_scene(sw, sh) == pytest.approx((4.0, 3.0))
            px, py = f.polar_to_scene(5.0, math.pi / 6.0)
            r_back, phi_back = f.polar_from_scene(px, py)
            assert r_back == pytest.approx(5.0)
            assert phi_back == pytest.approx(math.pi / 6.0)
            assert f.length_from_scene(px, py) == pytest.approx(5.0)

    # xrange == 0 / yrange == 0 -> khong chia 0, delta_to_scene == 0
    fz = CoordFrame.from_axes(10.0, 20.0, 50.0, 50.0, 0.0, 0.0, 1, 0)
    assert fz.to_scene(9.0, 9.0) == (10.0, 20.0)
    assert fz.delta_to_scene(9.0, 9.0) == (0.0, 0.0)
    assert fz.from_scene(99.0, 99.0) == (0.0, 0.0)


def test_coordinate_widget_signed_delta_qpointf_and_small_paint(qtbot):
    from PyQt6.QtCore import QPointF, QRectF
    from PyQt6.QtGui import QImage, QPainter
    from PyQt6.QtWidgets import QStyleOptionGraphicsItem

    ax = CoordinateWidget("ax1", width=146.0, height=146.0)
    put_on_scene(ax)
    ax.setPos(300.0, 200.0)
    # half_w = half_h = 146/2 - 23 = 50; range = 25 -> 2 px/unit; xdir=1, ydir=0 (UP)
    assert ax.to_screen(QPointF(10.0, 5.0)) == pytest.approx((320.0, 190.0))
    assert ax.to_world(QPointF(320.0, 190.0)) == pytest.approx((10.0, 5.0))
    assert ax.from_screen(320.0, 190.0) == pytest.approx((10.0, 5.0))
    # delta_to_screen co dau (Y UP -> am theo scene)
    assert ax.delta_to_screen(10.0, 5.0) == pytest.approx((20.0, -10.0))
    assert ax.delta_from_screen(20.0, -10.0) == pytest.approx((10.0, 5.0))
    # size_to_screen luon duong
    assert ax.size_to_screen(10.0, 5.0) == pytest.approx((20.0, 10.0))
    assert ax.size_from_screen(20.0, 10.0) == pytest.approx((10.0, 5.0))
    assert ax._cached_coord_frame == ax.coord_frame()

    # Khung nho < 46 px va yrange thap phan van ve khong loi
    ax.model.put("xrange", 0.25)
    ax.model.put("ydirection", 1)
    ax.setRect(QRectF(-15.0, -15.0, 30.0, 30.0))
    img = QImage(64, 64, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    p.translate(32.0, 32.0)
    ax.paint(p, QStyleOptionGraphicsItem())
    p.end()


def test_graph_widget_inverted_axes_and_full_api(qtbot):
    from PyQt6.QtCore import QPointF

    g = GraphWidget("g1")
    g.add_scale()
    g.scales[0].x_min, g.scales[0].x_max = 10.0, -10.0   # truc X dao nguoc
    g.scales[0].y_min, g.scales[0].y_max = 0.0, 100.0
    g.scales[1].x_min, g.scales[1].x_max = -50.0, 50.0
    g.scales[1].y_min, g.scales[1].y_max = -200.0, 200.0
    put_on_scene(g)
    g.setPos(250.0, 180.0)

    sx, sy = g.to_screen(4.0, 25.0, 0)
    assert g.to_world(QPointF(sx, sy), scale_idx=0) == pytest.approx((4.0, 25.0))
    assert g.from_screen(sx, sy, 0) == pytest.approx((4.0, 25.0))
    # Truc X dao: dx > 0 -> dsx < 0
    dsx, dsy = g.delta_to_screen(2.0, 10.0, 0)
    assert dsx < 0 and dsy < 0
    assert g.delta_from_screen(dsx, dsy, 0) == pytest.approx((2.0, 10.0))
    sw, sh = g.size_to_screen(2.0, 10.0, 0)
    assert sw > 0 and sh > 0
    assert g.size_from_screen(sw, sh, 0) == pytest.approx((2.0, 10.0))
    # Cache cho ca 2 thang do
    assert len(g._cached_coord_frames) == 2
    assert g.from_screen(*g.to_screen(12.0, -40.0, 1), 1) == pytest.approx((12.0, -40.0))


def test_widget_resolve_coord_guards_self_legacy_key_and_design_tool_visibility(qtbot):
    g = GraphWidget("g1")
    ax = CoordinateWidget("ax1")
    r = RectWidget("r1")
    scene = put_on_scene(g, ax, r)

    # Chan tu gan
    g.model.put(ATTR_COORDSYS, "g1")
    assert g._resolve_coord_widget() is None
    assert g._coord_frame().is_screen is True

    # Khoa legacy "coordSys"
    r.model.put("coordSys", "ax1")
    assert r._resolve_coord_widget() is ax
    assert r._coord_frame().is_screen is False

    # IS_DESIGN_TOOL khong bi ep hien lai khi update_from_model ngoai Design Mode
    scene.is_design_mode = False
    ax.set_design_mode(False)
    assert ax.isVisible() is False
    ax.update_from_model()
    assert ax.isVisible() is False


# ---------------- Giai doan 2: Hop thoai Properties & dong bo giua cac tab ----------------

def test_coordsys_sheet_excludes_self_deleted_and_handles_missing_or_default_scale(qtbot):
    from util.constants import ATTR_COORDSYS_IDX

    doc = Document()
    doc.animation_elements.append({"name": "deleted_ax", "__CLASS__": AXES_CLASS})
    doc.animation_elements.append({"name": "live_ax", "__CLASS__": AXES_CLASS})

    g = GraphWidget("g1")
    ax = CoordinateWidget("live_ax")
    r = RectWidget("r1")
    for w in (g, ax, r):
        w.doc = doc
        w.model.doc = doc
    put_on_scene(g, ax, r)

    # 1. GraphWidget khong tu liet ke chinh no; widget da xoa bi an khi co scene
    sg = make_sheet(qtbot, g)
    sg.load_properties(g.model)
    g_items = items_of(sg)
    assert "live_ax" in g_items
    assert "deleted_ax" not in g_items
    assert all(not it.startswith("g1") for it in g_items)

    # 2. Thieu coordsysidx tren GraphWidget (transe5.pap) -> tu chon Scale0
    r.model.put(ATTR_COORDSYS, "g1")
    r.model.remove(ATTR_COORDSYS_IDX)
    sr = make_sheet(qtbot, r)
    sr.load_properties(r.model)
    assert sr.selected_coordsys() == ("g1", 0)
    assert sr.cb_coord.currentText() == "g1:Scale0"

    # 3. Dich bi xoa/thieu -> hien muc (missing) va giu nguyen userData khi OK
    r.model.put(ATTR_COORDSYS, "ghost_ax")
    r.model.remove(ATTR_COORDSYS_IDX)
    sr.load_properties(r.model)
    assert "ghost_ax" in sr.cb_coord.currentText()
    assert sr.selected_coordsys() == ("ghost_ax", -1)
    assert sr._lbl_missing.isHidden() is False
    sr.save_properties(r.model)
    assert r.model.get_string(ATTR_COORDSYS) == "ghost_ax"
    assert not r.model.contains(ATTR_COORDSYS_IDX)

    # 4. Signal coordsys_changed phat dung khi doi combo
    seen = []
    sr.coordsys_changed.connect(lambda n, i: seen.append((n, i)))
    idx_live = sr.cb_coord.findText("live_ax")
    sr.cb_coord.setCurrentIndex(idx_live)
    assert seen[-1] == ("live_ax", -1)


def test_mouse_measure_and_labeled_have_coordsys_tab(qtbot):
    from gui.widget.labeled_widget import LabeledWidget
    from gui.widget.mouse_measure_widget import MouseMeasureWidget

    for cls in (MouseMeasureWidget, LabeledWidget):
        w = cls()
        dlg = w.create_property_dialog(parent=None)
        qtbot.addWidget(dlg)
        titles = [dlg.tab_widget.tabText(i) for i in range(dlg.tab_widget.count())]
        assert TAB_COORDINATE_SYSTEM in titles


def test_property_dialog_ort_sheet_switch_keep_pos_and_edit_in_new_coordsys(qtbot):
    from gui.dlg.ort_sheet import OrtSheet
    from util.constants import POS_SOURCE_LOCATION, ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT

    ax = CoordinateWidget("ax1", width=146.0, height=146.0)
    r = RectWidget("r1", width=40.0, height=20.0)
    other = RectWidget("other", width=20.0, height=20.0)
    put_on_scene(ax, r, other)
    ax.setPos(300.0, 200.0)   # half=50, range=25 -> 2 px/unit, ydir=0 (UP)
    r.setPos(320.0, 190.0)    # trong ax1 = (10, 5); top-left = (300, 180)
    r.model.put(ATTR_X, 300.0)
    r.model.put(ATTR_Y, 180.0)
    r.model.put(ATTR_WIDTH, 40.0)
    r.model.put(ATTR_HEIGHT, 20.0)

    dlg = r.create_property_dialog()
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    cs = next(s for s in dlg.sheets if isinstance(s, CoordinateSystemSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION)

    # Doi sang ax1 -> so tinh tu quy doi, cong thuc giu nguyen
    cs.cb_coord.setCurrentIndex(cs.cb_coord.findText("ax1"))
    assert float(ort.edit_x.text()) == pytest.approx(10.0)
    assert float(ort.edit_y.text()) == pytest.approx(5.0)
    assert float(ort.edit_w.text()) == pytest.approx(20.0)
    assert float(ort.edit_h.text()) == pytest.approx(10.0)
    assert ort._lbl_coordsys_badge.isHidden() is False

    # Luu ngay -> vat dung yen (0 px drift)
    dlg.save_properties()
    assert r.model.get_string(ATTR_COORDSYS) == "ax1"
    assert float(r.model.get(ATTR_X)) == pytest.approx(300.0)
    assert float(r.model.get(ATTR_Y)) == pytest.approx(180.0)
    assert float(r.model.get(ATTR_WIDTH)) == pytest.approx(40.0)
    assert float(r.model.get(ATTR_HEIGHT)) == pytest.approx(20.0)

    # Mo lai, nhap X=0, Y=0, W=10, H=5 trong ax1 -> tam tai (300, 200), size (20, 10)
    dlg2 = r.create_property_dialog()
    qtbot.addWidget(dlg2)
    ort2 = next(s for s in dlg2.sheets if isinstance(s, OrtSheet))
    ort2.set_pos_source(POS_SOURCE_LOCATION)
    ort2.edit_x.setText("0")
    ort2.edit_y.setText("0")
    ort2.edit_w.setText("10")
    ort2.edit_h.setText("5")
    dlg2.save_properties()
    assert float(r.model.get(ATTR_WIDTH)) == pytest.approx(20.0)
    assert float(r.model.get(ATTR_HEIGHT)) == pytest.approx(10.0)
    assert float(r.model.get(ATTR_X)) + 10.0 == pytest.approx(300.0)
    assert float(r.model.get(ATTR_Y)) + 5.0 == pytest.approx(200.0)

    # Goi y lien ket cheo he quy chieu (khong khoa)
    ort2.edit_x.setText("<other>.centerx")
    ort2._update_cross_coordsys_hint()
    assert ort2._lbl_cross_coordsys_hint.isHidden() is False
    assert "other" in ort2._lbl_cross_coordsys_hint.text()
    # Cung he -> an
    other.model.put(ATTR_COORDSYS, "ax1")
    ort2._update_cross_coordsys_hint()
    assert ort2._lbl_cross_coordsys_hint.isHidden() is True


def test_polygon_vertices_pin_and_fromto_preserve_scene_in_coordsys(qtbot):
    from PyQt6.QtCore import QPointF
    from gui.dlg.ort_sheet import OrtSheet
    from gui.dlg.pin_dialog_sheet import PinDialogSheet
    from gui.widget.pin_widget import PinWidget
    from util.constants import (
        POS_SOURCE_LOCATION, POLY_FORMULA_VERTICES, ATTR_FROM, ATTR_TO, ATTR_X, ATTR_Y,
    )

    ax = CoordinateWidget("ax1", width=146.0, height=146.0)
    poly = PolygonWidget("p1")
    pin = PinWidget("pin1")
    vec = VectorWidget("v1")
    put_on_scene(ax, poly, pin, vec)
    ax.setPos(300.0, 200.0)

    # 1. Polygon vertices: gan ax1, mo -> OK khong lam hong dinh
    poly.model.put(ATTR_COORDSYS, "ax1")
    geom = poly.point_adapter()
    before_pts = [geom.read_point(poly.model, p) for p in poly.point_names]
    pdlg = poly.create_property_dialog()
    qtbot.addWidget(pdlg)
    port = next(s for s in pdlg.sheets if isinstance(s, OrtSheet))
    port.set_pos_source(POS_SOURCE_LOCATION)
    port.set_poly_formula_mode(POLY_FORMULA_VERTICES)
    panel = port._poly_formula_vertices_panel
    # Dinh dau hien theo ax1, khong phai pixel tho
    exp_u0 = ax.from_screen(*before_pts[0])
    assert float(panel._rows[0][1].text()) == pytest.approx(exp_u0[0], rel=1e-4)
    assert float(panel._rows[0][2].text()) == pytest.approx(exp_u0[1], rel=1e-4)
    pdlg.save_properties()
    after_pts = [geom.read_point(poly.model, p) for p in poly.point_names]
    for b, a in zip(before_pts, after_pts):
        assert a == pytest.approx(b, abs=1e-4)

    # 2. PinDialogSheet: doi coordsys giu vi tri, nhap (5, -5) -> (310, 210)
    pin.model.put(ATTR_X, 320.0)
    pin.model.put(ATTR_Y, 190.0)
    pindlg = pin.create_property_dialog()
    qtbot.addWidget(pindlg)
    pins = next(s for s in pindlg.sheets if isinstance(s, PinDialogSheet))
    pincs = next(s for s in pindlg.sheets if isinstance(s, CoordinateSystemSheet))
    pincs.cb_coord.setCurrentIndex(pincs.cb_coord.findText("ax1"))
    assert float(pins.edit_x.text()) == pytest.approx(10.0)
    assert float(pins.edit_y.text()) == pytest.approx(5.0)
    pins.edit_x.setText("5")
    pins.edit_y.setText("-5")
    pindlg.save_properties()
    assert float(pin.model.get(ATTR_X)) == pytest.approx(310.0)
    assert float(pin.model.get(ATTR_Y)) == pytest.approx(210.0)

    # 3. VectorWidget From-to formula: gan ax1, nhap (0,0) -> (10, 5) -> scene (300,200) -> (320,190)
    vec.set_endpoints(QPointF(300.0, 200.0), QPointF(340.0, 200.0), commit_model=True)
    vec.model.put(ATTR_COORDSYS, "ax1")
    vdlg = vec.create_property_dialog()
    qtbot.addWidget(vdlg)
    vort = next(s for s in vdlg.sheets if isinstance(s, OrtSheet))
    vort.set_pos_source(POS_SOURCE_LOCATION)
    assert float(vort.edit_start_x.text()) == pytest.approx(0.0)
    assert float(vort.edit_end_x.text()) == pytest.approx(20.0)
    vort.edit_end_x.setText("10")
    vort.edit_end_y.setText("5")
    vdlg.save_properties()
    assert vec.model.get_point(ATTR_FROM) == pytest.approx((300.0, 200.0))
    assert vec.model.get_point(ATTR_TO) == pytest.approx((320.0, 190.0))


def test_coordinate_widget_sheet_validation_preview_and_cancel(qtbot):
    from gui.dlg.coordinate_widget_sheet import CoordinateWidgetSheet
    from util.constants import ATTR_XRANGE, ATTR_XACTIVE, ATTR_YACTIVE

    ax = CoordinateWidget("ax1")
    put_on_scene(ax)
    ax.model.remove(ATTR_XACTIVE)
    ax.model.remove(ATTR_YACTIVE)
    dlg = ax.create_property_dialog()
    qtbot.addWidget(dlg)
    sheet = next(s for s in dlg.sheets if isinstance(s, CoordinateWidgetSheet))

    # 0 khong hop le (khong tu doi ngam -> 1.0)
    sheet.edit_xrange.setText("0")
    assert sheet.edit_xrange.is_valid() is False

    # Live preview cap nhat model + Cancel khoi phuc
    sheet.edit_xrange.setText("50")
    assert float(ax.model.get(ATTR_XRANGE)) == pytest.approx(50.0)
    dlg.reject()
    assert float(ax.model.get(ATTR_XRANGE)) == pytest.approx(25.0)
    assert not ax.model.contains(ATTR_XACTIVE)


# ---------------- Giai doan 3: Runtime, PointBinding, @o va widget dac thu ----------------

def test_runtime_delta_anchor_and_widthterm_in_coordsys(qtbot):
    from util.constants import (
        ATTR_POS_RELATIVE, ATTR_BASE_X, ATTR_BASE_Y, ATTR_SELF_ANCHOR,
        ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT, ATTR_XRANGE, ATTR_YRANGE,
        POS_SOURCE_LOCATION, ATTR_POS_SOURCE,
    )

    ax1 = CoordinateWidget("ax1", width=146.0, height=146.0)
    ax_big = CoordinateWidget("ax_big", width=246.0, height=246.0)
    ax_big.model.put(ATTR_XRANGE, 1.0)   # half=100, range=1 -> 100 px/unit
    ax_big.model.put(ATTR_YRANGE, 1.0)
    r = RectWidget("r1", width=40.0, height=20.0)
    ref = RectWidget("ref", width=20.0, height=30.0)
    put_on_scene(ax1, ax_big, r, ref)
    ax1.setPos(300.0, 200.0)      # sx=2, sy=-2
    ax_big.setPos(0.0, 0.0)

    # 1. Delta mode: base (310, 190) + delta (5, 5) trong ax1 -> (320, 180)
    r.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    r.model.put(ATTR_COORDSYS, "ax1")
    r.model.put(ATTR_POS_RELATIVE, 1)
    r.model.put(ATTR_BASE_X, 310.0)
    r.model.put(ATTR_BASE_Y, 190.0)
    r.model.put(ATTR_TERM_X, "5")
    r.model.put(ATTR_TERM_Y, "5")
    r.apply_simulation_step(0.0, {})
    c = r.mapToScene(r.rect().center())
    assert (c.x(), c.y()) == pytest.approx((320.0, 180.0))

    # 2. self_anchor = left, chi dat xterm = "0" -> mep trai tai 300, Y giu nguyen
    r.model.remove(ATTR_POS_RELATIVE)
    r.model.put(ATTR_SELF_ANCHOR, "left")
    r.model.put(ATTR_TERM_X, "0")
    r.model.remove(ATTR_TERM_Y)
    r.apply_simulation_step(0.0, {})
    assert r.mapToScene(r.rect().topLeft()).x() == pytest.approx(300.0)
    assert r.mapToScene(r.rect().center()).y() == pytest.approx(180.0)

    # 3. widthterm = "0.5" trong ax_big (100 px/unit) -> 50 px (khong bi chan <= 1.0 truoc khi scale)
    r.model.put(ATTR_COORDSYS, "ax_big")
    r.model.put(ATTR_TERM_WIDTH, "0.5")
    r.model.put(ATTR_TERM_HEIGHT, "0.25")
    r.apply_simulation_step(0.0, {})
    assert r.rect().width() == pytest.approx(50.0)
    assert r.rect().height() == pytest.approx(25.0)

    # 4. widthterm = "<ref>.width" cheo he -> khop chieu rong that cua ref (20 px)
    r.model.put(ATTR_COORDSYS, "ax1")
    r.model.put(ATTR_TERM_WIDTH, "<ref>.width")
    r.model.remove(ATTR_TERM_HEIGHT)
    r.apply_simulation_step(0.0, {})
    assert r.rect().width() == pytest.approx(20.0)


def test_at_object_cross_coordsys_receiver_frame_and_anisotropic(qtbot):
    from PyQt6.QtCore import QPointF
    from util.constants import ATTR_POS_SOURCE, POS_SOURCE_LOCATION

    ax = CoordinateWidget("ax_aniso", width=146.0, height=246.0)  # half_w=50 (sx=2), half_h=100 (sy=-4)
    ref = RectWidget("ref", width=40.0, height=80.0)
    vec = VectorWidget("vec")
    recv = RectWidget("recv", width=10.0, height=10.0)
    put_on_scene(ax, ref, vec, recv)
    ax.setPos(300.0, 200.0)
    ref.setPos(320.0, 160.0)
    vec.set_endpoints(QPointF(0.0, 0.0), QPointF(6.0, 16.0), commit_model=True)

    recv.model.put(ATTR_COORDSYS, "ax_aniso")
    assert recv._eval_bound_term("<ref>.centerx", {}, True) == pytest.approx(10.0)
    assert recv._eval_bound_term("<ref>.centery", {}, False) == pytest.approx(10.0)
    assert recv._eval_bound_term("<ref>.width", {}, True) == pytest.approx(20.0)
    assert recv._eval_bound_term("<ref>.height", {}, False) == pytest.approx(20.0)
    # Do dai xien bat dang huong: hypot(6/2, 16/-4) = hypot(3, -4) = 5
    assert recv._eval_bound_term("<vec>.length", {}, True) == pytest.approx(5.0)
    # Thuoc tinh phi hinh hoc giu nguyen
    assert recv._eval_bound_term("<ax_aniso>.xrange", {}, True) == pytest.approx(25.0)

    # Dat recv theo <ref>.centerx/centery -> trung khit tam ref (320, 160)
    recv.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    recv.model.put(ATTR_TERM_X, "<ref>.centerx")
    recv.model.put(ATTR_TERM_Y, "<ref>.centery")
    recv.apply_simulation_step(0.0, {})
    c = recv.mapToScene(recv.rect().center())
    assert (c.x(), c.y()) == pytest.approx((320.0, 160.0))


def test_point_binding_coordsys_runtime_pick_and_cross_hint(qtbot):
    import math
    from gui.dlg.ort_sheet import OrtSheet
    from util.coord_convention import CoordFrame
    from util.point_binding import (
        MODE_ABSOLUTE, MODE_RELATIVE, NULL_MODE_ABSOLUTE,
        PointBinding, resolve_point, write_binding,
    )
    from util.constants import ATTR_POS_SOURCE, POS_SOURCE_POINTS

    frame = CoordFrame.from_axes(300.0, 200.0, 50.0, 50.0, 25.0, 25.0, 1, 0, label="ax1")
    ev = lambda name: {"x": 10.0, "y": 5.0, "r": 10.0, "phi": math.pi / 2.0}.get(name)

    # Absolute khong null_point -> goc (300, 200)
    b_abs = PointBinding(mode=MODE_ABSOLUTE, var_x="x", var_y="y")
    assert resolve_point(b_abs, lambda t, r: None, (0.0, 0.0), eval_var=ev, coord_frame=frame) == pytest.approx((320.0, 190.0))

    # Relative cheo he: moc giu nguyen scene (100, 400), offset dung frame (sx=2, sy=-2)
    b_rel = PointBinding(mode=MODE_RELATIVE, target="other", ref_point="P1", var_x="x", var_y="y")
    assert resolve_point(b_rel, lambda t, r: (100.0, 400.0), (0.0, 0.0), eval_var=ev, coord_frame=frame) == pytest.approx((120.0, 390.0))

    # Polar voi bien
    b_pol = PointBinding(mode=MODE_ABSOLUTE, polar=True, var_x="r", var_y="phi")
    assert resolve_point(b_pol, lambda t, r: None, (0.0, 0.0), eval_var=ev, coord_frame=frame) == pytest.approx((300.0, 180.0))

    # var_y truyen is_x=False (khong bi ep True)
    seen_axes = []
    def ev_axis(name, is_x=True):
        seen_axes.append((name, is_x))
        return 1.0
    ev_axis._accepts_axis = True
    resolve_point(b_abs, lambda t, r: None, (0.0, 0.0), eval_var=ev_axis, coord_frame=frame)
    assert ("x", True) in seen_axes and ("y", False) in seen_axes

    # PointBindingSheet: Pick... quy doi Screen Y-up -> ax1 + cross-coordsys hint
    ax = CoordinateWidget("ax1", width=146.0, height=146.0)
    r = RectWidget("r1", width=20.0, height=20.0)
    other = RectWidget("other", width=20.0, height=20.0)
    scene = put_on_scene(ax, r, other)
    ax.setPos(300.0, 200.0)
    r.model.put(ATTR_COORDSYS, "ax1")
    r.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(r.model, "P1", PointBinding(mode=MODE_RELATIVE, target="other", ref_point="Center"))

    # Gia lap request_canvas_pick tra (320, -190) = Screen Y-up cua scene (320, 190) = ax1 (10, 5)
    scene.request_canvas_pick = lambda mode, cb: cb((320.0, -190.0))
    scene.show_names = False

    dlg = r.create_property_dialog()
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ps1 = ort.point_sheets["P1"]
    assert ps1._lbl_cross_hint.isHidden() is False
    assert "other" in ps1._lbl_cross_hint.text()
    # Chuyen sang Absolute va bam Pick...
    ps1._set_mode(MODE_ABSOLUTE)
    idx_abs = ps1.combo_null_mode.findData(NULL_MODE_ABSOLUTE)
    ps1.combo_null_mode.setCurrentIndex(idx_abs)
    ps1._on_pick_null_clicked()
    assert float(ps1.edit_null_x.text()) == pytest.approx(10.0)
    assert float(ps1.edit_null_y.text()) == pytest.approx(5.0)


def test_arrow_mouse_scale_chain_and_multi_vector_in_coordsys(qtbot):
    from PyQt6.QtCore import QPointF
    from gui.widget.chain_vector_widget import ChainVectorWidget
    from gui.widget.mouse_measure_widget import MouseMeasureWidget
    from gui.widget.multi_vector_widget import MultiVectorWidget
    from gui.widget.scale_widget import ScaleWidget
    from util.constants import (
        ATTR_END_X_TERM, ATTR_END_Y_TERM, ATTR_COORDSYS_IDX,
        ATTR_SCALE_REFERENCE, ATTR_SCALE_REF_POINT, SCALE_REF_POINT_END,
    )

    ax = CoordinateWidget("ax1", width=146.0, height=146.0)
    g = GraphWidget("g1")
    g.add_scale()
    g.scales[1].x_min, g.scales[1].x_max = -100.0, 100.0
    g.scales[1].y_min, g.scales[1].y_max = -200.0, 200.0
    vec = VectorWidget("v1")
    mm = MouseMeasureWidget("mm1")
    sc_g = ScaleWidget("sc_g")
    sc_ax = ScaleWidget("sc_ax")
    cv = ChainVectorWidget("cv1")
    mv = MultiVectorWidget("mv1")
    put_on_scene(ax, g, vec, mm, sc_g, sc_ax, cv, mv)
    ax.setPos(300.0, 200.0)
    g.setPos(100.0, 100.0)

    # 1. ArrowWidget._resolve_endpoint_scene dung coordsys
    vec.model.put(ATTR_COORDSYS, "ax1")
    vec.model.put(ATTR_END_X_TERM, "10")
    vec.model.put(ATTR_END_Y_TERM, "5")
    ep = vec._resolve_endpoint_scene("to")
    assert (ep.x(), ep.y()) == pytest.approx((320.0, 190.0))

    # 2. MouseMeasureWidget ho tro GraphWidget + coordsysidx=1
    mm.model.put(ATTR_COORDSYS, "g1")
    mm.model.put(ATTR_COORDSYS_IDX, 1)
    pt_s = g.to_screen(25.0, -50.0, 1)
    assert mm.sample_cursor(QPointF(*pt_s)) == pytest.approx((25.0, -50.0))

    # 3. ScaleWidget gan GraphWidget:Scale1 khong crash + dung Scale1
    sc_g.setPos(100.0, 100.0)
    sc_g.model.put(ATTR_COORDSYS, "g1")
    sc_g.model.put(ATTR_COORDSYS_IDX, 1)
    vmin, vmax = sc_g.value_range()
    assert vmax > vmin
    # ScaleWidget reference CoordinateWidget end -> vach chia duong (to_screen(xr, yr))
    sc_ax.model.put(ATTR_SCALE_REFERENCE, "ax1")
    sc_ax.model.put(ATTR_SCALE_REF_POINT, SCALE_REF_POINT_END)
    rp = sc_ax.reference_point_scene()
    assert (rp.x(), rp.y()) == pytest.approx(ax.to_screen(25.0, 25.0))

    # 4. ChainVectorWidget & MultiVectorWidget dung CoordFrame (giu world storage)
    cv.model.put(ATTR_COORDSYS, "ax1")
    cv.model.put("posx", 10.0)
    cv.model.put("posy", 5.0)
    cv.model.put("count", 1)
    cv.model.put("length", 10.0)
    cv.model.put("angle", 0.0)
    cv.update_from_model()
    assert (cv.pos().x(), cv.pos().y()) == pytest.approx((320.0, 190.0))
    assert cv._vectors[0][1].x() == pytest.approx(20.0)

    mv.model.put(ATTR_COORDSYS, "ax1")
    mv.model.put("x1", 0.0)
    mv.model.put("y1", 0.0)
    mv.model.put("x2", 10.0)
    mv.model.put("y2", 5.0)
    mv.model.put("count", 2)
    mv.update_from_model()
    assert (mv._p_from.x(), mv._p_from.y()) == pytest.approx((300.0, 200.0))
    assert (mv._p_to.x(), mv._p_to.y()) == pytest.approx((320.0, 190.0))


# ---------------- Giai doan 4: Script PASCL (WidgetWrapper, ScriptContext, PMScriptGenerator) ----------------

def test_widget_wrapper_roundtrip_polar_graph_scale_and_thread_safety(qtbot):
    import math
    import threading
    from pme.script.script_context import ScriptContext

    ax = CoordinateWidget("Ax1", width=146.0, height=146.0)
    g = GraphWidget("G1")
    g.add_scale()
    g.scales[1].x_min, g.scales[1].x_max = -100.0, 100.0
    g.scales[1].y_min, g.scales[1].y_max = -200.0, 200.0
    r = RectWidget("r1", width=40.0, height=20.0)
    r_g = RectWidget("r_g", width=20.0, height=20.0)
    vec = VectorWidget("v1")
    scene = put_on_scene(ax, g, r, r_g, vec)
    ax.setPos(300.0, 200.0)   # sx=2, sy=-2
    g.setPos(100.0, 100.0)

    # Tra cuu khong phan biet hoa/thuong ("ax1" vs "Ax1")
    r.model.put(ATTR_COORDSYS, "ax1")
    vec.model.put(ATTR_COORDSYS, "AX1")
    r_g.model.put(ATTR_COORDSYS, "g1")
    r_g.model.put(ATTR_COORDSYS_IDX, 1)

    ctx = ScriptContext(scene)
    wr = ctx.get_widget("r1")
    wv = ctx.get_widget("v1")
    wrg = ctx.get_widget("r_g")
    wax = ctx.get_widget("Ax1")

    # 1. resize / getWidth / getHeight round-trip (luon duong du ydir=UP)
    wr.resize(15.0, 10.0)
    assert float(r.model.get("width")) == pytest.approx(30.0)
    assert float(r.model.get("height")) == pytest.approx(20.0)
    assert wr.getWidth() == pytest.approx(15.0)
    assert wr.getHeight() == pytest.approx(10.0)

    # 2. moveTo / getX / getY va moveCenterTo / getCenterX / getCenterY round-trip
    wr.moveTo(5.0, 4.0)
    assert (wr.getX(), wr.getY()) == pytest.approx((5.0, 4.0))
    wr.moveCenterTo(0.0, 0.0)
    assert (wr.getCenterX(), wr.getCenterY()) == pytest.approx((0.0, 0.0))
    assert float(r.model.get("x")) + 15.0 == pytest.approx(300.0)
    assert float(r.model.get("y")) + 10.0 == pytest.approx(200.0)

    # 3. moveEndPolar cong diem `from` (khong keo ve goc (0,0) nhu bug leiterschaukelind.pap)
    wv.moveStart(10.0, 5.0)
    wv.moveEndPolar(10.0, math.pi / 2.0)
    assert (wv.getStartX(), wv.getStartY()) == pytest.approx((10.0, 5.0))
    assert (wv.getEndX(), wv.getEndY()) == pytest.approx((10.0, 15.0))
    assert wv.getLength() == pytest.approx(10.0)
    assert vec.model.get_point("to") == pytest.approx((320.0, 170.0))

    # 4. GraphWidget:Scale1
    wrg.moveCenterTo(25.0, -50.0)
    assert (wrg.getCenterX(), wrg.getCenterY()) == pytest.approx((25.0, -50.0))
    exp_s = g.to_screen(25.0, -50.0, 1)
    assert (float(r_g.model.get("x")) + 10.0, float(r_g.model.get("y")) + 10.0) == pytest.approx(exp_s)

    # 5. setAttr("x", ...) tren CoordinateWidget cap nhat ngay _cached_coord_frame
    wax.setAttr("x", 400.0 - 73.0)
    assert ax._cached_coord_frame.ox == pytest.approx(400.0)

    # 6. An toan luong: tren thread khac khong goi scene.items()
    orig_items = scene.items
    called_items = []
    scene.items = lambda *a, **kw: called_items.append(1) or orig_items(*a, **kw)
    err = []
    def _worker():
        try:
            w = ctx.get_widget("r1")
            w.moveCenterTo(2.0, 3.0)
            assert (w.getCenterX(), w.getCenterY()) == pytest.approx((2.0, 3.0))
            wg = ctx.get_widget("r_g")
            wg.moveCenterTo(10.0, 20.0)
            assert (wg.getCenterX(), wg.getCenterY()) == pytest.approx((10.0, 20.0))
        except Exception as exc:
            err.append(exc)
    try:
        t = threading.Thread(target=_worker)
        t.start()
        t.join(timeout=5.0)
    finally:
        scene.items = orig_items
        ctx.stop()
    assert not err, f"Worker thread error: {err}"
    assert called_items == []


def test_pms_script_generator_no_double_transform_in_coordsys():
    from pme.pms_script_generator import PMScriptGenerator

    doc = Document()
    # ax1: center=(300, 200), size=(146, 146) -> sx=2, sy=-2
    doc.animation_elements = [
        {
            "name": "ax1", "__CLASS__": AXES_CLASS,
            "x": 227.0, "y": 127.0, "width": 146.0, "height": 146.0,
            "xrange": 25.0, "yrange": 25.0, "xdirection": 1, "ydirection": 0,
        },
        {
            "name": "box1", "__CLASS__": "RectWidget",
            "x": 310.0, "y": 180.0, "width": 20.0, "height": 20.0,  # center (320, 190) -> ax1 (10, 5)
            "coordsys": "ax1",
            "xterm": "t",  # thieu yterm -> phai sinh 5.0 (KHONG phai 190.0!)
        },
        {
            "name": "box2", "__CLASS__": "RectWidget",
            "x": 300.0, "y": 190.0, "width": 20.0, "height": 20.0,
            "coordsys": "ax1",
            "posrelative": 1, "xbase": 310.0, "ybase": 190.0,  # base trong ax1 = (5, 5)
            "xterm": "t", "yterm": "0",
        },
    ]
    script = PMScriptGenerator(doc).generate_script()
    assert "<box1>.moveCenterTo(t, 5.0);" in script or "<box1>.moveCenterTo(t, 5);" in script
    assert "190" not in script
    assert "<box2>.moveCenterTo((5) + (t), (5) + (0));" in script


# ---------------- Giai doan 5: Vong doi Rename / Delete / Undo / Cascade / Clipboard ----------------

def test_lifecycle_rename_delete_undo_cascade_and_duplicate_coordsys(qtbot):
    from PyQt6.QtCore import QPointF
    from gui.action.clipboard_manager import ClipboardManager
    from gui.command.delete_widget_cmd import DeleteWidgetCommand
    from gui.widget.widget import Widget
    from gui.widget.widget_panel import WidgetPanel
    from util import scene_index
    from util.constants import ATTR_POS_SOURCE, POS_SOURCE_LOCATION

    doc = Document()
    doc.animation_elements.append({"name": "r1", "coordsys": "AxOld"})
    panel = WidgetPanel()
    panel.document = doc
    ax = CoordinateWidget("AxOld", width=146.0, height=146.0)
    r_formula = RectWidget("r_formula", width=20.0, height=20.0)
    r_static = RectWidget("r_static", width=20.0, height=20.0)
    for w in (ax, r_formula, r_static):
        w.doc = doc
        w.model.doc = doc
        panel.addItem(w)
    ax.setPos(300.0, 200.0)
    r_static.setPos(500.0, 500.0)
    r_formula.model.put(ATTR_COORDSYS, "axold")
    r_formula.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    r_formula.model.put(ATTR_TERM_X, "10")
    r_formula.model.put(ATTR_TERM_Y, "0")
    r_static.model.put(ATTR_COORDSYS, "AxOld")

    # 1. Cascade khi keo CoordinateWidget: vat cong thuc di theo, vat tinh dung yen (Option A)
    Widget.cascade_formula_updates(ax)
    assert r_formula.pos().x() == pytest.approx(320.0)
    ax.setPos(400.0, 200.0)
    Widget.cascade_formula_updates(ax)
    assert r_formula.pos().x() == pytest.approx(420.0)
    assert (r_static.pos().x(), r_static.pos().y()) == pytest.approx((500.0, 500.0))

    # 2. Rename qua PropertyDialog cap nhat ca scene, doc va invalidate scene_index
    dlg = ax.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.edit_name.setText("AxNew")
    dlg._on_ok()
    assert r_formula.model.get_string(ATTR_COORDSYS) == "AxNew"
    assert r_static.model.get_string(ATTR_COORDSYS) == "AxNew"
    assert doc.animation_elements[0]["coordsys"] == "AxNew"
    assert scene_index.find_widget(panel, "AxNew") is ax

    # 3. Duplicate ca cap -> remap coordsys sang ban sao moi va ghi "name" (chu thuong)
    cb = ClipboardManager()
    cb.copy_widgets([ax, r_static])
    paste_cmd = cb.paste_widgets(panel, offset=QPointF(20.0, 20.0))
    assert paste_cmd is not None
    pasted = paste_cmd.widgets
    pasted_ax = next(w for w in pasted if isinstance(w, CoordinateWidget))
    pasted_r = next(w for w in pasted if isinstance(w, RectWidget))
    assert pasted_r.model.get_string(ATTR_COORDSYS) == pasted_ax.name
    assert pasted_r.model.get_string("name") == pasted_r.name

    # 4. Delete + Undo: xoa AxNew go coordsys; Undo khoi phuc nguyen ven
    del_cmd = DeleteWidgetCommand(panel, [ax])
    del_cmd.do_it()
    assert not r_formula.model.contains(ATTR_COORDSYS)
    assert not r_static.model.contains(ATTR_COORDSYS)
    del_cmd.undo_it()
    assert r_formula.model.get_string(ATTR_COORDSYS) == "AxNew"
    assert r_static.model.get_string(ATTR_COORDSYS) == "AxNew"


def test_graph_view_set_document_and_restore_refresh_coordsys_vectors(qtbot):
    from gui.graph_view import GraphView
    from gui.widget.chain_vector_widget import ChainVectorWidget
    from gui.widget.multi_vector_widget import MultiVectorWidget

    # Dat ChainVector/MultiVector TRUOC CoordinateWidget (giong thu tu trong demo-pap/coordtrans2.pap)
    doc = Document()
    doc.animation_elements = [
        {
            "name": "ChainVectorWidget1",
            "__CLASS__": "de.uniwuerzburg.physik.pakma.gui.widget.ChainVectorWidget",
            "coordsys": "CoordinateWidget1",
            "posx": 32.8, "posy": -20.0, "count": 3, "length": 10.0, "angle": 0.0,
        },
        {
            "name": "MultiVectorWidget1",
            "__CLASS__": "de.uniwuerzburg.physik.pakma.gui.widget.MultiVectorWidget",
            "coordsys": "CoordinateWidget1",
            "x1": 7.2, "y1": 4.6, "x2": -35.4, "y2": 7.2, "count": 5, "length": 50.0,
        },
        {
            "name": "CoordinateWidget1",
            "__CLASS__": AXES_CLASS,
            "x": 111.0, "y": 268.0, "width": 191.0, "height": 186.0,
            "xrange": 25.0, "yrange": 25.0, "xdirection": 1, "ydirection": 1,
        },
    ]
    gv = GraphView()
    qtbot.addWidget(gv)
    gv.set_document(doc)

    by_name = {w.name: w for w in gv.animation_widgets}
    ax = by_name["CoordinateWidget1"]
    cv = by_name["ChainVectorWidget1"]
    mv = by_name["MultiVectorWidget1"]
    assert isinstance(ax, CoordinateWidget)
    assert isinstance(cv, ChainVectorWidget)
    assert isinstance(mv, MultiVectorWidget)

    # Ngay sau khi nap: vi tri phai duoc doi qua CoordinateWidget1 (KHONG con o (32.8, -20.0))
    exp_cv = ax.to_screen(32.8, -20.0)
    assert (cv.pos().x(), cv.pos().y()) == pytest.approx(exp_cv)
    assert (mv._p_from.x(), mv._p_from.y()) == pytest.approx(ax.to_screen(7.2, 4.6))
    assert (mv._p_to.x(), mv._p_to.y()) == pytest.approx(ax.to_screen(-35.4, 7.2))

    # Chup snapshot -> doi ca CoordinateWidget1 lan ChainVector -> restore_design_state phai ve dung vi tri goc
    panel = gv.canvas_scene
    snap = panel.snapshot_design_state()
    ax.model.put("x", 311.0)
    ax.update_from_model()
    cv.model.put("posx", 0.0)
    cv.update_from_model()
    assert cv.pos().x() != pytest.approx(exp_cv[0])

    panel.restore_design_state(snap)
    assert (cv.pos().x(), cv.pos().y()) == pytest.approx(exp_cv)
    assert (mv._p_from.x(), mv._p_from.y()) == pytest.approx(ax.to_screen(7.2, 4.6))


def test_worker_thread_graph_move_matches_auto_scaled_add_point(qtbot):
    import threading
    from PyQt6.QtWidgets import QApplication
    from pme.script.script_context import ScriptContext

    g = GraphWidget("G1")
    g.scales[0].auto_scale = True
    g.scales[0].x_min, g.scales[0].x_max = 0.0, 1.0
    g.scales[0].y_min, g.scales[0].y_max = 0.0, 1.0
    if not g.curves:
        g.add_curve("c0", 0)
    r = RectWidget("R1", width=20.0, height=20.0)
    scene = put_on_scene(g, r)
    g.setPos(250.0, 250.0)
    r.model.put(ATTR_COORDSYS, "G1")

    ctx = ScriptContext(scene)
    err = []
    def _worker():
        try:
            wg = ctx.get_widget("G1")
            wr = ctx.get_widget("R1")
            wg.addGraphPoint(0, 5.0, 5.0)
            wr.moveCenterTo(5.0, 5.0)
            # Round-trip ngay tren luong nen khong loi / khong lech
            assert (wr.getCenterX(), wr.getCenterY()) == pytest.approx((5.0, 5.0))
        except Exception as exc:
            err.append(exc)
    t = threading.Thread(target=_worker)
    t.start()
    t.join(timeout=5.0)
    for _ in range(5):
        QApplication.processEvents()
    qtbot.wait(30)
    QApplication.processEvents()
    ctx.stop()

    assert not err, f"Worker thread error: {err}"
    assert g.scales[0].x_max >= 5.0
    exp_s = g.to_screen(5.0, 5.0, 0)
    assert (r.pos().x(), r.pos().y()) == pytest.approx(exp_s)
    assert float(r.model.get("x")) + 10.0 == pytest.approx(exp_s[0])
    assert float(r.model.get("y")) + 10.0 == pytest.approx(exp_s[1])






