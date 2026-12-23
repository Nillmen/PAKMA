"""
Tests for:
  1. Top-level PointMarkerOverlayItem (P1/P2/P3/P1..PN always above overlapping widgets,
     global anti-overlap collision avoidance across multiple selected widgets, clean clear).
  2. Complete, deduplicated 9-anchor Relative reference points across all widget categories
     (Rect/Oval/Image/Gauges/Circle/Arrow/MultiVector/ChainVector/Triangle/Polygon/Pin),
     legacy alias preservation, and rotation-safe read_point_live().
"""
from __future__ import annotations

import math
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import QComboBox
import pytest

from gui.dlg.point_binding_sheet import (
    lookup_widget_point,
    populate_ref_point_combo,
    ref_point_entries_for_target,
    ref_points_for_target,
)
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.bar_widget import BarWidget
from gui.widget.chain_vector_widget import ChainVectorWidget
from gui.widget.circle_widget import CircleWidget
from gui.widget.clock_widget import ClockWidget
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.image_widget import ImageWidget
from gui.widget.line_widget import LineWidget
from gui.widget.multi_vector_widget import MultiVectorWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.pin_widget import PinWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.scale_widget import ScaleWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.text_widget import TextWidget
from gui.widget.triangle_widget import TriangleWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.widget_panel import WidgetPanel
from util.constants import ATTR_COLOR, POINT_MARKER_Z_VALUE


def test_p1p2_overlay_renders_above_higher_z_occluding_shape():
    panel = WidgetPanel(width=400, height=300)

    # Bottom widget (z = -5): selected, so its P1/P2 must show ON TOP of everything
    bottom = RectWidget("bottom_rect", width=100, height=80)
    bottom.setPos(150.0, 150.0)
    bottom.setZValue(-5.0)
    bottom.color = QColor("#10B981")
    bottom.model.set_color(ATTR_COLOR, QColor("#10B981"))

    # Top opaque dark cover widget (z = +50): completely covers bottom_rect AND its P1/P2 area!
    cover = RectWidget("top_cover", width=260, height=220)
    cover.setPos(150.0, 150.0)
    cover.setZValue(50.0)
    cover.color = QColor("#0F172A")
    cover.model.set_color(ATTR_COLOR, QColor("#0F172A"))

    panel.addItem(bottom)
    panel.addItem(cover)
    bottom.setSelected(True)

    ov = panel._point_marker_overlay
    assert ov is not None
    assert ov.zValue() == POINT_MARKER_Z_VALUE
    assert ov.zValue() > cover.zValue()
    assert len(ov._placed) == 2

    # Render full scene -> pill pixels at P1 & P2 centers must NOT be covered by dark #0F172A!
    img = QImage(320, 300, QImage.Format.Format_ARGB32)
    img.fill(QColor("#FFFFFF"))
    p = QPainter(img)
    panel.render(p, QRectF(0, 0, 320, 300), QRectF(0, 0, 320, 300))
    p.end()

    for _spec, _font, center_pt, _pill_rect, _draw_pill in ov._placed:
        px = img.pixelColor(int(round(center_pt.x())), int(round(center_pt.y())))
        # Pill background is warm light cream (~255,251,235) or amber accent text — never dark #0F172A!
        assert (px.red() > 150 or px.green() > 80), f"Pill at {center_pt} appears occluded: {px.name()}"

    # Deselecting clears overlay bounds cleanly (0 ghosting)
    bottom.setSelected(False)
    assert ov._placed == []
    assert ov.boundingRect().isEmpty()


def test_p1p2_overlay_never_blocks_mouse_hit_test_or_right_click_context_menu():
    from PyQt6.QtGui import QTransform

    panel = WidgetPanel(width=400, height=300)
    rect = RectWidget("box1", width=120, height=80)
    rect.setPos(150.0, 140.0)
    panel.addItem(rect)
    rect.setSelected(True)

    ov = panel._point_marker_overlay
    assert ov is not None and len(ov._placed) == 2

    # Right-clicking on the widget body AND directly on its P1/P2 corner or pill must never hit overlay!
    center_pt = QPointF(150.0, 140.0)
    assert ov not in panel.items(center_pt)
    assert panel.itemAt(center_pt, QTransform()) is rect
    assert panel.item_with_own_menu(center_pt) is rect

    # Right-clicking directly on a ResizeHandle must also fall through to RectWidget's context menu
    handle_pt = rect.mapToScene(rect.rect().topLeft())
    assert ov not in panel.items(handle_pt)
    assert panel.item_with_own_menu(handle_pt) is rect


