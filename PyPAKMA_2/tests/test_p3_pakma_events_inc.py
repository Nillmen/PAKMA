# -*- coding: utf-8 -*-
"""Test P3: lib/pakma_events.inc (9 ham PASCL thuan) + 10 snippet PASCL +
SnippetPickerDialog + tu dong chen `include "lib/pakma_events.inc";`."""
from PyQt6.QtWidgets import QGraphicsScene

from gui.dlg.snippet_picker_dialog import (
    SnippetPickerDialog,
    ensure_include_line,
    load_pascl_snippets,
    substitute_snippet_widgets,
)
from gui.script_view import ScriptView
from gui.widget.rect_widget import RectWidget
from gui.widget.text_widget import TextWidget
from pme.script.ast_evaluator import ASTEvaluator
from pme.script.pascl_interpreter import PASCLInterpreter
from pme.script.pascl_parser import PASCLParser
from pme.script.script_context import ScriptContext
from util.constants import ATTR_COLOR, ATTR_TEXT


def _run_pascl_sync(source: str, scene: QGraphicsScene):
    from PyQt6.QtCore import QCoreApplication

    parser = PASCLParser.from_source(source)
    ast = parser.parse()
    assert not parser.errors, f"Parse errors: {parser.errors}"
    ctx = ScriptContext(scene)
    ev = ASTEvaluator(ast, ctx)
    ev.run()
    QCoreApplication.processEvents()
    ctx._flush_dirty_widgets()
    return ev


def test_pakma_events_inc_compiles_cleanly():
    src = 'include "lib/pakma_events.inc";\nx := 1;\n'
    interp = PASCLInterpreter()
    assert interp.compile(src), f"Compile errors: {interp.compile_errors}"


def test_pakma_events_inc_functions_execute_correctly():
    scene = QGraphicsScene()
    r1 = RectWidget("Rect1")
    r2 = RectWidget("Rect2")
    t1 = TextWidget("Txt1")
    t2 = TextWidget("Txt2")
    r1.setPos(0, 0)
    r2.setPos(10, 0)  # trung nhau
    t1.model.put(ATTR_TEXT, "ON")
    for w in (r1, r2, t1, t2):
        scene.addItem(w)

    src = """
include "lib/pakma_events.inc";
t := 0.0;
hit1 := collided( <Rect1>, <Rect2> );
is_near := near( <Rect1>, <Rect2>, 50 );
res1 := toggleText( <Txt1>, "ON", "OFF" );
res2 := toggleText( <Txt1>, "ON", "OFF" );
p0 := pulse( <Rect1>, 255, 0, 0, 0, 255, 0, 0.5 );
t := 0.6;
p1 := pulse( <Rect1>, 255, 0, 0, 0, 255, 0, 0.5 );
s1 := stampEvery( <Rect1>, 0.5 );
t := 0.7;
s2 := stampEvery( <Rect1>, 0.5 );
t := 1.2;
s3 := stampEvery( <Rect1>, 0.5 );
showOnly( <Txt1>, { <Txt1>, <Txt2> } );
"""
    ev = _run_pascl_sync(src, scene)
    assert ev.globals["hit1"] == 1
    assert ev.globals["is_near"] == 1
    assert ev.globals["res1"] == "OFF"
    assert ev.globals["res2"] == "ON"
    assert ev.globals["p0"] == 0
    assert ev.globals["p1"] == 1
    assert ev.globals["s1"] == 1
    assert ev.globals["s2"] == 0
    assert ev.globals["s3"] == 1
    assert t1.isVisible() is True
    assert t2.isVisible() is False


def test_all_10_snippets_load_and_compile():
    snippets = load_pascl_snippets()
    assert len(snippets) == 10

    for sn in snippets:
        body = sn["code"]
        req = sn.get("requires_include", "")
        full = ensure_include_line(body, req)
        interp = PASCLInterpreter()
        assert interp.compile(full), f"Snippet {sn['id']} failed: {interp.compile_errors}"


def test_ensure_include_idempotent_and_script_view_insert(qtbot):
    s1 = ensure_include_line('waitChanged(<Btn1>);', 'lib/pakma_events.inc')
    assert s1.startswith('include "lib/pakma_events.inc";\n')
    assert ensure_include_line(s1, 'lib/pakma_events.inc') == s1

    sv = ScriptView()
    qtbot.addWidget(sv)
    snippets = load_pascl_snippets()
    sv.insert_snippet(snippets[0])
    text = sv.text_pane.toPlainText()
    assert 'include "lib/pakma_events.inc";' in text
    assert 'waitChanged(' in text

    dlg = SnippetPickerDialog()
    qtbot.addWidget(dlg)
    assert dlg.list_widget.count() == 10


def test_snippet_auto_fills_real_canvas_widget_names(qtbot):
    raw = 'waitChanged( <ButtonWidget1> );\n<TextWidget1>.setText( "Hi" );'
    filled = substitute_snippet_widgets(raw, {"button": ["btnStart"], "text": ["lblOut"]})
    assert "<btnStart>" in filled
    assert "<lblOut>" in filled
    assert "<ButtonWidget1>" not in filled

    dlg = SnippetPickerDialog(widgets_by_kind={"button": ["btnStart"], "text": ["lblOut"]})
    qtbot.addWidget(dlg)
    assert "<btnStart>" in dlg.preview.toPlainText()

