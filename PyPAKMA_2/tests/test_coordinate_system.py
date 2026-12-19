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