def test_p1p2_overlay_avoids_pill_collisions_across_connected_selected_widgets():
    panel = WidgetPanel(width=400, height=300)
    r = RectWidget("box", width=80, height=60)
    r.setPos(150.0, 150.0)
    sp = SpringWidget("spring")
    # Connect Spring P1 directly to box's top-left (same exact anchor as box's P1!)
    p1_scene = r.mapToScene(r.rect().topLeft())
    sp.set_endpoints(p1_scene, QPointF(p1_scene.x() - 80.0, p1_scene.y()))
    panel.addItem(r)
    panel.addItem(sp)

    r.setSelected(True)
    sp.setSelected(True)

    ov = panel._point_marker_overlay
    assert ov is not None
    pills = [pill_r for _s, _f, _c, pill_r, draw_p in ov._placed if draw_p]
    assert len(pills) == 4
    # No two pills may overlap even though box.P1 and spring.P1 share the exact same anchor!
    for i in range(len(pills)):
        for j in range(i + 1, len(pills)):
            assert not pills[i].intersects(pills[j]), f"Pills {i} and {j} overlapped: {pills[i]} vs {pills[j]}"


def test_relative_ref_points_complete_and_deduplicated_across_all_widget_types():
    panel = WidgetPanel()
    owner = RectWidget("owner")
    panel.addItem(owner)

    # 1. Bbox widgets with P1/P2 -> 9 unique points (P1=TopLeft, P2=BottomRight, no duplicates)
    for cls in (RectWidget, OvalWidget, ScaleWidget, ClockWidget):
        w = cls(f"t_{cls.__name__}")
        panel.addItem(w)
        entries = ref_point_entries_for_target(owner, w.name)
        keys = [k for k, _ in entries]
        assert len(keys) == 9
        assert set(keys) == {"Center", "P1", "Top", "TopRight", "Left", "Right", "BottomLeft", "Bottom", "P2"}
        assert "TopLeft" not in keys and "BottomRight" not in keys

    # 2. Single-point widgets -> 9 unique points (P1=TopLeft, BottomRight included)
    for cls in (ImageWidget, TextWidget):
        w = cls(f"t_{cls.__name__}")
        panel.addItem(w)
        keys = ref_points_for_target(owner, w.name)
        assert len(keys) == 9
        assert set(keys) == {"Center", "P1", "Top", "TopRight", "Left", "Right", "BottomLeft", "Bottom", "BottomRight"}

    # 3. CircleWidget -> NO duplicate P1/Center; includes 4 diagonal 45° rim points + P2
    c = CircleWidget("t_circle")
    panel.addItem(c)
    c_entries = ref_point_entries_for_target(owner, c.name)
    c_keys = [k for k, _ in c_entries]
    assert "P1" not in c_keys
    assert ("Center", "Center (P1)") in c_entries
    assert ("P2", "Perimeter (P2)") in c_entries
    assert set(c_keys) == {
        "Center", "P2", "Top", "Bottom", "Left", "Right",
        "TopLeft", "TopRight", "BottomLeft", "BottomRight",
    }

    # 4. 2-endpoint widgets + MultiVector -> clean 3 points (no bogus Top/Bottom/Left/Right!)
    for cls in (ArrowWidget, VectorWidget, SpringWidget, LineWidget, BarWidget, MultiVectorWidget):
        w = cls(f"t_{cls.__name__}")
        panel.addItem(w)
        keys = ref_points_for_target(owner, w.name)
        assert keys == ["P1", "Center", "P2"], f"{cls.__name__} got {keys}"

    # 5. ChainVectorWidget -> P1, Center, End (no bogus bbox sides!)
    cv = ChainVectorWidget("t_chain")
    panel.addItem(cv)
    assert ref_points_for_target(owner, cv.name) == ["P1", "Center", "End"]

    # 6. TriangleWidget -> clean P1, P2, P3, Center
    tri = TriangleWidget("t_tri")
    panel.addItem(tri)
    assert ref_points_for_target(owner, tri.name) == ["P1", "P2", "P3", "Center"]

    # 7. PolygonWidget -> P1..PN + 9 box points
    poly = PolygonWidget("t_poly")
    panel.addItem(poly)
    p_keys = ref_points_for_target(owner, poly.name)
    assert "P1" in p_keys and "TopRight" in p_keys and "BottomLeft" in p_keys

    # 8. Non-point-binding box widgets -> all 9 bbox anchors
    for cls in (AnalogGaugeWidget, CoordinateWidget):
        w = cls(f"t_{cls.__name__}")
        panel.addItem(w)
        keys = ref_points_for_target(owner, w.name)
        assert set(keys) == {"Center", "TopLeft", "Top", "TopRight", "Left", "Right", "BottomLeft", "Bottom", "BottomRight"}

    # 9. PinWidget -> Center only
    pin = PinWidget("t_pin")
    panel.addItem(pin)
    assert ref_points_for_target(owner, pin.name) == ["Center"]


