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
from PyQt6.QtWidgets import QGraphicsScene, QWidget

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
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_COORDSYS, ATTR_COORDSYS_IDX, ATTR_TERM_X, ATTR_TERM_Y,
    LBL_SCREEN_COORDS, TAB_COORDINATE_SYSTEM,
)

AXES_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.CoordinateWidget"
GRAPH_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.GraphWidget"

# Giu Scene song suot phien test (Scene bi thu dọn se xoa cac widget ben trong).
_SCENES = []


@pytest.fixture(autouse=True)
def _need_qapp(qapp):
    """Moi test o day deu tao QWidget -> phai co QApplication truoc."""
    return qapp


class FakeOwner(QWidget):
    """Owner toi thieu cua PropertyDialogSheet: `model`, `widget` va `scene`."""

    def __init__(self, widget=None):
        super().__init__()
        self.widget = widget
        self.model = widget.model if widget is not None else WidgetModel("owner")
        self.scene = widget.scene() if widget is not None else None


def put_on_scene(*widgets):
    """Widget cua PyPAKMA la QGraphicsWidget (khong phai QWidget) -> dua vao Scene.

    Scene phai duoc giu tham chieu: Scene bi thu dọn se xoa luon cac item trong no.
    """
    scene = QGraphicsScene()
    for w in widgets:
        scene.addItem(w)
    _SCENES.append(scene)
    return scene


def make_sheet(qtbot, widget=None):
    owner = FakeOwner(widget)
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
