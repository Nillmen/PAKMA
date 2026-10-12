"""
Ánh xạ 1:1 từ EndpunktSheet.java trong JPAKMA.
Tab cấu hình Điểm ngọn / Đích vector (Vector tip / to) cho Vector, Arrow, Lò xo, Thanh Bar.
Hỗ trợ cả Tọa độ Đề-các (Cartesian) và Tọa độ Cực (Polar: lengthterm, angleterm, Deg/Rad),
kèm tính năng gắn trực tiếp vào vật thể (Attach to Object).
"""
import math
import re
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QComboBox, QRadioButton, QButtonGroup, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import is_pure_number
from model.widget_model import WidgetModel
from util.i18n import tr
from util.constants import (
    TAB_VECTOR_TIP, LBL_COORD_X, LBL_COORD_Y,
    ATTR_END_X_TERM, ATTR_END_Y_TERM, ATTR_TO, ATTR_FROM,
    ATTR_IS_POLAR, ATTR_TERM_LENGTH, ATTR_TERM_ANGLE,
    LBL_CARTESIAN_COORDS, LBL_POLAR_COORDS,
    GRP_CARTESIAN_TIP, GRP_POLAR_TIP,
    LBL_LENGTH, LBL_ANGLE_ROT, LBL_DEGREES, LBL_RADIANS,
    ATTR_ATTACH_MODE_END, ATTACH_MODE_ELASTIC, ATTACH_MODE_TETHER,
    ATTR_ATTACH_TARGET_END, ATTR_ATTACH_ANCHOR_END
)


class EndpunktSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Điểm ngọn / Đích vector (Ánh xạ 1:1 từ EndpunktSheet.java).
    Hỗ trợ chế độ tọa độ Descartes (Cartesian) và Tọa độ cực (Polar) chuẩn JPAKMA.
    """
    def __init__(self, owner=None, title: str = TAB_VECTOR_TIP, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.angle_is_rad = True  # Mặc định Radian chuẩn Java JPAKMA

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # 0. Bộ chọn chế độ Tọa độ (Cartesian vs Polar)
        h_mode = QHBoxLayout()
        h_mode.setSpacing(20)
        self.rb_cartesian = QRadioButton(tr('dialog.cartesian_coords', LBL_CARTESIAN_COORDS), self)
        self.rb_cartesian.setObjectName("coordModeRadio")
        self.rb_cartesian.setChecked(True)

        self.rb_polar = QRadioButton(tr('dialog.polar_coords', LBL_POLAR_COORDS), self)
        self.rb_polar.setObjectName("coordModeRadio")

        self.mode_group = QButtonGroup(self)
        self.mode_group.addButton(self.rb_cartesian, 0)
        self.mode_group.addButton(self.rb_polar, 1)

        h_mode.addWidget(self.rb_cartesian)
        h_mode.addWidget(self.rb_polar)
        h_mode.addStretch()
        layout.addLayout(h_mode)

        # 1. Khung Tọa độ Descartes (Cartesian coords)
        self.box_cartesian = self.create_sub_panel(tr('dialog.grp_cartesian_tip', GRP_CARTESIAN_TIP))
        self.box_cartesian.setObjectName("cartesianBox")
        grid_cart = QGridLayout(self.box_cartesian)
        grid_cart.setContentsMargins(12, 14, 12, 12)
        grid_cart.setHorizontalSpacing(10)
        grid_cart.setVerticalSpacing(8)

        # Gắn vào đối tượng (Attach to Object)
        lbl_target = QLabel(tr("sheets.target_object", "Target Object"), self.box_cartesian)
        self.combo_target = QComboBox(self.box_cartesian)
        self.combo_target.setMinimumHeight(26)
        grid_cart.addWidget(lbl_target, 0, 0)
        grid_cart.addWidget(self.combo_target, 0, 1)

        lbl_anchor = QLabel(tr("sheets.anchor_point", "Anchor Point"), self.box_cartesian)
        self.combo_anchor = QComboBox(self.box_cartesian)
        self.combo_anchor.setMinimumHeight(26)
        # Phan tach hien thi (tr()) va gia tri (data) de logic doc neo khong phu thuoc chuoi dich.
        for anchor_val, anchor_key, anchor_default in [
            ("center", "sheets.anchor_center", "Center"),
            ("top", "sheets.anchor_top", "Top"),
            ("bottom", "sheets.anchor_bottom", "Bottom"),
            ("left", "sheets.anchor_left", "Left"),
            ("right", "sheets.anchor_right", "Right"),
        ]:
            self.combo_anchor.addItem(tr(anchor_key, anchor_default), anchor_val)
        grid_cart.addWidget(lbl_anchor, 1, 0)
        grid_cart.addWidget(self.combo_anchor, 1, 1)

        lbl_mode = QLabel(tr("sheets.attach_mode", "Attach Mode"), self.box_cartesian)
        h_attach_mode = QHBoxLayout()
        h_attach_mode.setSpacing(12)
        self.rb_mode_elastic = QRadioButton("🔗 " + tr("sheets.rb_dynamic_stretch", "Dynamic Stretch"), self.box_cartesian)
        self.rb_mode_elastic.setToolTip(tr("sheets.rb_elastic_tip", "Tip stretches and stays attached to the object's anchor as it moves"))
        self.rb_mode_elastic.setChecked(True)

        self.rb_mode_tether = QRadioButton("📍 " + tr("sheets.rb_dashed_tether", "Dashed Tether"), self.box_cartesian)
        self.rb_mode_tether.setToolTip(tr("sheets.rb_tether_tip", "Keeps an independent position and shows a dashed tether line to the object"))

        self.attach_mode_group = QButtonGroup(self)
        self.attach_mode_group.addButton(self.rb_mode_elastic, 0)
        self.attach_mode_group.addButton(self.rb_mode_tether, 1)

        h_attach_mode.addWidget(self.rb_mode_elastic)
        h_attach_mode.addWidget(self.rb_mode_tether)
        h_attach_mode.addStretch()

        grid_cart.addWidget(lbl_mode, 2, 0)
        grid_cart.addLayout(h_attach_mode, 2, 1)

        self.lbl_attach_status = QLabel(tr("sheets.status_manual", "Enter coordinates manually below"), self.box_cartesian)
        self.lbl_attach_status.setObjectName("attachStatusLabel")
        grid_cart.addWidget(self.lbl_attach_status, 3, 0, 1, 2)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), self.box_cartesian)
        self.edit_x = FormulaLineEdit(self.box_cartesian, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_num_or_formula", "Number or formula (e.g. {example})", example="120, x(t)..."))
        grid_cart.addWidget(lbl_x, 4, 0)
        grid_cart.addWidget(self.edit_x, 4, 1)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), self.box_cartesian)
        self.edit_y = FormulaLineEdit(self.box_cartesian, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_num_or_formula", "Number or formula (e.g. {example})", example="100, y(t)..."))
        grid_cart.addWidget(lbl_y, 5, 0)
        grid_cart.addWidget(self.edit_y, 5, 1)

        layout.addWidget(self.box_cartesian)

        # 2. Khung Tọa độ cực (Polar coords: Length & Angle)
        self.box_polar = self.create_sub_panel(tr('dialog.grp_polar_tip', GRP_POLAR_TIP))
        self.box_polar.setObjectName("polarBox")
        grid_pol = QGridLayout(self.box_polar)
        grid_pol.setContentsMargins(12, 14, 12, 12)
        grid_pol.setHorizontalSpacing(10)
        grid_pol.setVerticalSpacing(8)

        lbl_len = QLabel(tr('dialog.lbl_length', LBL_LENGTH), self.box_polar)
        self.edit_length = FormulaLineEdit(self.box_polar, scope="animation")
        self.edit_length.setPlaceholderText(tr("sheets.ph_length", "Length or expression (e.g. 100, vwind...)"))
        grid_pol.addWidget(lbl_len, 0, 0)
        grid_pol.addWidget(self.edit_length, 0, 1)

        lbl_ang = QLabel(tr('dialog.lbl_angle_rot', LBL_ANGLE_ROT), self.box_polar)
        self.edit_angle = FormulaLineEdit(self.box_polar, scope="animation")
        self.edit_angle.setPlaceholderText(tr("sheets.ph_angle", "Rotation angle or expression (e.g. 0, phi...)"))
        grid_pol.addWidget(lbl_ang, 1, 0)
        grid_pol.addWidget(self.edit_angle, 1, 1)

        # Đơn vị góc (Degrees vs Radians)
        h_unit = QHBoxLayout()
        h_unit.setSpacing(15)
        self.rb_deg = QRadioButton(tr('dialog.degrees', LBL_DEGREES), self.box_polar)
        self.rb_rad = QRadioButton(tr('dialog.radians', LBL_RADIANS), self.box_polar)
        self.rb_rad.setChecked(True)

        self.unit_group = QButtonGroup(self)
        self.unit_group.addButton(self.rb_deg, 0)
        self.unit_group.addButton(self.rb_rad, 1)

        h_unit.addWidget(self.rb_deg)
        h_unit.addWidget(self.rb_rad)
        h_unit.addStretch()
        grid_pol.addLayout(h_unit, 2, 1)

        layout.addWidget(self.box_polar)
        layout.addStretch()

        # Kết nối sự kiện
        self.combo_target.currentIndexChanged.connect(self._on_target_changed)
        self.combo_anchor.currentIndexChanged.connect(self._on_anchor_changed)
        self.rb_cartesian.toggled.connect(self._on_mode_changed)
        self.rb_deg.toggled.connect(self._on_angle_unit_toggled)

        self._on_mode_changed()

        # Đăng ký ô nhập để bật Input Assistant (khớp PropertyDialogSheetIA.java)
        self.register_input_target(self.edit_x)
        self.register_input_target(self.edit_y)
        self.register_input_target(self.edit_length)
        self.register_input_target(self.edit_angle)

    def _on_mode_changed(self):
        """Kích hoạt/vô hiệu hóa các ô nhập liệu tùy theo chế độ tọa độ đã chọn."""
        is_polar = self.rb_polar.isChecked()
        self.box_cartesian.setEnabled(not is_polar)
        self.box_polar.setEnabled(is_polar)

    def _on_angle_unit_toggled(self, checked: bool):
        """Chuyển đổi hiển thị giữa Độ (Degrees) và Radian (Radians)."""
        to_deg = self.rb_deg.isChecked()
        if to_deg == (not self.angle_is_rad):
            return

        text = self.edit_angle.text().strip()
        if to_deg:
            self.angle_is_rad = False
            self.edit_angle.setText(self._change_string_to_deg(text))
        else:
            self.angle_is_rad = True
            self.edit_angle.setText(self._change_string_to_rad(text))

    def _change_string_to_deg(self, s: str) -> str:
        if not s:
            return s
        try:
            val = float(s)
            deg = math.degrees(val)
            return f"{deg:.2f}" if not deg.is_integer() else str(int(deg))
        except ValueError:
            return f"({s})*180/pi"

    def _change_string_to_rad(self, s: str) -> str:
        if not s:
            return s
        try:
            val = float(s)
            rad = math.radians(val)
            return f"{rad:.4f}"
        except ValueError:
            return f"({s})*pi/180"

    def _populate_target_combo(self):
        """Liệt kê danh sách các Widget khác trên Canvas Scene để người dùng chọn gắn vào."""
        self.combo_target.blockSignals(True)
        self.combo_target.clear()
        self.combo_target.addItem(tr("sheets.target_none", "-- None (Manual Coordinates) --"), None)

        scene = None
        owner = getattr(self, "owner", None)
        if owner:
            scene = getattr(owner, "scene", None)
            if callable(scene):
                scene = scene()
            if not scene and hasattr(owner, "widget") and owner.widget:
                scene = getattr(owner.widget, "scene", lambda: None)
                if callable(scene):
                    scene = scene()
            if not scene and hasattr(owner, "parent") and owner.parent():
                p = owner.parent()
                if hasattr(p, "scene") and callable(p.scene):
                    scene = p.scene()
                elif hasattr(p, "canvas_scene"):
                    scene = p.canvas_scene

        curr_widget = getattr(owner, "widget", None) if owner else None
        if curr_widget is None and owner and hasattr(owner, "model"):
            curr_widget = getattr(owner, "parent", None)

        if scene:
            from gui.widget.widget import Widget
            for it in scene.items():
                if isinstance(it, Widget) and it != curr_widget:
                    if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                        continue
                    if it.__class__.__name__ in ("ResizeHandle", "RotateModifier", "ArrowWidgetModifier"):
                        continue
                    w_name = getattr(it, "name", "")
                    c_name = it.__class__.__name__.replace("Widget", "")
                    label_text = f"🎯 {w_name} ({c_name})" if w_name else f"🎯 {c_name}"
                    self.combo_target.addItem(label_text, w_name)

        self.combo_target.blockSignals(False)

    def _on_target_changed(self, index: int):
        target_name = self.combo_target.currentData()
        if not target_name:
            self.lbl_attach_status.setText(tr("sheets.status_manual", "Enter coordinates manually below"))
            self.lbl_attach_status.setProperty("status", "neutral")
            self.lbl_attach_status.style().polish(self.lbl_attach_status)
            return

        self._apply_anchor_to_edits(target_name)

    def _on_anchor_changed(self, index: int):
        target_name = self.combo_target.currentData()
        if target_name:
            self._apply_anchor_to_edits(target_name)

    def _apply_anchor_to_edits(self, target_name: str):
        anchor = self.combo_anchor.currentData()
        prefix = f"<{target_name}>" if (" " in target_name or not target_name.isidentifier()) else target_name
        if anchor == "center":
            method_x = "x"
            method_y = "y"
        elif anchor == "top":
            method_x = "x"
            method_y = "top"
        elif anchor == "bottom":
            method_x = "x"
            method_y = "bottom"
        elif anchor == "left":
            method_x = "left"
            method_y = "y"
        elif anchor == "right":
            method_x = "right"
            method_y = "y"
        else:
            method_x = "x"
            method_y = "y"

        self.edit_x.setText(f"{prefix}.{method_x}")
        self.edit_y.setText(f"{prefix}.{method_y}")
        self.lbl_attach_status.setText(tr("sheets.status_connected", "✓ Attached to {target} ({anchor})", target=target_name, anchor=self.combo_anchor.currentText()))
        self.lbl_attach_status.setProperty("status", "connected")
        self.lbl_attach_status.style().polish(self.lbl_attach_status)

    def load_properties(self, model: WidgetModel):
        # Pha lại danh sách biến gợi ý theo scope animation (exported + model vars).
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        for _edit in (self.edit_x, self.edit_y, self.edit_length, self.edit_angle):
            _edit.set_allowed_variables(exported_vars, model_variables=all_vars)
        self._populate_target_combo()

        # Kiểm tra cờ ispolarused hoặc lengthterm trong model
        is_polar = (model.get_int(ATTR_IS_POLAR, 0) == 1) or bool(model.get_string(ATTR_TERM_LENGTH, ""))

        pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
        pt_to = model.get_point(ATTR_TO, (50.0, 0.0))

        dx = pt_to[0] - pt_from[0]
        dy = pt_to[1] - pt_from[1]
        length = math.hypot(dx, dy)
        angle = math.atan2(dy, dx)

        # 1. Nạp dữ liệu Descartes (Cartesian)
        # TO point luôn được kéo thả trên canvas đồng bộ → term chỉ là số literal
        # (legacy .pap) không tin bằng điểm hiện hành, tránh kích thước giật ngược.
        xterm = model.get_string(ATTR_END_X_TERM, "")
        if xterm and not is_pure_number(xterm):
            self.edit_x.setText(xterm)
        else:
            self.edit_x.setText(str(pt_to[0]))

        yterm = model.get_string(ATTR_END_Y_TERM, "")
        if yterm and not is_pure_number(yterm):
            self.edit_y.setText(yterm)
        else:
            self.edit_y.setText(str(pt_to[1]))

        # 2. Nạp dữ liệu Cực (Polar) — cùng nguyên tắc: số literal thì suy ra
        # từ điểm TO/FROM hiện hành (đã kéo thả), chỉ term công thức thật mới giữ.
        lterm = model.get_string(ATTR_TERM_LENGTH, "")
        if lterm and not is_pure_number(lterm):
            self.edit_length.setText(lterm)
        else:
            self.edit_length.setText(f"{length:.2f}" if not length.is_integer() else str(int(length)))

        aterm = model.get_string(ATTR_TERM_ANGLE, "")
        if aterm and not is_pure_number(aterm):
            self.edit_angle.setText(aterm)
        else:
            p_ang = math.degrees(angle) if not self.angle_is_rad else angle
            self.edit_angle.setText(f"{p_ang:.2f}" if not p_ang.is_integer() else str(int(p_ang)))

        # Chọn mode
        if is_polar:
            self.rb_polar.setChecked(True)
        else:
            self.rb_cartesian.setChecked(True)
        self._on_mode_changed()

        # Nạp chế độ gắn mút (Attach Mode)
        attach_mode = model.get_string(ATTR_ATTACH_MODE_END, ATTACH_MODE_ELASTIC)
        if attach_mode == ATTACH_MODE_TETHER:
            self.rb_mode_tether.setChecked(True)
        else:
            self.rb_mode_elastic.setChecked(True)

        # Tự động chọn đối tượng trong dropdown nếu xterm/yterm có chứa <target> hoặc target.x
        matched = False
        term_to_check = f"{xterm} {yterm}"
        m = re.search(r"<([\w\s]+)>", term_to_check)
        if not m:
            m = re.search(r"\b([a-zA-Z_]\w*)\.(get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right)\b", term_to_check)
        if m:
            target_name = m.group(1).strip()
            for idx in range(1, self.combo_target.count()):
                item_data = str(self.combo_target.itemData(idx) or "")
                if item_data.lower() == target_name.lower():
                    self.combo_target.blockSignals(True)
                    self.combo_target.setCurrentIndex(idx)
                    self.combo_target.blockSignals(False)
                    self.lbl_attach_status.setText(tr("sheets.status_connected_simple", "✓ Attached to {target}", target=target_name))
                    self.lbl_attach_status.setProperty("status", "connected")
                    self.lbl_attach_status.style().polish(self.lbl_attach_status)
                    matched = True
                    break

            lower_term = term_to_check.lower()
            if ".top" in lower_term:
                self.combo_anchor.blockSignals(True)
                self.combo_anchor.setCurrentIndex(1)
                self.combo_anchor.blockSignals(False)
            elif ".bottom" in lower_term:
                self.combo_anchor.blockSignals(True)
                self.combo_anchor.setCurrentIndex(2)
                self.combo_anchor.blockSignals(False)
            elif ".left" in lower_term:
                self.combo_anchor.blockSignals(True)
                self.combo_anchor.setCurrentIndex(3)
                self.combo_anchor.blockSignals(False)
            elif ".right" in lower_term:
                self.combo_anchor.blockSignals(True)
                self.combo_anchor.setCurrentIndex(4)
                self.combo_anchor.blockSignals(False)

        # Kiểm tra xem điểm mút này có đang được liên kết cơ học bởi PinWidget nào không
        pin_linker = None
        owner = getattr(self, "owner", None)
        scene = getattr(owner, "scene", None) if owner else None
        if callable(scene):
            scene = scene()
        if not scene and owner and hasattr(owner, "widget") and owner.widget:
            scene = getattr(owner.widget, "scene", lambda: None)()
        if callable(scene):
            scene = scene()
        if scene:
            for it in scene.items():
                if it.__class__.__name__ == "PinWidget" and hasattr(it, "model") and it.model:
                    cnt = int(it.model.get("targetCount", 0))
                    for i in range(cnt):
                        tn = str(it.model.get(f"targetName{i}", ""))
                        tk = str(it.model.get(f"targetKey{i}", ""))
                        if tn == model.name and tk in ("to", ATTR_TO):
                            pin_linker = getattr(it, "name", "PinWidget")
                            break
                    if pin_linker:
                        break
        if not pin_linker and owner:
            doc = getattr(owner, "doc", None)
            if not doc and hasattr(owner, "widget") and hasattr(owner.widget, "scene"):
                sc = owner.widget.scene()
                if hasattr(sc, "doc"):
                    doc = sc.doc
            if doc and hasattr(doc, "animation_elements"):
                for elem in doc.animation_elements:
                    if "PinWidget" in elem.get("__CLASS__", ""):
                        cnt = int(elem.get("targetCount", 0))
                        for i in range(cnt):
                            tn = str(elem.get(f"targetName{i}", ""))
                            tk = str(elem.get(f"targetKey{i}", ""))
                            if tn == model.name and tk in ("to", ATTR_TO):
                                pin_linker = elem.get("name", "PinWidget")
                                break
                        if pin_linker:
                            break

        if pin_linker:
            self.lbl_attach_status.setText(tr("sheets.status_pinned", "📌 Mechanically linked by: {pin}", pin=pin_linker))
            self.lbl_attach_status.setProperty("status", "connected")
            self.lbl_attach_status.style().polish(self.lbl_attach_status)
        elif not matched:
            self.combo_target.setCurrentIndex(0)
            self.lbl_attach_status.setText(tr("sheets.status_manual", "Enter coordinates manually below"))
            self.lbl_attach_status.setProperty("status", "neutral")
            self.lbl_attach_status.style().polish(self.lbl_attach_status)

    def save_properties(self, model: WidgetModel):
        is_polar = self.rb_polar.isChecked()
        model.set_int(ATTR_IS_POLAR, 1 if is_polar else 0)

        pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
        pt_to = model.get_point(ATTR_TO, (50.0, 0.0))

        if is_polar:
            # 1. Chế độ Tọa độ Cực (Polar)
            tl = self.edit_length.text().strip()
            try:
                xend = float(tl)
                model.remove(ATTR_TERM_LENGTH)
            except ValueError:
                dx = pt_to[0] - pt_from[0]
                dy = pt_to[1] - pt_from[1]
                xend = math.hypot(dx, dy)
                if tl:
                    model.put(ATTR_TERM_LENGTH, tl)
                else:
                    model.remove(ATTR_TERM_LENGTH)

            ta = self.edit_angle.text().strip()
            try:
                yend = float(ta)
                if not self.angle_is_rad:
                    yend = math.radians(yend)
                model.remove(ATTR_TERM_ANGLE)
            except ValueError:
                if not self.angle_is_rad and ta:
                    ta = self._change_string_to_rad(ta)
                dx = pt_to[0] - pt_from[0]
                dy = pt_to[1] - pt_from[1]
                yend = math.atan2(dy, dx)
                if ta:
                    model.put(ATTR_TERM_ANGLE, ta)
                else:
                    model.remove(ATTR_TERM_ANGLE)

            # Cập nhật điểm to hình học
            new_to_x = pt_from[0] + xend * math.cos(yend)
            new_to_y = pt_from[1] + xend * math.sin(yend)
            model.set_point(ATTR_TO, new_to_x, new_to_y)
            model.remove(ATTR_END_X_TERM)
            model.remove(ATTR_END_Y_TERM)

        else:
            # 2. Chế độ Tọa độ Descartes (Cartesian)
            tx = self.edit_x.text().strip()
            ty = self.edit_y.text().strip()

            pattern_target = r"<([\w\s]+)>|\b([a-zA-Z_]\w*)\.(?:get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right)"
            mx = re.search(pattern_target, tx)
            my = re.search(pattern_target, ty)
            if mx and not my and ty.lower() in ("y", "gety", "gety()"):
                t_name = (mx.group(1) or mx.group(2)).strip()
                prefix = f"<{t_name}>" if (" " in t_name or not t_name.isidentifier()) else t_name
                ty = f"{prefix}.y"
                self.edit_y.setText(ty)
            elif my and not mx and tx.lower() in ("x", "getx", "getx()"):
                t_name = (my.group(1) or my.group(2)).strip()
                prefix = f"<{t_name}>" if (" " in t_name or not t_name.isidentifier()) else t_name
                tx = f"{prefix}.x"
                self.edit_x.setText(tx)

            try:
                val_x = float(tx)
                is_num_x = True
            except ValueError:
                is_num_x = False

            try:
                val_y = float(ty)
                is_num_y = True
            except ValueError:
                is_num_y = False

            old_to = model.get_point(ATTR_TO, (50.0, 0.0))
            target_name = self.combo_target.currentData()
            is_tether = self.rb_mode_tether.isChecked()

            if target_name:
                mode = ATTACH_MODE_TETHER if is_tether else ATTACH_MODE_ELASTIC
                model.put(ATTR_ATTACH_MODE_END, mode)
                model.put(ATTR_ATTACH_TARGET_END, target_name)
                anchor = self.combo_anchor.currentData()
                model.put(ATTR_ATTACH_ANCHOR_END, anchor)
            else:
                model.remove(ATTR_ATTACH_MODE_END)
                model.remove(ATTR_ATTACH_TARGET_END)
                model.remove(ATTR_ATTACH_ANCHOR_END)

            if target_name and is_tether:
                # Ở chế độ Tether: Giữ nguyên tọa độ điểm ngọn hiện tại, không co dãn biến dạng lò xo
                resolved_x = val_x if is_num_x else old_to[0]
                resolved_y = val_y if is_num_y else old_to[1]
            else:
                resolved_x = val_x if is_num_x else self._resolve_coord(tx, True, model, old_to[0], companion=ty)
                resolved_y = val_y if is_num_y else self._resolve_coord(ty, False, model, old_to[1], companion=tx)

            model.set_point(ATTR_TO, resolved_x, resolved_y)

            if not is_num_x and tx:
                model.put(ATTR_END_X_TERM, tx)
            else:
                model.remove(ATTR_END_X_TERM)

            if not is_num_y and ty:
                model.put(ATTR_END_Y_TERM, ty)
            else:
                model.remove(ATTR_END_Y_TERM)

            model.remove(ATTR_TERM_LENGTH)
            model.remove(ATTR_TERM_ANGLE)

    def _resolve_coord(self, term: str, is_x: bool, model: WidgetModel, fallback: float, companion: str = "") -> float:
        """Giải mã tọa độ thiết kế từ biểu thức tham chiếu đối tượng (vd: <ball>.getX(), ball.x, ball.top...)."""
        if not term:
            return fallback
        try:
            return float(term)
        except ValueError:
            pass

        m = re.search(r"<([\w\s]+)>", term)
        prop = ""
        if m:
            target_name = m.group(1).strip()
            pm = re.search(r"<[\w\s]+>\.([a-zA-Z0-9_]+)", term)
            if pm:
                prop = pm.group(1).lower()
        else:
            m = re.search(r"\b([a-zA-Z_]\w*)\.(get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right)\b", term)
            if m:
                target_name = m.group(1).strip()
                prop = m.group(2).lower()
            else:
                target_name = None

        if not target_name and companion:
            cm = re.search(r"<([\w\s]+)>", companion)
            if not cm:
                cm = re.search(r"\b([a-zA-Z_]\w*)\.(get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right)\b", companion)
            if cm:
                target_name = cm.group(1).strip()

        if not target_name:
            return fallback

        def _calc_coord(it):
            if hasattr(it, "rect") and hasattr(it, "mapToScene"):
                pt = it.mapToScene(it.rect().center())
                w = float(it.rect().width())
                h = float(it.rect().height())
            else:
                pt = it.scenePos()
                w = 0.0
                h = 0.0

            p = (prop or "").lower()
            if is_x or "x" in p or p in ("left", "right"):
                if p == "left":
                    return float(pt.x() - w / 2.0)
                elif p == "right":
                    return float(pt.x() + w / 2.0)
                return float(pt.x())
            else:
                if p == "top":
                    return float(pt.y() - h / 2.0)
                elif p == "bottom":
                    return float(pt.y() + h / 2.0)
                return float(pt.y())

        # 1. Tra cứu trực tiếp trên Canvas Scene
        scene = None
        if hasattr(self, "owner") and self.owner:
            scene = getattr(self.owner, "scene", None)
            if callable(scene):
                scene = scene()
            if not scene and hasattr(self.owner, "widget") and self.owner.widget:
                scene = getattr(self.owner.widget, "scene", lambda: None)
                if callable(scene):
                    scene = scene()
            if not scene and hasattr(self.owner, "parent") and self.owner.parent():
                p = self.owner.parent()
                if hasattr(p, "scene") and callable(p.scene):
                    scene = p.scene()
                elif hasattr(p, "canvas_scene"):
                    scene = p.canvas_scene

        if scene:
            # 1a. Tra cứu chính xác theo tên trên Canvas Scene
            for it in scene.items():
                it_name = getattr(it, "name", "").strip().lower()
                model_name = getattr(it.model, "name", "").strip().lower() if hasattr(it, "model") and it.model else ""
                if it_name == target_name.lower() or model_name == target_name.lower():
                    return _calc_coord(it)

            # 1b. Dự phòng thông minh: nếu tìm "ball", "bong", "oval"... tự động liên kết với OvalWidget trên Scene
            if target_name.lower() in ("ball", "circle", "oval", "sphere", "bong", "quabong", "qua_bong", "qua_cau"):
                for it in scene.items():
                    cname = it.__class__.__name__
                    it_name = getattr(it, "name", "").strip().lower()
                    if cname == "OvalWidget" or it_name.startswith("oval"):
                        return _calc_coord(it)

            # 1c. Dự phòng nếu chỉ có duy nhất 1 đối tượng khác trên Scene
            from gui.widget.widget import Widget
            other_widgets = [
                it for it in scene.items()
                if isinstance(it, Widget)
                and it != getattr(self, "owner", None)
                and it != getattr(getattr(self, "owner", None), "widget", None)
                and not getattr(it, "_is_handle", False)
                and not getattr(it, "_is_modifier", False)
                and it.__class__.__name__ not in ("ResizeHandle", "RotateModifier", "ArrowWidgetModifier")
            ]
            if len(other_widgets) == 1:
                return _calc_coord(other_widgets[0])

        # 2. Tra cứu trên doc.animation_elements và doc.get(target_name)
        doc = getattr(model, "doc", None)
        if not doc and hasattr(self, "owner") and self.owner:
            doc = getattr(self.owner, "doc", None)
            if not doc and hasattr(self.owner, "widget") and self.owner.widget:
                doc = getattr(self.owner.widget, "doc", None)

        if doc:
            p = (prop or "").lower()
            for elem in getattr(doc, "animation_elements", []):
                e_name = (elem.get("name") or elem.get("__NAME__", "")).strip().lower()
                c_name = elem.get("__CLASS__", "")
                is_match = (e_name == target_name.lower())
                if not is_match and target_name.lower() in ("ball", "circle", "oval", "sphere", "bong", "quabong"):
                    is_match = e_name.startswith("oval") or "oval" in c_name.lower()

                if is_match:
                    x = float(elem.get("x", 0.0) or 0.0)
                    y = float(elem.get("y", 0.0) or 0.0)
                    w = float(elem.get("width", 0.0) or 0.0)
                    h = float(elem.get("height", 0.0) or 0.0)
                    cx = x + w / 2.0
                    cy = y + h / 2.0
                    if is_x or "x" in p or p in ("left", "right"):
                        if p == "left":
                            return cx - w / 2.0
                        elif p == "right":
                            return cx + w / 2.0
                        return cx
                    else:
                        if p == "top":
                            return cy - h / 2.0
                        elif p == "bottom":
                            return cy + h / 2.0
                        return cy

            twm = doc.get(target_name)
            if twm:
                tx = twm.get("x", None)
                ty = twm.get("y", None)
                tw = float(twm.get("width", 0.0) or 0.0)
                th = float(twm.get("height", 0.0) or 0.0)
                if tx is not None and ty is not None:
                    cx = float(tx) + tw / 2.0
                    cy = float(ty) + th / 2.0
                    if is_x or "x" in p or p in ("left", "right"):
                        if p == "left":
                            return cx - tw / 2.0
                        elif p == "right":
                            return cx + tw / 2.0
                        return cx
                    else:
                        if p == "top":
                            return cy - th / 2.0
                        elif p == "bottom":
                            return cy + th / 2.0
                        return cy
                pt_from = twm.get_point("from", None)
                if pt_from:
                    return float(pt_from[0] if is_x else pt_from[1])

        return fallback
