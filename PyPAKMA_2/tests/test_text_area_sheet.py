# -*- coding: utf-8 -*-
"""Kiem thu tab "Text" cua TextArea: HTML mode + Alignment (TextAreaSheet.java).

JPAKMA: TextWidget dung TextSheet (chi co o chu + Script mode), TextAreaWidget
dung TextAreaSheet (+ HTML mode + Alignment). PyPAKMA truoc day dung chung
TextSheet cho ca hai -> thieu 2 dieu khien nay.
"""
import pytest
from PyQt6.QtWidgets import QWidget

from gui.dlg.text_sheet import TextAreaSheet, TextSheet
from gui.widget.text_area_widget import TextAreaWidget
from gui.widget.text_widget import TextWidget
from model.widget_model import WidgetModel
from util.constants import (
    ALIGN_CENTER, ALIGN_LEFT, ALIGN_RIGHT, ATTR_ALIGN, ATTR_HTML, ATTR_TEXT,
    TAB_TEXT,
)


@pytest.fixture(autouse=True)
def _need_qapp(qapp):
    """Sheet la QWidget -> phai co QApplication truoc khi dung."""
    return qapp


class FakeOwner(QWidget):
    """Owner toi thieu cua PropertyDialogSheet: `model`, `widget`, `scene`."""

    def __init__(self, widget=None):
        super().__init__()
        self.widget = widget
        self.model = widget.model if widget is not None else WidgetModel("owner")
        self.scene = widget.scene() if widget is not None else None


def make_model(**attrs):
    model = WidgetModel("textarea1")
    for key, value in attrs.items():
        model.put(key, value)
    return model


def make_sheet(qtbot, model=None):
    owner = FakeOwner()
    if model is not None:
        owner.model = model
    qtbot.addWidget(owner)
    sheet = TextAreaSheet(owner)
    qtbot.addWidget(sheet)
    return sheet


# ---------------- Co du 2 dieu khien moi ----------------

def test_text_area_sheet_has_html_and_alignment(qtbot):
    sheet = make_sheet(qtbot)
    assert sheet.chk_html.text() == "HTML mode"
    assert [sheet.cb_align.itemText(i) for i in range(sheet.cb_align.count())] == [
        ALIGN_LEFT, ALIGN_CENTER, ALIGN_RIGHT,
    ]


def test_plain_text_sheet_has_no_html_controls(qtbot):
    """TextWidget (mot dong) giu nguyen TextSheet: khong co HTML/Alignment."""
    owner = FakeOwner()
    qtbot.addWidget(owner)
    sheet = TextSheet(owner)
    qtbot.addWidget(sheet)
    assert not hasattr(sheet, "chk_html")
    assert not hasattr(sheet, "cb_align")


# ---------------- Doc / ghi thuoc tinh ----------------

def test_load_reads_html_and_align(qtbot):
    model = make_model(**{ATTR_TEXT: "ghi chu", ATTR_HTML: 1, ATTR_ALIGN: 2})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.chk_html.isChecked() is True
    assert sheet.cb_align.currentIndex() == 2


def test_load_defaults_when_attrs_missing(qtbot):
    model = make_model(**{ATTR_TEXT: "abc"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.chk_html.isChecked() is False
    assert sheet.cb_align.currentIndex() == 0


def test_save_writes_html_and_align(qtbot):
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.edit_text.setText("noi dung moi")
    sheet.chk_html.setChecked(True)
    sheet.cb_align.setCurrentIndex(1)
    sheet.save_properties(model)
    assert model.get_bool(ATTR_HTML) is True
    assert model.get_int(ATTR_ALIGN) == 1
    assert model.get_string(ATTR_TEXT) == "noi dung moi"


def test_save_untick_clears_html(qtbot):
    model = make_model(**{ATTR_HTML: 1, ATTR_ALIGN: 2})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.chk_html.setChecked(False)
    sheet.cb_align.setCurrentIndex(0)
    sheet.save_properties(model)
    assert model.get_bool(ATTR_HTML) is False
    assert model.get_int(ATTR_ALIGN) == 0


# ---------------- Noi vao hop thoai dung widget ----------------

def tab_index_of(dlg, sheet):
    """Tab cua PropertyDialog boc sheet trong QScrollArea -> phai mo lop."""
    for i in range(dlg.tab_widget.count()):
        page = dlg.tab_widget.widget(i)
        wrapped = getattr(page, "widget", lambda: None)()
        if wrapped is sheet:
            return i
    return -1


def test_text_area_dialog_uses_text_area_sheet(qtbot):
    widget = TextAreaWidget("textarea1")
    dlg = widget.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    sheet = [s for s in dlg.sheets if isinstance(s, TextAreaSheet)][0]
    # JPAKMA dat TextAreaSheet o FRONT -> tab dau tien ten "Text".
    idx = tab_index_of(dlg, sheet)
    assert idx == 0
    assert dlg.tab_widget.tabText(idx) == TAB_TEXT


def test_text_widget_dialog_keeps_plain_text_sheet(qtbot):
    widget = TextWidget("text1")
    dlg = widget.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    assert not any(isinstance(s, TextAreaSheet) for s in dlg.sheets)
    assert any(type(s) is TextSheet for s in dlg.sheets)
