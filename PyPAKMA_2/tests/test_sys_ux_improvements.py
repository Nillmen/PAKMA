"""Tests for the system-wide UX improvements across PyPAKMA_2:
1. SysUX-1: Floating Canvas SimStatusBadge (Running / Paused / Replaying + live t)
2. SysUX-2: Full Undo/Redo (Ctrl+Z / Ctrl+Y) for PropertyDialog via ChangePropertyCommand
3. SysUX-4: Rich Model Variable dropdown (`x  [Cumulate = 0]`, `dx  [Rate]`) in Event Board
"""
from __future__ import annotations

from PyQt6.QtCore import QPointF, Qt

from gui.command.command_processor import CommandProcessor
from gui.command.property_cmd import ChangePropertyCommand
from gui.events.event_board_frame import EventBoardFrame
from gui.events.rule_editor_widget import RuleEditorWidget
from gui.main_view import MainView
from gui.widget.shapes import ButtonWidget, RectWidget
from gui.widget.sim_status_badge import SimStatusBadge
from gui.widget.widget_panel import WidgetPanel
from model.document import Document
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_TERM_X,
    SIM_STATE_PAUSED,
    SIM_STATE_REPLAYING,
    SIM_STATE_RUNNING,
    SIM_STATE_STOPPED,
    TRIGGER_VAR_COND,
)


# ---------------------------------------------------------------------------
# SysUX-1: Floating Canvas Simulation Status Badge
# ---------------------------------------------------------------------------
def test_sim_status_badge_transitions_and_mouse_transparency(qtbot):
    badge = SimStatusBadge()
    qtbot.addWidget(badge)

    assert badge.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
    assert not badge.isVisible()

    badge.update_status(SIM_STATE_RUNNING)
    assert badge.isVisible()
    assert badge.text().startswith("● ")
    assert "Running" in badge.text()

    badge.update_time(1.25)
    assert "(t = 1.25s)" in badge.text()

    badge.update_status(SIM_STATE_PAUSED)
    assert badge.isVisible()
    assert badge.text().startswith("|| ")
    assert "Paused" in badge.text()
    assert "(t = 1.25s)" in badge.text()

    badge.update_status(SIM_STATE_REPLAYING, t=0.5)
    assert badge.isVisible()
    assert badge.text().startswith("> ")
    assert "Replaying" in badge.text()
    assert "(t = 0.50s)" in badge.text()

    badge.update_status(SIM_STATE_STOPPED)
    assert not badge.isVisible()
    assert badge._time is None


def test_main_view_wires_sim_status_badge_on_state_and_steps(qtbot):
    mv = MainView()
    qtbot.addWidget(mv)
    mv.resize(900, 600)
    mv.show()

    badge = mv.graph_view.sim_status_badge
    assert not badge.isVisible()

    mv.pme_engine.state_changed.emit(SIM_STATE_RUNNING)
    assert badge.isVisible()
    assert "Running" in badge.text()

    mv.pme_engine.step_dispatched.emit(2.5, {})
    assert "(t = 2.50s)" in badge.text()

    mv.pme_engine.state_changed.emit(SIM_STATE_PAUSED)
    assert badge.isVisible()
    assert "Paused" in badge.text()

    mv.pme_engine.state_changed.emit(SIM_STATE_STOPPED)
    assert not badge.isVisible()