def test_legacy_ref_point_aliases_and_accurate_corner_and_rotated_lookup(qtbot):
    panel = WidgetPanel()
    owner = VectorWidget("vec")
    rect = RectWidget("box", width=100, height=60)
    rect.setPos(200.0, 100.0)
    circle = CircleWidget("ball")
    circle.setPos(300.0, 200.0)
    circle.set_to_point(50.0, 0.0)
    panel.addItem(owner)
    panel.addItem(rect)
    panel.addItem(circle)

    # Legacy "P1" on CircleWidget maps cleanly to "Center (P1)" without adding a duplicate entry
    cb = QComboBox()
    qtbot.addWidget(cb)
    populate_ref_point_combo(cb, owner, "ball", preferred="P1")
    assert cb.currentData() == "Center"
    assert cb.currentText() == "Center (P1)"
    assert cb.count() == 10

    # Legacy "TopLeft" on RectWidget maps cleanly to "TopLeft (P1)" (key "P1")
    populate_ref_point_combo(cb, owner, "box", preferred="TopLeft")
    assert cb.currentData() == "P1"
    assert cb.currentText() == "TopLeft (P1)"
    assert cb.count() == 9

    # Exact corner lookup on RectWidget (center 200,100; w=100, h=60 -> x=[150..250], y=[70..130])
    assert lookup_widget_point(owner, "box", "TopRight") == pytest.approx((250.0, 70.0))
    assert lookup_widget_point(owner, "box", "BottomLeft") == pytest.approx((150.0, 130.0))

    # Rotation-safe lookup on RectWidget rotated 90° clockwise around center (200, 100):
    # local TopLeft (-50, -30) rotated +90° -> (+30, -50) -> scene (230, 50)
    rect.setRotation(90.0)
    assert lookup_widget_point(owner, "box", "P1") == pytest.approx((230.0, 50.0), abs=1e-4)
    assert lookup_widget_point(owner, "box", "TopLeft") == pytest.approx((230.0, 50.0), abs=1e-4)

    # Exact 45° rim corner lookup on CircleWidget (center 300,200; r=50 -> d=50/sqrt(2))
    d = 50.0 / math.sqrt(2.0)
    assert lookup_widget_point(owner, "ball", "TopRight") == pytest.approx((300.0 + d, 200.0 - d), abs=1e-4)
    assert lookup_widget_point(owner, "ball", "BottomLeft") == pytest.approx((300.0 - d, 200.0 + d), abs=1e-4)
    assert lookup_widget_point(owner, "ball", "Center") == pytest.approx((300.0, 200.0), abs=1e-4)
    assert lookup_widget_point(owner, "ball", "P1") == pytest.approx((300.0, 200.0), abs=1e-4)
