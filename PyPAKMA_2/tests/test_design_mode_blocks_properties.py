# -*- coding: utf-8 -*-
"""TC9-35: khi mô phỏng chạy (design_mode=False) thì double-click / chuột phải
KHÔNG được mở Properties hay menu ngữ cảnh thiết kế; ở chế độ Design thì vẫn mở.

Dùng QGraphicsView + QTest vì PyQt6 không cho tạo QGraphicsSceneMouseEvent trực tiếp.
"""
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsView
from PyQt6.QtTest import QTest

from gui.widget.rect_widget import RectWidget


def _make_view(qtbot, name="rect1"):
    scene = QGraphicsScene()
    scene.setSceneRect(-200, -200, 400, 400)
    rect = RectWidget(name)
    scene.addItem(rect)
    view = QGraphicsView(scene)
    view.resize(400, 400)
    view.show()
    qtbot.addWidget(view)
    return rect, scene, view


def _dbl_click(view, rect):
    QTest.mouseDClick(view.viewport(), Qt.MouseButton.LeftButton,
                      pos=view.mapFromScene(rect.scenePos()))


class _FakeMenuEvent:
    """Event tối thiểu cho contextMenuEvent (nhánh chặn chỉ gọi ignore/accept)."""

    def __init__(self):
        self._accepted = True

    def ignore(self):
        self._accepted = False

    def accept(self):
        self._accepted = True

    def isAccepted(self):
        return self._accepted

    def screenPos(self):
        return QPointF(0.0, 0.0)


def test_double_click_blocked_outside_design_mode(qtbot, monkeypatch):
    rect, scene, view = _make_view(qtbot)
    calls = []
    monkeypatch.setattr(rect, "open_properties_dialog",
                        lambda *a, **k: calls.append(1))

    scene.is_design_mode = False
    _dbl_click(view, rect)
    assert calls == [], "Đang chạy mô phỏng mà vẫn mở Properties"

    scene.is_design_mode = True
    _dbl_click(view, rect)
    assert calls == [1], "Chế độ thiết kế phải mở được Properties"


def test_double_click_uses_widget_flag_when_scene_has_no_flag(qtbot, monkeypatch):
    """Scene không có cờ is_design_mode -> lấy cờ của chính widget."""
    rect, scene, view = _make_view(qtbot, name="rect2")
    calls = []
    monkeypatch.setattr(rect, "open_properties_dialog",
                        lambda *a, **k: calls.append(1))

    rect.is_design_mode = False
    _dbl_click(view, rect)
    assert calls == []

    rect.is_design_mode = True
    _dbl_click(view, rect)
    assert calls == [1]


def test_context_menu_blocked_outside_design_mode(qtbot, monkeypatch):
    rect = RectWidget("rect3")
    scene = QGraphicsScene()
    scene.addItem(rect)
    monkeypatch.setattr(rect, "get_context_menu", lambda: None)

    scene.is_design_mode = False
    ev = _FakeMenuEvent()
    rect.contextMenuEvent(ev)
    assert ev.isAccepted() is False, "Đang chạy mà vẫn hiện menu ngữ cảnh"

    scene.is_design_mode = True
    ev2 = _FakeMenuEvent()
    rect.contextMenuEvent(ev2)
    assert ev2.isAccepted() is True