# ---------------------------------------------------------------------------
# SysUX-2: PropertyDialog Undo / Redo via ChangePropertyCommand
# ---------------------------------------------------------------------------
def test_change_property_command_full_undo_redo_and_backward_compat(qtbot):
    doc = Document()
    panel = WidgetPanel()
    panel.document = doc
    proc = CommandProcessor()
    panel.command_processor = proc

    wm = WidgetModel("Rect1", "de.pakma.widgets.RectWidget")
    wm.doc = doc
    wm.put("x", 10.0)
    wm.put("y", 20.0)
    wm.put("width", 60.0)
    wm.put("height", 40.0)
    doc.animation_elements.append({"name": "Rect1"})

    w = RectWidget(wm)
    w.setPos(QPointF(10.0, 20.0))
    panel.addItem(w)

    old_data = dict(wm.data)
    old_props = dict(wm.properties)
    old_pos = QPointF(w.pos())

    # Simulate edits made inside PropertyDialog (adding a brand-new xterm + rename + move)
    wm.put(ATTR_TERM_X, "50 + x")
    wm.put("width", 120.0)
    w.setPos(QPointF(50.0, 20.0))
    doc.rename_widget("Rect1", "BoxA")
    wm.name = "BoxA"
    wm.put("__NAME__", "BoxA")
    wm.put("name", "BoxA")
    w.name = "BoxA"

    cmd = ChangePropertyCommand(
        w,
        old_data,
        dict(wm.data),
        old_props_dict=old_props,
        new_props_dict=dict(wm.properties),
        old_pos=old_pos,
        new_pos=QPointF(w.pos()),
        old_name="Rect1",
        new_name="BoxA",
    )
    proc.push(cmd)
    assert proc.can_undo()

    # Undo: must delete newly added ATTR_TERM_X from both data and properties, restore pos & name
    assert proc.undo()
    assert w.name == "Rect1"
    assert wm.name == "Rect1"
    assert any(e.get("name") == "Rect1" for e in doc.animation_elements)
    assert not any(e.get("name") == "BoxA" for e in doc.animation_elements)
    assert ATTR_TERM_X not in wm.data
    assert ATTR_TERM_X not in wm.properties
    assert wm.get("width") == 60.0
    assert w.pos() == QPointF(10.0, 20.0)

    # Redo: must restore BoxA, ATTR_TERM_X, width=120, pos=(50, 20)
    assert proc.redo()
    assert w.name == "BoxA"
    assert wm.name == "BoxA"
    assert any(e.get("name") == "BoxA" for e in doc.animation_elements)
    assert wm.get(ATTR_TERM_X) == "50 + x"
    assert wm.properties.get(ATTR_TERM_X) == "50 + x"
    assert wm.get("width") == 120.0
    assert w.pos() == QPointF(50.0, 20.0)

    # Backward-compatible 3-arg call (without kwargs)
    cmd_legacy = ChangePropertyCommand(w, {"width": 120.0}, {"width": 150.0})
    assert proc.execute(cmd_legacy)
    assert wm.get("width") == 150.0
    assert proc.undo()
    assert wm.get("width") == 120.0


def test_open_properties_dialog_pushes_undo_on_ok_and_restores_on_cancel(qtbot, monkeypatch):
    panel = WidgetPanel()
    proc = CommandProcessor()
    panel.command_processor = proc

    wm = WidgetModel("Rect1", "de.pakma.widgets.RectWidget")
    wm.put("x", 10.0)
    wm.put("y", 10.0)
    wm.put("width", 80.0)
    wm.put("height", 50.0)
    w = RectWidget(wm)
    w.setPos(QPointF(10.0, 10.0))
    panel.addItem(w)

    class _FakeDialogOK:
        sheets = []

        def exec(self):
            w.model.put(ATTR_TERM_X, "t * 10")
            w.model.put("width", 140.0)
            w.setPos(QPointF(40.0, 10.0))
            return 1

    monkeypatch.setattr(w, "create_property_dialog", lambda parent=None: _FakeDialogOK())
    w.open_properties_dialog()

    assert proc.can_undo()
    assert w.model.get(ATTR_TERM_X) == "t * 10"
    assert w.model.properties.get(ATTR_TERM_X) == "t * 10"
    pos_after_ok = QPointF(w.pos())

    assert proc.undo()
    assert ATTR_TERM_X not in w.model.data
    assert ATTR_TERM_X not in w.model.properties
    assert w.model.get("width") == 80.0
    assert w.pos() == QPointF(10.0, 10.0)

    assert proc.redo()
    assert w.model.get(ATTR_TERM_X) == "t * 10"
    assert w.model.get("width") == 140.0
    assert w.pos() == pos_after_ok

    # Now simulate Cancel after live preview mutated both data and properties
    class _FakeDialogCancel:
        sheets = []

        def exec(self):
            w.model.put("yterm", "99")
            w.setPos(QPointF(200.0, 200.0))
            return 0

    monkeypatch.setattr(w, "create_property_dialog", lambda parent=None: _FakeDialogCancel())
    w.open_properties_dialog()
    assert "yterm" not in w.model.data
    assert "yterm" not in w.model.properties
    assert w.pos() == pos_after_ok


