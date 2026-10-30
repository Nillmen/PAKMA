# -*- coding: utf-8 -*-
"""Kiểm thử cầu nối PME -> Giao diện (gui/pme_view_bridge.py).

PMEEngine chỉ được làm việc với interface này, không được biết MainView
(xem tests/test_architecture.py::test_pme_khong_cham_main_view).
"""
from types import SimpleNamespace

from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsScene, QTabWidget, QWidget

from gui.pme_view_bridge import PMEViewBridge
from model.document import Document
from pme.pme_engine import PMEEngine


class _FakeItem(QGraphicsRectItem):
    """Item giả có đủ giao diện mà cầu nối dùng tới."""

    def __init__(self, calls, name="item1"):
        super().__init__()
        self.calls = calls
        self.name = name

    def reset_graph(self):
        self.calls.append(("reset_graph", self.name))

    def set_current_value(self, value):
        self.calls.append(("set_current_value", self.name, value))


class _FakeGraphView(QWidget):
    def __init__(self, scene):
        super().__init__()
        self.panel = scene
        self.canvas_scene = scene
        self.calls = []
        self.rebuilt_with = None

    def set_document(self, doc):
        self.rebuilt_with = doc

    def clear_canvas_trails(self):
        self.calls.append("clear_canvas_trails")

    def clear_stamped_canvas(self):
        self.calls.append("clear_stamped_canvas")


class _FakeScriptPane:
    def __init__(self):
        self.text = None

    def setPlainText(self, text):
        self.text = text


class _FakeMainView(QWidget):
    """MainView rút gọn: đủ thuộc tính cho PMEViewBridge."""

    def __init__(self):
        super().__init__()
        self.calls = []
        self.document = Document()
        self.anim_scene = QGraphicsScene()
        self.model_scene = QGraphicsScene()
        self.graph_view = _FakeGraphView(self.anim_scene)
        self.pm_view = SimpleNamespace(panel=self.model_scene)
        self.text_pane = _FakeScriptPane()
        self.script_view = SimpleNamespace(text_pane=self.text_pane)
        self.tabbed_pane = QTabWidget()
        self.tabbed_pane.addTab(QWidget(), "Animation")
        self.tabbed_pane.addTab(QWidget(), "Model")
        self.tabbed_pane.setCurrentIndex(1)

    def sync_document_from_views(self):
        self.calls.append("sync_document_from_views")


def _bridge():
    view = _FakeMainView()
    return view, PMEViewBridge(view)


def test_sync_document_va_script_text(qapp):
    view, bridge = _bridge()
    bridge.sync_document()
    assert view.calls == ["sync_document_from_views"]

    bridge.set_script_text("program test;")
    assert view.text_pane.text == "program test;"


def test_show_animation_tab_va_scene(qapp):
    view, bridge = _bridge()
    bridge.show_animation_tab()
    assert view.tabbed_pane.currentIndex() == 0
    assert bridge.animation_scene() is view.anim_scene
    assert bridge.animation_panel() is view.anim_scene


def test_item_va_reset_graph_va_clear_stamps(qapp):
    view, bridge = _bridge()
    calls = []
    view.anim_scene.addItem(_FakeItem(calls, "rect1"))
    view.model_scene.addItem(_FakeItem(calls, "m1"))

    assert len(bridge.animation_items()) == 1
    assert len(bridge.model_items()) == 1

    bridge.reset_graphs()
    assert calls == [("reset_graph", "rect1")]

    bridge.clear_stamps()
    assert view.graph_view.calls == ["clear_canvas_trails"]


def test_rebuild_animation_dung_lai_tu_document(qapp):
    view, bridge = _bridge()
    bridge.rebuild_animation()
    assert view.graph_view.rebuilt_with is view.document


def test_engine_dispatch_qua_cau_noi(qapp):
    """PMEEngine phát bước mô phỏng qua cầu nối, không tự chạm widget."""
    view, bridge = _bridge()
    calls = []

    class _AnimItem(_FakeItem):
        def apply_simulation_step(self, t, state):
            calls.append(("anim", self.name, t))

    anim = _AnimItem(calls, "rect1")
    view.anim_scene.addItem(anim)
    view.model_scene.addItem(_FakeItem(calls, "m1"))

    engine = PMEEngine(Document())
    engine.attach_view(bridge)
    engine.dispatch_simulation_step(0.25, {"m1": 3.5})

    assert ("anim", "rect1", 0.25) in calls
    assert ("set_current_value", "m1", 3.5) in calls
