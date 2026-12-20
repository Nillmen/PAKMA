# -*- coding: utf-8 -*-
"""TC7-120..TC7-123: MouseMeasure có tab "Event script" như bản Java (0.7.23).

JPAKMA: MouseMeasureWidget.java ke thừa InteractiveWidgetBase, còn
InteractiveWidgetBase.createPropertyDialog() LUON them
`new OnChangeScriptSheet(pd, LT("Event script"))` o cuoi danh sach.
PyPAKMA truoc day dung createPropertyDialog() mac dinh cua Widget (chi Geometry
+ Display) nen dung cu do chuot khong co tab Event.

  TC7-120  Tab Event script xuat hien va nam CUOI danh sach tab.
  TC7-121  Kich ban luu vao thuoc tinh `script`, nap lai duoc, Save Guard dung.
  TC7-122  Bo sinh ma PMScriptGenerator thuc su phat `<mouse1>.onChange(...)`.
  TC7-123  Cac widget tuong tac khac (Button) van giu thu tu tab cu.
"""
import pytest

from gui.dlg.farb_sheet import FarbSheet
from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
from gui.dlg.ort_sheet import OrtSheet
from gui.widget.button_widget import ButtonWidget
from gui.widget.mouse_measure_widget import MouseMeasureWidget
from model.document import Document
from pme.model_parameters import ModelParameters
from pme.pms_script_generator import PMScriptGenerator
from pme.script_writer import ScriptWriter
from util.constants import ATTR_ONCHANGE_SCRIPT, TAB_EVENT_SCRIPT


def _dialog(qtbot, widget):
    dlg = widget.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    return dlg


def _titles(dlg):
    tabs = dlg.tab_widget
    return [tabs.tabText(i) for i in range(tabs.count())]


def _event_sheet(dlg):
    return next(s for s in dlg.sheets if isinstance(s, OnChangeScriptSheet))


# ----------------------------------------------------------------------------
# TC7-120 — đối tượng mới ẩn tab Event script; đối tượng có script cũ tự hiện ở cuối
# ----------------------------------------------------------------------------
def test_tc7_120_mouse_measure_dialog_has_event_tab(qtbot):
    # Tạo mới (chưa có script) -> ẩn tab Event script, quy về Event Board
    fresh = MouseMeasureWidget("mouse1")
    dlg_fresh = _dialog(qtbot, fresh)
    assert _titles(dlg_fresh) == ["Mouse measure", "Geometry", "Display", "Coordinate system"]
    assert isinstance(dlg_fresh.sheets[1], OrtSheet)
    assert isinstance(dlg_fresh.sheets[2], FarbSheet)
    assert dlg_fresh.tab_widget.count() == len(dlg_fresh.sheets)

    # Mở file .pap cũ đã có sẵn script -> tự hiện tab Event script ở cuối kèm banner Legacy
    legacy = MouseMeasureWidget("mouse1")
    legacy.model.put(ATTR_ONCHANGE_SCRIPT, "<Anzeige1>.setVisible(0);")
    dlg = _dialog(qtbot, legacy)
    assert _titles(dlg) == ["Mouse measure", "Geometry", "Display", "Coordinate system", TAB_EVENT_SCRIPT]
    assert isinstance(dlg.sheets[-1], OnChangeScriptSheet)
    assert dlg.sheets[-1].legacy_banner.isHidden() is False
    assert dlg.tab_widget.count() == len(dlg.sheets)


# ----------------------------------------------------------------------------
# TC7-121 — luu / nap / xoa kich ban legacy qua thuoc tinh `script`
# ----------------------------------------------------------------------------
def test_tc7_121_script_round_trip_and_save_guard(qtbot):
    widget = MouseMeasureWidget("mouse1")
    manual = "<Anzeige1>.setText(format(\"0.0\", mouse1Value));"
    widget.model.put(ATTR_ONCHANGE_SCRIPT, manual)

    # Mo hop thoai: kich ban tay -> tab tu mo che do Advanced, dung noi dung
    dlg = _dialog(qtbot, widget)
    sheet = _event_sheet(dlg)
    assert sheet.is_advanced() is True
    assert sheet.edit_script.toPlainText() == manual
    assert sheet.validate_all_inputs()[0] is True
    dlg.save_properties()
    assert widget.model.get_string(ATTR_ONCHANGE_SCRIPT) == manual

    # Bam nut "Clear legacy script" -> xoa sach khoa khoi .pap va lan mo sau an tab
    sheet._on_clear_legacy_script()
    dlg.save_properties()
    assert not widget.model.contains(ATTR_ONCHANGE_SCRIPT)

    dlg_after = _dialog(qtbot, widget)
    assert TAB_EVENT_SCRIPT not in _titles(dlg_after)


# ----------------------------------------------------------------------------
# TC7-122 — bo sinh ma phat duoc handler cho MouseMeasure
# ----------------------------------------------------------------------------
def test_tc7_122_generator_emits_onchange_for_mouse_measure(qtbot):
    widget = MouseMeasureWidget("mouse1")
    widget.model.put(ATTR_ONCHANGE_SCRIPT, "<Anzeige1>.setVisible(0);")
    dlg = _dialog(qtbot, widget)
    sheet = _event_sheet(dlg)
    sheet.set_advanced(True)
    sheet.edit_script.setPlainText("<Anzeige1>.setVisible(0);")
    dlg.save_properties()

    doc = Document()
    doc.animation_elements.append({
        "name": "mouse1", "__NAME__": "mouse1",
        "script": widget.model.get_string(ATTR_ONCHANGE_SCRIPT)})
    writer = ScriptWriter()
    PMScriptGenerator(doc)._print_animation_subroutines(
        writer, ModelParameters(doc.settings))
    out = writer.to_string()

    assert "<mouse1>.onChange( onChange_mouse1() );" in out
    assert "sub onChange_mouse1()" in out
    assert "<Anzeige1>.setVisible(0);" in out
    # Bien dong hanh <ten>Value (JPAKMA) de kich ban doc duoc so do hien tai
    assert out.count("mouse1Value := <mouse1>.getValue();") == 2


# ----------------------------------------------------------------------------
# TC7-123 — thu tu tab cua widget tuong tac: an mac dinh, hien cuoi khi co script cu
# ----------------------------------------------------------------------------
def test_tc7_123_other_interactive_widget_order_unchanged(qtbot):
    btn_fresh = ButtonWidget("Knopf1")
    titles_fresh = _titles(_dialog(qtbot, btn_fresh))
    assert TAB_EVENT_SCRIPT not in titles_fresh
    assert "Display" in titles_fresh and "Geometry" in titles_fresh

    btn_legacy = ButtonWidget("Knopf1")
    btn_legacy.model.put(ATTR_ONCHANGE_SCRIPT, "beep();")
    titles_legacy = _titles(_dialog(qtbot, btn_legacy))
    assert titles_legacy[-1] == TAB_EVENT_SCRIPT
    assert "Display" in titles_legacy and "Geometry" in titles_legacy
