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

