"""
Ánh xạ từ WinkelSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Góc xoay (Angle of rotation) và Góc xiên (Angle of shear).

0.7.6: các Properties Dialog của component hình học KHÔNG còn thêm tab này —
góc xoay đã nằm trong tab "Geometry" (nhóm Rotation, xem
`gui/dlg/ort_sheet.py`). Lớp vẫn được giữ cho tương thích (file/dialog cũ,
JPAKMA parity) và dùng chung đúng một bộ điều khiển `AngleControls` để
không có hai bản logic quy đổi độ/radian khác nhau.
"""
from PyQt6.QtWidgets import QVBoxLayout
from gui.dlg.ort_sheet import AngleControls
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import TAB_ANGLE
from util.i18n import tr


class WinkelSheet(PropertyDialogSheet):
    """Tab Góc xoay & Góc xiên (giữ API cũ: edit_angle/edit_shear/rad_deg...)."""

    def __init__(self, owner=None, title: str = TAB_ANGLE, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        box_angle = self.create_sub_panel(tr('dialog.grp_angle', TAB_ANGLE))
        v_box = QVBoxLayout(box_angle)
        v_box.setContentsMargins(12, 16, 12, 12)
        v_box.setSpacing(8)

        self.angles = AngleControls(box_angle, with_shear=True)
        v_box.addWidget(self.angles)
        if self.angles.shear_row is not None:
            v_box.addWidget(self.angles.shear_row)
        layout.addWidget(box_angle)
        layout.addStretch()

        # API công khai giữ nguyên như bản cũ.
        self.edit_angle = self.angles.edit_angle
        self.edit_shear = self.angles.edit_shear
        self.rad_deg = self.angles.rad_deg
        self.rad_rad = self.angles.rad_rad
        self.unit_group = self.angles.unit_group

        self.register_input_target(self.edit_angle)
        if self.edit_shear is not None:
            self.register_input_target(self.edit_shear)

    @property
    def angle_is_rad(self) -> bool:
        return self.angles.angle_is_rad

    @angle_is_rad.setter
    def angle_is_rad(self, value: bool):
        self.angles.angle_is_rad = bool(value)

    def load_properties(self, model: WidgetModel):
        self.angles.set_allowed_variables(
            self.get_exported_variables(), self.get_all_model_variables())
        self.angles.load(model)

    def save_properties(self, model: WidgetModel):
        self.angles.save(model)
