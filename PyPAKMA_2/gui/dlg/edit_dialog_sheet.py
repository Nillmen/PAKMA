# -*- coding: utf-8 -*-
"""Tab cấu hình giá trị ban đầu cho EditWidget (Input field)."""
from PyQt6.QtWidgets import QGridLayout, QLabel, QVBoxLayout

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import NumberLineEdit, parse_number
from model.widget_model import WidgetModel
from util.constants import ATTR_VALUE
from util.i18n import tr
from util.math_util import format_number


class EditDialogSheet(PropertyDialogSheet):
    """Tab thuộc tính giá trị ban đầu cho ô nhập liệu EditWidget."""

    def __init__(self, owner=None, title: str = "Input", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        box = self.create_sub_panel(tr("sheets.edit_grp_value", "Initial Value"))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl = QLabel(tr("sheets.edit_initial_value", "Initial value:"), box)
        self.edit_value = NumberLineEdit(box, "0", kind="float")
        self.edit_value.setPlaceholderText("0.0")
        grid.addWidget(lbl, 0, 0)
        grid.addWidget(self.edit_value, 0, 1)

        layout.addWidget(box)
        layout.addStretch()

        self.register_validation_target(self.edit_value)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        raw = model.get(ATTR_VALUE, "0.0")
        num = parse_number(str(raw), None)
        if num is not None:
            self.edit_value.setText(format_number(num))
        else:
            self.edit_value.setText("0")

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        num = parse_number(self.edit_value.text(), 0.0)
        model.put(ATTR_VALUE, repr(float(num)))

