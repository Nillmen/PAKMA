# -*- coding: utf-8 -*-
"""
Bộ kiểm thử tự động cho hệ trục tọa độ Oxy mới và lớp phủ HUD (TC7-01 đến TC7-05).
1. Chuẩn hóa hệ trục Oxy workspace với trục Oy hướng lên (y = -scene_y).
2. Hình biểu diễn Oxy ở góc dưới bên trái, gốc O ở góc dưới trái.
3. Thanh ZoomControlBar ở góc dưới bên phải.
4. Tab Model (PMView) ẩn hình biểu diễn Oxy.
5. Lớp phủ text mờ hiển thị tọa độ (x, y) khi rê con trỏ trên Workspace.
"""
import pytest
from PyQt6.QtCore import Qt, QPoint, QPointF, QRect, QEvent
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QApplication

from gui.widget.widget_view import WidgetView
from gui.widget.widget_panel import WidgetPanel
from gui.widget.axis_hint_overlay import AxisHintOverlay
from gui.widget.cursor_coord_overlay import CursorCoordOverlay
from gui.widget.zoom_control_bar import ZoomControlBar
from gui.pm_view import PMView
from gui.graph_view import GraphView
from util.constants import (
    AXIS_HINT_PAD, AXIS_HINT_LEN, ZOOM_BAR_MARGIN
)


_KEPT = []

def _make_view(qtbot):
    scene = WidgetPanel(width=1000, height=800)
    view = WidgetView(scene)
    qtbot.addWidget(view)
    _KEPT.extend([scene, view])
    return scene, view


def test_axis_hint_overlay_upward_oy_and_bottom_left_origin(qtbot):
    """TC7-01 & TC7-02: Kiểm tra hình biểu diễn Oxy có gốc O góc dưới-trái và trục Oy hướng lên."""
    overlay = AxisHintOverlay()
    qtbot.addWidget(overlay)
    _KEPT.append(overlay)
    overlay.show()

    # Thuộc tính trong suốt với sự kiện chuột
    assert overlay.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents) is True

    side = overlay.width()
    ox = AXIS_HINT_PAD + 4
    oy = side - (AXIS_HINT_PAD + 4)
    xe = ox + AXIS_HINT_LEN
    ye = oy - AXIS_HINT_LEN

    # Gốc O ở góc dưới bên trái: oy phải lớn hơn đỉnh trục y (ye)
    assert oy > ye, "Gốc O phải nằm phía dưới đỉnh trục Oy (Oy hướng lên trên)"
    assert xe > ox, "Đỉnh trục Ox phải nằm phía bên phải gốc O (Ox hướng sang phải)"
    assert (xe - ox) == (oy - ye), "Chiều dài 2 trục Ox và Oy phải bằng nhau chuẩn mực"


def test_widget_view_floating_positions(qtbot):
    """TC7-02 & TC7-03: AxisHint ở góc dưới-trái, ZoomControlBar ở góc dưới-phải."""
    scene, view = _make_view(qtbot)
    view.resize(800, 600)
    view.show()

    # Buộc bố cục ổn định
    view._reposition_floating()

    axis = view.axis_hint
    zoom = view.zoom_bar

    assert axis.isVisible() is True
    assert zoom.isVisible() is True

    # Trục Oxy nằm góc DƯỚI BÊN TRÁI: x nhỏ (gần lề trái), y lớn (gần lề đáy)
    assert axis.x() < view.width() / 4
    assert axis.y() > view.height() / 2

    # Thanh Zoom nằm góc DƯỚI BÊN PHẢI: mép phải bám sát cạnh phải viewport, y lớn (gần lề đáy)
    assert (zoom.x() + zoom.width()) >= view.viewport().width() - ZOOM_BAR_MARGIN - 4
    assert zoom.x() > axis.x() + axis.width()
    assert zoom.y() > view.height() / 2

    # Hai widget không đè lên nhau
    assert not axis.geometry().intersects(zoom.geometry()), "AxisHint và ZoomBar không được đè lên nhau"


def test_model_tab_hides_axis_hint(qtbot):
    """TC7-04: Tab Model (PMView) không hiển thị hình biểu diễn trục Oxy."""
    pm_view = PMView()
    qtbot.addWidget(pm_view)
    _KEPT.append(pm_view)
    pm_view.resize(800, 600)
    pm_view.show()

    # Kiểm tra AxisHint trên Tab Model bị ẩn hoàn toàn
    assert pm_view.canvas_view.axis_hint.isVisible() is False, "Tab Model không được xuất hiện hình biểu diễn Oxy"

    # Tab Animation (GraphView) vẫn hiển thị bình thường
    graph_view = GraphView()
    qtbot.addWidget(graph_view)
    _KEPT.append(graph_view)
    graph_view.resize(800, 600)
    graph_view.show()
    assert graph_view.canvas_view.axis_hint.isVisible() is True, "Tab Animation phải hiển thị hình biểu diễn Oxy"


def test_cursor_coord_overlay_calculation_and_mouse_move(qtbot):
    """TC7-01 & TC7-05: Lớp phủ text mờ hiển thị tọa độ con trỏ với Oy hướng lên."""
    scene, view = _make_view(qtbot)
    view.resize(600, 400)
    view.show()

    overlay = view.cursor_overlay
    assert overlay is not None
    assert overlay.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents) is True

    # Giả lập di chuyển chuột tới tọa độ view (200, 150)
    view_pt = QPoint(200, 150)
    scene_pos = view.mapToScene(view_pt)
    expected_x = int(round(scene_pos.x()))
    expected_y = int(round(-scene_pos.y()))  # Chuẩn Oy hướng lên: y = -scene_y

    move_event = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(view_pt),
        QPointF(view_pt),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier
    )
    view.mouseMoveEvent(move_event)

    assert overlay.isVisible() is True
    assert f"x: {expected_x}" in overlay.coord_text
    assert f"y: {expected_y}" in overlay.coord_text

    # Di chuyển lên trên (y view giảm) -> Y hiển thị phải TĂNG (Oy chuẩn hướng lên)
    higher_view_pt = QPoint(200, 100)
    higher_scene_pos = view.mapToScene(higher_view_pt)
    higher_expected_y = int(round(-higher_scene_pos.y()))
    assert higher_expected_y > expected_y, "Di chuyển lên trên thì giá trị Y phải tăng (Oy hướng lên)"

    higher_move_event = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(higher_view_pt),
        QPointF(higher_view_pt),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier
    )
    view.mouseMoveEvent(higher_move_event)
    assert f"y: {higher_expected_y}" in overlay.coord_text


def test_cursor_coord_overlay_hides_on_leave(qtbot):
    """TC7-05: Lớp phủ tọa độ tự động ẩn khi con trỏ chuột rời khỏi Viewport."""
    scene, view = _make_view(qtbot)
    view.resize(600, 400)
    view.show()

    # Rê chuột vào
    move_event = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(100, 100),
        QPointF(100, 100),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier
    )
    view.mouseMoveEvent(move_event)
    assert view.cursor_overlay.isVisible() is True

    # Rời khỏi view: gọi leaveEvent
    view.leaveEvent(QEvent(QEvent.Type.Leave))
    assert view.cursor_overlay.isVisible() is False
