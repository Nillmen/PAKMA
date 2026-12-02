# -*- coding: utf-8 -*-
"""Tab tùy chọn cung tròn / quạt tròn cho OvalWidget (`startAngle`, `arcAngle`)."""
from PyQt6.QtWidgets import QCheckBox, QGridLayout, QLabel, QSpinBox, QVBoxLayout

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import ATTR_ARC_ANGLE, ATTR_START_ANGLE
from util.i18n import tr


class OvalArcSheet(PropertyDialogSheet):
    """Tab cấu hình góc bắt đầu và góc quét cho OvalWidget (mặc định tắt = elip trọn vẹn)."""

    def __init__(self, owner=None, title: str = "Arc", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        box = self.create_sub_panel(tr("sheets.oval_grp_arc", "Ellipse / Arc Sector"))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        self.chk_arc = QCheckBox(
            tr("sheets.oval_enable_arc", "Draw as arc / pie sector"), box
        )
        grid.addWidget(self.chk_arc, 0, 0, 1, 2)

        lbl_start = QLabel(tr("sheets.oval_start_angle", "Start angle (°):"), box)
        self.spin_start = QSpinBox(box)
        self.spin_start.setRange(-360, 360)
        self.spin_start.setValue(0)
        grid.addWidget(lbl_start, 1, 0)
        grid.addWidget(self.spin_start, 1, 1)

        lbl_arc = QLabel(tr("sheets.oval_arc_angle", "Arc span (°):"), box)
        self.spin_arc = QSpinBox(box)
        self.spin_arc.setRange(0, 360)
        self.spin_arc.setValue(270)
        grid.addWidget(lbl_arc, 2, 0)
        grid.addWidget(self.spin_arc, 2, 1)

        self.chk_arc.toggled.connect(self._sync_enabled)
        self._sync_enabled(False)

        layout.addWidget(box)
        layout.addStretch()

    def _sync_enabled(self, enabled: bool):
        self.spin_start.setEnabled(bool(enabled))
        self.spin_arc.setEnabled(bool(enabled))

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        try:
            aa = int(model.get(ATTR_ARC_ANGLE, -1))
        except (TypeError, ValueError):
            aa = -1
        try:
            sa = int(model.get(ATTR_START_ANGLE, 0))
        except (TypeError, ValueError):
            sa = 0
        is_arc = aa >= 0
        self.chk_arc.setChecked(is_arc)
        self.spin_start.setValue(max(-360, min(360, sa)))
        self.spin_arc.setValue(max(0, min(360, aa if is_arc else 270)))
        self._sync_enabled(is_arc)

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        if self.chk_arc.isChecked():
            model.put(ATTR_START_ANGLE, int(self.spin_start.value()))
            model.put(ATTR_ARC_ANGLE, int(self.spin_arc.value()))
        else:
            model.remove(ATTR_START_ANGLE)
            model.remove(ATTR_ARC_ANGLE)

