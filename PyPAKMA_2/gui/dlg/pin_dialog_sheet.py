"""
Ánh xạ từ PinDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab thuộc tính chuyên biệt cho Chốt ghim trục quay (PinWidget).
Bao gồm:
  - Tọa độ tâm chốt ghim (Location: X, Y).
  - Góc quay (Angle of rotation) và Đơn vị góc (Degrees / Radians).
  - Tùy chọn Liên kết cứng (Rigid connections).
  - Danh sách trực quan các đối tượng đang được liên kết (Connected Targets) và nút gỡ liên kết.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QCheckBox, QRadioButton, QButtonGroup, QGroupBox, QListWidget,
    QListWidgetItem, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit, install_angle_wrap
from model.widget_model import WidgetModel
from util.constants import (
    TAB_LOCATION, LBL_LOCATION, LBL_COORD_X, LBL_COORD_Y,
    TAB_ANGLE, LBL_ANGLE_ROTATION, LBL_SCALE_UNIT, LBL_DEGREES, LBL_RADIANS,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_ANGLE, ATTR_ANGLE, ATTR_X, ATTR_Y,
    ATTR_RIGID_CONNECTION, ATTR_TARGET_COUNT, ATTR_TARGET_NAME, ATTR_TARGET_KEY,
    ATTR_FROM, ATTR_TO
)
from util.coord_convention import CoordFrame
from util.i18n import tr
from util.math_util import format_number, wrap_deg_angle_term, unwrap_deg_angle_term


class PinDialogSheet(PropertyDialogSheet):
    """
    Tab thuộc tính chuẩn cho PinWidget (Ánh xạ 1:1 từ PinDialogSheet.java).
    """
    def __init__(self, owner=None, title: str = "Pin", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.angle_is_rad = False  # Mặc định hiển thị Độ (Degrees) theo Java JPAKMA
        self._loading = False

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(10)

        # 1. Khung Vị trí tâm ghim (Location: X, Y)
        box_loc = self.create_sub_panel(tr('dialog.location', LBL_LOCATION))
        grid_loc = QGridLayout(box_loc)
        grid_loc.setContentsMargins(12, 14, 12, 12)
        grid_loc.setHorizontalSpacing(10)
        grid_loc.setVerticalSpacing(8)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), box_loc)
        self.edit_x = FormulaLineEdit(box_loc, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="165, x(t)..."))
        grid_loc.addWidget(lbl_x, 0, 0)
        grid_loc.addWidget(self.edit_x, 0, 1)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), box_loc)
        self.edit_y = FormulaLineEdit(box_loc, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="97, y(t)..."))
        grid_loc.addWidget(lbl_y, 1, 0)
        grid_loc.addWidget(self.edit_y, 1, 1)

        main_layout.addWidget(box_loc)

        # 2. Khung Góc xoay (Angle of rotation) & Đơn vị đo (Scale Unit)
        box_angle = self.create_sub_panel(tr('dialog.grp_angle', TAB_ANGLE))
        grid_angle = QGridLayout(box_angle)
        grid_angle.setContentsMargins(12, 14, 12, 12)
        grid_angle.setHorizontalSpacing(10)
        grid_angle.setVerticalSpacing(8)

        lbl_rot = QLabel(tr('dialog.lbl_angle_rotation', LBL_ANGLE_ROTATION), box_angle)
        self.edit_angle = FormulaLineEdit(box_angle, scope="animation")
        self.edit_angle.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="45, phi1, theta(t)..."))
        grid_angle.addWidget(lbl_rot, 0, 0)
        grid_angle.addWidget(self.edit_angle, 0, 1)

        # Radio button Degrees / Radians chuẩn PinDialogSheet.java
        self.group_unit = QButtonGroup(self)
        self.rb_deg = QRadioButton(tr('dialog.degrees', LBL_DEGREES), box_angle)
        self.rb_rad = QRadioButton(tr('dialog.radians', LBL_RADIANS), box_angle)
        self.group_unit.addButton(self.rb_deg)
        self.group_unit.addButton(self.rb_rad)
        self.rb_deg.setChecked(True)

        self.rb_deg.toggled.connect(self._on_angle_unit_toggled)
        # 0.8.7: roi o goc dinh -> so tuong duong gon ([0,360) do / [0,2pi) rad).
        install_angle_wrap(self.edit_angle, lambda: self.rb_deg.isChecked())

        h_unit = QHBoxLayout()
        h_unit.addWidget(QLabel(tr('dialog.angle_unit_label', "Angle unit:"), box_angle))
        h_unit.addWidget(self.rb_deg)
        h_unit.addWidget(self.rb_rad)
        h_unit.addStretch()
        grid_angle.addLayout(h_unit, 1, 0, 1, 2)

        main_layout.addWidget(box_angle)

        # 3. Checkbox: Liên kết cứng (Rigid connections) chuẩn PinDialogSheet.java
        self.cb_rigid = QCheckBox(tr('dialog.rigid_connections', "Rigid connections"), self)
        self.cb_rigid.setObjectName("pinRigidCheckBox")
        self.cb_rigid.setChecked(True)
        main_layout.addWidget(self.cb_rigid)

        # 4. Khung Danh sách đối tượng đang được liên kết (Connected Targets)
        box_targets = self.create_sub_panel(tr('dialog.grp_connected_objects', "Connected Objects"))
        layout_targets = QVBoxLayout(box_targets)
        layout_targets.setContentsMargins(12, 12, 12, 10)
        layout_targets.setSpacing(8)

        self.list_targets = QListWidget(box_targets)
        self.list_targets.setObjectName("pinTargetsList")
        self.list_targets.setMaximumHeight(100)
        layout_targets.addWidget(self.list_targets)

        h_btn = QHBoxLayout()
        self.btn_clear_conns = QPushButton(tr('dialog.btn_clear_all_connections', "Clear all connections"), box_targets)
        self.btn_clear_conns.setObjectName("btnClearConnections")
        self.btn_clear_conns.clicked.connect(self._on_clear_connections)
        h_btn.addStretch()
        h_btn.addWidget(self.btn_clear_conns)
        layout_targets.addLayout(h_btn)

        main_layout.addWidget(box_targets)
        main_layout.addStretch()

        # Đăng ký 3 ô công thức để bật Input Assistance và Save Guard (chuẩn JPAKMA).
        self.register_input_target(self.edit_x)
        self.register_input_target(self.edit_y)
        self.register_input_target(self.edit_angle)

    def _on_angle_unit_toggled(self, checked: bool):
        """Chuyển đổi định dạng hiển thị góc giữa Degrees và Radians."""
        if getattr(self, "_loading", False):
            return
        to_deg = self.rb_deg.isChecked()
        if to_deg == (not self.angle_is_rad):
            return
        text = self.edit_angle.text().strip().replace(",", ".")
        if text:
            try:
                val = float(text)
                if to_deg:  # Từ Radian sang Degree
                    deg = math.degrees(val)
                    self.edit_angle.setText(format_number(deg, 2))
                else:  # Từ Degree sang Radian
                    rad = math.radians(val)
                    self.edit_angle.setText(format_number(rad, 4))
            except ValueError:
                pass
        self.angle_is_rad = not to_deg

    def load_properties(self, model: WidgetModel):
        self._loading = True
        try:
            self.bind_formula_contexts()
            # 1. Nạp tọa độ vị trí (quy đổi qua hệ tọa độ đang hoạt động)
            frame = self.active_coord_frame()
            raw_x = float(model.get(ATTR_X, 0) or 0)
            raw_y = float(model.get(ATTR_Y, 0) or 0)
            ux, uy = frame.from_scene(raw_x, raw_y)
            self._loaded_raw_xy = (raw_x, raw_y)

            xterm = model.get_string(ATTR_TERM_X, "")
            if xterm:
                self.edit_x.setText(xterm)
            else:
                self.edit_x.setText(format_number(ux))

            yterm = model.get_string(ATTR_TERM_Y, "")
            if yterm:
                self.edit_y.setText(yterm)
            else:
                self.edit_y.setText(format_number(uy))
            self._loaded_x_text = self.edit_x.text().strip()
            self._loaded_y_text = self.edit_y.text().strip()

            # 2. Nạp góc quay (nhận diện công thức bọc *pi/180 -> Độ, công thức thô -> Radian)
            angle_term = model.get_string(ATTR_TERM_ANGLE, "")
            if angle_term:
                disp_expr, was_deg = unwrap_deg_angle_term(angle_term)
                self.rb_deg.setChecked(was_deg)
                self.rb_rad.setChecked(not was_deg)
                self.angle_is_rad = not was_deg
                self.edit_angle.setText(disp_expr)
            else:
                angle_rad = float(model.get(ATTR_ANGLE, 0.0))
                if self.rb_deg.isChecked():
                    deg = math.degrees(angle_rad)
                    self.edit_angle.setText(format_number(deg, 2))
                else:
                    self.edit_angle.setText(format_number(angle_rad, 4))

            # 3. Nạp tùy chọn Liên kết cứng (rigidconnection)
            is_rigid = (int(model.get(ATTR_RIGID_CONNECTION, 1)) == 1)
            self.cb_rigid.setChecked(is_rigid)

            # 4. Nạp danh sách các đối tượng mục tiêu đang được ghim
            self.list_targets.clear()
            target_count = int(model.get(ATTR_TARGET_COUNT, 0))
            if target_count == 0:
                self.list_targets.addItem(QListWidgetItem(tr('dialog.pin_no_targets', "No objects are connected to this pin yet.")))
                self.btn_clear_conns.setEnabled(False)
            else:
                self.btn_clear_conns.setEnabled(True)
                for i in range(target_count):
                    t_name = str(model.get(f"{ATTR_TARGET_NAME}{i}", ""))
                    t_key = str(model.get(f"{ATTR_TARGET_KEY}{i}", ""))
                    if t_key in ("from", ATTR_FROM):
                        key_desc = tr('dialog.pin_desc_from', "Tail point (from)")
                    elif t_key in ("to", ATTR_TO):
                        key_desc = tr('dialog.pin_desc_to', "Tip point (to)")
                    else:
                        # KHONG truyen key= vao tr(): ten nay dung voi tham so dau
                        # `key` cua tr() -> TypeError. Lay template roi format thu cong.
                        key_desc = tr('dialog.pin_desc_point', "Point {key}").format(key=t_key)
                    item_text = f"🎯 {t_name} — [{key_desc}]"
                    self.list_targets.addItem(QListWidgetItem(item_text))
        finally:
            self._loading = False

    def on_coordsys_changed(self, old_frame: CoordFrame, new_frame: CoordFrame):
        """Quy đổi tọa độ số tĩnh của Pin từ old_frame -> scene -> new_frame; giữ công thức."""
        prev = self._loading
        self._loading = True
        try:
            raw_x, raw_y = getattr(self, "_loaded_raw_xy", (0.0, 0.0))
            tx = self.edit_x.text().strip()
            try:
                vx = float(tx.replace(",", "."))
                sx = raw_x if tx == getattr(self, "_loaded_x_text", None) else old_frame.to_scene(vx, 0.0)[0]
                ntx = format_number(new_frame.from_scene(sx, 0.0)[0])
                self.edit_x.blockSignals(True)
                self.edit_x.setText(ntx)
                self.edit_x.blockSignals(False)
                self._loaded_x_text = ntx
                raw_x = sx
            except ValueError:
                pass
            ty = self.edit_y.text().strip()
            try:
                vy = float(ty.replace(",", "."))
                sy = raw_y if ty == getattr(self, "_loaded_y_text", None) else old_frame.to_scene(0.0, vy)[1]
                nty = format_number(new_frame.from_scene(0.0, sy)[1])
                self.edit_y.blockSignals(True)
                self.edit_y.setText(nty)
                self.edit_y.blockSignals(False)
                self._loaded_y_text = nty
                raw_y = sy
            except ValueError:
                pass
            self._loaded_raw_xy = (raw_x, raw_y)
        finally:
            self._loading = prev

    def save_properties(self, model: WidgetModel):
        for _ed in (self.edit_x, self.edit_y, self.edit_angle):
            _ed.normalize_self_refs()
        frame = self.active_coord_frame()
        raw_x, raw_y = getattr(self, "_loaded_raw_xy", (float(model.get(ATTR_X, 0) or 0), float(model.get(ATTR_Y, 0) or 0)))
        # 1. Lưu tọa độ vị trí
        tx = self.edit_x.text().strip()
        try:
            vx_u = float(tx.replace(",", "."))
            vx = raw_x if tx == getattr(self, "_loaded_x_text", None) else frame.to_scene(vx_u, 0.0)[0]
            model.put(ATTR_X, int(vx) if float(vx).is_integer() else vx)
            model.remove(ATTR_TERM_X)
        except ValueError:
            if tx:
                model.put(ATTR_TERM_X, tx)
            else:
                model.remove(ATTR_TERM_X)

        ty = self.edit_y.text().strip()
        try:
            vy_u = float(ty.replace(",", "."))
            vy = raw_y if ty == getattr(self, "_loaded_y_text", None) else frame.to_scene(0.0, vy_u)[1]
            model.put(ATTR_Y, int(vy) if float(vy).is_integer() else vy)
            model.remove(ATTR_TERM_Y)
        except ValueError:
            if ty:
                model.put(ATTR_TERM_Y, ty)
            else:
                model.remove(ATTR_TERM_Y)

        # 2. Lưu góc quay (nếu đang chọn Độ và nhập công thức -> bọc *pi/180 cho engine)
        ta = self.edit_angle.text().strip()
        try:
            va = float(ta.replace(",", "."))
            rad = math.radians(va) if self.rb_deg.isChecked() else va
            model.put(ATTR_ANGLE, rad)
            model.remove(ATTR_TERM_ANGLE)
            owner_w = getattr(self.owner, "widget", None)
            if owner_w and hasattr(owner_w, "set_angle_rad"):
                owner_w.set_angle_rad(rad)
        except ValueError:
            if ta:
                model.put(ATTR_TERM_ANGLE, wrap_deg_angle_term(ta) if self.rb_deg.isChecked() else ta)
            else:
                model.remove(ATTR_TERM_ANGLE)

        # 3. Lưu liên kết cứng
        model.put(ATTR_RIGID_CONNECTION, 1 if self.cb_rigid.isChecked() else 0)

    def _on_clear_connections(self):
        """Xóa toàn bộ các đối tượng đang liên kết khỏi PinWidget."""
        res = QMessageBox.question(
            self,
            tr('dialog.clear_confirm_title', "Remove connections"),
            tr('dialog.clear_confirm_msg', "Are you sure you want to remove all objects from this pin?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if res == QMessageBox.StandardButton.Yes:
            owner_w = getattr(self.owner, "widget", None)
            if owner_w and hasattr(owner_w, "clear_connections"):
                owner_w.clear_connections()
            elif hasattr(self.owner, "model"):
                m = self.owner.model
                cnt = int(m.get(ATTR_TARGET_COUNT, 0))
                for i in range(cnt):
                    m.remove(f"{ATTR_TARGET_NAME}{i}")
                    m.remove(f"{ATTR_TARGET_KEY}{i}")
                m.remove(ATTR_TARGET_COUNT)
            self.list_targets.clear()
            self.list_targets.addItem(QListWidgetItem(tr('dialog.pin_cleared', "All connections have been removed.")))
            self.btn_clear_conns.setEnabled(False)
