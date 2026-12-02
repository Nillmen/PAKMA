# -*- coding: utf-8 -*-
"""Tab cấu hình cho MouseMeasureWidget: bật/tắt đo chuột (active) và chu kỳ lấy mẫu (delay)."""
from PyQt6.QtWidgets import QCheckBox, QGridLayout, QLabel, QSpinBox, QVBoxLayout

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.i18n import tr


class MouseMeasureDialogSheet(PropertyDialogSheet):
    """Tab thuộc tính cho công cụ đo toạ độ chuột MouseMeasureWidget."""

    def __init__(self, owner=None, title: str = "Mouse measure", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        box = self.create_sub_panel(tr("sheets.mm_grp_settings", "Mouse Measurement"))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        self.chk_active = QCheckBox(
            tr("sheets.mm_active", "Enable mouse measurement while running"), box
        )
        grid.addWidget(self.chk_active, 0, 0, 1, 2)

        lbl_delay = QLabel(tr("sheets.mm_delay", "Sampling delay (ms):"), box)
        self.spin_delay = QSpinBox(box)
        self.spin_delay.setRange(10, 5000)
        self.spin_delay.setSingleStep(10)
        self.spin_delay.setValue(50)
        grid.addWidget(lbl_delay, 1, 0)
        grid.addWidget(self.spin_delay, 1, 1)

        layout.addWidget(box)
        layout.addStretch()

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        self.chk_active.setChecked(model.get_bool("active", True))
        try:
            delay = int(model.get_int("delay", 50))
        except (TypeError, ValueError):
            delay = 50
        self.spin_delay.setValue(max(10, min(5000, delay)))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        model.put("active", self.chk_active.isChecked())
        model.put("delay", int(self.spin_delay.value()))

