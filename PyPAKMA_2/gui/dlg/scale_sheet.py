"""
Tab thuộc tính bổ sung cho linh kiện PAKMA Borland Delphi 5.0:
  pakconst.pas: zSkala (id 18) -> TSkala
Cấu hình thang chia độ: giá trị nhỏ nhất / lớn nhất, số khoảng chia và hướng thang.
"""
from PyQt6.QtWidgets import QGridLayout, QLabel, QCheckBox

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import NumberLineEdit, parse_number
from model.widget_model import WidgetModel
from util.constants import (
    LBL_MORE_PROPERTIES,
    SCALE_MIN, SCALE_MAX, SCALE_TICKS,
    ATTR_SCALE_MIN, ATTR_SCALE_MAX, ATTR_SCALE_TICKS, ATTR_SCALE_VERTICAL,
)
from util.i18n import tr
from util.math_util import format_number


class ScaleSheet(PropertyDialogSheet):
    """Tab thang chia độ (giá trị đầu / cuối, số khoảng chia, hướng)."""

    def __init__(self, owner=None, title: str = None, parent=None):
        if title is None:
            title = tr("sheets.scale", "Scale")
        super().__init__(owner=owner, title=title, parent=parent)

        box = self.create_sub_panel(tr("dialog.lbl_more_properties", LBL_MORE_PROPERTIES))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_min = QLabel(tr("sheets.scale_min", "Minimum"), box)
        self.edit_min = NumberLineEdit(box, kind="float", allow_empty=True)
        self.edit_min.setPlaceholderText(tr("sheets.ph_scale_min", "e.g. 0"))
        self.register_validation_target(self.edit_min)
        grid.addWidget(lbl_min, 0, 0)
        grid.addWidget(self.edit_min, 0, 1)

        lbl_max = QLabel(tr("sheets.scale_max", "Maximum"), box)
        self.edit_max = NumberLineEdit(box, kind="float", allow_empty=True)
        self.edit_max.setPlaceholderText(tr("sheets.ph_scale_max", "e.g. 10"))
        self.register_validation_target(self.edit_max)
        grid.addWidget(lbl_max, 1, 0)
        grid.addWidget(self.edit_max, 1, 1)

        lbl_ticks = QLabel(tr("sheets.scale_ticks", "Divisions"), box)
        self.edit_ticks = NumberLineEdit(box, kind="int", allow_empty=True)
        self.edit_ticks.setPlaceholderText(tr("sheets.ph_scale_ticks", "e.g. 10"))
        self.register_validation_target(self.edit_ticks)
        grid.addWidget(lbl_ticks, 2, 0)
        grid.addWidget(self.edit_ticks, 2, 1)

        self.chk_vertical = QCheckBox(tr("sheets.scale_vertical", "Vertical scale"), box)
        grid.addWidget(self.chk_vertical, 3, 0, 1, 2)

        self.main_layout.insertWidget(self.main_layout.count() - 1, box)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        self.edit_min.setText(format_number(model.get_double(ATTR_SCALE_MIN, SCALE_MIN)))
        self.edit_max.setText(format_number(model.get_double(ATTR_SCALE_MAX, SCALE_MAX)))
        self.edit_ticks.setText(str(model.get_int(ATTR_SCALE_TICKS, SCALE_TICKS)))
        self.chk_vertical.setChecked(bool(model.get_int(ATTR_SCALE_VERTICAL, 0)))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        vmin = parse_number(self.edit_min.text(), None)
        if vmin is not None:
            model.put(ATTR_SCALE_MIN, vmin)
        vmax = parse_number(self.edit_max.text(), None)
        if vmax is not None:
            model.put(ATTR_SCALE_MAX, vmax)
        ticks = parse_number(self.edit_ticks.text(), None)
        if ticks is not None and int(ticks) > 0:
            model.put(ATTR_SCALE_TICKS, int(ticks))
        model.put(ATTR_SCALE_VERTICAL, 1 if self.chk_vertical.isChecked() else 0)