# ---------------------------------------------------------------------------
# SysUX-4: Rich Model Variable Dropdown in Event Board
# ---------------------------------------------------------------------------
def test_event_board_rich_model_var_entries_and_clean_extraction(qtbot):
    doc = Document()

    wm_x = WidgetModel("x", "de.pakma.widgets.pm.CumulateWidget")
    wm_x.put("start", "10")
    doc.model.add_widget(wm_x)

    wm_g = WidgetModel("g", "de.pakma.widgets.pm.ConstantWidget")
    wm_g.put("formula", "9.81")
    doc.model.add_widget(wm_g)

    wm_v = WidgetModel("v", "de.pakma.widgets.pm.VariationWidget")
    doc.model.add_widget(wm_v)

    wm_e = WidgetModel("E", "de.pakma.widgets.pm.FunctionWidget")
    doc.model.add_widget(wm_e)

    panel = WidgetPanel()
    panel.document = doc
    btn_m = WidgetModel("Btn1", "de.pakma.widgets.ButtonWidget")
    panel.addItem(ButtonWidget(btn_m))

    board = EventBoardFrame(doc=doc, panel=panel)
    qtbot.addWidget(board)

    entries = dict(board._model_var_entries())
    assert entries["x"] == "x  [Cumulate = 10]"
    assert entries["dx"] == "dx  [Rate]"
    assert entries["g"] == "g  [Constant = 9.81]"
    assert entries["v"] == "v  [Rate]"
    assert entries["dv"] == "dv  [Rate]"
    assert entries["E"] == "E  [Function]"

    editor = board.editor
    # Select TRIGGER_VAR_COND and pick "x  [Cumulate = 10]" from cmb_var
    trig_idx = editor.cmb_trigger.findData(TRIGGER_VAR_COND)
    editor.cmb_trigger.setCurrentIndex(trig_idx)
    x_idx = editor.cmb_var.findData("x")
    assert x_idx >= 0
    assert editor.cmb_var.itemText(x_idx) == "x  [Cumulate = 10]"
    editor.cmb_var.setCurrentIndex(x_idx)

    # Enable If: Variable and select "g  [Constant = 9.81]"
    editor.cb_if.setChecked(True)
    var_kind_idx = editor.cmb_if_kind.findData("var")
    editor.cmb_if_kind.setCurrentIndex(var_kind_idx)
    g_idx = editor.cmb_if_name.findData("g")
    assert g_idx >= 0
    assert editor.cmb_if_name.itemText(g_idx) == "g  [Constant = 9.81]"
    editor.cmb_if_name.setCurrentIndex(g_idx)

    built = editor.build_rule()
    assert built.when.type == TRIGGER_VAR_COND
    assert built.when.var == "x"
    assert built.condition is not None
    assert built.condition.kind == "var"
    assert built.condition.name == "g"

    # Even if user manually types annotated string, _clean_var_name strips "  [...]"
    editor.cmb_var.setEditText("dx  [Rate]")
    assert RuleEditorWidget._clean_var_name(editor.cmb_var) == "dx"

    # Round-trip load_rule re-selects the rich label for "x" and "g"
    editor.load_rule(built)
    assert editor.cmb_var.currentText() == "x  [Cumulate = 10]"
    assert editor.cmb_if_name.currentText() == "g  [Constant = 9.81]"
