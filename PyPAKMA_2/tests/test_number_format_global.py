"""Number format dung chung: pane, Project Options, ModelParameters va PASCL.

JPAKMA co 3 noi dung cung TextFormatPane.java: TextAreaSheet ("format" cua
widget), ScrollBarDialogSheet ("rangeformat") va ProjectOptionsDialog
("format" toan cuc). Key cua Project Options duoc ModelParameters.java:42 doc
va ModelScripter.java:194-195 phat ra `format( "<pattern>" );`; ham `format`
cua BuiltInFunctions.java:228 dat number format toan cuc cho RealDataObj nen
moi phep doi real -> chuoi deu theo mau do.
"""
from pme.model_parameters import ModelParameters
from pme.model_scripter import ModelScripter
from pme.script.ast_evaluator import ASTEvaluator
from pme.script.pascl_interpreter import PASCLParser
from pme.script.script_context import ScriptContext
from model.settings_model import SettingsModel
from gui.dlg.format_pane import FORMAT_PRESETS, NumberFormatPane
from gui.dlg.project_options_dialog import ProjectOptionsDialog
from util.constants import ATTR_NUMBER_FORMAT


# --- Format pane dung chung ---------------------------------------------

def test_pane_default_and_custom_states():
    pane = NumberFormatPane()
    assert pane.combo.count() == 2 + len(FORMAT_PRESETS)
    assert pane.pattern() == ""              # "default" -> khong ghi key
    assert not pane.edit.isEnabled()

    pane.combo.setCurrentIndex(1)            # "custom"
    assert pane.edit.isEnabled()
    pane.edit.setText("0.0 kg")
    assert pane.pattern() == "0.0 kg"


def test_pane_stock_format_copies_pattern_and_locks_edit():
    pane = NumberFormatPane()
    pane.combo.setCurrentIndex(2)            # mau dau tien: "0.##"
    assert pane.edit.text() == "0.##"
    assert not pane.edit.isEnabled()
    assert pane.pattern() == "0.##"


def test_pane_set_pattern_selects_matching_item():
    pane = NumberFormatPane()
    pane.set_pattern("0.00 m/s")
    assert pane.combo.currentIndex() == 2 + FORMAT_PRESETS.index("0.00 m/s")
    assert pane.pattern() == "0.00 m/s"

    pane.set_pattern("0.0 kg")               # mau tu go -> "custom"
    assert pane.combo.currentIndex() == 1
    assert pane.pattern() == "0.0 kg"

    pane.set_pattern("")                     # quay ve "default"
    assert pane.combo.currentIndex() == 0
    assert pane.pattern() == ""


# --- Project Options <-> SettingsModel ----------------------------------

def test_project_options_roundtrip_number_format(qtbot):
    settings = SettingsModel()
    settings.put(ATTR_NUMBER_FORMAT, "0.00 m/s")

    dlg = ProjectOptionsDialog(settings)
    qtbot.addWidget(dlg)
    assert dlg.pane_number_format.pattern() == "0.00 m/s"

    dlg.pane_number_format.set_pattern("0.##")
    dlg.save_to_model(settings)
    assert settings.get_string(ATTR_NUMBER_FORMAT, "") == "0.##"

    # Chon "default" -> key bi xoa (TextFormatPane.saveProperties)
    dlg.pane_number_format.set_pattern("")
    dlg.save_to_model(settings)
    assert not settings.contains(ATTR_NUMBER_FORMAT)


def test_model_parameters_reads_number_format():
    settings = SettingsModel()
    settings.put(ATTR_NUMBER_FORMAT, "0.000")
    assert ModelParameters(settings).number_format == "0.000"

    assert ModelParameters(SettingsModel()).number_format is None


def test_model_scripter_emits_format_line():
    settings = SettingsModel()
    settings.put(ATTR_NUMBER_FORMAT, "0.00")
    scripter = ModelScripter(settings=settings)
    scripter.print_start_values()
    assert 'format( "0.00" );' in scripter.script.to_string()

    plain = ModelScripter(settings=SettingsModel())
    plain.print_start_values()
    assert "format(" not in plain.script.to_string()


# --- PASCL builtin format() --------------------------------------------

def run_script(source: str) -> ASTEvaluator:
    program = PASCLParser.from_source(source).parse()
    evaluator = ASTEvaluator(program, ScriptContext(None))
    evaluator.run()
    return evaluator


def test_format_two_args_formats_expression():
    evaluator = run_script('x := format( "0.0", 1.234 );')
    assert evaluator.globals["x"] == "1.2"

    evaluator = run_script('x := format( "0.00 m/s", 1.5 );')
    assert evaluator.globals["x"] == "1.50 m/s"


def test_format_one_arg_sets_global_and_returns_previous():
    evaluator = run_script(
        'a := format( "0.0" );\n'
        'b := format( "0.00" );\n'
    )
    assert evaluator.number_format == "0.00"
    assert evaluator.globals["a"] is None     # truoc do chua co format
    assert evaluator.globals["b"] == "0.0"    # tra lai mau truoc do


def test_global_format_applies_to_real_to_text():
    """RealDataObj.getStringValue: real -> chuoi theo number format toan cuc."""
    evaluator = run_script(
        'format( "0.0" );\n'
        'x := str(1.234);\n'
        'y := "v=" + 1.6;\n'
    )
    assert evaluator.globals["x"] == "1.2"
    assert evaluator.globals["y"] == "v=1.6"


def test_two_arg_format_does_not_change_global():
    evaluator = run_script(
        'format( "0" );\n'
        'x := format( "0.000", 1.5 );\n'
        'y := str(1.234);\n'
    )
    assert evaluator.globals["x"] == "1.500"
    assert evaluator.number_format == "0"
    assert evaluator.globals["y"] == "1"


def test_without_format_real_to_text_keeps_plain_str():
    evaluator = run_script('x := str(1.5);\ny := "v=" + 1.5;')
    assert evaluator.globals["x"] == "1.5"
    assert evaluator.globals["y"] == "v=1.5"


def test_integer_values_keep_plain_text():
    """IntDataObj cua JPAKMA khong di qua DecimalFormat (chi real moi format)."""
    evaluator = run_script(
        'format( "0.00" );\n'
        'x := str(3);\n'
        'y := "n=" + 3;\n'
    )
    assert evaluator.globals["x"] == "3"
    assert evaluator.globals["y"] == "n=3"


def test_invalid_pattern_resets_global_format():
    """DecimalFormat(pattern) loi -> RealDataObj giu format mac dinh (None)."""
    evaluator = run_script('format( "0.0" );\nformat( "abc" );\nx := str(1.234);')
    assert evaluator.number_format is None
    assert evaluator.globals["x"] == "1.234"
