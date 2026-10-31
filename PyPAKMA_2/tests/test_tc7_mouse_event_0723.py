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
# TC7-120 — tab Event nam cuoi
# ----------------------------------------------------------------------------
def test_tc7_120_mouse_measure_dialog_has_event_tab(qtbot):
    dlg = _dialog(qtbot, MouseMeasureWidget("mouse1"))

    assert _titles(dlg) == ["Geometry", "Display", TAB_EVENT_SCRIPT]
    assert isinstance(dlg.sheets[0], OrtSheet)
    assert isinstance(dlg.sheets[1], FarbSheet)
    assert isinstance(dlg.sheets[-1], OnChangeScriptSheet)
    # So tab va so sheet khop nhau: khong co tab trung hay tab rong
    assert dlg.tab_widget.count() == len(dlg.sheets)


# ----------------------------------------------------------------------------
# TC7-121 — luu / nap kich ban qua thuoc tinh `script`
# ----------------------------------------------------------------------------
def test_tc7_121_script_round_trip_and_save_guard(qtbot):
    widget = MouseMeasureWidget("mouse1")
    dlg = _dialog(qtbot, widget)
    sheet = _event_sheet(dlg)

    # Mac dinh: che do Builder, chua co kich ban -> model khong bi them khoa
    assert sheet.is_advanced() is False
    dlg.save_properties()
    assert not widget.model.contains(ATTR_ONCHANGE_SCRIPT)

    # Viet kich ban che do Advanced -> luu vao `script`
    manual = "<Anzeige1>.setText(format(\"0.0\", mouse1Value));"
    sheet.set_advanced(True)
    sheet.edit_script.setPlainText(manual)
    assert sheet.validate_all_inputs()[0] is True
    dlg.save_properties()
    assert widget.model.get_string(ATTR_ONCHANGE_SCRIPT) == manual

    # Mo lai hop thoai: kich ban tay -> tab tu mo che do Advanced, dung noi dung
    dlg2 = _dialog(qtbot, widget)
    sheet2 = _event_sheet(dlg2)
    assert sheet2.is_advanced() is True
    assert sheet2.edit_script.toPlainText() == manual

    # Xoa kich ban thi khoa bi go bo (khong de lai chuoi rong trong .pap)
    sheet2.edit_script.setPlainText("")
    dlg2.save_properties()
    assert not widget.model.contains(ATTR_ONCHANGE_SCRIPT)


# ----------------------------------------------------------------------------
# TC7-122 — bo sinh ma phat duoc handler cho MouseMeasure
# ----------------------------------------------------------------------------
def test_tc7_122_generator_emits_onchange_for_mouse_measure(qtbot):
    widget = MouseMeasureWidget("mouse1")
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
# TC7-123 — thu tu tab cua widget tuong tac khac khong doi
# ----------------------------------------------------------------------------
def test_tc7_123_other_interactive_widget_order_unchanged(qtbot):
    dlg = _dialog(qtbot, ButtonWidget("Knopf1"))
    titles = _titles(dlg)

    assert titles[-1] == TAB_EVENT_SCRIPT
    assert "Display" in titles and "Geometry" in titles
