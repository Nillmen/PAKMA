"""
Ánh xạ 1:1 từ EndpunktSheet.java trong JPAKMA.
Tab cấu hình Điểm ngọn / Đích vector (Vector tip / to) cho Vector, Arrow, Lò xo, Thanh Bar.
Hỗ trợ cả Tọa độ Đề-các (Cartesian) và Tọa độ Cực (Polar: lengthterm, angleterm, Deg/Rad),
kèm tính năng gắn điểm mút vào tọa độ đối tượng khác qua @o autocomplete.
"""
import math
import re
from typing import Optional
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QRadioButton, QButtonGroup
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit, install_angle_wrap
from gui.input.number_line_edit import is_pure_number
from model.widget_model import WidgetModel
from util.coord_convention import y_scene_to_user, y_user_to_scene
from util.i18n import tr
from util.math_util import format_number
from util.constants import (
    TAB_VECTOR_TIP, LBL_COORD_X, LBL_COORD_Y,
    ATTR_END_X_TERM, ATTR_END_Y_TERM, ATTR_TO, ATTR_FROM,
    ATTR_IS_POLAR, ATTR_TERM_LENGTH, ATTR_TERM_ANGLE,
    LBL_CARTESIAN_COORDS, LBL_POLAR_COORDS,
    GRP_CARTESIAN_TIP, GRP_POLAR_TIP,
    LBL_LENGTH, LBL_ANGLE_ROT, LBL_DEGREES, LBL_RADIANS,
)


class EndpunktSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Điểm ngọn / Đích vector (Ánh xạ 1:1 từ EndpunktSheet.java).
    Hỗ trợ chế độ tọa độ Descartes (Cartesian) và Tọa độ cực (Polar) chuẩn JPAKMA.
    """
    def __init__(self, owner=None, title: str = TAB_VECTOR_TIP, parent=None,
                 cartesian_title: Optional[str] = None, polar_title: Optional[str] = None,
                 length_label: Optional[str] = None, length_placeholder: Optional[str] = None):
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
        cart_title = cartesian_title or tr('dialog.grp_cartesian_tip', GRP_CARTESIAN_TIP)
        self.box_cartesian = self.create_sub_panel(cart_title)
        self.box_cartesian.setObjectName("cartesianBox")
        grid_cart = QGridLayout(self.box_cartesian)
        grid_cart.setContentsMargins(12, 14, 12, 12)
        grid_cart.setHorizontalSpacing(10)
        grid_cart.setVerticalSpacing(8)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), self.box_cartesian)
        self.edit_x = FormulaLineEdit(self.box_cartesian, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Ball>.centerx + 30"))
        self.res_x = QLabel("", self.box_cartesian)
        self.res_x.setObjectName("formulaResultLabel")
        grid_cart.addWidget(lbl_x, 0, 0)
        grid_cart.addWidget(self.edit_x, 0, 1)
        grid_cart.addWidget(self.res_x, 0, 2)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), self.box_cartesian)
        self.edit_y = FormulaLineEdit(self.box_cartesian, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Ball>.top"))
        grid_cart.addWidget(lbl_y, 1, 0)
        grid_cart.addWidget(self.edit_y, 1, 1)
        self.res_y = QLabel("", self.box_cartesian)
        self.res_y.setObjectName("formulaResultLabel")
        grid_cart.addWidget(self.res_y, 1, 2)

        layout.addWidget(self.box_cartesian)

        # 2. Khung Tọa độ cực (Polar coords: Length & Angle)
        pol_title = polar_title or tr('dialog.grp_polar_tip', GRP_POLAR_TIP)
        self.box_polar = self.create_sub_panel(pol_title)
        self.box_polar.setObjectName("polarBox")
        grid_pol = QGridLayout(self.box_polar)
        grid_pol.setContentsMargins(12, 14, 12, 12)
        grid_pol.setHorizontalSpacing(10)
        grid_pol.setVerticalSpacing(8)

        lbl_len_txt = length_label or tr('dialog.lbl_length', LBL_LENGTH)
        self.lbl_length = QLabel(lbl_len_txt, self.box_polar)
        self.edit_length = FormulaLineEdit(self.box_polar, scope="animation")
        len_ph = length_placeholder or tr("sheets.ph_length", "Length or expression (e.g. 100, vwind...)")
        self.edit_length.setPlaceholderText(len_ph)
        self.res_len = QLabel("", self.box_polar)
        self.res_len.setObjectName("formulaResultLabel")
        grid_pol.addWidget(self.lbl_length, 0, 0)
        grid_pol.addWidget(self.edit_length, 0, 1)
        grid_pol.addWidget(self.res_len, 0, 2)

        lbl_ang = QLabel(tr('dialog.lbl_angle_rot', LBL_ANGLE_ROT), self.box_polar)
        self.edit_angle = FormulaLineEdit(self.box_polar, scope="animation")
        self.edit_angle.setPlaceholderText(tr("sheets.ph_angle", "Rotation angle or expression (e.g. 0, phi...)"))
        self.res_ang = QLabel("", self.box_polar)
        self.res_ang.setObjectName("formulaResultLabel")
        grid_pol.addWidget(lbl_ang, 1, 0)
        grid_pol.addWidget(self.edit_angle, 1, 1)
        grid_pol.addWidget(self.res_ang, 1, 2)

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

        # Ket noi su kien
        self.rb_cartesian.toggled.connect(self._on_mode_changed)
        self.rb_deg.toggled.connect(self._on_angle_unit_toggled)
        # 0.8.7: roi o goc phieu cuc -> so tuong duong gon ([0,360) do / [0,2pi) rad).
        install_angle_wrap(self.edit_angle, lambda: self.rb_deg.isChecked())

        self._on_mode_changed()

        # Đăng ký ô nhập để bật Input Assistant (khớp PropertyDialogSheetIA.java)
        self.register_input_target(self.edit_x)
        self.register_input_target(self.edit_y)
        self.register_input_target(self.edit_length)
        self.register_input_target(self.edit_angle)

        # Xem trước SỐNG: khi ô tọa độ ngọn/đích (chế độ Đề-các) được validate hợp
        # lệ, dời ngay điểm 'to' của widget trên Canvas (không cần bấm OK).
        self.edit_x.validation_changed.connect(self._live_preview_end)
        self.edit_y.validation_changed.connect(self._live_preview_end)
        self.edit_length.validation_changed.connect(self._live_preview_end)
        self.edit_angle.validation_changed.connect(self._live_preview_end)

        # Nhan ket qua 3 trang thai (Part D) ben canh moi o cong thuc.
        self.edit_x.set_result_label(self.res_x)
        self.edit_y.set_result_label(self.res_y)
        self.edit_length.set_result_label(self.res_len)
        self.edit_angle.set_result_label(self.res_ang)

    def _live_preview_end(self, *args):
        """Goi preview dời điểm 'to' trên widget chủ từ văn bản đang gõ (cả Cartesian lẫn Polar)."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is None or not hasattr(widget, "preview_endpoint_point_from_text"):
            return
        if getattr(self, "rb_polar", None) is not None and self.rb_polar.isChecked():
            tl = self.edit_length.text().strip()
            ta = self.edit_angle.text().strip()
            if (tl == getattr(self, "_loaded_len_text", None)
                    and ta == getattr(self, "_loaded_ang_text", None)):
                return
            try:
                l_val = float(widget._eval_bound_term(tl, {}, is_x=True)) if tl else None
            except (TypeError, ValueError):
                l_val = None
            try:
                a_val = float(widget._eval_bound_term(ta, {}, is_x=False)) if ta else None
            except (TypeError, ValueError):
                a_val = None
            if l_val is None or a_val is None or not (math.isfinite(l_val) and math.isfinite(a_val)):
                return
            ang_rad = a_val if self.angle_is_rad else math.radians(a_val)
            cur_p1 = widget.scenePos() + widget.p_from
            to_x = cur_p1.x() + l_val * math.cos(ang_rad)
            to_y_scene = cur_p1.y() - l_val * math.sin(ang_rad)
            widget.preview_endpoint_point_from_text("to", str(to_x), str(y_scene_to_user(to_y_scene)))
            return

        if (self.edit_x.text().strip() == getattr(self, "_loaded_x_text", None)
                and self.edit_y.text().strip() == getattr(self, "_loaded_y_text", None)):
            return
        widget.preview_endpoint_point_from_text("to", self.edit_x.text(), self.edit_y.text())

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

    def _get_scene_from_owner(self):
        """Resolve QGraphicsScene tu owner (dong nhat voi logic _populate_target_combo cu)."""
        owner = getattr(self, "owner", None)
        if not owner:
            return None
        scene = getattr(owner, "scene", None)
        if callable(scene):
            scene = scene()
        if not scene and hasattr(owner, "widget") and getattr(owner, "widget", None):
            scene = getattr(owner.widget, "scene", None)
            if callable(scene):
                scene = scene()
        if not scene and hasattr(owner, "parent") and owner.parent():
            p = owner.parent()
            if hasattr(p, "scene") and callable(p.scene):
                scene = p.scene()
            elif hasattr(p, "canvas_scene"):
                scene = p.canvas_scene
        return scene

    def load_properties(self, model: WidgetModel):
        # Pha lại danh sách biến gợi ý theo scope animation (exported + model vars).
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        for _edit in (self.edit_x, self.edit_y, self.edit_length, self.edit_angle):
            _edit.set_allowed_variables(exported_vars, model_variables=all_vars)
        # Truyen scene reference cho @o autocomplete (Section 3.2)
        _scene = self._get_scene_from_owner()
        _owner_widget = getattr(getattr(self, "owner", None), "widget", None)
        _doc = self.get_document()
        if _scene is not None:
            for _edit in (self.edit_x, self.edit_y, self.edit_length, self.edit_angle):
                try:
                    _edit.set_scene(_scene)
                    if _owner_widget is not None:
                        _edit.set_excluded_widget(_owner_widget)
                except AttributeError:
                    pass
        # Bo doc + widget chu cho bo phan loai 3 trang thai (Part D).
        for _edit in (self.edit_x, self.edit_y, self.edit_length, self.edit_angle):
            _edit.set_formula_context(doc=_doc, widget=_owner_widget)

        # Kiểm tra cờ ispolarused hoặc lengthterm trong model
        is_polar = (model.get_int(ATTR_IS_POLAR, 0) == 1) or bool(model.get_string(ATTR_TERM_LENGTH, ""))

        pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
        pt_to = model.get_point(ATTR_TO, (50.0, 0.0))
        self._loaded_pt_from = (float(pt_from[0]), float(pt_from[1]))
        self._loaded_pt_to = (float(pt_to[0]), float(pt_to[1]))

        dx = pt_to[0] - pt_from[0]
        dy = pt_to[1] - pt_from[1]
        length = math.hypot(dx, dy)
        # Quy uoc goc NGUOC chieu kim dong ho (CCW), 0 do = +X (phai), 90 do = LEN,
        # dao dau Y vi man hinh co truc Y huong XUONG. KHOP engine
        # (widget.apply_simulation_step: atan2(-dy, dx)) + arrow_widget.set_polar.
        angle = math.atan2(-dy, dx)

        # Gia tri HIEN TAI tren workspace (diem TO + chieu dai/goc cuc), dung
        # lam phuong an hien thi khi term UNDETERMINED (tham chieu vat da xoa).
        self.edit_x.set_current_value(pt_to[0])
        self.edit_y.set_current_value(y_scene_to_user(pt_to[1]))
        self.edit_length.set_current_value(length)
        self.edit_angle.set_current_value(
            angle if self.angle_is_rad else math.degrees(angle))

        # 1. Nạp dữ liệu Descartes (Cartesian)
        # TO point luôn được kéo thả trên canvas đồng bộ → term chỉ là số literal
        # (legacy .pap) không tin bằng điểm hiện hành, tránh kích thước giật ngược.
        xterm = model.get_string(ATTR_END_X_TERM, "")
        if xterm and not is_pure_number(xterm):
            self.edit_x.setText(xterm)
        else:
            self.edit_x.setText(format_number(pt_to[0]))

        yterm = model.get_string(ATTR_END_Y_TERM, "")
        if yterm and not is_pure_number(yterm):
            self.edit_y.setText(yterm)
        else:
            try:
                val = float(yterm.replace(",", ".")) if (yterm and is_pure_number(yterm)) else pt_to[1]
                self.edit_y.setText(format_number(y_scene_to_user(val)))
            except ValueError:
                self.edit_y.setText(format_number(y_scene_to_user(pt_to[1])))

        # 2. Nạp dữ liệu Cực (Polar) — cùng nguyên tắc: số literal thì suy ra
        # từ điểm TO/FROM hiện hành (đã kéo thả), chỉ term công thức thật mới giữ.
        lterm = model.get_string(ATTR_TERM_LENGTH, "")
        if lterm and not is_pure_number(lterm):
            self.edit_length.setText(lterm)
        else:
            self.edit_length.setText(format_number(length))

        aterm = model.get_string(ATTR_TERM_ANGLE, "")
        if aterm and not is_pure_number(aterm):
            self.edit_angle.setText(aterm)
        else:
            p_ang = math.degrees(angle) if not self.angle_is_rad else angle
            self.edit_angle.setText(format_number(p_ang))

        # Ep moi tham chieu <chinh-no>.<token> (symbolic vong tron) trong 4 o
        # ve HANG SO hien tai, de khong sup doi tuong luc preview/sim.
        for _edit in (self.edit_x, self.edit_y, self.edit_length, self.edit_angle):
            _edit.normalize_self_refs()

        self._loaded_x_text = self.edit_x.text().strip()
        self._loaded_y_text = self.edit_y.text().strip()
        self._loaded_len_text = self.edit_length.text().strip()
        self._loaded_ang_text = self.edit_angle.text().strip()
        self._loaded_is_polar = is_polar

        # Chọn mode
        if is_polar:
            self.rb_polar.setChecked(True)
        else:
            self.rb_cartesian.setChecked(True)
        self._on_mode_changed()

    def validate_all_inputs(self):
        """Kiểm tra tính hợp lệ của các ô nhập tương ứng với chế độ đang chọn (Cartesian hoặc Polar)."""
        if self.rb_polar.isChecked():
            targets = [self.edit_length, self.edit_angle]
        else:
            targets = [self.edit_x, self.edit_y]
        for target in targets:
            if hasattr(target, "is_valid") and hasattr(target, "get_error_message"):
                try:
                    ok = bool(target.is_valid())
                except Exception:
                    continue
                if not ok:
                    return False, target, target.get_error_message()
        return True, None, ""

    def save_properties(self, model: WidgetModel):
        # Chan term TU-THAM-CHIEU symbolic ('<spring1>.length' trong End point
        # cua spring1) truoc khi luu: vong tron runtime -> term khong giai duoc
        # gay xep hinh khi keo/preview. Convert ve HANG SO tai thoi diem OK.
        for _edit in (self.edit_x, self.edit_y, self.edit_length, self.edit_angle):
            _edit.normalize_self_refs()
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
                yend = math.atan2(-dy, dx)  # CCW, khop engine (xem load_properties)
                if ta:
                    model.put(ATTR_TERM_ANGLE, ta)
                else:
                    model.remove(ATTR_TERM_ANGLE)

            # Cap nhat diem to hinh hoc. Dao dau sin de theo quy uoc CCW
            # (0 = phai, 90 do = LEN), KHOP set_polar + apply_simulation_step.
            new_to_x = pt_from[0] + xend * math.cos(yend)
            new_to_y = pt_from[1] - xend * math.sin(yend)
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
                val_y = y_user_to_scene(float(ty))
                is_num_y = True
            except ValueError:
                is_num_y = False

            old_to = model.get_point(ATTR_TO, (50.0, 0.0))
            loaded_to = getattr(self, "_loaded_pt_to", old_to)
            loaded_from = getattr(self, "_loaded_pt_from", pt_from)
            if is_num_x and tx == getattr(self, "_loaded_x_text", None):
                val_x = float(loaded_to[0])
            if is_num_y and ty == getattr(self, "_loaded_y_text", None):
                val_y = float(loaded_to[1])

            owner_w = getattr(getattr(self, "owner", None), "widget", None)
            is_circle = (getattr(owner_w, "PREFIX", "") == "circle"
                         or type(owner_w).__name__ == "CircleWidget"
                         or type(self).__name__ == "CircleRadiusSheet")
            if (is_circle
                    and is_num_x and is_num_y
                    and tx == getattr(self, "_loaded_x_text", None)
                    and ty == getattr(self, "_loaded_y_text", None)):
                # Nếu người dùng chỉ sửa Tâm P1 ở CircleCenterSheet mà không đụng tới P2 Cartesian,
                # tịnh tiến P2 theo cùng độ dời của P1 để bảo toàn bán kính R của hình tròn.
                val_x = float(loaded_to[0]) + (float(pt_from[0]) - float(loaded_from[0]))
                val_y = float(loaded_to[1]) + (float(pt_from[1]) - float(loaded_from[1]))

            # Cong thuc la nguon duy nhat: luon giai diem ngon theo term
            # (khong con che do attach tether/elastic).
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
        # UU TIEN resolver runtime (_eval_bound_term) — nguon that duy nhat ma
        # live-preview va simulation dang dung: hieu day du 10 token neo TACH
        # (rightx/righty/leftx/...), offset va phep toan. Phia duoi chi bat
        # duoc token gop legacy (left/right/top/bottom) nen 'rightx' roi nhanh
        # ve TAM doi tuong (bug: bam OK keo mút ve center du preview dung).
        widget = getattr(getattr(self, "owner", None), "widget", None)
        if widget is not None and hasattr(widget, "_eval_bound_term"):
            try:
                v = widget._eval_bound_term(term, {}, is_x=is_x)
                if v is not None:
                    fv = float(v)
                    if math.isfinite(fv):
                        return fv if is_x else y_user_to_scene(fv)
            except (TypeError, ValueError):
                pass
        if not term:
            return fallback
        try:
            fv = float(term)
            return fv if is_x else y_user_to_scene(fv)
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
