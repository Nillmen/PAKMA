"""Loi thuc thi PASCL duoc bao ra thay vi nuot im lang (Phase 57).

Anh xa CallFunctionNode.java: goi ham khong ton tai -> "undefined subroutine"
va dung kich ban; sai so doi so cung phai bao loi thay vi tra ve 0.
"""
import pytest

from pme.script.ast_evaluator import ASTEvaluator
from pme.script.pascl_interpreter import PASCLParser
from pme.script.script_context import ScriptContext
from pme.script.script_thread import ScriptThread
from pme.script.signals import ScriptExecutionError


def run_script(source: str) -> ASTEvaluator:
    program = PASCLParser.from_source(source).parse()
    ctx = ScriptContext(None)
    try:
        evaluator = ASTEvaluator(program, ctx)
        evaluator.run()
        return evaluator
    finally:
        ctx.stop()


def test_undefined_function_raises():
    with pytest.raises(ScriptExecutionError) as exc:
        run_script("foo( 1 );\n")
    assert "undefined function 'foo'" in str(exc.value)


def test_wrong_argument_count_raises():
    with pytest.raises(ScriptExecutionError) as exc:
        run_script("x := sin();\n")
    assert "wrong number of arguments" in str(exc.value)


def test_error_carries_line_number():
    with pytest.raises(ScriptExecutionError) as exc:
        run_script("a := 1;\nb := 2;\nmissing( a );\n")
    assert exc.value.line == 3
    assert "missing" in str(exc.value)


def test_known_function_still_returns_value():
    ev = run_script("x := sin( 0 );\n")
    assert ev.globals["x"] == 0


def test_inc_updates_variable():
    ev = run_script("i := 1;\ninc( i );\ninc( i, 2 );\n")
    assert ev.globals["i"] == 4


def test_dec_returns_new_value():
    ev = run_script("i := 5;\nj := dec( i, 2 );\n")
    assert ev.globals["i"] == 3
    assert ev.globals["j"] == 3


def test_inc_updates_array_element():
    ev = run_script("a[0] := 5;\ninc( a[0] );\n")
    assert ev.globals["a"][0] == 6


def test_inc_without_argument_raises():
    with pytest.raises(ScriptExecutionError) as exc:
        run_script("inc();\n")
    assert "at least one argument" in str(exc.value)


def test_script_thread_emits_runtime_error():
    from PyQt6.QtCore import QCoreApplication

    captured = []
    program = PASCLParser.from_source("nope();\n").parse()
    ctx = ScriptContext(None)
    thread = ScriptThread(program, ctx)
    thread.script_error.connect(captured.append)
    try:
        thread.start()
        assert thread.wait(5000), "ScriptThread khong ket thuc trong 5s"
        QCoreApplication.processEvents()
    finally:
        # Cho QThread ket thuc han va dung QTimer cua ScriptContext truoc khi GC
        thread.wait(5000)
        ctx.stop()
    assert captured, "ScriptThread phai phat script_error"
    assert "undefined function 'nope'" in captured[0]
