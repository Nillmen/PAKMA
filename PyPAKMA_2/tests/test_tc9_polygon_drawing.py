"""Kiểm thử TC9-15: PolygonDrawingStrategy cơ chế vẽ tương tác đa giác chuẩn JPAKMA."""
# -*- coding: utf-8 -*-
"""TC7 Test suite cho PolygonDrawingStrategy (EditPolygonControl.java).
Kiểm tra chiến lược vẽ đa giác tự do điểm nối tiếp trên Canvas.
"""
import pytest
from PyQt6.QtWidgets import QApplication, QGraphicsSceneMouseEvent
from PyQt6.QtCore import Qt, QPointF, QEvent
from PyQt6.QtGui import QKeyEvent

from gui.widget.widget_panel import WidgetPanel
from gui.control.polygon_drawing_strategy import PolygonDrawingStrategy
from gui.widget.polygon_widget import PolygonWidget
from util.constants import Icons


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


class DummyMouseEvent:
    def __init__(self, scene_pos: QPointF, button=Qt.MouseButton.LeftButton):
        self._scene_pos = scene_pos
        self._button = button

    def scenePos(self) -> QPointF:
        return self._scene_pos

    def button(self):
        return self._button


def make_mouse_event(scene_pos: QPointF, button=Qt.MouseButton.LeftButton):
    return DummyMouseEvent(scene_pos, button)


def test_polygon_drawing_multi_vertex(qapp):
    """Vẽ đa giác 4 đỉnh P0 -> P1 -> P2 -> P3 -> click P0 để đóng."""
    panel = WidgetPanel()
    p0 = QPointF(100.0, 100.0)
    strat = PolygonDrawingStrategy(panel, p0)
    assert len(strat.points) == 1
    assert strat.preview_pos == p0
    assert strat.preview_item in panel.items()

    # Move chuột và click P1
    p1 = QPointF(200.0, 100.0)
    strat.mouse_move(make_mouse_event(p1))
    assert strat.preview_pos == p1
    strat.mouse_press(make_mouse_event(p1))
    assert len(strat.points) == 2

    # Click P2
    p2 = QPointF(200.0, 200.0)
    strat.mouse_press(make_mouse_event(p2))
    assert len(strat.points) == 3

    # Click P3
    p3 = QPointF(100.0, 200.0)
    strat.mouse_press(make_mouse_event(p3))
    assert len(strat.points) == 4

    # Rê chuột về gần P0 (< 12px)
    strat.mouse_move(make_mouse_event(QPointF(102.0, 101.0)))
    assert strat.is_near_start() is True

    # Click để khép kín đa giác
    strat.mouse_press(make_mouse_event(QPointF(102.0, 101.0)))

    # Kiểm tra widget được tạo trên panel
    polys = [it for it in panel.items() if isinstance(it, PolygonWidget)]
    assert len(polys) == 1
    poly_widget = polys[0]
    assert poly_widget.isSelected() is True
    assert poly_widget.is_vertex_editing() is True
    assert len(poly_widget._point_tuples()) == 4
    # Preview item đã được dọn dẹp
    assert strat.preview_item is None


def test_polygon_drawing_right_click_finish(qapp):
    """Vẽ 3 đỉnh rồi click chuột phải để hoàn tất."""
    panel = WidgetPanel()
    p0 = QPointF(50.0, 50.0)
    strat = PolygonDrawingStrategy(panel, p0)
    strat.mouse_press(make_mouse_event(QPointF(150.0, 50.0)))
    strat.mouse_press(make_mouse_event(QPointF(100.0, 120.0)))
    assert len(strat.points) == 3

    # Chuột phải
    strat.mouse_press(make_mouse_event(QPointF(100.0, 120.0), button=Qt.MouseButton.RightButton))

    polys = [it for it in panel.items() if isinstance(it, PolygonWidget)]
    assert len(polys) == 1
    assert len(polys[0]._point_tuples()) == 3


def test_polygon_drawing_cancel_escape(qapp):
    """Bấm phím Escape hủy vẽ và dọn dẹp preview."""
    panel = WidgetPanel()
    strat = PolygonDrawingStrategy(panel, QPointF(10.0, 10.0))
    key_event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Escape, Qt.KeyboardModifier.NoModifier)
    strat.key_press(key_event)

    assert strat.preview_item is None
    polys = [it for it in panel.items() if isinstance(it, PolygonWidget)]
    assert len(polys) == 0


def test_polygon_drawing_backspace_undo_vertex(qapp):
    """Phím Backspace xóa đỉnh vừa đặt."""
    panel = WidgetPanel()
    strat = PolygonDrawingStrategy(panel, QPointF(0.0, 0.0))
    strat.mouse_press(make_mouse_event(QPointF(50.0, 0.0)))
    strat.mouse_press(make_mouse_event(QPointF(50.0, 50.0)))
    assert len(strat.points) == 3

    bs_event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Backspace, Qt.KeyboardModifier.NoModifier)
    strat.key_press(bs_event)
    assert len(strat.points) == 2
