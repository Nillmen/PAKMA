"""
Ánh xạ từ WinkelSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Góc xoay (Angle of rotation) và Góc xiên (Angle of shear).
Hỗ trợ cả Degrees (Độ) và Radians (Radian), cùng các biểu thức kịch bản động (angleterm, shearterm).
"""
import math
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QRadioButton, QButtonGroup, QGroupBox
)
from gui.input.formula_line_edit import FormulaLineEdit
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_ANGLE, LBL_ANGLE_ROTATION, LBL_ANGLE_SHEAR,
    LBL_SCALE_UNIT, LBL_DEGREES, LBL_RADIANS,
    ATTR_TERM_ANGLE, ATTR_TERM_SHEAR_ANGLE, ATTR_SHEAR_ANGLE,
    ATTR_ANGLE
)
from util.i18n import tr


class WinkelSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Góc xoay & Góc xiên (Ánh xạ 1:1 từ WinkelSheet.java).
    """
    def __init__(self, owner=None, title: str = TAB_ANGLE, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.angle_is_rad = False  # Mặc định hiển thị độ (Degrees) cho người dùng dễ nhìn

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Nhập góc
        box_angle = self.create_sub_panel(tr('dialog.grp_angle', TAB_ANGLE))
        grid = QGridLayout(box_angle)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_rot = QLabel(tr('dialog.lbl_angle_rotation', LBL_ANGLE_ROTATION), box_angle)
        self.edit_angle = FormulaLineEdit(box_angle, scope="animation")
        self.edit_angle.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="45, theta(t)..."))
        grid.addWidget(lbl_rot, 0, 0)
        grid.addWidget(self.edit_angle, 0, 1)

        lbl_shear = QLabel(tr('dialog.lbl_angle_shear', LBL_ANGLE_SHEAR), box_angle)
        self.edit_shear = FormulaLineEdit(box_angle, scope="animation")
        self.edit_shear.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="0, shear(t)..."))
        grid.addWidget(lbl_shear, 1, 0)
        grid.addWidget(self.edit_shear, 1, 1)

        layout.addWidget(box_angle)

        # Đăng ký input targets
        self.register_input_target(self.edit_angle)
        self.register_input_target(self.edit_shear)

        # 2. Khung Đơn vị đo (Scale Unit: Degrees vs Radians)
        box_unit = self.create_sub_panel(tr('dialog.grp_scale_unit', LBL_SCALE_UNIT))
        h_unit = QHBoxLayout(box_unit)
        h_unit.setContentsMargins(12, 16, 12, 12)
        h_unit.setSpacing(20)

        self.unit_group = QButtonGroup(self)
        self.rad_deg = QRadioButton(tr('dialog.degrees', LBL_DEGREES), box_unit)
        self.rad_deg.setChecked(True)
        self.rad_rad = QRadioButton(tr('dialog.radians', LBL_RADIANS), box_unit)

        self.unit_group.addButton(self.rad_deg, 0)
        self.unit_group.addButton(self.rad_rad, 1)

        self.rad_deg.toggled.connect(self._on_unit_toggled)

        h_unit.addStretch()
        h_unit.addWidget(self.rad_deg)
        h_unit.addWidget(self.rad_rad)
        h_unit.addStretch()

        layout.addWidget(box_unit)
        layout.addStretch()

    def _on_unit_toggled(self, checked: bool):
        """Chuyển đổi hiển thị giữa Độ và Radian."""
        to_deg = self.rad_deg.isChecked()
        if to_deg == (not self.angle_is_rad):
            return  # Không đổi

        # Chuyển đổi giá trị trong edit_angle nếu là số
        text = self.edit_angle.text().strip()
        try:
            val = float(text)
            if to_deg:
                # rad -> deg
                new_val = math.degrees(val)
            else:
                # deg -> rad
                new_val = math.radians(val)
            self.edit_angle.setText(f"{new_val:.2f}" if not new_val.is_integer() else str(int(new_val)))
        except ValueError:
            pass  # Nếu là công thức thì giữ nguyên

        self.angle_is_rad = not to_deg

    def load_properties(self, model: WidgetModel):
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        self.edit_angle.set_allowed_variables(exported_vars, model_variables=all_vars)
        self.edit_shear.set_allowed_variables(exported_vars, model_variables=all_vars)

        angleterm = model.get_string(ATTR_TERM_ANGLE, "")
        if angleterm:
            self.edit_angle.setText(angleterm)
        else:
            # Góc trong model lưu bằng Radian chuẩn Java
            angle_rad = model.get_double(ATTR_ANGLE, 0.0)
            if self.rad_deg.isChecked():
                angle_deg = math.degrees(angle_rad)
                self.edit_angle.setText(f"{angle_deg:.1f}" if not angle_deg.is_integer() else str(int(angle_deg)))
            else:
                self.edit_angle.setText(f"{angle_rad:.3f}")

        shearterm = model.get_string(ATTR_TERM_SHEAR_ANGLE, "")
        if shearterm:
            self.edit_shear.setText(shearterm)
        else:
            shear_val = model.get_double(ATTR_SHEAR_ANGLE, 0.0)
            self.edit_shear.setText(str(shear_val))

    def save_properties(self, model: WidgetModel):
        # Lưu Angle
        ta = self.edit_angle.text().strip()
        try:
            val = float(ta)
            # Nếu đang nhập bằng Degree thì chuyển về Radian để lưu vào model
            angle_rad = math.radians(val) if self.rad_deg.isChecked() else val
            model.put(ATTR_ANGLE, angle_rad)
            model.remove(ATTR_TERM_ANGLE)
        except ValueError:
            if ta:
                model.put(ATTR_TERM_ANGLE, ta)
            else:
                model.remove(ATTR_TERM_ANGLE)

        # Lưu Shear
        ts = self.edit_shear.text().strip()
        try:
            val = float(ts)
            model.put(ATTR_SHEAR_ANGLE, val)
            model.remove(ATTR_TERM_SHEAR_ANGLE)
        except ValueError:
            if ts:
                model.put(ATTR_TERM_SHEAR_ANGLE, ts)
            else:
                model.remove(ATTR_TERM_SHEAR_ANGLE)
