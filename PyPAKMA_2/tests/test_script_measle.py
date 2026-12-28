"""Gan phan ra { a, b } := expr va 7 ham do luong Measle (Phase 58).

Anh xa:
  - AssignFunctionNode.java: ve trai la ArrayScriptNode -> chia gia tri cho
    tung dich (mang thi theo chi so, vo huong thi gan cho tat ca).
  - WidgetFunctions.java:762-925 (MeasleSetup/Start/Stop/Tidyup/DefineChannels/
    GetMeasurement/GetChannels).
"""
import pytest
from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsScene

from measle.measle_manager import (
    MeasleManager, get_shared_measle_manager, reset_shared_measle_manager,
)
from pme.script.ast_evaluator import ASTEvaluator
from pme.script.dynamic_array import DynamicArray
from pme.script.pascl_parser import PASCLParser
from pme.script.script_context import ScriptContext


def run_script(source: str, context: ScriptContext = None) -> ASTEvaluator:
    program = PASCLParser.from_source(source).parse()
    owns_ctx = context is None
    ctx = context or ScriptContext(None)
    try:
        evaluator = ASTEvaluator(program, ctx)
        evaluator.run()
        return evaluator
    finally:
        if owns_ctx:
            ctx.stop()


def make_manager_context() -> ScriptContext:
    """Context co san MeasleManager rieng (thiet bi ao, khong dung singleton)."""
    ctx = ScriptContext(None)
    ctx.measle = MeasleManager()
    return ctx


# ----------------------------------------------------------------------
# Gan phan ra { a, b } := expr
# ----------------------------------------------------------------------

PAIR_SUB = """
sub pair()
begin
    return { 7, 8 };
end
sub single()
begin
    return { 42 };
end
"""


def test_destructuring_from_array():
    ev = run_script(PAIR_SUB + "{ a, b } := pair();\n")
    assert ev.globals["a"] == 7
    assert ev.globals["b"] == 8


def test_destructuring_scalar_copies_to_every_target():
    ev = run_script("{ a, b } := 5;\n")
    assert ev.globals["a"] == 5
    assert ev.globals["b"] == 5


def test_destructuring_missing_element_becomes_nil():
    ev = run_script(PAIR_SUB + "{ a, b, c } := pair();\n")
    assert ev.globals["a"] == 7
    assert ev.globals["b"] == 8
    assert ev.globals["c"] is None


def test_destructuring_into_array_element():
    ev = run_script(PAIR_SUB + "v[0] := 0;\n{ v[0], w } := pair();\n")
    assert ev.globals["v"][0] == 7
    assert ev.globals["w"] == 8


def test_destructuring_skips_widget_target():
    scene = QGraphicsScene()
    item = QGraphicsRectItem(0, 0, 10, 10)
    item.name = "M1"
    scene.addItem(item)

    ctx = ScriptContext(scene)
    ev = run_script(PAIR_SUB + "{ M1, x } := pair();\n", ctx)
    # Dich la ten widget -> bo qua (ModelDataObj.setValue rong), khong tao bien.
    assert "M1" not in ev.globals
    assert ev.globals["x"] == 8


def test_destructuring_compound_operator_reported():
    parser = PASCLParser.from_source("{ a, b } += 1;\n")
    parser.parse()
    assert any("cannot be applied" in e for e in parser.errors)


# ----------------------------------------------------------------------
# 7 ham do luong Measle
# ----------------------------------------------------------------------


def test_get_measurement_channels_returns_array_without_off():
    ev = run_script("ch := getMeasurementChannels();\n", make_manager_context())
    channels = ev.globals["ch"]
    assert isinstance(channels, DynamicArray)
    names = channels.to_list()
    assert "<off>" not in names
    assert names and all(n.startswith("Synthetic:") for n in names)


def test_open_measurement_channels_accepts_array():
    ctx = make_manager_context()
    run_script("openMeasurementChannels( { \"A\", \"B\" } );\n", ctx)
    assert ctx.measle._defined == ["A", "B"]


def test_measurement_channel_alias_maps_labpro_to_device():
    ctx = make_manager_context()
    run_script('openMeasurementChannels("LabPro:Channel#1");\n', ctx)
    assert ctx.measle._defined == ["Synthetic:Channel#1"]


def test_get_measurement_reads_samples_after_start():
    ctx = make_manager_context()
    ev = run_script(
        'openMeasurementChannels("LabPro:Channel#1");\n'
        "startMeasurement(100);\n"
        "for i := 0 to 3 do timed(20) begin\n"
        "    { v } := getMeasurement();\n"
        "end\n"
        "stopMeasurement();\n",
        ctx,
    )
    assert ev.globals["v"] == pytest.approx(0.8090169943749475)
    assert ctx.measle._defined == ["Synthetic:Channel#1"]


def test_two_channel_measurement_destructured():
    ctx = make_manager_context()
    ev = run_script(
        'openMeasurementChannels("LabPro:Channel#1", "LabPro:Channel#2");\n'
        "startMeasurement(100);\n"
        "for i := 0 to 2 do timed(20) begin\n"
        "    { m1, m2 } := getMeasurement();\n"
        "end\n"
        "stopMeasurement();\n",
        ctx,
    )
    # Kenh 1 = sine 0.5 Hz, kenh 2 = ramp 1 Hz; tai t = 0.2 s.
    assert ev.globals["m1"] == pytest.approx(0.5877852522924731)
    assert ev.globals["m2"] == pytest.approx(0.2)


def test_setup_and_tidyup_do_not_raise():
    ctx = make_manager_context()
    run_script("setupMeasurement();\ntidyupMeasurement();\n", ctx)


def test_manager_get_channel_value_accepts_pap_alias():
    mgr = MeasleManager()
    mgr.define_measurement(["LabPro:Channel#1"])
    mgr.start_measurement(100)
    mgr.get_measurement()
    assert mgr.get_channel_value("LabPro:Channel#1") == mgr.get_channel_value(
        "Synthetic:Channel#1")


def test_script_falls_back_to_shared_manager():
    reset_shared_measle_manager()
    try:
        ev = run_script('openMeasurementChannels("LabPro:Channel#1");\n')
        assert ev.globals  # kịch bản chạy xong, không lỗi
        assert get_shared_measle_manager()._defined == ["Synthetic:Channel#1"]
    finally:
        reset_shared_measle_manager()


def test_print_formats_array_like_java():
    """Tu 0.8.2 print/println khong ra stdout nua ma phat tung dong qua
    signal console_output cua ScriptContext (nhiem thu nhat trong test la
    do SetLiteralNode render - van phai "{1, 2}" kieu ArrayDataObj Java)."""
    ctx = ScriptContext(None)
    lines = []
    ctx.console_output.connect(lines.append)
    run_script('println( { 1, 2 } );\n', context=ctx)
    assert lines == ["{1, 2}"]
