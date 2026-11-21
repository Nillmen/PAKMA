# -*- coding: utf-8 -*-
"""Test P0.2 (Phan I1): nguon su that `pme/execution_mode.py`, thuoc tinh
`scriptMode` (auto | ode | script), ProjectOptionsDialog va tu dong sinh script
cho du an co onChange PASCL (ca khi co PM lan khi khong co PM)."""
import tempfile
from pathlib import Path

from gui.dlg.project_options_dialog import ProjectOptionsDialog
from model.document import Document
from model.document_reader import DocumentReader
from model.document_writer import DocumentWriter
from model.settings_model import SettingsModel
from model.widget_model import WidgetModel
from pme.execution_mode import (
    auto_generate_script,
    get_script_mode,
    has_pascl_onchange,
    is_script_driven,
    should_auto_generate_script,
)
from pme.pme_engine import PMEEngine
from pme.script.pascl_interpreter import PASCLInterpreter
from util.constants import (
    ATTR_AUTO_SCRIPT,
    ATTR_ONCHANGE_SCRIPT,
    ATTR_SCRIPT_MODE,
    ATTR_SETUP_SCRIPT,
    SCRIPT_MODE_AUTO,
    SCRIPT_MODE_ODE,
    SCRIPT_MODE_SCRIPT,
)


def _add_pm_constant(doc: Document, name: str = "k", value: str = "1.0"):
    wm = WidgetModel(name=name, widget_type="de.uniwuerzburg.physik.pakma.model.PMConstantWidget")
    wm.put("__PID__", "PM")
    wm.put("__CLASS__", "de.uniwuerzburg.physik.pakma.model.PMConstantWidget")
    wm.put("formula", value)
    doc.model.add_widget(wm)


def _add_onchange_button(doc: Document, name: str = "Btn1", body: str = '<Txt1>.setText("Hi");'):
    doc.animation_elements.append({
        "name": name,
        "__PID__": "GR",
        "__CLASS__": "de.uniwuerzburg.physik.pakma.gui.widget.ButtonWidget",
        ATTR_ONCHANGE_SCRIPT: body,
    })


def test_ode_with_pm_and_no_events_remains_ode():
    doc = Document()
    _add_pm_constant(doc)
    script = auto_generate_script(doc)
    assert script is not None and script.strip()
    assert get_script_mode(doc) == SCRIPT_MODE_AUTO
    assert is_script_driven(doc) is False


def test_pm_with_onchange_runs_script_without_fake_setup_animation():
    """Sua bug P0: co PM + autoScript=1 + onChange PASCL KHONG can setupScript gia."""
    doc = Document()
    _add_pm_constant(doc)
    _add_onchange_button(doc, "Btn1", '<Txt1>.setText("Clicked");')

    assert has_pascl_onchange(doc) is True
    assert str(doc.settings.get(ATTR_SETUP_SCRIPT, "")).strip() == ""

    script = auto_generate_script(doc)
    assert script is not None
    assert "onChange_Btn1" in script
    assert is_script_driven(doc) is True

    interp = PASCLInterpreter()
    assert interp.compile(script), f"Compile errors: {interp.compile_errors}"


def test_interactive_only_no_pm_with_onchange_generates_and_compiles():
    """Sua cai bay (a) o Phan I0: KHONG co PM + autoScript=1 + onChange PASCL van sinh & chay duoc."""
    doc = Document()
    _add_onchange_button(doc, "Btn1", '<Txt1>.setVisible(0);')

    assert should_auto_generate_script(doc) is True
    script = auto_generate_script(doc)
    assert script is not None
    assert "onChange_Btn1" in script
    assert "<Btn1>.onChange(" in script
    assert is_script_driven(doc) is True

    interp = PASCLInterpreter()
    assert interp.compile(script), f"Compile errors: {interp.compile_errors}"


def test_handwritten_script_without_pm_or_onchange_is_not_overwritten():
    """Tuong thich file cu dang sinusbommel.pap: autoScript=1, khong PM, khong onChange, co __SCRIPT__."""
    doc = Document()
    manual = 'x := 1;\nprintln("manual");\n'
    doc.script_content = manual

    assert should_auto_generate_script(doc) is False
    assert auto_generate_script(doc) is None
    assert doc.script_content == manual
    assert is_script_driven(doc) is True


def test_explicit_script_mode_overrides_auto():
    doc = Document()
    _add_pm_constant(doc)
    _add_onchange_button(doc)
    auto_generate_script(doc)

    # Mac dinh auto + co onChange -> script-driven
    assert is_script_driven(doc) is True

    # Ep ODE -> False ngay ca khi co onChange & setupScript
    doc.settings.put(ATTR_SETUP_SCRIPT, "x := 1;")
    doc.settings.script_mode = SCRIPT_MODE_ODE
    assert is_script_driven(doc) is False

    # Ep Script -> True ngay ca khi khong co onChange/setupScript
    doc2 = Document()
    _add_pm_constant(doc2)
    auto_generate_script(doc2)
    assert is_script_driven(doc2) is False
    doc2.settings.script_mode = SCRIPT_MODE_SCRIPT
    assert is_script_driven(doc2) is True


def test_settings_model_script_mode_roundtrip_xml():
    doc = Document()
    # Mac dinh 'auto' khong chen key thua
    doc.settings.script_mode = SCRIPT_MODE_AUTO
    assert not doc.settings.contains(ATTR_SCRIPT_MODE)

    # Luu 'script' -> ghi XML -> doc lai van la 'script'
    doc.settings.script_mode = SCRIPT_MODE_SCRIPT
    assert doc.settings.get(ATTR_SCRIPT_MODE) == SCRIPT_MODE_SCRIPT

    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "test_mode.pap"
        assert DocumentWriter.write_to_file(doc, str(path)) is True
        loaded = DocumentReader.read_from_file(str(path))
        assert loaded.settings.script_mode == SCRIPT_MODE_SCRIPT


def test_project_options_dialog_loads_and_saves_script_mode(qtbot):
    settings = SettingsModel()
    settings.script_mode = SCRIPT_MODE_ODE

    dlg = ProjectOptionsDialog(settings)
    qtbot.addWidget(dlg)
    assert dlg.combo_script_mode.currentData() == SCRIPT_MODE_ODE

    idx_script = dlg.combo_script_mode.findData(SCRIPT_MODE_SCRIPT)
    assert idx_script >= 0
    dlg.combo_script_mode.setCurrentIndex(idx_script)
    dlg.save_to_model(settings)
    assert settings.script_mode == SCRIPT_MODE_SCRIPT

    idx_auto = dlg.combo_script_mode.findData(SCRIPT_MODE_AUTO)
    dlg.combo_script_mode.setCurrentIndex(idx_auto)
    dlg.save_to_model(settings)
    assert settings.script_mode == SCRIPT_MODE_AUTO
    assert not settings.contains(ATTR_SCRIPT_MODE)


def test_pme_engine_delegates_auto_create_and_mode_detection():
    doc = Document()
    doc.settings.put(ATTR_AUTO_SCRIPT, 1)
    _add_onchange_button(doc, "Btn1", '<Txt1>.setText("OK");')

    captured = {}

    class _StubView:
        def sync_document(self):
            captured["synced"] = True

        def set_script_text(self, text):
            captured["script"] = text

    engine = PMEEngine(doc)
    engine.view = _StubView()
    engine._auto_create_script()
    assert captured.get("synced") is True
    assert "onChange_Btn1" in captured.get("script", "")
    assert engine._is_script_driven() is True
