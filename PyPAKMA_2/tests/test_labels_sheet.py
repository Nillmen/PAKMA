# -*- coding: utf-8 -*-
"""Kiểm thử tab Labels (LabelsSheet) cho LabeledWidget (lrect)."""
from conftest import FakeOwner
from gui.dlg.labels_sheet import LabelsSheet
from gui.widget.labeled_widget import LabeledWidget
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL,
    TAB_LABELS
)


def test_labels_sheet_load_save(qtbot):
    model = WidgetModel("lrect1")
    model.put(ATTR_TOP_LABEL, "Top text")
    model.put(ATTR_BOTTOM_LABEL, "Bottom text")
    model.put(ATTR_LEFT_LABEL, "Left text")
    model.put(ATTR_RIGHT_LABEL, "Right text")

    owner = FakeOwner(model)
    qtbot.addWidget(owner)
    sheet = LabelsSheet(owner)
    qtbot.addWidget(sheet)

    sheet.load_properties(model)
    assert sheet.edit_top.text() == "Top text"
    assert sheet.edit_bottom.text() == "Bottom text"
    assert sheet.edit_left.text() == "Left text"
    assert sheet.edit_right.text() == "Right text"

    # Sửa nội dung
    sheet.edit_top.setText("New Top")
    sheet.edit_bottom.setText("New Bot")
    sheet.edit_left.setText("")
    sheet.edit_right.setText("New Right")

    saved_model = WidgetModel("lrect1")
    sheet.save_properties(saved_model)

    assert saved_model.get(ATTR_TOP_LABEL) == "New Top"
    assert saved_model.get(ATTR_BOTTOM_LABEL) == "New Bot"
    assert saved_model.get(ATTR_LEFT_LABEL) == ""
    assert saved_model.get(ATTR_RIGHT_LABEL) == "New Right"


def test_labeled_widget_dialog_has_labels_sheet(qapp):
    widget = LabeledWidget("lrect1")
    dlg = widget.create_property_dialog()
    # Kiểm tra tab Labels là tab đầu tiên
    assert isinstance(dlg.sheets[0], LabelsSheet)
    assert dlg.sheets[0].title == TAB_LABELS

