"""
Ánh xạ từ OrtSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.

0.7.6: tab này gộp vị trí + kích thước + góc xoay thành MỘT tab "Geometry"
(Position / Anchor / Size / Rotation), thay cho hai tab Location + Angle
trước đây. Vị trí tương đối (Δ), gốc X₀/Y₀ và góc xiên (shear) được đưa vào
mục "Advanced" thu gọn — cơ chế backend giữ nguyên, chỉ đổi chỗ hiển thị.
"""
import math
from typing import Optional
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox,
    QToolButton, QWidget, QCheckBox, QRadioButton, QButtonGroup, QStackedWidget,
    QSizePolicy, QSpinBox, QPushButton, QMessageBox, QComboBox,
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet, format_coordsys_cross_hint
from gui.dlg.point_picker_widget import PointPickerWidget
from gui.input.formula_line_edit import FormulaLineEdit, install_angle_wrap
from gui.input.number_line_edit import make_number_validator
from model.widget_model import WidgetModel
from util.constants import (
    TAB_GEOMETRY, TAB_LOCATION, TAB_ANGLE, GRP_POSITION, GRP_ROTATION,
    GRP_ADVANCED, LBL_LOCATION, LBL_SIZE, LBL_SCALE_UNIT,
    LBL_COORD_X, LBL_COORD_Y, LBL_WIDTH, LBL_HEIGHT, LBL_ANCHOR,
    LBL_ANGLE_ROTATION, LBL_ANGLE_SHEAR, LBL_DEGREES, LBL_RADIANS,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
    ATTR_FROM, ATTR_TO, ATTR_IS_POLAR, ATTR_TERM_LENGTH,
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_SELF_ANCHOR, SELF_ANCHOR_GRID, SELF_ANCHOR_DEFAULT,
    ATTR_POS_RELATIVE, ATTR_BASE_X, ATTR_BASE_Y,
    ATTR_TERM_ANGLE, ATTR_TERM_SHEAR_ANGLE, ATTR_SHEAR_ANGLE, ATTR_ANGLE,
    ATTR_POS_SOURCE, POS_SOURCE_POINTS, POS_SOURCE_LOCATION,
    ATTR_POLY_FORMULA_MODE, POLY_FORMULA_SHAPE, POLY_FORMULA_VERTICES,
    ATTR_IS_CLOSED,
    POLY_ANCHOR_PICKER_WIDTH, POLY_ANCHOR_PICKER_HEIGHT,
    LBL_POS_SOURCE, LBL_POS_SOURCE_POINTS, LBL_POS_SOURCE_POINTS_TRI,
    LBL_POS_SOURCE_POINTS_POLY, LBL_POS_SOURCE_POINT_SINGLE,
    LBL_POS_SOURCE_LOCATION, LBL_SELECT_POINT,
    LBL_CARTESIAN_COORDS, LBL_POLAR_COORDS, LBL_LENGTH, LBL_ANGLE_ROT,
)
from util.coord_convention import CoordFrame
from util.i18n import tr
from util.math_util import (
    format_number, wrap_shear_deg, wrap_deg_angle_term, unwrap_deg_angle_term,
)
from util.ref_graph import extract_refs, find_cycle


_ANCHOR_TOOLTIPS = {
    "topleft": ("dialog.self_anchor_topleft", "Top-left"),
    "top": ("dialog.self_anchor_top", "Top center"),
    "topright": ("dialog.self_anchor_topright", "Top-right"),
    "left": ("dialog.self_anchor_left", "Middle-left"),
    "center": ("dialog.self_anchor_center", "Center"),
    "right": ("dialog.self_anchor_right", "Middle-right"),
    "bottomleft": ("dialog.self_anchor_bottomleft", "Bottom-left"),
    "bottom": ("dialog.self_anchor_bottom", "Bottom center"),
    "bottomright": ("dialog.self_anchor_bottomright", "Bottom-right"),
    "apex": ("dialog.self_anchor_apex", "Apex"),
    "p0": ("dialog.self_anchor_p0", "Vertex P1"),
    "p1": ("dialog.self_anchor_p1", "Vertex P2"),
    "p2": ("dialog.self_anchor_p2", "Vertex P3"),
}


def _anchor_tooltip(name: str) -> str:
    entry = _ANCHOR_TOOLTIPS.get((name or "").strip().lower())
    if entry:
        return tr(entry[0], entry[1])
    return str(name)


def _is_static_number(text: str) -> bool:
    s = (text or "").strip().replace(",", ".")
    if not s:
        return False
    try:
        v = float(s)
        return math.isfinite(v)
    except ValueError:
        return False


class AngleControls(QWidget):
    """Cụm ô góc xoay + đơn vị °/rad, dùng chung cho tab Geometry và mọi sheet
    cần chỉnh góc (0.7.18: bỏ lớp WinkelSheet không còn ai dùng).

    Góc xiên (shear) được tạo SẴN nhưng KHÔNG gắn vào layout ở đây: chủ sở
    hữu quyết định đặt `shear_row` vào đâu (Geometry → mục Advanced).
    """

    def __init__(self, parent=None, with_shear: bool = True):
        super().__init__(parent)
        self.angle_is_rad = False  # mặc định hiển thị Độ cho dễ đọc

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_rot = QLabel(tr('dialog.lbl_angle_rotation', LBL_ANGLE_ROTATION), self)
        self.edit_angle = FormulaLineEdit(self, scope="animation")
        self.edit_angle.setPlaceholderText(
            tr("formula.placeholder_num_or_formula", example="45, theta(t)..."))
        # 0.8.7: roi o (Enter/Tab/click cho khac) ma dang la SO thuan -> viet
        # lại thanh goc tuong duong gon hon (9999999999 -> 279). Cong thuc giu nguyen.
        # Bo gan dung chung `install_angle_wrap` cho moi o goc trong app.
        install_angle_wrap(self.edit_angle, lambda: self.rad_deg.isChecked())
        grid.addWidget(lbl_rot, 0, 0)
        grid.addWidget(self.edit_angle, 0, 1)
        lay.addLayout(grid)

        # Đơn vị đo (° / rad) — đổi đơn vị thì quy đổi luôn số đang hiện.
        unit_row = QWidget(self)
        h_unit = QHBoxLayout(unit_row)
        h_unit.setContentsMargins(0, 0, 0, 0)
        h_unit.setSpacing(16)
        h_unit.addWidget(QLabel(tr('dialog.grp_scale_unit', LBL_SCALE_UNIT), unit_row))
        self.unit_group = QButtonGroup(self)
        self.rad_deg = QRadioButton(tr('dialog.degrees', LBL_DEGREES), unit_row)
        self.rad_deg.setChecked(True)
        self.rad_rad = QRadioButton(tr('dialog.radians', LBL_RADIANS), unit_row)
        self.unit_group.addButton(self.rad_deg, 0)
        self.unit_group.addButton(self.rad_rad, 1)
        self.rad_deg.toggled.connect(self._on_unit_toggled)
        h_unit.addWidget(self.rad_deg)
        h_unit.addWidget(self.rad_rad)
        h_unit.addStretch()
        lay.addWidget(unit_row)

        # Góc xiên (shear) — widget rời, chủ sở hữu tự gắn vào (mục Advanced).
        self.shear_row = None
        self.edit_shear = None
        if with_shear:
            # Một tầng QVBox bọc ngoài hàng ngang là CÓ CHỦ ĐÍCH: khung kiểm tra
            # tại chỗ chèn nhãn lỗi vào layout con của widget chứa ô nhập, và bỏ
            # qua widget mà chính nó đã mang QHBoxLayout (không có chỗ chèn) —
            # thiếu tầng này thì ô góc xiên mất hẳn nhãn lỗi dưới ô.
            self.shear_row = QWidget()
            v_shear = QVBoxLayout(self.shear_row)
            v_shear.setContentsMargins(0, 0, 0, 0)
            v_shear.setSpacing(2)
            h_shear = QHBoxLayout()
            h_shear.setContentsMargins(0, 0, 0, 0)
            h_shear.setSpacing(10)
            lbl_shear = QLabel(tr('dialog.lbl_angle_shear', LBL_ANGLE_SHEAR),
                               self.shear_row)
            h_shear.addWidget(lbl_shear)
            self.edit_shear = FormulaLineEdit(self.shear_row, scope="animation")
            self.edit_shear.setPlaceholderText(
                tr("formula.placeholder_num_or_formula", example="0, shear(t)..."))
            # 0.8.7: quy số hiển thị về đúng giá trị widget đang áp
            # (widget.set_shear_deg cũng gói (-90,90] + kẹp ±80 — giữ đồng bộ 1-1).
            self.edit_shear.editingFinished.connect(self._normalize_shear_display)
            # Nhãn gợi ý cho hộp Save Guard (ngoài QFormLayout nên không tự đọc được).
            self.edit_shear._field_label_text = lbl_shear.text()
            h_shear.addWidget(self.edit_shear)
            v_shear.addLayout(h_shear)

    def _normalize_shear_display(self):
        """0.8.7: góc xiên là SỐ thuần -> hiện đúng giá trị widget áp dụng,
        gọi cùng hàm gói góc `wrap_shear_deg` với widget.set_shear_deg nên số
        trong ô và hình nghiêng trên canvas KHÔNG BAO GIỜ cũng khớp nhau."""
        try:
            val = float(self.edit_shear.text().strip().replace(",", "."))
        except ValueError:
            return
        self.edit_shear.setText(format_number(wrap_shear_deg(val)))

    def _on_unit_toggled(self, checked: bool):
        """Chuyển đổi hiển thị giữa Độ và Radian (giữ nguyên nếu là công thức)."""
        to_deg = self.rad_deg.isChecked()
        if to_deg == (not self.angle_is_rad):
            return  # Không đổi
        text = self.edit_angle.text().strip()
        try:
            val = float(text)
            new_val = math.degrees(val) if to_deg else math.radians(val)
            self.edit_angle.setText(
                f"{new_val:.2f}" if not new_val.is_integer() else str(int(new_val)))
        except ValueError:
            pass  # công thức -> giữ nguyên
        self.angle_is_rad = not to_deg

    def set_allowed_variables(self, exported_vars, all_vars=None):
        self.edit_angle.set_allowed_variables(exported_vars, model_variables=all_vars)
        if self.edit_shear is not None:
            self.edit_shear.set_allowed_variables(exported_vars, model_variables=all_vars)

    def load(self, model: WidgetModel):
        """Nạp góc xoay (term hoặc số, model lưu radian) và góc xiên."""
        angleterm = model.get_string(ATTR_TERM_ANGLE, "")
        self._loaded_angle_rad = float(model.get_double(ATTR_ANGLE, 0.0))
        if angleterm:
            disp_expr, was_deg = unwrap_deg_angle_term(angleterm)
            self.rad_deg.blockSignals(True)
            self.rad_rad.blockSignals(True)
            self.rad_deg.setChecked(was_deg)
            self.rad_rad.setChecked(not was_deg)
            self.angle_is_rad = not was_deg
            self.rad_deg.blockSignals(False)
            self.rad_rad.blockSignals(False)
            self.edit_angle.setText(disp_expr)
        else:
            angle_rad = self._loaded_angle_rad
            if self.rad_deg.isChecked():
                angle_deg = math.degrees(angle_rad)
                self.edit_angle.setText(
                    f"{angle_deg:.1f}" if not angle_deg.is_integer() else str(int(angle_deg)))
            else:
                self.edit_angle.setText(f"{angle_rad:.3f}")
        self._loaded_angle_text = self.edit_angle.text().strip()
        self._loaded_angle_is_deg = self.rad_deg.isChecked()

        if self.edit_shear is not None:
            shearterm = model.get_string(ATTR_TERM_SHEAR_ANGLE, "")
            if shearterm:
                self.edit_shear.setText(shearterm)
            else:
                self.edit_shear.setText(str(model.get_double(ATTR_SHEAR_ANGLE, 0.0)))

    def save(self, model: WidgetModel):
        """Lưu góc (quy về radian) và góc xiên."""
        ta = self.edit_angle.text().strip()
        try:
            val = float(ta.replace(",", "."))
            if (ta == getattr(self, "_loaded_angle_text", None)
                    and self.rad_deg.isChecked() == getattr(self, "_loaded_angle_is_deg", None)
                    and hasattr(self, "_loaded_angle_rad")):
                model.put(ATTR_ANGLE, self._loaded_angle_rad)
            else:
                model.put(ATTR_ANGLE, math.radians(val) if self.rad_deg.isChecked() else val)
            model.remove(ATTR_TERM_ANGLE)
        except ValueError:
            if ta:
                model.put(
                    ATTR_TERM_ANGLE,
                    wrap_deg_angle_term(ta) if self.rad_deg.isChecked() else ta,
                )
            else:
                model.remove(ATTR_TERM_ANGLE)

        if self.edit_shear is None:
            return
        ts = self.edit_shear.text().strip()
        try:
            model.put(ATTR_SHEAR_ANGLE, float(ts))
            model.remove(ATTR_TERM_SHEAR_ANGLE)
        except ValueError:
            if ts:
                model.put(ATTR_TERM_SHEAR_ANGLE, ts)
            else:
                model.remove(ATTR_TERM_SHEAR_ANGLE)


class _LazyPointSheetDict(dict):
    """Dict tương thích ngược cho `ort.point_sheets`: chỉ dựng sẵn P1 lúc mở
    hộp thoại; P2/P3 tự động khởi tạo khi người dùng bấm chọn hoặc test truy cập."""

    def __init__(self, ort_sheet: "OrtSheet"):
        super().__init__()
        self._ort = ort_sheet

    def _known_names(self) -> tuple:
        return getattr(self._ort, "_point_names_tuple", ()) or ()

    def __contains__(self, key):
        return dict.__contains__(self, key) or key in self._known_names()

    def __len__(self):
        return len(self._known_names()) or dict.__len__(self)

    def __bool__(self):
        return bool(self._known_names()) or bool(dict.__len__(self))

    def __getitem__(self, key):
        if not dict.__contains__(self, key) and key in self._known_names():
            self._ort._ensure_point_sheet(key)
        return dict.__getitem__(self, key)

    def get(self, key, default=None):
        if not dict.__contains__(self, key) and key in self._known_names():
            self._ort._ensure_point_sheet(key)
        return dict.get(self, key, default)

    def _materialize_all(self):
        for p in self._known_names():
            if not dict.__contains__(self, p):
                self._ort._ensure_point_sheet(p)

    def values(self):
        self._materialize_all()
        return dict.values(self)

    def items(self):
        self._materialize_all()
        return dict.items(self)

    def keys(self):
        self._materialize_all()
        return dict.keys(self)

    def __iter__(self):
        self._materialize_all()
        return dict.__iter__(self)


class OrtSheet(PropertyDialogSheet):
    """
    Tab "Geometry" thống nhất:
    - Với hình hỗ trợ cả hai (Rect/Oval/Clock/Scale/Triangle/Polygon/Text/Image/Video):
      chuyển đổi rõ ràng giữa "Đa điểm (P1/P2)" (kiểu PAKMA, mặc định) và
      "1 điểm & Kích thước (Công thức)" (kiểu JPAKMA).
    - Với hình 2 điểm mút thuần túy (Bar/Line/Arrow/Spring/Circle/...): chỉ hiện
      trang Đa điểm (P1/P2) kèm sơ đồ chọn nhanh.
    - Với điều khiển UI / đồng hồ đo: chỉ hiện trang 1 điểm & Kích thước.
    """
    def __init__(self, owner=None, title: Optional[str] = None, parent=None,
                 with_rotation: bool = True, with_shear: bool = True,
                 points_only: bool = False):
        super().__init__(
            owner=owner,
            title=title or tr('dialog.tab_geometry', TAB_GEOMETRY),
            parent=parent)

        owner_widget = getattr(self.owner, "widget", None) if self.owner else None
        # Tự ẩn các điều khiển không hỗ trợ (Rotation / Shear / Width-Height) theo năng lực thật của widget.
        if owner_widget is not None:
            with_rotation = bool(with_rotation and getattr(owner_widget, "is_rotatable", False))
            with_shear = bool(with_shear and getattr(owner_widget, "supports_shear", False))
            self._can_resize = bool(getattr(owner_widget, "is_resizable", True))
        else:
            self._can_resize = True
        self._box_dim = None
        self._supports_points = bool(getattr(owner_widget, "supports_point_binding", False))
        self._is_fromto = bool(
            owner_widget is not None
            and hasattr(owner_widget, "p_from")
            and hasattr(owner_widget, "p_to")
        )
        self.is_points_only = bool(
            points_only
            or (owner_widget is not None
                and hasattr(owner_widget, "is_point_only_widget")
                and owner_widget.is_point_only_widget())
        )
        self._dual_mode = self._supports_points and not self.is_points_only
        self._initial_pos_source = POS_SOURCE_POINTS if self._supports_points else POS_SOURCE_LOCATION

        self._point_names_tuple = ()
        self._point_geom = None
        self._loaded_model = None
        self._contexts_bound = False
        self.point_sheets = _LazyPointSheetDict(self)
        self.polygon_points_sheet = None
        self.point_picker = None
        self._point_stack = None
        self._points_page = None
        self._location_page = None
        self._pos_source_row = None
        self._pos_source_group = None
        self.btn_source_points = None
        self.btn_source_location = None
        self.edit_x = None
        self.edit_y = None
        self.edit_w = None
        self.edit_h = None
        self.res_x = None
        self.res_y = None
        self.res_w = None
        self.res_h = None
        # Ô công thức riêng cho vật 2 điểm mút (Arrow/Spring/Vector/Bar/Line/Resistor/Circle)
        self.edit_start_x = None
        self.edit_start_y = None
        self.edit_end_x = None
        self.edit_end_y = None
        self.edit_length = None
        self.edit_end_angle = None
        self.res_start_x = None
        self.res_start_y = None
        self.res_end_x = None
        self.res_end_y = None
        self.res_length = None
        self.res_end_angle = None
        self.rb_fromto_cart = None
        self.rb_fromto_polar = None
        self.rb_fromto_deg = None
        self.rb_fromto_rad = None
        self._fromto_angle_is_rad = True
        self._fromto_cart_box = None
        self._fromto_polar_box = None
        self._anchor_buttons = {}
        self._custom_self_anchor = None
        self._anchor_panel = None
        self._anchor_grid = None
        self._anchor_box = None
        self._lbl_anchor = None
        self.chk_delta = None
        self.edit_x0 = None
        self.edit_y0 = None
        self._rel_row = None
        self.angles = None
        self.btn_advanced = None
        self._adv_panel = None
        self._poly_shape_box = None
        self.spin_poly_vertices = None
        self.btn_poly_edit_path = None
        self._poly_anchor_panel = None
        self._poly_anchor_combo = None
        self._poly_anchor_picker = None
        self._poly_formula_row = None
        self.btn_poly_formula_shape = None
        self.btn_poly_formula_vertices = None
        self._poly_shape_box_loc = None
        self._poly_formula_vertices_panel = None
        self._poly_formula_mode = POLY_FORMULA_SHAPE

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        self._pos_source_stack = QStackedWidget(self)
        if self._supports_points:
            self._points_page = self._build_points_page(owner_widget)
            self._pos_source_stack.addWidget(self._points_page)

        # Thanh thuộc tính hình dạng Polygon (Số đỉnh / Khép kín / Sửa trên canvas)
        # luôn nằm ở đầu tab Geometry để dùng được ở cả 2 chế độ Points & 1 point & Size.
        if self.polygon_points_sheet is not None:
            self._poly_shape_box = self._build_polygon_shape_bar(owner_widget)
            layout.addWidget(self._poly_shape_box)
            self.polygon_points_sheet.chk_closed.toggled.connect(self._on_poly_closed_toggled)

        # Thanh chuyển chế độ nguồn điều khiển duy nhất (chỉ hiện với widget hỗ trợ cả 2)
        self._lbl_coordsys_badge = QLabel("", self)
        self._lbl_coordsys_badge.setObjectName("coordsysBadge")
        self._lbl_coordsys_badge.setVisible(False)
        if self._dual_mode:
            self._pos_source_row = self._build_pos_source_row(self, owner_widget)
            layout.addWidget(self._pos_source_row)
        else:
            layout.addWidget(self._lbl_coordsys_badge, 0, Qt.AlignmentFlag.AlignRight)

        if not self.is_points_only:
            if self._is_fromto:
                self._location_page = self._build_fromto_formula_page(owner_widget)
            else:
                self._location_page = self._build_location_page(owner_widget)
            self._pos_source_stack.addWidget(self._location_page)

        layout.addWidget(self._pos_source_stack)

        self._lbl_cross_coordsys_hint = QLabel("", self)
        self._lbl_cross_coordsys_hint.setObjectName("pointPolyDesc")
        self._lbl_cross_coordsys_hint.setWordWrap(True)
        self._lbl_cross_coordsys_hint.setVisible(False)
        layout.addWidget(self._lbl_cross_coordsys_hint)

        # Khung Góc xoay + mục "Advanced" thu gọn (chỉ dành cho widget khối, không áp cho 2 điểm mút)
        if not self.is_points_only and not self._is_fromto:
            if with_rotation:
                box_rot = self.create_sub_panel(tr('dialog.grp_rotation', GRP_ROTATION))
                v_rot = QVBoxLayout(box_rot)
                v_rot.setContentsMargins(12, 16, 12, 12)
                self.angles = AngleControls(box_rot, with_shear=with_shear)
                v_rot.addWidget(self.angles)
                layout.addWidget(box_rot)

            self._adv_panel = QWidget(self)
            _adv_v = QVBoxLayout(self._adv_panel)
            _adv_v.setContentsMargins(0, 0, 0, 0)
            _adv_v.setSpacing(8)
            _adv_v.addWidget(self._rel_row)
            if self.angles is not None and self.angles.shear_row is not None:
                _adv_v.addWidget(self.angles.shear_row)
            adv_tip = QLabel(tr(
                "dialog.advanced_tip",
                "Relative position (Δ) and shear angle — rarely needed, hidden by default."),
                self._adv_panel)
            adv_tip.setWordWrap(True)
            adv_tip.setMinimumWidth(0)
            adv_tip.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Minimum)
            _adv_v.addWidget(adv_tip)

            self.btn_advanced = QToolButton(self)
            self.btn_advanced.setCheckable(True)
            self.btn_advanced.setChecked(False)
            self.btn_advanced.setArrowType(Qt.ArrowType.RightArrow)
            self.btn_advanced.setToolButtonStyle(
                Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            self.btn_advanced.setText(tr('dialog.grp_advanced', GRP_ADVANCED))
            self.btn_advanced.setAutoRaise(True)
            self.btn_advanced.clicked.connect(self._on_advanced_toggled)

            layout.addWidget(self.btn_advanced)
            self._adv_panel.setVisible(False)
            layout.addWidget(self._adv_panel)

            # Đăng ký các ô nhập liệu vào PropertyDialogSheet để hỗ trợ Input Assistant & Save Guard
            self.register_input_target(self.edit_x)
            self.register_input_target(self.edit_y)
            if self._can_resize:
                self.register_input_target(self.edit_w)
                self.register_input_target(self.edit_h)
            if self.angles is not None:
                self.register_input_target(self.angles.edit_angle)
                if self.angles.edit_shear is not None:
                    self.register_input_target(self.angles.edit_shear)

            self.edit_x.validation_changed.connect(self._live_preview_location)
            self.edit_y.validation_changed.connect(self._live_preview_location)
            self.edit_w.validation_changed.connect(self._live_preview_size)
            self.edit_h.validation_changed.connect(self._live_preview_size)
            if self.angles is not None:
                self.angles.edit_angle.validation_changed.connect(self._live_preview_angle)
                self.angles.rad_deg.toggled.connect(self._live_preview_angle)
                if self.angles.edit_shear is not None:
                    self.angles.edit_shear.validation_changed.connect(self._live_preview_shear)

            self.edit_x.set_result_label(self.res_x)
            self.edit_y.set_result_label(self.res_y)
            self.edit_w.set_result_label(self.res_w)
            self.edit_h.set_result_label(self.res_h)
        elif self._is_fromto and not self.is_points_only:
            for ed, res in (
                (self.edit_start_x, self.res_start_x),
                (self.edit_start_y, self.res_start_y),
                (self.edit_end_x, self.res_end_x),
                (self.edit_end_y, self.res_end_y),
                (self.edit_length, self.res_length),
                (self.edit_end_angle, self.res_end_angle),
            ):
                self.register_input_target(ed)
                ed.set_result_label(res)
                ed.validation_changed.connect(self._live_preview_fromto)

        layout.addStretch(1)
        self._update_stack_policies()

    def _build_pos_source_row(self, parent, owner_widget) -> QWidget:
        """Hàng chọn nguồn điều khiển hình học ở đầu tab Geometry."""
        row = QWidget(parent)
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 2)
        lay.setSpacing(6)

        lbl = QLabel(tr("dialog.pos_source_label", LBL_POS_SOURCE), row)
        lbl.setObjectName("geometryModeLabel")
        lay.addWidget(lbl)

        kind = getattr(owner_widget, "point_geometry_kind", "bbox") if owner_widget else "bbox"
        pts = tuple(getattr(owner_widget, "point_names", ("P1", "P2")) or ("P1", "P2"))
        if kind == "poly":
            pts_label = tr("dialog.pos_source_points_poly", LBL_POS_SOURCE_POINTS_POLY)
        elif len(pts) == 1:
            pts_label = tr("dialog.pos_source_point_single", LBL_POS_SOURCE_POINT_SINGLE)
        elif len(pts) == 3:
            pts_label = tr("dialog.pos_source_points_tri", LBL_POS_SOURCE_POINTS_TRI)
        else:
            pts_label = tr("dialog.pos_source_points", LBL_POS_SOURCE_POINTS)

        self._pos_source_group = QButtonGroup(self)
        self.btn_source_points = self._mode_button(pts_label, row)
        self.btn_source_location = self._mode_button(
            tr("dialog.pos_source_location", LBL_POS_SOURCE_LOCATION), row)
        self._pos_source_group.addButton(self.btn_source_points)
        self._pos_source_group.addButton(self.btn_source_location)
        self.btn_source_points.setChecked(True)
        self.btn_source_points.clicked.connect(
            lambda: self.set_pos_source(POS_SOURCE_POINTS))
        self.btn_source_location.clicked.connect(
            lambda: self.set_pos_source(POS_SOURCE_LOCATION))
        lay.addWidget(self.btn_source_points)
        lay.addWidget(self.btn_source_location)
        lay.addStretch(1)
        if getattr(self, "_lbl_coordsys_badge", None) is not None:
            lay.addWidget(self._lbl_coordsys_badge)
        return row

    def _picker_shape_kind(self, owner_widget) -> str:
        if owner_widget is None:
            return "bbox"
        cls_name = owner_widget.__class__.__name__.lower()
        if "circle" in cls_name:
            return "circle"
        if "oval" in cls_name:
            return "oval"
        return getattr(owner_widget, "point_geometry_kind", "bbox")

    def _build_points_page(self, owner_widget) -> QWidget:
        """Trang Đa điểm (P1/P2/P3 hoặc bảng Points của Polygon)."""
        page = QWidget(self._pos_source_stack)
        lay = QHBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        kind = getattr(owner_widget, "point_geometry_kind", "bbox") if owner_widget else "bbox"
        if kind == "poly":
            from gui.dlg.polygon_points_sheet import PolygonPointsSheet
            self.polygon_points_sheet = PolygonPointsSheet(
                owner=self.owner, parent=page, show_closed_checkbox=False,
            )
            lay.addWidget(self.polygon_points_sheet, 1)
            return page

        pts = tuple(getattr(owner_widget, "point_names", ("P1", "P2")) or ("P1", "P2"))
        geom = owner_widget.point_adapter() if (owner_widget is not None and hasattr(owner_widget, "point_adapter")) else None
        self._point_names_tuple = pts
        self._point_geom = geom

        self._point_stack = QStackedWidget(page)
        # Chỉ dựng trước điểm đầu tiên (P1) khi mở dialog để giảm 50-65% số widget
        # cần polish; P2/P3 khởi tạo tức thì khi bấm trên sơ đồ hoặc truy cập.
        if pts:
            self._ensure_point_sheet(pts[0])
        lay.addWidget(self._point_stack, 1)

        if len(pts) > 1:
            picker_box = QWidget(page)
            pv = QVBoxLayout(picker_box)
            pv.setContentsMargins(0, 4, 0, 0)
            pv.setSpacing(4)
            lbl_pick = QLabel(tr("dialog.select_point", LBL_SELECT_POINT), picker_box)
            lbl_pick.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            lbl_pick.setObjectName("geometryModeLabel")
            self.point_picker = PointPickerWidget(
                points=pts,
                shape_kind=self._picker_shape_kind(owner_widget),
                parent=picker_box,
            )
            self.point_picker.point_selected.connect(self.select_point)
            pv.addWidget(lbl_pick)
            pv.addWidget(self.point_picker, 0, Qt.AlignmentFlag.AlignHCenter)
            pv.addStretch(1)
            lay.addWidget(picker_box, 0, Qt.AlignmentFlag.AlignTop)

        return page

    def _build_polygon_shape_bar(self, owner_widget) -> QGroupBox:
        """Khung gọn phía trên cùng cho Polygon: Số đỉnh, Đa giác khép kín và nút sửa đỉnh trên canvas."""
        from util.constants import POLYGON_MIN_POINTS, POLYGON_MAX_POINTS
        from gui.dlg.dialog_scroll_fit import fit_fixed_width

        box = self.create_sub_panel(tr("sheets.polygon_shape_group", "Polygon"))
        row = QHBoxLayout(box)
        row.setContentsMargins(10, 8, 10, 6)
        row.setSpacing(10)

        lbl_v = QLabel(tr("sheets.polygon_vertices", "Vertices:"), box)
        self.spin_poly_vertices = QSpinBox(box)
        self.spin_poly_vertices.setRange(POLYGON_MIN_POINTS, POLYGON_MAX_POINTS)
        self.spin_poly_vertices.setValue(POLYGON_MIN_POINTS)
        fit_fixed_width(self.spin_poly_vertices, 58)
        self.spin_poly_vertices.valueChanged.connect(self._on_poly_vertices_changed)
        row.addWidget(lbl_v)
        row.addWidget(self.spin_poly_vertices)

        # Dùng chung trực tiếp chk_closed của PolygonPointsSheet để giữ tương thích 100% API/test.
        chk = self.polygon_points_sheet.chk_closed
        chk.setParent(box)
        row.addWidget(chk)

        row.addStretch(1)

        self.btn_poly_edit_path = QPushButton(
            tr("menu.edit_path", "Edit path"), box
        )
        self.btn_poly_edit_path.setToolTip(
            tr("sheets.polygon_edit_on_canvas", "Edit vertices on canvas")
        )
        self.btn_poly_edit_path.clicked.connect(self._on_poly_edit_on_canvas)
        row.addWidget(self.btn_poly_edit_path)
        return box

    def _on_poly_vertices_changed(self, value: int):
        if getattr(self, "_loading_sheet", False) or self.polygon_points_sheet is None:
            return
        cur_n = len(self.polygon_points_sheet._rows)
        if value == cur_n:
            return
        if not self.polygon_points_sheet.change_vertex_count(value, preview=False):
            self.spin_poly_vertices.blockSignals(True)
            self.spin_poly_vertices.setValue(cur_n)
            self.spin_poly_vertices.blockSignals(False)
            QMessageBox.information(
                self,
                tr("dialog.polygon_points_title", "Vertex count"),
                tr("dialog.polygon_points_keep_shape",
                   "Cannot reduce the number of vertices without changing the shape: "
                   "only vertices lying on a straight edge can be removed. Use "
                   "\"Edit path\" to drag or insert vertices."),
            )
            return
        pts = (
            self.polygon_points_sheet._pending_scene_points
            or self.polygon_points_sheet._base_scene_points()
        )
        closed = self.polygon_points_sheet.chk_closed.isChecked()
        if self._poly_anchor_combo is not None:
            self._sync_poly_anchor_choices(pts, closed=closed, preferred=self._selected_anchor())
        if self._poly_formula_vertices_panel is not None:
            self._poly_formula_vertices_panel.sync_vertex_count(pts, closed=closed)
        self._sync_live_preview_for_active_mode()

    def _on_poly_closed_toggled(self, checked: bool):
        if self._poly_anchor_picker is not None:
            self._poly_anchor_picker.set_closed(checked)
        if self._poly_formula_vertices_panel is not None:
            self._poly_formula_vertices_panel.set_closed(checked)

    def _on_poly_edit_on_canvas(self):
        widget = self._resolve_owner_widget()
        owner = self.get_owner()
        if owner is not None and hasattr(owner, "_on_ok"):
            owner._on_ok()
            if hasattr(owner, "result") and owner.result() != owner.DialogCode.Accepted:
                return
        if widget is not None and hasattr(widget, "begin_vertex_edit"):
            widget.setSelected(True)
            widget.begin_vertex_edit()

    def _build_fromto_formula_page(self, owner_widget) -> QWidget:
        """Trang Công thức chuyên biệt cho vật 2 điểm mút (Spring, Arrow, Vector, Bar, Line, Resistor, Circle)."""
        page = QWidget(self._pos_source_stack)
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)

        is_circle = bool(owner_widget is not None and "circle" in owner_widget.__class__.__name__.lower())

        # 1. Khung Điểm đầu P1 (hoặc Tâm P1 cho Circle)
        p1_title = (
            tr("dialog.fromto_p1_circle", "Center (P1)")
            if is_circle
            else tr("dialog.fromto_p1_start", "Start point (P1)")
        )
        box_p1 = self.create_sub_panel(p1_title)
        g1 = QGridLayout(box_p1)
        g1.setContentsMargins(12, 16, 12, 12)
        g1.setHorizontalSpacing(10)
        g1.setVerticalSpacing(2)

        lbl_x1 = QLabel(tr("dialog.coord_x", LBL_COORD_X), box_p1)
        self.edit_start_x = FormulaLineEdit(box_p1, scope="animation")
        self.edit_start_x.setPlaceholderText(
            tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Ball>.centerx"))
        self.res_start_x = QLabel("", box_p1)
        self.res_start_x.setObjectName("formulaResultLabel")
        g1.addWidget(lbl_x1, 0, 0)
        g1.addWidget(self.edit_start_x, 0, 1)
        g1.addWidget(self.res_start_x, 0, 2)

        lbl_y1 = QLabel(tr("dialog.coord_y", LBL_COORD_Y), box_p1)
        self.edit_start_y = FormulaLineEdit(box_p1, scope="animation")
        self.edit_start_y.setPlaceholderText(
            tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Ball>.centery"))
        self.res_start_y = QLabel("", box_p1)
        self.res_start_y.setObjectName("formulaResultLabel")
        g1.addWidget(lbl_y1, 1, 0)
        g1.addWidget(self.edit_start_y, 1, 1)
        g1.addWidget(self.res_start_y, 1, 2)
        g1.setColumnStretch(1, 1)
        v.addWidget(box_p1)

        # 2. Khung Điểm cuối P2 (hoặc Chu vi / Bán kính P2 cho Circle): chọn Cartesian hoặc Polar
        p2_title = (
            tr("dialog.fromto_p2_circle", "Perimeter / Radius (P2)")
            if is_circle
            else tr("dialog.fromto_p2_end", "End point (P2)")
        )
        box_p2 = self.create_sub_panel(p2_title)
        v2 = QVBoxLayout(box_p2)
        v2.setContentsMargins(12, 16, 12, 12)
        v2.setSpacing(8)

        mode_row = QHBoxLayout()
        mode_row.setContentsMargins(0, 0, 0, 0)
        mode_row.setSpacing(16)
        self.rb_fromto_cart = QRadioButton(tr("dialog.cartesian_coords", LBL_CARTESIAN_COORDS), box_p2)
        self.rb_fromto_polar = QRadioButton(tr("dialog.polar_coords", LBL_POLAR_COORDS), box_p2)
        self.rb_fromto_cart.setChecked(True)
        self._fromto_coord_group = QButtonGroup(box_p2)
        self._fromto_coord_group.addButton(self.rb_fromto_cart, 0)
        self._fromto_coord_group.addButton(self.rb_fromto_polar, 1)
        mode_row.addWidget(self.rb_fromto_cart)
        mode_row.addWidget(self.rb_fromto_polar)
        mode_row.addStretch(1)
        v2.addLayout(mode_row)

        # 2a. Descartes (X2, Y2)
        self._fromto_cart_box = QWidget(box_p2)
        gc = QGridLayout(self._fromto_cart_box)
        gc.setContentsMargins(0, 2, 0, 0)
        gc.setHorizontalSpacing(10)
        gc.setVerticalSpacing(2)
        lbl_x2 = QLabel(tr("dialog.coord_x", LBL_COORD_X), self._fromto_cart_box)
        self.edit_end_x = FormulaLineEdit(self._fromto_cart_box, scope="animation")
        self.edit_end_x.setPlaceholderText(
            tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Target>.centerx"))
        self.res_end_x = QLabel("", self._fromto_cart_box)
        self.res_end_x.setObjectName("formulaResultLabel")
        gc.addWidget(lbl_x2, 0, 0)
        gc.addWidget(self.edit_end_x, 0, 1)
        gc.addWidget(self.res_end_x, 0, 2)

        lbl_y2 = QLabel(tr("dialog.coord_y", LBL_COORD_Y), self._fromto_cart_box)
        self.edit_end_y = FormulaLineEdit(self._fromto_cart_box, scope="animation")
        self.edit_end_y.setPlaceholderText(
            tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Target>.top"))
        self.res_end_y = QLabel("", self._fromto_cart_box)
        self.res_end_y.setObjectName("formulaResultLabel")
        gc.addWidget(lbl_y2, 1, 0)
        gc.addWidget(self.edit_end_y, 1, 1)
        gc.addWidget(self.res_end_y, 1, 2)
        gc.setColumnStretch(1, 1)
        v2.addWidget(self._fromto_cart_box)

        # 2b. Cực (Length / Radius & Angle)
        self._fromto_polar_box = QWidget(box_p2)
        gp = QGridLayout(self._fromto_polar_box)
        gp.setContentsMargins(0, 2, 0, 0)
        gp.setHorizontalSpacing(10)
        gp.setVerticalSpacing(2)
        len_lbl_txt = (
            tr("dialog.circle_radius_lbl", "Radius:")
            if is_circle
            else tr("dialog.lbl_length", LBL_LENGTH)
        )
        lbl_len = QLabel(len_lbl_txt, self._fromto_polar_box)
        self.edit_length = FormulaLineEdit(self._fromto_polar_box, scope="animation")
        self.edit_length.setPlaceholderText(
            tr("sheets.ph_length", "Length or expression (e.g. 100, sqrt(vx^2+vy^2)...)"))
        self.res_length = QLabel("", self._fromto_polar_box)
        self.res_length.setObjectName("formulaResultLabel")
        gp.addWidget(lbl_len, 0, 0)
        gp.addWidget(self.edit_length, 0, 1)
        gp.addWidget(self.res_length, 0, 2)

        lbl_ang = QLabel(tr("dialog.lbl_angle_rot", LBL_ANGLE_ROT), self._fromto_polar_box)
        self.edit_end_angle = FormulaLineEdit(self._fromto_polar_box, scope="animation")
        self.edit_end_angle.setPlaceholderText(
            tr("formula.placeholder_num_or_formula", example="0, atan2(vy, vx)..."))
        install_angle_wrap(self.edit_end_angle, lambda: self.rb_fromto_deg.isChecked())
        self.res_end_angle = QLabel("", self._fromto_polar_box)
        self.res_end_angle.setObjectName("formulaResultLabel")
        gp.addWidget(lbl_ang, 1, 0)
        gp.addWidget(self.edit_end_angle, 1, 1)
        gp.addWidget(self.res_end_angle, 1, 2)

        unit_row = QWidget(self._fromto_polar_box)
        hu = QHBoxLayout(unit_row)
        hu.setContentsMargins(0, 0, 0, 0)
        hu.setSpacing(14)
        hu.addWidget(QLabel(tr("dialog.grp_scale_unit", LBL_SCALE_UNIT), unit_row))
        self.rb_fromto_rad = QRadioButton(tr("dialog.radians", LBL_RADIANS), unit_row)
        self.rb_fromto_deg = QRadioButton(tr("dialog.degrees", LBL_DEGREES), unit_row)
        self.rb_fromto_rad.setChecked(True)
        self._fromto_unit_group = QButtonGroup(unit_row)
        self._fromto_unit_group.addButton(self.rb_fromto_rad, 0)
        self._fromto_unit_group.addButton(self.rb_fromto_deg, 1)
        hu.addWidget(self.rb_fromto_rad)
        hu.addWidget(self.rb_fromto_deg)
        hu.addStretch(1)
        gp.addWidget(unit_row, 2, 0, 1, 3)
        gp.setColumnStretch(1, 1)
        v2.addWidget(self._fromto_polar_box)
        self._fromto_polar_box.setVisible(False)

        self.rb_fromto_cart.toggled.connect(self._on_fromto_coord_toggled)
        self.rb_fromto_rad.toggled.connect(self._on_fromto_unit_toggled)
        v.addWidget(box_p2)
        return page

    def _on_fromto_coord_toggled(self, *_args):
        if self._fromto_cart_box is None or self._fromto_polar_box is None:
            return
        is_cart = self.rb_fromto_cart.isChecked()
        self._fromto_cart_box.setVisible(is_cart)
        self._fromto_polar_box.setVisible(not is_cart)
        self._live_preview_fromto()

    def _on_fromto_unit_toggled(self, *_args):
        if self.edit_end_angle is None or self.rb_fromto_rad is None:
            return
        to_rad = self.rb_fromto_rad.isChecked()
        if to_rad == self._fromto_angle_is_rad:
            return
        text = self.edit_end_angle.text().strip().replace(",", ".")
        try:
            val = float(text)
            converted = math.radians(val) if to_rad else math.degrees(val)
            self.edit_end_angle.setText(self._fmt(converted))
        except ValueError:
            pass
        self._fromto_angle_is_rad = to_rad

    def _live_preview_fromto(self, *args, force: bool = False):
        """Xem trước sống vị trí 2 đầu mút khi gõ công thức trên trang Formula 2 điểm."""
        if getattr(self, "_loading_sheet", False):
            return
        if not self._is_fromto or self.current_pos_source() != POS_SOURCE_LOCATION:
            return
        st = getattr(self, "_loaded_fromto_state", None)
        if st is not None and not force:
            if (self.edit_start_x.text().strip() == st.get("x1")
                    and self.edit_start_y.text().strip() == st.get("y1")
                    and self.edit_end_x.text().strip() == st.get("x2")
                    and self.edit_end_y.text().strip() == st.get("y2")
                    and self.edit_length.text().strip() == st.get("len")
                    and self.edit_end_angle.text().strip() == st.get("ang")
                    and self.rb_fromto_polar.isChecked() == st.get("polar")):
                return
        widget = self._resolve_owner_widget()
        if widget is None or not hasattr(widget, "_endpoint_targets_scene") or not hasattr(widget, "set_endpoints"):
            return
        frame = self.active_coord_frame()
        is_polar = bool(self.rb_fromto_polar.isChecked())
        x1 = widget._finite_term_value(self.edit_start_x.text(), {}, True, receiver_frame=frame)
        y1 = widget._finite_term_value(self.edit_start_y.text(), {}, False, receiver_frame=frame)
        x2 = y2 = length = angle = None
        if is_polar:
            length = widget._finite_term_value(self.edit_length.text(), {}, True, receiver_frame=frame)
            ang_txt = self.edit_end_angle.text().strip()
            if ang_txt:
                if self.rb_fromto_deg.isChecked():
                    try:
                        angle = math.radians(float(ang_txt.replace(",", ".")))
                    except ValueError:
                        angle = widget._finite_term_value(f"({ang_txt})*pi/180", {}, False, receiver_frame=frame)
                else:
                    angle = widget._finite_term_value(ang_txt, {}, False, receiver_frame=frame)
        else:
            x2 = widget._finite_term_value(self.edit_end_x.text(), {}, True, receiver_frame=frame)
            y2 = widget._finite_term_value(self.edit_end_y.text(), {}, False, receiver_frame=frame)
        pts = widget._endpoint_targets_scene(
            x1, y1, x2, y2, length=length, angle=angle,
            polar=is_polar, coord_frame=frame,
        )
        self._update_cross_coordsys_hint()
        if pts is None:
            return
        widget._preview_no_model_write = True
        try:
            widget.set_endpoints(pts[0], pts[1], commit_model=False)
        finally:
            widget._preview_no_model_write = False
        if widget.scene():
            widget.scene().update()

    def _build_location_page(self, owner_widget) -> QWidget:
        """Trang 1 điểm & Kích thước (Position + Anchor + Size) và chế độ Đỉnh (Polygon)."""
        page = QWidget(self._pos_source_stack)
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8 if self.polygon_points_sheet is not None else 12)

        is_poly = self.polygon_points_sheet is not None
        if is_poly:
            from gui.dlg.polygon_formula_vertices_panel import PolygonFormulaVerticesPanel
            self._poly_formula_row = QWidget(page)
            pf_lay = QHBoxLayout(self._poly_formula_row)
            pf_lay.setContentsMargins(0, 0, 0, 0)
            pf_lay.setSpacing(6)
            lbl_pf = QLabel(tr("sheets.polygon_formula_mode_lbl", "Formula mode:"), self._poly_formula_row)
            lbl_pf.setObjectName("geometryModeLabel")
            pf_lay.addWidget(lbl_pf)
            self._poly_formula_group = QButtonGroup(self._poly_formula_row)
            self.btn_poly_formula_shape = self._mode_button(
                tr("sheets.polygon_formula_shape", "Whole shape (Anchor + Size)"),
                self._poly_formula_row,
            )
            self.btn_poly_formula_vertices = self._mode_button(
                tr("sheets.polygon_formula_vertices", "Vertices (P1..PN)"),
                self._poly_formula_row,
            )
            self._poly_formula_group.addButton(self.btn_poly_formula_shape)
            self._poly_formula_group.addButton(self.btn_poly_formula_vertices)
            self.btn_poly_formula_shape.setChecked(True)
            self.btn_poly_formula_shape.clicked.connect(
                lambda: self.set_poly_formula_mode(POLY_FORMULA_SHAPE)
            )
            self.btn_poly_formula_vertices.clicked.connect(
                lambda: self.set_poly_formula_mode(POLY_FORMULA_VERTICES)
            )
            pf_lay.addWidget(self.btn_poly_formula_shape)
            pf_lay.addWidget(self.btn_poly_formula_vertices)
            pf_lay.addStretch(1)
            v.addWidget(self._poly_formula_row)

        # 1. Khung Vị trí (Position: X, Y + neo 3x3 hoặc Anchor đa giác)
        # Tách lưới X/Y vào widget con căn giữa dọc cạnh Anchor để chiều cao
        # của lưới Anchor không kéo giãn khoảng cách giữa hàng X và hàng Y.
        box_loc = self.create_sub_panel(tr('dialog.grp_position', GRP_POSITION))
        self._poly_shape_box_loc = box_loc
        loc_row = QHBoxLayout(box_loc)
        loc_row.setContentsMargins(12, 16, 12, 12)
        loc_row.setSpacing(12)

        xy_wrap = QWidget(box_loc)
        xy_wrap.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        grid_loc = QGridLayout(xy_wrap)
        grid_loc.setContentsMargins(0, 0, 0, 0)
        grid_loc.setHorizontalSpacing(10)
        grid_loc.setVerticalSpacing(1)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), xy_wrap)
        self.edit_x = FormulaLineEdit(xy_wrap, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="100, x(t)..."))
        self.res_x = QLabel("", xy_wrap)
        self.res_x.setObjectName("formulaResultLabel")
        grid_loc.addWidget(lbl_x, 0, 0)
        grid_loc.addWidget(self.edit_x, 0, 1)
        grid_loc.addWidget(self.res_x, 0, 2)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), xy_wrap)
        self.edit_y = FormulaLineEdit(xy_wrap, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="150, y(t)..."))
        self.res_y = QLabel("", xy_wrap)
        self.res_y.setObjectName("formulaResultLabel")
        grid_loc.addWidget(lbl_y, 1, 0)
        grid_loc.addWidget(self.edit_y, 1, 1)
        grid_loc.addWidget(self.res_y, 1, 2)
        grid_loc.setColumnStretch(1, 1)

        loc_row.addWidget(xy_wrap, 1, Qt.AlignmentFlag.AlignTop)

        # --- Self-anchor picker: lưới 3x3 chọn điểm đại diện cho X/Y ---
        self._anchor_panel = QWidget(box_loc)
        self._anchor_grid = QGridLayout(self._anchor_panel)
        self._anchor_grid.setContentsMargins(0, 0, 0, 0)
        self._anchor_grid.setHorizontalSpacing(2)
        self._anchor_grid.setVerticalSpacing(2)
        self._rebuild_anchor_buttons(self._default_anchor_layout())
        self._lbl_anchor = QLabel(tr('dialog.anchor', LBL_ANCHOR))
        self._lbl_anchor.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self._anchor_box = QWidget(box_loc)
        _abox = QVBoxLayout(self._anchor_box)
        _abox.setContentsMargins(0, 0, 0, 0)
        _abox.setSpacing(3)
        if is_poly:
            from gui.dlg.polygon_vertex_picker import PolygonVertexPicker
            self._anchor_panel.setVisible(False)
            ahdr = QHBoxLayout()
            ahdr.setContentsMargins(0, 0, 0, 0)
            ahdr.setSpacing(4)
            self._lbl_anchor.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            self._poly_anchor_combo = QComboBox(self._anchor_box)
            self._poly_anchor_combo.setMinimumWidth(68)
            self._poly_anchor_combo.currentIndexChanged.connect(self._on_poly_anchor_combo_changed)
            ahdr.addWidget(self._lbl_anchor)
            ahdr.addWidget(self._poly_anchor_combo, 1)
            _abox.addLayout(ahdr)
            self._poly_anchor_picker = PolygonVertexPicker(
                self._anchor_box,
                include_center=True,
                show_expand_button=True,
                show_footer_tip=False,
                show_all_labels=False,
                width=POLY_ANCHOR_PICKER_WIDTH,
                height=POLY_ANCHOR_PICKER_HEIGHT,
            )
            self._poly_anchor_picker.anchor_selected.connect(self._on_poly_anchor_picker_selected)
            _abox.addWidget(self._poly_anchor_picker, 0, Qt.AlignmentFlag.AlignHCenter)
        else:
            _abox.addWidget(self._lbl_anchor)
            _abox.addWidget(self._anchor_panel, 0, Qt.AlignmentFlag.AlignHCenter)
        loc_row.addWidget(self._anchor_box, 0, Qt.AlignmentFlag.AlignTop)

        # --- Chế độ Delta (vị trí tương đối) ---
        self.chk_delta = QCheckBox(tr("dialog.pos_relative", "Vị trí tương đối (Δ)"), box_loc)
        self.chk_delta.setToolTip(tr(
            "dialog.pos_relative_tip",
            "Bật: công thức X/Y là độ dời so với gốc X₀/Y₀, "
            "vật không còn nhảy khỏi vị trí thiết kế khi bắt đầu chạy."))
        self.chk_delta.toggled.connect(self._on_delta_toggled)

        self.edit_x0 = QLineEdit(box_loc)
        self.edit_y0 = QLineEdit(box_loc)
        for _edit0 in (self.edit_x0, self.edit_y0):
            _edit0.setFixedWidth(72)
            _edit0.setValidator(make_number_validator(_edit0, "float"))
            _edit0.setEnabled(False)
            _edit0.setPlaceholderText("0")
            _edit0.textEdited.connect(self._live_preview_location)

        self._rel_row = QWidget(self)
        _rel_layout = QHBoxLayout(self._rel_row)
        _rel_layout.setContentsMargins(0, 0, 0, 0)
        _rel_layout.setSpacing(6)
        _rel_layout.addWidget(self.chk_delta)
        _rel_layout.addWidget(QLabel("X₀", self._rel_row))
        _rel_layout.addWidget(self.edit_x0)
        _rel_layout.addWidget(QLabel("Y₀", self._rel_row))
        _rel_layout.addWidget(self.edit_y0)
        _rel_layout.addStretch()

        v.addWidget(box_loc)

        # 2. Khung Kích thước (Size: Width, Height)
        box_dim = self.create_sub_panel(tr('dialog.size', LBL_SIZE))
        self._box_dim = box_dim
        grid_dim = QGridLayout(box_dim)
        grid_dim.setContentsMargins(12, 16, 12, 12)
        grid_dim.setHorizontalSpacing(10)
        grid_dim.setVerticalSpacing(1)

        lbl_w = QLabel(tr('dialog.width', LBL_WIDTH), box_dim)
        self.edit_w = FormulaLineEdit(box_dim, scope="animation")
        self.edit_w.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="60, w(t)..."))
        self.res_w = QLabel("", box_dim)
        self.res_w.setObjectName("formulaResultLabel")
        grid_dim.addWidget(lbl_w, 0, 0)
        grid_dim.addWidget(self.edit_w, 0, 1)
        grid_dim.addWidget(self.res_w, 0, 2)

        lbl_h = QLabel(tr('dialog.height', LBL_HEIGHT), box_dim)
        self.edit_h = FormulaLineEdit(box_dim, scope="animation")
        self.edit_h.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="40, h(t)..."))
        self.res_h = QLabel("", box_dim)
        self.res_h.setObjectName("formulaResultLabel")
        grid_dim.addWidget(lbl_h, 1, 0)
        grid_dim.addWidget(self.edit_h, 1, 1)
        grid_dim.addWidget(self.res_h, 1, 2)
        grid_dim.setColumnStretch(1, 1)

        # Dong bo be rong cot nhan ben trai giua Position (X/Y) va Size (Width/Height)
        # de cac o nhap thang hang doc nhu thuoc ke.
        lbl_col_w = max(
            lbl_x.sizeHint().width(),
            lbl_y.sizeHint().width(),
            lbl_w.sizeHint().width(),
            lbl_h.sizeHint().width(),
        )
        for _lbl in (lbl_x, lbl_y, lbl_w, lbl_h):
            _lbl.setMinimumWidth(lbl_col_w)

        if not self._can_resize:
            box_dim.setVisible(False)
            self.edit_w.setEnabled(False)
            self.edit_h.setEnabled(False)

        v.addWidget(box_dim)

        if is_poly:
            self._poly_formula_vertices_panel = PolygonFormulaVerticesPanel(self, page)
            self._poly_formula_vertices_panel.setVisible(False)
            self._poly_formula_vertices_panel.setEnabled(False)
            v.addWidget(self._poly_formula_vertices_panel)

        return page

    # ---------------------------------------- nguồn điều khiển (points | location)
    def current_pos_source(self) -> str:
        """Nguồn hình học đang hiển thị: 'points' hoặc 'location'."""
        if self.is_points_only:
            return POS_SOURCE_POINTS
        if not self._dual_mode:
            return POS_SOURCE_LOCATION
        if self.btn_source_points is not None and self.btn_source_points.isChecked():
            return POS_SOURCE_POINTS
        return POS_SOURCE_LOCATION

    def current_poly_formula_mode(self) -> str:
        if self.polygon_points_sheet is None:
            return POLY_FORMULA_SHAPE
        if (self.btn_poly_formula_vertices is not None
                and self.btn_poly_formula_vertices.isChecked()):
            return POLY_FORMULA_VERTICES
        return POLY_FORMULA_SHAPE

    def _sync_poly_formula_mode_visibility(self):
        """Đồng bộ ẩn/hiện & bật/tắt giữa Whole shape và Vertices (P1..PN) ở tab Formula của Polygon."""
        if self.polygon_points_sheet is None or self.is_points_only or self._is_fromto:
            return
        is_loc = (self.current_pos_source() == POS_SOURCE_LOCATION)
        is_shape = (self.current_poly_formula_mode() == POLY_FORMULA_SHAPE)
        if self._poly_shape_box_loc is not None:
            self._poly_shape_box_loc.setVisible(is_shape)
            self._poly_shape_box_loc.setEnabled(is_loc and is_shape)
        if self._box_dim is not None:
            self._box_dim.setVisible(is_shape and self._can_resize)
            self._box_dim.setEnabled(is_loc and is_shape and self._can_resize)
        if self._poly_formula_vertices_panel is not None:
            self._poly_formula_vertices_panel.setVisible(not is_shape)
            self._poly_formula_vertices_panel.setEnabled(is_loc and not is_shape)
        for ed in (self.edit_x, self.edit_y):
            if ed is not None:
                ed.setEnabled(is_loc and is_shape)
        for ed in (self.edit_w, self.edit_h):
            if ed is not None:
                ed.setEnabled(is_loc and is_shape and self._can_resize)
        if self._rel_row is not None:
            self._rel_row.setVisible(is_loc and is_shape)
        if self.btn_advanced is not None:
            has_shear = self.angles is not None and self.angles.shear_row is not None
            adv_available = (is_loc and is_shape) or has_shear
            self.btn_advanced.setVisible(adv_available)
            if not adv_available and self._adv_panel is not None:
                self._adv_panel.setVisible(False)

    def set_poly_formula_mode(self, mode: str, sync_preview: bool = True):
        """Chuyển qua lại giữa 'Whole shape (Anchor + Size)' và 'Vertices (P1..PN)' trên Polygon."""
        if self.polygon_points_sheet is None:
            return
        target = POLY_FORMULA_VERTICES if mode == POLY_FORMULA_VERTICES else POLY_FORMULA_SHAPE
        self._poly_formula_mode = target
        if self.btn_poly_formula_shape is not None and self.btn_poly_formula_vertices is not None:
            self.btn_poly_formula_shape.setChecked(target == POLY_FORMULA_SHAPE)
            self.btn_poly_formula_vertices.setChecked(target == POLY_FORMULA_VERTICES)
        self._sync_poly_formula_mode_visibility()
        self._update_stack_policies()
        if sync_preview:
            self._sync_live_preview_for_active_mode()
            owner = self.get_owner()
            if owner is not None:
                if hasattr(owner, "_update_input_assistance_state"):
                    owner._update_input_assistance_state()
                if hasattr(owner, "_refit_width_to_content"):
                    owner._refit_width_to_content()

    def _sync_poly_anchor_choices(self, pts, closed: bool = True, preferred: Optional[str] = None):
        """Cập nhật danh sách neo (Center, P1..PN) và sơ đồ PolygonVertexPicker của khung Position."""
        if self._poly_anchor_combo is None or self._poly_anchor_picker is None:
            return
        keep = (preferred if preferred is not None else self._selected_anchor()).strip().lower()
        n = len(pts) if pts else 0
        self._poly_anchor_combo.blockSignals(True)
        try:
            self._poly_anchor_combo.clear()
            self._poly_anchor_combo.addItem(tr("dialog.self_anchor_center", "Center"), "center")
            for i in range(n):
                self._poly_anchor_combo.addItem(f"P{i + 1}", f"p{i + 1}")
            idx = self._poly_anchor_combo.findData(keep)
            if idx < 0:
                idx = 0
            self._poly_anchor_combo.setCurrentIndex(idx)
            chosen = str(self._poly_anchor_combo.currentData() or "center")
        finally:
            self._poly_anchor_combo.blockSignals(False)
        self._poly_anchor_picker.set_state(
            pts or (),
            closed=closed,
            selected_anchor=chosen,
        )

    def _on_poly_anchor_combo_changed(self, _index: int):
        if getattr(self, "_loading_sheet", False) or self._poly_anchor_combo is None:
            return
        anch = str(self._poly_anchor_combo.currentData() or "center")
        if self._poly_anchor_picker is not None:
            self._poly_anchor_picker.set_selected_anchor(anch)
        self._on_anchor_button_clicked()

    def _on_poly_anchor_picker_selected(self, anchor: str):
        if getattr(self, "_loading_sheet", False):
            return
        norm = (anchor or "center").strip().lower()
        if self._poly_anchor_combo is not None:
            idx = self._poly_anchor_combo.findData(norm)
            if idx >= 0:
                self._poly_anchor_combo.blockSignals(True)
                self._poly_anchor_combo.setCurrentIndex(idx)
                self._poly_anchor_combo.blockSignals(False)
        self._on_anchor_button_clicked()

    def set_pos_source(self, source: str, sync_refit: bool = True):
        """Chuyển giữa trang Đa điểm (P1/P2) và trang 1 điểm & Kích thước (Công thức)."""
        if self.is_points_only:
            target = POS_SOURCE_POINTS
        elif not self._dual_mode:
            target = POS_SOURCE_LOCATION
        else:
            target = POS_SOURCE_POINTS if source == POS_SOURCE_POINTS else POS_SOURCE_LOCATION

        if self.btn_source_points is not None and self.btn_source_location is not None:
            self.btn_source_points.setChecked(target == POS_SOURCE_POINTS)
            self.btn_source_location.setChecked(target == POS_SOURCE_LOCATION)

        is_pts = (target == POS_SOURCE_POINTS)
        # Bat/tat trang dich TRUOC khi doi trang tren QStackedWidget de
        # _EnabledChangeFilter kip bat retainSizeWhenHidden=True + pha cache
        # layout truoc khung ve dau tien cua trang Location (tranh giat doc).
        if self._points_page is not None:
            self._points_page.setEnabled(is_pts)
        if self._location_page is not None:
            self._location_page.setEnabled(not is_pts)

        if is_pts and self._points_page is not None:
            self._pos_source_stack.setCurrentWidget(self._points_page)
        elif not is_pts and self._location_page is not None:
            self._pos_source_stack.setCurrentWidget(self._location_page)

        # Mục Advanced: Delta chỉ có nghĩa ở Location (Whole shape); Shear dùng được ở cả hai.
        self._sync_poly_formula_mode_visibility()
        if self.polygon_points_sheet is None:
            if self._rel_row is not None:
                self._rel_row.setVisible(not is_pts)
            if self.btn_advanced is not None:
                has_shear = self.angles is not None and self.angles.shear_row is not None
                adv_available = (not is_pts) or has_shear
                self.btn_advanced.setVisible(adv_available)
                if not adv_available and self._adv_panel is not None:
                    self._adv_panel.setVisible(False)
        self._update_cross_coordsys_hint()

        self._update_stack_policies()
        if self.isVisible():
            from gui.input.status_feedback import sync_validation_feedback_layout
            sync_validation_feedback_layout(self)
        if sync_refit:
            self._sync_live_preview_for_active_mode()
            owner = self.get_owner()
            if owner is not None:
                if hasattr(owner, "_update_input_assistance_state"):
                    owner._update_input_assistance_state()

    def _sync_live_preview_for_active_mode(self):
        """Đồng bộ tức thì xem trước trên Canvas khi người dùng bấm đổi giữa Points ↔ Formula."""
        if getattr(self, "_loading_sheet", False):
            return
        if self.current_pos_source() == POS_SOURCE_POINTS:
            if self.polygon_points_sheet is not None:
                self.polygon_points_sheet.preview_live()
            else:
                built = self._built_point_sheets()
                if built:
                    built[0].preview_live()
            return
        if self._is_fromto:
            self._live_preview_fromto(force=True)
        elif (self.polygon_points_sheet is not None
              and self.current_poly_formula_mode() == POLY_FORMULA_VERTICES
              and self._poly_formula_vertices_panel is not None):
            self.polygon_points_sheet.restore_location_preview_base()
            self._poly_formula_vertices_panel.preview_live()
        else:
            if self.polygon_points_sheet is not None:
                self.polygon_points_sheet.restore_location_preview_base()
            self._preview_location(force=True)
            self._live_preview_size(force=True)

    def _built_point_sheets(self) -> list:
        """Trả về các PointBindingSheet ĐÃ khởi tạo (không kích hoạt lazy-build P2/P3)."""
        return list(dict.values(self.point_sheets))

    def _ensure_point_sheet(self, point_name: str):
        """Khởi tạo PointBindingSheet cho `point_name` nếu chưa có (lazy-build P2/P3)."""
        if dict.__contains__(self.point_sheets, point_name):
            return dict.__getitem__(self.point_sheets, point_name)
        if self._point_stack is None or point_name not in self._point_names_tuple:
            return None
        from gui.dlg.point_binding_sheet import PointBindingSheet
        ps = PointBindingSheet(
            owner=self.owner,
            point_name=point_name,
            geometry=self._point_geom,
            points=self._point_names_tuple,
            parent=self._point_stack,
        )
        if ps.layout() is not None:
            ps.layout().setContentsMargins(0, 0, 0, 0)
        dict.__setitem__(self.point_sheets, point_name, ps)
        self._point_stack.addWidget(ps)
        if self._loaded_model is not None:
            ps.load_properties(self._loaded_model)
        if self._contexts_bound and hasattr(ps, "bind_formula_contexts"):
            ps.bind_formula_contexts()
        return ps

    def select_point(self, point_name: str):
        """Chuyển nhanh tới điểm P1/P2/P3 trong trang Đa điểm."""
        if self._point_stack is None or not self._point_names_tuple:
            return
        ps = self._ensure_point_sheet(point_name)
        if ps is None:
            return
        prev = self._point_stack.currentWidget()
        if prev is not None and prev is not ps and hasattr(prev, "sheet_leave"):
            prev.sheet_leave()
        self._point_stack.setCurrentWidget(ps)
        if self.point_picker is not None:
            self.point_picker.set_current_point(point_name)
        if hasattr(ps, "sheet_enter"):
            ps.sheet_enter()
        self._update_stack_policies()

    def _update_stack_policies(self):
        """Chỉ giữ size policy Preferred cho trang đang hiện để dialog không bị phình thừa."""
        for stack in (self._pos_source_stack, self._point_stack):
            if stack is None:
                continue
            cur = stack.currentWidget()
            for i in range(stack.count()):
                w = stack.widget(i)
                if w is cur:
                    w.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
                else:
                    w.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
            stack.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
            stack.updateGeometry()

    def bind_formula_contexts(self):
        self._contexts_bound = True
        super().bind_formula_contexts()
        for ps in self._built_point_sheets():
            if hasattr(ps, "bind_formula_contexts"):
                ps.bind_formula_contexts()
        if self.polygon_points_sheet is not None and hasattr(self.polygon_points_sheet, "bind_formula_contexts"):
            self.polygon_points_sheet.bind_formula_contexts()
        if self._poly_formula_vertices_panel is not None:
            self._poly_formula_vertices_panel.bind_formula_contexts()

    def sheet_enter(self):
        if self.current_pos_source() == POS_SOURCE_POINTS and self._point_stack is not None:
            cur = self._point_stack.currentWidget()
            if cur is not None and hasattr(cur, "sheet_enter"):
                cur.sheet_enter()

    def sheet_leave(self):
        if self._point_stack is not None:
            cur = self._point_stack.currentWidget()
            if cur is not None and hasattr(cur, "sheet_leave"):
                cur.sheet_leave()

    def has_input_assistance(self) -> bool:
        """Kiểm tra nhanh hỗ trợ Input Assistance mà KHÔNG khởi tạo dialog ẩn."""
        if self.current_pos_source() == POS_SOURCE_POINTS:
            if self.angles is not None and self.angles.hasFocus():
                return super().has_input_assistance()
            if self._point_stack is not None:
                cur = self._point_stack.currentWidget()
                if cur is not None and hasattr(cur, "has_input_assistance"):
                    if cur.has_input_assistance():
                        return True
            if self.is_points_only:
                return False
        return super().has_input_assistance()

    def get_input_assistance(self):
        if self.current_pos_source() == POS_SOURCE_POINTS:
            # Nếu con trỏ đang đứng ở ô góc xoay/xiên của OrtSheet thì dùng IA của OrtSheet.
            if self.angles is not None and self.angles.hasFocus():
                return super().get_input_assistance()
            if self._point_stack is not None:
                cur = self._point_stack.currentWidget()
                if cur is not None and hasattr(cur, "get_input_assistance"):
                    ia = cur.get_input_assistance()
                    if ia is not None:
                        return ia
            if self.is_points_only:
                return None
        elif (self.current_pos_source() == POS_SOURCE_LOCATION
              and self.current_poly_formula_mode() == POLY_FORMULA_VERTICES
              and self._poly_formula_vertices_panel is not None):
            # Chọn mặc định ô active đầu tiên thuộc trang Vertices nếu target cũ đã bị disable.
            cur = self.active_input_target
            v_edits = self._poly_formula_vertices_panel.input_edits()
            if v_edits and (cur is None or not cur.isEnabled() or cur not in v_edits):
                if not (self.angles is not None and self.angles.hasFocus()):
                    idx = self._poly_formula_vertices_panel._selected_index
                    row_pair = self._poly_formula_vertices_panel._rows[idx] if 0 <= idx < len(self._poly_formula_vertices_panel._rows) else None
                    self.active_input_target = row_pair[1] if row_pair is not None else v_edits[0]
        else:
            cur = self.active_input_target
            if self.edit_x is not None and (cur is None or not cur.isEnabled()):
                self.active_input_target = self.edit_x
        return super().get_input_assistance()

    @staticmethod
    def _anchor_offset_scene(widget, anchor: str, w: float, h: float):
        """Vector độ lệch trên Scene từ tâm (x + w/2, y + h/2) tới điểm neo `anchor`.
        Dùng chung cho load_properties, save_properties và _on_anchor_button_clicked
        để custom triangle / widget xoay không bao giờ bị lệch vị trí khi đóng/mở."""
        u, v = SELF_ANCHOR_GRID.get(anchor, (0.5, 0.5))
        if widget is not None and hasattr(widget, "self_anchor_scene_offset") and not (
            hasattr(widget, "p_from") and hasattr(widget, "p_to")
        ):
            try:
                off = widget.self_anchor_scene_offset(anchor)
                return float(off.x()), float(off.y())
            except Exception:
                pass
        return (u - 0.5) * w, (v - 0.5) * h

    def _resolve_owner_widget(self):
        """Widget đang sửa: ưu tiên `owner.widget`; nếu thiếu (dialog dựng không
        kèm widget/view) thì tra theo `model` trên scene. Tránh phụ thuộc ngầm
        khiến thao tác neo/preview im lặng không làm gì."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is not None:
            return widget
        scene = self._resolve_scene_for_owner()
        model = getattr(self, "model", None)
        if scene is not None and model is not None:
            for item in scene.items():
                if getattr(item, "model", None) is model:
                    return item
        return None

    def _live_preview_location(self, *args):
        """Cầu nối cho tín hiệu `validation_changed` của các ô nhập (không force)."""
        self._preview_location(force=False)

    def _preview_location(self, force: bool = False):
        """Xem trước SỐNG vị trí của điểm neo từ văn bản đang gõ (chưa lưu).

        Bôi trơn qua validation_changed của FormulaLineEdit (đã debounce + chặn
        khi cú pháp sai). Widget khối mới áp dụng; các loại khác bỏ qua.
        Khi bật chế độ Delta, gốc (X0, Y0) được cộng thêm vào độ dời.

        force=False: bỏ qua khi trạng thái trùng `_loaded_state` — tránh dời vật
        ngay lúc mở dialog (setText phát validation). force=True: luôn áp, dùng
        khi người dùng CHỦ ĐỘNG đổi điểm neo.

        0.8.11: ô Y hiển thị theo quy ước vật lý Y-hướng-lên — trước khi đưa
        cho widget (vẫn tính theo scene) phải lật lại: số thuần thì đổi dấu,
        công thức giữ nguyên vì engine đánh giá trực tiếp theo hệ scene.
        """
        if getattr(self, "_loading_sheet", False):
            return
        if self.current_pos_source() != POS_SOURCE_LOCATION:
            return
        if (self.polygon_points_sheet is not None
                and self.current_poly_formula_mode() != POLY_FORMULA_SHAPE):
            return
        st = getattr(self, "_loaded_state", None)
        if st is not None and not force:
            if (self.edit_x.text().strip() == st.get("x")
                    and self.edit_y.text().strip() == st.get("y")
                    and self.edit_x0.text().strip() == st.get("x0")
                    and self.edit_y0.text().strip() == st.get("y0")
                    and self._delta_enabled() == st.get("rel")
                    and self._selected_anchor() == st.get("anchor")):
                return
        widget = self._resolve_owner_widget()
        if widget is None or not hasattr(widget, "preview_location_from_text"):
            return
        frame = self.active_coord_frame()
        base_x = base_y = 0.0
        rel = self._delta_enabled()
        if rel:
            base_x, base_y = frame.to_scene(
                self._parse_float(self.edit_x0.text(), 0.0),
                self._parse_float(self.edit_y0.text(), 0.0),
            )
        widget.preview_location_from_text(self.edit_x.text(), self.edit_y.text(),
                                          anchor_name=self._selected_anchor(),
                                          base_x=base_x, base_y=base_y,
                                          coord_frame=frame, is_delta=rel)
        self._update_cross_coordsys_hint()

    def _live_preview_size(self, *args, force: bool = False):
        """Xem trước SỐNG Width / Height ở trang Formula (không ghi model)."""
        if getattr(self, "_loading_sheet", False):
            return
        if self.current_pos_source() != POS_SOURCE_LOCATION or self._is_fromto:
            return
        if (self.polygon_points_sheet is not None
                and self.current_poly_formula_mode() != POLY_FORMULA_SHAPE):
            return
        if self.edit_w is None or self.edit_h is None:
            return
        st = getattr(self, "_loaded_state", None)
        if st is not None and not force:
            if (self.edit_w.text().strip() == st.get("w")
                    and self.edit_h.text().strip() == st.get("h")):
                return
        widget = self._resolve_owner_widget()
        if widget is not None and hasattr(widget, "preview_size_from_text"):
            widget.preview_size_from_text(
                self.edit_w.text(), self.edit_h.text(),
                coord_frame=self.active_coord_frame(),
            )
        self._update_cross_coordsys_hint()

    def _live_preview_angle(self, *args):
        """Xem trước SỐNG góc xoay (Rotation) trên Canvas (dùng cho cả Points & Formula)."""
        if getattr(self, "_loading_sheet", False) or self.angles is None:
            return
        st = getattr(self, "_loaded_state", None)
        cur_txt = self.angles.edit_angle.text().strip()
        cur_deg = bool(self.angles.rad_deg.isChecked())
        if st is not None and cur_txt == st.get("angle") and cur_deg == st.get("angle_deg"):
            return
        widget = self._resolve_owner_widget()
        if widget is not None and hasattr(widget, "preview_angle_from_text"):
            widget.preview_angle_from_text(cur_txt, in_deg=cur_deg)

    def _live_preview_shear(self, *args):
        """Xem trước SỐNG góc xiên (Shear) trên Canvas (dùng cho cả Points & Formula)."""
        if getattr(self, "_loading_sheet", False) or self.angles is None or self.angles.edit_shear is None:
            return
        st = getattr(self, "_loaded_state", None)
        cur_txt = self.angles.edit_shear.text().strip()
        if st is not None and cur_txt == st.get("shear"):
            return
        widget = self._resolve_owner_widget()
        if widget is not None and hasattr(widget, "preview_shear_from_text"):
            widget.preview_shear_from_text(cur_txt)

    def _on_anchor_button_clicked(self):
        """Bấm một điểm neo trong lưới 3x3:
        - Nếu X/Y là số tĩnh: GIỮ NGUYÊN vị trí vật trên canvas, cập nhật 2 ô X/Y
          hiển thị đúng tọa độ của điểm neo mới (chuẩn Figma/Illustrator).
        - Nếu X/Y là công thức động: giữ nguyên công thức, xem trước vật dời để
          điểm neo mới bám đúng tọa độ công thức.
        Model chỉ đổi khi bấm OK, nên Cancel luôn khôi phục nguyên vị trí.
        """
        if self.edit_x is None or self.edit_y is None:
            return
        self._custom_self_anchor = None
        new_anchor = self._selected_anchor()
        widget = self._resolve_owner_widget()
        st = getattr(self, "_loaded_state", None)

        x_static = _is_static_number(self.edit_x.text())
        y_static = _is_static_number(self.edit_y.text())

        if (x_static or y_static) and widget is not None and hasattr(widget, "self_anchor_local_point"):
            try:
                pt = widget.mapToScene(widget.self_anchor_local_point(new_anchor))
                new_ax, new_ay = float(pt.x()), float(pt.y())
            except Exception:
                new_ax = new_ay = None
            if new_ax is not None and new_ay is not None:
                frame = self.active_coord_frame()
                rel = self._delta_enabled()
                if rel:
                    base_x, base_y = frame.to_scene(
                        self._parse_float(self.edit_x0.text(), 0.0),
                        self._parse_float(self.edit_y0.text(), 0.0),
                    )
                    new_ux, new_uy = frame.delta_from_scene(new_ax - base_x, new_ay - base_y)
                else:
                    new_ux, new_uy = frame.from_scene(new_ax, new_ay)
                if x_static:
                    disp_x = self._fmt(new_ux)
                    self.edit_x.setText(disp_x)
                    self.edit_x.set_current_value(new_ux)
                    if st is not None:
                        st["x"] = disp_x
                        st["raw_ax"] = new_ax
                if y_static:
                    disp_y = self._fmt(new_uy)
                    self.edit_y.setText(disp_y)
                    self.edit_y.set_current_value(new_uy)
                    if st is not None:
                        st["y"] = disp_y
                        st["raw_ay"] = new_ay
                if st is not None:
                    st["anchor"] = new_anchor

        if not (x_static and y_static):
            self._preview_location(force=True)
            if st is not None:
                st["anchor"] = new_anchor

    def _delta_enabled(self) -> bool:
        """Che do vi tri tuong doi (Delta) co dang bat khong."""
        return getattr(self, "chk_delta", None) is not None and self.chk_delta.isChecked()

    @staticmethod
    def _parse_float(text, fallback: float = 0.0) -> float:
        """Doc so tu o nhap (chap nhan dau phay thap phan), loi -> fallback."""
        try:
            return float(str(text).strip().replace(",", "."))
        except (TypeError, ValueError):
            return fallback

    def _design_anchor_pos(self) -> tuple:
        """Vi tri DIEM NEO hien tai cua widget tren workspace (mac dinh cho X0/Y0)."""
        widget = self._resolve_owner_widget()
        if widget is None or not hasattr(widget, "self_anchor_local_point"):
            return 0.0, 0.0
        try:
            pt = widget.mapToScene(widget.self_anchor_local_point(self._selected_anchor()))
            return float(pt.x()), float(pt.y())
        except Exception:
            return 0.0, 0.0

    def _on_delta_toggled(self, checked: bool):
        """Bat/tat che do Delta: mo khoa o goc va tu dien goc ban dau."""
        self.edit_x0.setEnabled(checked)
        self.edit_y0.setEnabled(checked)
        if checked:
            base_x, base_y = self._design_anchor_pos()
            bux, buy = self.active_coord_frame().from_scene(base_x, base_y)
            if not self.edit_x0.text().strip():
                self.edit_x0.setText(self._fmt(bux))
            if not self.edit_y0.text().strip():
                self.edit_y0.setText(self._fmt(buy))
        self._live_preview_location()

    def _on_advanced_toggled(self, checked: bool):
        """Mo/dong muc "Advanced" va doi mui ten chi huong."""
        self._adv_panel.setVisible(checked)
        self.btn_advanced.setArrowType(
            Qt.ArrowType.DownArrow if checked else Qt.ArrowType.RightArrow)

    def reveal_advanced(self):
        """Mo san muc Advanced (vd khi nguoi dung bam 'Edit angle/shear')."""
        self.btn_advanced.setChecked(True)
        self._on_advanced_toggled(True)

    def focus_angle(self) -> bool:
        """Dua con tro vao o goc xoay (dung cho action 'Rotate/Angle...')."""
        if self.angles is None:
            return False
        self.angles.edit_angle.setFocus()
        self.angles.edit_angle.selectAll()
        return True

    def focus_shear(self) -> bool:
        """Mo muc Advanced + dua con tro vao o goc xien (action 'Shear...')."""
        self.reveal_advanced()
        if self.angles is None or self.angles.edit_shear is None:
            return False
        self.angles.edit_shear.setFocus()
        self.angles.edit_shear.selectAll()
        return True

    @staticmethod
    def _mode_button(text: str, parent) -> QToolButton:
        """Nút chọn chế độ dạng viên thuốc (style tập trung ở dialog.qss)."""
        btn = QToolButton(parent)
        btn.setObjectName("geometryModeBtn")
        btn.setText(text)
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        return btn

    def _selected_anchor(self) -> str:
        """Ten diem neo dang duoc chon: nut luoi 3x3 dang bat, combo da giac,
        hoac diem neo rieng cua widget (vd p0/p1/p2/apex), fallback center."""
        if self._poly_anchor_combo is not None:
            val = str(self._poly_anchor_combo.currentData() or "").strip().lower()
            return val or SELF_ANCHOR_DEFAULT
        for nm, btn in getattr(self, "_anchor_buttons", {}).items():
            if btn.isChecked():
                return nm
        return getattr(self, "_custom_self_anchor", None) or SELF_ANCHOR_DEFAULT

    @staticmethod
    def _anchor_applies(widget) -> bool:
        """Khoi chon diem neo (self-anchor) co hien cho widget nay khong.

        - Widget 2 diem mut (co p_from/p_to): khong dung OrtSheet -> an.
        - Widget khai bao `uses_self_anchor = False` (vd PolygonWidget): an,
          X/Y luon tinh theo TAM (mac dinh)."""
        if widget is None:
            return True
        if hasattr(widget, "p_from") and hasattr(widget, "p_to"):
            return False
        return bool(getattr(widget, "uses_self_anchor", True))

    @staticmethod
    def _valid_anchors_for(widget) -> tuple:
        """Tap diem neo hop le do chinh widget khai bao (valid_self_anchors);
        khong co widget -> 9 diem luoi SELF_ANCHOR_GRID."""
        fn = getattr(widget, "valid_self_anchors", None)
        if callable(fn):
            try:
                return tuple(fn())
            except Exception:
                pass
        return tuple(SELF_ANCHOR_GRID.keys())

    @staticmethod
    def _default_anchor_layout() -> tuple:
        """Luoi 3x3 day du (9 diem hop bao) - mac dinh cho hinh chu nhat/hop."""
        return (
            ("topleft", 0, 0), ("top", 0, 1), ("topright", 0, 2),
            ("left", 1, 0), ("center", 1, 1), ("right", 1, 2),
            ("bottomleft", 2, 0), ("bottom", 2, 1), ("bottomright", 2, 2),
        )

    def _anchor_layout_for(self, widget) -> tuple:
        """Bo nut chon diem neo theo tung hinh do widget khai bao
        (`anchor_picker_layout`); thieu thi dung luoi 3x3 mac dinh."""
        fn = getattr(widget, "anchor_picker_layout", None)
        if callable(fn):
            try:
                items = tuple(fn())
                if items:
                    return items
            except Exception:
                pass
        return self._default_anchor_layout()

    def _rebuild_anchor_buttons(self, items):
        """Dung lai bo nut chon diem neo tu danh sach (ten, hang, cot)."""
        grid = getattr(self, "_anchor_grid", None)
        if grid is not None:
            while grid.count():
                child = grid.takeAt(0)
                wdg = child.widget()
                if wdg is not None:
                    wdg.setParent(None)
                    wdg.deleteLater()
        self._anchor_buttons = {}
        for name, row, col in items:
            btn = QToolButton(self._anchor_panel)
            btn.setObjectName("anchorDotBtn")
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setFixedSize(17, 17)
            btn.setToolTip(_anchor_tooltip(name))
            btn.clicked.connect(self._on_anchor_button_clicked)
            self._anchor_grid.addWidget(btn, row, col)
            self._anchor_buttons[name] = btn
        default = SELF_ANCHOR_DEFAULT if SELF_ANCHOR_DEFAULT in self._anchor_buttons \
            else next(iter(self._anchor_buttons), None)
        if default is not None:
            self._anchor_buttons[default].setChecked(True)

    def _set_selected_anchor(self, anchor: str):
        """Dat diem neo dang chon. Polygon -> dong bo combo & so do; thuoc luoi 3x3 ->
        bat nut tuong ung; diem rieng -> giu ten neo de luu lai khi OK."""
        if self._poly_anchor_combo is not None:
            norm = (anchor or SELF_ANCHOR_DEFAULT).strip().lower()
            idx = self._poly_anchor_combo.findData(norm)
            if idx < 0:
                idx = self._poly_anchor_combo.findData(SELF_ANCHOR_DEFAULT)
            self._poly_anchor_combo.blockSignals(True)
            if idx >= 0:
                self._poly_anchor_combo.setCurrentIndex(idx)
            self._poly_anchor_combo.blockSignals(False)
            chosen = str(self._poly_anchor_combo.currentData() or SELF_ANCHOR_DEFAULT)
            if self._poly_anchor_picker is not None:
                self._poly_anchor_picker.set_selected_anchor(chosen)
            self._custom_self_anchor = None if chosen == SELF_ANCHOR_DEFAULT else chosen
            return
        buttons = getattr(self, "_anchor_buttons", {})
        if anchor in buttons:
            self._custom_self_anchor = None
            buttons[anchor].setChecked(True)
            return
        self._custom_self_anchor = anchor
        for btn in buttons.values():
            btn.setAutoExclusive(False)
            btn.setChecked(False)
            btn.setAutoExclusive(True)

    def _set_anchor_visible(self, visible: bool):
        """An bo chon anchor cho doi tuong khong phai vhat khoi (du phong: OrtSheet
        chi gan cho vhat khoi, nhung widget 2 mut khong dung sheet nay)."""
        if getattr(self, "_anchor_box", None) is not None:
            self._anchor_box.setVisible(visible)
        else:
            if getattr(self, "_anchor_panel", None) is not None:
                self._anchor_panel.setVisible(visible)
            if getattr(self, "_lbl_anchor", None) is not None:
                self._lbl_anchor.setVisible(visible)

    def _location_terms(self) -> str:
        """Noi cac term vi tri/kich thuoc HIEN TAI trong o nhap (pending, chua luu)."""
        if self._is_fromto:
            if self.rb_fromto_polar is not None and self.rb_fromto_polar.isChecked():
                return " ".join([
                    self.edit_start_x.text(), self.edit_start_y.text(),
                    self.edit_length.text(), self.edit_end_angle.text(),
                ])
            return " ".join([
                self.edit_start_x.text(), self.edit_start_y.text(),
                self.edit_end_x.text(), self.edit_end_y.text(),
            ])
        if (self._poly_formula_vertices_panel is not None
                and self.current_poly_formula_mode() == POLY_FORMULA_VERTICES):
            return self._poly_formula_vertices_panel.all_terms_text()
        return " ".join([self.edit_x.text(), self.edit_y.text(),
                         self.edit_w.text(), self.edit_h.text()])

    def _detect_location_cycle(self) -> Optional[list]:
        """G: dung do thi phu thuoc term cua moi widget (ca vat khoi lan 2 diem mut)
        va kiem tra viec luu term cua widget dang sua co KHEP VONG cross-object (A<->B) khong."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is None:
            return None
        scene = self._resolve_scene_for_owner()
        if scene is None:
            return None
        from gui.widget.widget import Widget
        my_name = (getattr(widget, "name", "")
                   or getattr(getattr(widget, "model", None), "name", "") or "").strip().lower()
        if not my_name:
            return None
        names, nodes = set(), {}
        all_term_keys = (
            ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
            ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
            ATTR_TERM_LENGTH, ATTR_TERM_ANGLE,
        )
        from util.point_binding import point_binding_targets
        extra_edges = {}
        for it in scene.items():
            if not isinstance(it, Widget):
                continue
            if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                continue
            if not (hasattr(it, "model") and it.model):
                continue
            nm = (getattr(it, "name", "") or getattr(it.model, "name", "") or "").strip().lower()
            if not nm:
                continue
            names.add(nm)
            if it is widget:
                nodes[nm] = self._location_terms()  # van ban dang go (pending)
            elif hasattr(it, "effective_pos_source") and it.effective_pos_source() == POS_SOURCE_POINTS:
                nodes[nm] = ""
                extra_edges[nm] = point_binding_targets(
                    it.model, getattr(it, "point_names", ("P1", "P2"))
                )
            else:
                keys = list(all_term_keys)
                if (hasattr(it, "uses_vertex_formulas") and callable(it.uses_vertex_formulas)
                        and it.uses_vertex_formulas()):
                    for p in getattr(it, "point_names", ()) or ():
                        low = p.strip().lower()
                        keys.extend((f"{low}_term_x", f"{low}_term_y"))
                nodes[nm] = " ".join(str(it.model.get_string(k, "") or "") for k in keys)
        names.add(my_name)
        nodes[my_name] = self._location_terms()  # bao dam dung term dang so
        edges = {}
        for nm, text in nodes.items():
            refs = extract_refs(text, names) | (extra_edges.get(nm, set()) & names)
            edges[nm] = refs - {nm}  # loai ty-quy (normalize xu ly)
        return find_cycle(edges, my_name)

    def validate_all_inputs(self):
        """Mo rong Save Guard theo nguon hinh hoc dang hoat dong."""
        if self.current_pos_source() == POS_SOURCE_POINTS:
            if self.polygon_points_sheet is not None:
                ok, wid, msg = self.polygon_points_sheet.validate_all_inputs()
                if not ok:
                    return ok, wid, msg
            for p_name, ps in list(dict.items(self.point_sheets)):
                ok, wid, msg = ps.validate_all_inputs()
                if not ok:
                    self.select_point(p_name)
                    return ok, wid, msg
            if self.angles is not None:
                for ed in (self.angles.edit_angle, self.angles.edit_shear):
                    if ed is not None and ed.isEnabled() and hasattr(ed, "is_valid") and not ed.is_valid():
                        return False, ed, ed.get_error_message()
            return True, None, ""

        if self._is_fromto:
            active_edits = [self.edit_start_x, self.edit_start_y]
            if self.rb_fromto_polar is not None and self.rb_fromto_polar.isChecked():
                active_edits.extend([self.edit_length, self.edit_end_angle])
            else:
                active_edits.extend([self.edit_end_x, self.edit_end_y])
            for ed in active_edits:
                if ed is not None and ed.isEnabled() and hasattr(ed, "is_valid") and not ed.is_valid():
                    return False, ed, ed.get_error_message()
            cycle = self._detect_location_cycle()
            if cycle:
                path = " -> ".join(cycle)
                return False, self.edit_start_x, tr(
                    'dialog.cycle_ref',
                    "Circular location reference: {path}. Two objects cannot both "
                    "position each other.", path=path)
            return True, None, ""

        if (self._poly_formula_vertices_panel is not None
                and self.current_poly_formula_mode() == POLY_FORMULA_VERTICES):
            ok, wid, msg = self._poly_formula_vertices_panel.validate_all_inputs()
            if not ok:
                return ok, wid, msg
            if self.angles is not None:
                for ed in (self.angles.edit_angle, self.angles.edit_shear):
                    if ed is not None and ed.isEnabled() and hasattr(ed, "is_valid") and not ed.is_valid():
                        return False, ed, ed.get_error_message()
            cycle = self._detect_location_cycle()
            if cycle:
                path = " -> ".join(cycle)
                first_ed = (self._poly_formula_vertices_panel.input_edits()[0]
                            if self._poly_formula_vertices_panel.input_edits()
                            else self._poly_formula_vertices_panel.table)
                return False, first_ed, tr(
                    'dialog.cycle_ref',
                    "Circular location reference: {path}. Two objects cannot both "
                    "position each other.", path=path)
            return True, None, ""

        ok, wid, msg = super().validate_all_inputs()
        if not ok:
            return ok, wid, msg
        cycle = self._detect_location_cycle()
        if cycle:
            path = " -> ".join(cycle)
            return False, self.edit_x, tr(
                'dialog.cycle_ref',
                "Circular location reference: {path}. Two objects cannot both "
                "position each other.", path=path)
        return True, None, ""

    @staticmethod
    def _fmt(v: float) -> str:
        """Format so: bo du thua so 0 / dau . (100.0 -> '100', 2.5 -> '2.5')."""
        return format_number(v)

    def load_properties(self, model: WidgetModel):
        self._loading_sheet = True
        try:
            self._load_properties_body(model)
        finally:
            self._loading_sheet = False

    def _load_properties_body(self, model: WidgetModel):
        self._loaded_model = model
        # Nạp các sheet Đa điểm đã khởi tạo (P2/P3 sẽ tự nạp khi được mở)
        for ps in self._built_point_sheets():
            ps.load_properties(model)
        if self.polygon_points_sheet is not None:
            self.polygon_points_sheet.load_properties(model)
            if self.spin_poly_vertices is not None:
                n_pts = max(3, len(self.polygon_points_sheet._rows))
                self.spin_poly_vertices.blockSignals(True)
                self.spin_poly_vertices.setValue(n_pts)
                self.spin_poly_vertices.blockSignals(False)

        if self.is_points_only:
            self._initial_pos_source = POS_SOURCE_POINTS
            self.set_pos_source(POS_SOURCE_POINTS, sync_refit=False)
            self._update_coordsys_badge()
            return

        if self._is_fromto:
            self._load_fromto_formula(model)
            self._update_coordsys_badge()
            return

        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        for edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            edit.set_allowed_variables(exported_vars, model_variables=all_vars)
        if self.angles is not None:
            self.angles.set_allowed_variables(exported_vars, all_vars)

        w0 = float(model.get(ATTR_WIDTH, 50))
        h0 = float(model.get(ATTR_HEIGHT, 50))

        _owner = self.get_owner()
        _w = getattr(_owner, "widget", None) if _owner else None
        _anchor_applies = self._anchor_applies(_w)
        if self._poly_anchor_combo is not None and self.polygon_points_sheet is not None:
            init_poly_pts = list(self.polygon_points_sheet._initial_scene_points or [])
            init_closed = bool(model.get_int(ATTR_IS_CLOSED, 1)) if model.contains(ATTR_IS_CLOSED) else self.polygon_points_sheet.chk_closed.isChecked()
            raw_anch = (model.get_string(ATTR_SELF_ANCHOR, "") or SELF_ANCHOR_DEFAULT).strip().lower()
            self._sync_poly_anchor_choices(init_poly_pts, closed=init_closed, preferred=raw_anch)
            if self._poly_formula_vertices_panel is not None:
                self._poly_formula_vertices_panel.load_from_points(model, init_poly_pts, closed=init_closed)
        else:
            self._rebuild_anchor_buttons(self._anchor_layout_for(_w))
        _anch = (model.get_string(ATTR_SELF_ANCHOR, "") or SELF_ANCHOR_DEFAULT).strip().lower()
        if not _anchor_applies or _anch not in self._valid_anchors_for(_w):
            _anch = SELF_ANCHOR_DEFAULT
        self._set_selected_anchor(_anch)
        self._set_anchor_visible(_anchor_applies)

        # Vị trí CHÍNH ĐIỂM NEO trên Scene: anchor = center + off (thống nhất 1 dấu toàn hệ thống).
        cx0 = float(model.get(ATTR_X, 0)) + 0.5 * w0
        cy0 = float(model.get(ATTR_Y, 0)) + 0.5 * h0
        off_x0, off_y0 = self._anchor_offset_scene(_w, _anch, w0, h0)
        design_ax = cx0 + off_x0
        design_ay = cy0 + off_y0

        # Che do Delta (vi tri tuong doi): goc (X0, Y0) nam trong model (Scene px),
        # con cac o hien thi duoc quy doi qua active_coord_frame().
        frame = self.active_coord_frame()
        rel = bool(model.get_int(ATTR_POS_RELATIVE, 0))
        base_x = self._parse_float(model.get(ATTR_BASE_X, design_ax), design_ax) if rel else 0.0
        base_y = self._parse_float(model.get(ATTR_BASE_Y, design_ay), design_ay) if rel else 0.0
        bux, buy = frame.from_scene(base_x, base_y) if rel else (0.0, 0.0)
        if rel:
            cur_ux, cur_uy = frame.delta_from_scene(design_ax - base_x, design_ay - base_y)
        else:
            cur_ux, cur_uy = frame.from_scene(design_ax, design_ay)
        cur_uw, cur_uh = frame.size_from_scene(w0, h0)

        self.chk_delta.blockSignals(True)
        self.chk_delta.setChecked(rel)
        self.chk_delta.blockSignals(False)
        self.edit_x0.setEnabled(rel)
        self.edit_y0.setEnabled(rel)
        self.edit_x0.setText(self._fmt(bux) if rel else "")
        self.edit_y0.setText(self._fmt(buy) if rel else "")

        # Gia tri HIEN TAI tren workspace (diem neo + kich thuoc): dung lam phuong
        # an hien thi khi term UNDETERMINED (vd tham chieu vat da bi xoa).
        self.edit_x.set_current_value(cur_ux)
        self.edit_y.set_current_value(cur_uy)
        self.edit_w.set_current_value(cur_uw)
        self.edit_h.set_current_value(cur_uh)

        # 1. Nap Toa do X (ANCHOR = center + off_x; Delta -> do doi so voi X0)
        xterm = model.get_string(ATTR_TERM_X, "")
        if xterm:
            self.edit_x.setText(xterm)
        else:
            self.edit_x.setText(self._fmt(cur_ux))

        # 2. Nap Toa do Y
        yterm = model.get_string(ATTR_TERM_Y, "")
        if yterm:
            self.edit_y.setText(yterm)
        else:
            self.edit_y.setText(self._fmt(cur_uy))

        # 3. Nạp Chiều rộng Width
        wterm = model.get_string(ATTR_TERM_WIDTH, "")
        if wterm:
            self.edit_w.setText(wterm)
        else:
            self.edit_w.setText(self._fmt(cur_uw))

        # 4. Nạp Chiều cao Height
        hterm = model.get_string(ATTR_TERM_HEIGHT, "")
        if hterm:
            self.edit_h.setText(hterm)
        else:
            self.edit_h.setText(self._fmt(cur_uh))

        # Ep moi tham chieu <chinh-no>.<token> (symbolic vong tron, vd o vi tri
        # cua rect tham chieu chinh width/height/neo cua no) ve HANG SO hien tai.
        for _edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            _edit.normalize_self_refs()

        # Goc xoay + goc xien (truoc day thuoc tab Angle rieng)
        if self.angles is not None:
            self.angles.load(model)
            self.angles.edit_angle.normalize_self_refs()
            if self.angles.edit_shear is not None:
                self.angles.edit_shear.normalize_self_refs()

        self._loaded_state = {
            "x": self.edit_x.text().strip(),
            "y": self.edit_y.text().strip(),
            "w": self.edit_w.text().strip(),
            "h": self.edit_h.text().strip(),
            "x0": self.edit_x0.text().strip(),
            "y0": self.edit_y0.text().strip(),
            "rel": rel,
            "anchor": _anch,
            "angle": self.angles.edit_angle.text().strip() if self.angles is not None else "",
            "angle_deg": bool(self.angles.rad_deg.isChecked()) if self.angles is not None else True,
            "shear": (self.angles.edit_shear.text().strip()
                      if (self.angles is not None and self.angles.edit_shear is not None) else ""),
            "raw_w": w0,
            "raw_h": h0,
            "raw_ax": design_ax if not xterm else None,
            "raw_ay": design_ay if not yterm else None,
            "raw_base_x": base_x,
            "raw_base_y": base_y,
        }

        if self.polygon_points_sheet is not None:
            init_pf = (
                POLY_FORMULA_VERTICES
                if (_w is not None and hasattr(_w, "uses_vertex_formulas") and _w.uses_vertex_formulas())
                else POLY_FORMULA_SHAPE
            )
            self.set_poly_formula_mode(init_pf, sync_preview=False)

        # Nguồn hình học ban đầu (Single Source of Truth): file .pap cũ có công thức
        # tự mở ở 'location'; hình vẽ mới / đã dùng P1/P2 mở thẳng ở 'points' (PAKMA).
        if self._dual_mode and _w is not None and hasattr(_w, "effective_pos_source"):
            initial_source = _w.effective_pos_source()
        elif self._supports_points:
            initial_source = POS_SOURCE_POINTS
        else:
            initial_source = POS_SOURCE_LOCATION
        self._initial_pos_source = initial_source
        self.set_pos_source(initial_source, sync_refit=False)
        self._update_coordsys_badge(frame)

    def _save_embedded_points(self, model: WidgetModel, force: bool = False):
        """Lưu toàn bộ cấu hình Đa điểm nhúng (PointBindingSheet / PolygonPointsSheet)."""
        if self.polygon_points_sheet is not None:
            self.polygon_points_sheet.save_properties(model, force=force)
            return
        if not self._point_names_tuple:
            return
        built = self._built_point_sheets()
        any_dirty = force or any(ps.is_dirty() for ps in built)
        if not any_dirty:
            # Không có gì thay đổi: chỉ giữ cache đồng bộ, không ghi đè hình học (0px drift).
            for ps in built:
                ps.save_properties(model, force=False)
            return

        from util.point_binding import (
            MODE_ABSOLUTE, point_attr, resolve_point_live, write_binding,
        )
        model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
        # Khi thực sự lưu thay đổi: đảm bảo đủ mọi điểm để resolver đọc đồng bộ.
        sheets_list = list(self.point_sheets.values())
        first = sheets_list[0]
        # 1. Ghi toàn bộ binding + null point của mọi điểm trước để Rel-to đọc đúng điểm kia.
        for ps in sheets_list:
            binding = ps._binding_from_ui()
            write_binding(model, ps.point_name, binding)
            ps._write_null(model, ps.point_name, binding.mode == MODE_ABSOLUTE)

        # 2. Giải tất cả điểm MỘT LẦN và áp vào hình học widget (kèm eval_var cho <Obj>.prop).
        visiting = set()
        frame = self.active_coord_frame()
        coords = {
            p: resolve_point_live(
                model, p, first._lookup, visiting, first.geometry,
                eval_var=first._eval_var_design, coord_frame=frame,
            )
            for p in first.points
        }
        first.geometry.apply(model, [coords[p] for p in first.points])
        for p in first.points:
            vx, vy = coords[p]
            model.put(point_attr(p, "x"), int(vx) if float(vx).is_integer() else float(vx))
            model.put(point_attr(p, "y"), int(vy) if float(vy).is_integer() else float(vy))

    def save_properties(self, model: WidgetModel):
        active_source = self.current_pos_source()
        switched = (active_source != getattr(self, "_initial_pos_source", active_source))

        # --- Chế độ Đa điểm (P1/P2/P3/Points) ---
        if active_source == POS_SOURCE_POINTS:
            if self.angles is not None:
                self.angles.edit_angle.normalize_self_refs()
                if self.angles.edit_shear is not None:
                    self.angles.edit_shear.normalize_self_refs()
                self.angles.save(model)
            self._save_embedded_points(model, force=switched)
            return

        # --- Chế độ Công thức cho vật 2 điểm mút ---
        if self._is_fromto:
            self._save_fromto_formula(model)
            return

        # --- Chế độ 1 điểm & Kích thước (Location + Anchor + Công thức) / Đỉnh Polygon ---
        if self.polygon_points_sheet is not None:
            self.polygon_points_sheet.save_shape_options(model)
            if (self.current_poly_formula_mode() == POLY_FORMULA_VERTICES
                    and self._poly_formula_vertices_panel is not None):
                model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
                model.put(ATTR_POLY_FORMULA_MODE, POLY_FORMULA_VERTICES)
                if self.angles is not None:
                    self.angles.edit_angle.normalize_self_refs()
                    if self.angles.edit_shear is not None:
                        self.angles.edit_shear.normalize_self_refs()
                    self.angles.save(model)
                _owner_w = self._resolve_owner_widget()
                if _owner_w is not None and model.contains("angle") and hasattr(_owner_w, "set_angle_rad"):
                    _owner_w.set_angle_rad(float(model.get_double("angle", 0.0)))
                self._poly_formula_vertices_panel.save_properties(model)
                return
            model.put(ATTR_POLY_FORMULA_MODE, POLY_FORMULA_SHAPE)
        if self._dual_mode:
            model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
        for _edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            _edit.normalize_self_refs()
        if self.angles is not None:
            self.angles.edit_angle.normalize_self_refs()
            if self.angles.edit_shear is not None:
                self.angles.edit_shear.normalize_self_refs()
            self.angles.save(model)
        _anch = self._selected_anchor()
        if _anch and _anch != SELF_ANCHOR_DEFAULT:
            model.put(ATTR_SELF_ANCHOR, _anch)
        else:
            model.remove(ATTR_SELF_ANCHOR)
        st = getattr(self, "_loaded_state", None) or {}
        frame = self.active_coord_frame()
        if self._can_resize:
            tw = self.edit_w.text().strip()
            try:
                w_u = float(tw.replace(",", "."))
                if tw == st.get("w") and "raw_w" in st:
                    w_val = float(st["raw_w"])
                else:
                    w_val, _ = frame.size_to_scene(w_u, 0.0)
                model.put(ATTR_WIDTH, int(w_val) if float(w_val).is_integer() else w_val)
                model.remove(ATTR_TERM_WIDTH)
                w_used = w_val
            except ValueError:
                if tw:
                    model.put(ATTR_TERM_WIDTH, tw)
                else:
                    model.remove(ATTR_TERM_WIDTH)
                w_used = float(model.get(ATTR_WIDTH, 50))

            th = self.edit_h.text().strip()
            try:
                h_u = float(th.replace(",", "."))
                if th == st.get("h") and "raw_h" in st:
                    h_val = float(st["raw_h"])
                else:
                    _, h_val = frame.size_to_scene(0.0, h_u)
                model.put(ATTR_HEIGHT, int(h_val) if float(h_val).is_integer() else h_val)
                model.remove(ATTR_TERM_HEIGHT)
                h_used = h_val
            except ValueError:
                if th:
                    model.put(ATTR_TERM_HEIGHT, th)
                else:
                    model.remove(ATTR_TERM_HEIGHT)
                h_used = float(model.get(ATTR_HEIGHT, 50))
        else:
            w_used = float(model.get(ATTR_WIDTH, 50))
            h_used = float(model.get(ATTR_HEIGHT, 50))

        _owner = self.get_owner()
        _w = getattr(_owner, "widget", None) if _owner else None
        if _w is not None and not (hasattr(_w, "p_from") and hasattr(_w, "p_to")):
            from PyQt6.QtCore import QRectF
            if self.polygon_points_sheet is not None:
                # Khôi phục _rect về kích thước thật khớp với model["p00.."] trước khi co giãn
                # sang (w_used, h_used), tránh live preview trước đó làm bỏ qua bước scale đỉnh.
                _w._preview_points = None
                _w._preview_is_closed = None
                if not getattr(self.polygon_points_sheet, "_vertex_count_changed", False):
                    _base_w = float(st.get("raw_w", _w._rect.width()))
                    _base_h = float(st.get("raw_h", _w._rect.height()))
                    _prev_sc = getattr(_w, "_scaling_points", False)
                    _prev_nw = getattr(_w, "_preview_no_model_write", False)
                    _w._scaling_points = True
                    _w._preview_no_model_write = True
                    try:
                        _w.setRect(QRectF(-_base_w / 2.0, -_base_h / 2.0, _base_w, _base_h), update_pivot=False)
                    finally:
                        _w._scaling_points = _prev_sc
                        _w._preview_no_model_write = _prev_nw
            if hasattr(_w, "_rect") and (abs(_w._rect.width() - w_used) > 1e-9 or abs(_w._rect.height() - h_used) > 1e-9):
                _w.setRect(QRectF(-w_used / 2.0, -h_used / 2.0, w_used, h_used), update_pivot=False)
            if hasattr(_w, "_has_custom_points") and not model.get_bool("is_custom_triangle", False) and hasattr(_w, "_calc_orientation_points"):
                _w._has_custom_points = False
                _w._points = _w._calc_orientation_points()
            if self.angles is not None:
                if model.contains("angle") and hasattr(_w, "set_angle_rad"):
                    _w.set_angle_rad(float(model.get_double("angle", 0.0)))
                if getattr(_w, "supports_shear", False):
                    _w.set_shear_deg(float(model.get_double("shearangle", 0.0) or 0.0))

        off_x, off_y = self._anchor_offset_scene(_w, _anch, w_used, h_used)

        # --- Gốc Delta (X0, Y0): anchor = center + off ---
        rel = self._delta_enabled()
        fallback_ax = float(model.get(ATTR_X, 0)) + 0.5 * w_used + off_x
        fallback_ay = float(model.get(ATTR_Y, 0)) + 0.5 * h_used + off_y
        fb_ux, fb_uy = frame.from_scene(fallback_ax, fallback_ay)
        if rel and self.edit_x0.text().strip() == st.get("x0") and st.get("rel") and "raw_base_x" in st:
            base_x = float(st["raw_base_x"])
        elif rel:
            base_x = frame.to_scene(self._parse_float(self.edit_x0.text(), fb_ux), 0.0)[0]
        else:
            base_x = 0.0
        if rel and self.edit_y0.text().strip() == st.get("y0") and st.get("rel") and "raw_base_y" in st:
            base_y = float(st["raw_base_y"])
        elif rel:
            base_y = frame.to_scene(0.0, self._parse_float(self.edit_y0.text(), fb_uy))[1]
        else:
            base_y = 0.0
        if rel:
            model.put(ATTR_POS_RELATIVE, 1)
            model.put(ATTR_BASE_X, int(base_x) if float(base_x).is_integer() else base_x)
            model.put(ATTR_BASE_Y, int(base_y) if float(base_y).is_integer() else base_y)
        else:
            model.remove(ATTR_POS_RELATIVE)
            model.remove(ATTR_BASE_X)
            model.remove(ATTR_BASE_Y)

        # Lưu X: X = tọa độ CHÍNH điểm neo -> center = ax - off_x -> tl_x = (ax - off_x) - w/2
        tx = self.edit_x.text().strip()
        try:
            delta_x = float(tx.replace(",", "."))
            if (tx == st.get("x") and rel == st.get("rel")
                    and _anch == st.get("anchor") and st.get("raw_ax") is not None
                    and (not rel or self.edit_x0.text().strip() == st.get("x0"))):
                ax = float(st["raw_ax"])
            elif rel:
                ax = base_x + frame.delta_to_scene(delta_x, 0.0)[0]
            else:
                ax = frame.to_scene(delta_x, 0.0)[0]
            tl_x = (ax - off_x) - 0.5 * w_used
            model.put(ATTR_X, int(tl_x) if float(tl_x).is_integer() else tl_x)
            model.remove(ATTR_TERM_X)
        except ValueError:
            if tx:
                model.put(ATTR_TERM_X, tx)
            else:
                model.remove(ATTR_TERM_X)
            if rel:
                tl_x = (base_x - off_x) - 0.5 * w_used
                model.put(ATTR_X, int(tl_x) if float(tl_x).is_integer() else tl_x)

        # Lưu Y: quy đổi qua active_coord_frame() trước khi trừ off_y
        ty = self.edit_y.text().strip()
        try:
            delta_y = float(ty.replace(",", "."))
            if (ty == st.get("y") and rel == st.get("rel")
                    and _anch == st.get("anchor") and st.get("raw_ay") is not None
                    and (not rel or self.edit_y0.text().strip() == st.get("y0"))):
                ay = float(st["raw_ay"])
            elif rel:
                ay = base_y + frame.delta_to_scene(0.0, delta_y)[1]
            else:
                ay = frame.to_scene(0.0, delta_y)[1]
            tl_y = (ay - off_y) - 0.5 * h_used
            model.put(ATTR_Y, int(tl_y) if float(tl_y).is_integer() else tl_y)
            model.remove(ATTR_TERM_Y)
        except ValueError:
            if ty:
                model.put(ATTR_TERM_Y, ty)
            else:
                model.remove(ATTR_TERM_Y)
            if rel:
                tl_y = (base_y - off_y) - 0.5 * h_used
                model.put(ATTR_Y, int(tl_y) if float(tl_y).is_integer() else tl_y)

        # Đồng bộ cache p*_x/y (nếu model từng có ở chế độ tĩnh) để chuyển sang Points không bị lệch
        if self._built_point_sheets():
            for ps in self._built_point_sheets():
                ps.save_properties(model, force=False)
        elif self.polygon_points_sheet is not None:
            if _w is not None and hasattr(_w, "setPos") and hasattr(_w, "pos_from_model_xy"):
                if model.contains(ATTR_X) and model.contains(ATTR_Y):
                    _prev_ign = getattr(_w, "_ignore_position_change", False)
                    _w._ignore_position_change = True
                    try:
                        _w.setPos(_w.pos_from_model_xy(float(model.get(ATTR_X)), float(model.get(ATTR_Y))))
                    finally:
                        _w._ignore_position_change = _prev_ign
            if _w is not None and hasattr(_w, "sync_point_binding_cache_from_geometry"):
                _w.sync_point_binding_cache_from_geometry()

    def _load_fromto_formula(self, model: WidgetModel):
        """Nạp toàn bộ công thức & toạ độ cho vật 2 điểm mút trên trang Formula."""
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        edits = (
            self.edit_start_x, self.edit_start_y,
            self.edit_end_x, self.edit_end_y,
            self.edit_length, self.edit_end_angle,
        )
        for ed in edits:
            ed.set_allowed_variables(exported_vars, model_variables=all_vars)

        frame = self.active_coord_frame()
        pt_from = model.get_point(ATTR_FROM, (0.0, 0.0)) or (0.0, 0.0)
        pt_to = model.get_point(ATTR_TO, (100.0, 0.0)) or (100.0, 0.0)
        fx, fy = float(pt_from[0]), float(pt_from[1])
        tx, ty = float(pt_to[0]), float(pt_to[1])
        ufx, ufy = frame.from_scene(fx, fy)
        utx, uty = frame.from_scene(tx, ty)
        length, ang_rad = frame.polar_from_scene(tx - fx, ty - fy)

        self.rb_fromto_rad.blockSignals(True)
        self.rb_fromto_deg.blockSignals(True)
        self.rb_fromto_rad.setChecked(True)
        self._fromto_angle_is_rad = True
        self.rb_fromto_rad.blockSignals(False)
        self.rb_fromto_deg.blockSignals(False)

        self.edit_start_x.set_current_value(ufx)
        self.edit_start_y.set_current_value(ufy)
        self.edit_end_x.set_current_value(utx)
        self.edit_end_y.set_current_value(uty)
        self.edit_length.set_current_value(length)
        self.edit_end_angle.set_current_value(ang_rad)

        sx_term = model.get_string(ATTR_START_X_TERM, "")
        sy_term = model.get_string(ATTR_START_Y_TERM, "")
        ex_term = model.get_string(ATTR_END_X_TERM, "")
        ey_term = model.get_string(ATTR_END_Y_TERM, "")
        len_term = model.get_string(ATTR_TERM_LENGTH, "")
        ang_term = model.get_string(ATTR_TERM_ANGLE, "")

        self.edit_start_x.setText(sx_term if sx_term else self._fmt(ufx))
        self.edit_start_y.setText(sy_term if sy_term else self._fmt(ufy))
        self.edit_end_x.setText(ex_term if ex_term else self._fmt(utx))
        self.edit_end_y.setText(ey_term if ey_term else self._fmt(uty))
        self.edit_length.setText(len_term if len_term else self._fmt(length))
        if ang_term:
            ang_disp, ang_was_deg = unwrap_deg_angle_term(ang_term)
            if ang_was_deg:
                self.rb_fromto_rad.blockSignals(True)
                self.rb_fromto_deg.blockSignals(True)
                self.rb_fromto_deg.setChecked(True)
                self.rb_fromto_rad.setChecked(False)
                self._fromto_angle_is_rad = False
                self.rb_fromto_rad.blockSignals(False)
                self.rb_fromto_deg.blockSignals(False)
            self.edit_end_angle.setText(ang_disp)
        else:
            self.edit_end_angle.setText(self._fmt(ang_rad))

        for ed in edits:
            ed.normalize_self_refs()

        is_polar = bool(
            model.get_int(ATTR_IS_POLAR, 0)
            or (bool(len_term or ang_term) and not (ex_term or ey_term))
        )
        self.rb_fromto_cart.blockSignals(True)
        self.rb_fromto_polar.blockSignals(True)
        self.rb_fromto_polar.setChecked(is_polar)
        self.rb_fromto_cart.setChecked(not is_polar)
        self.rb_fromto_cart.blockSignals(False)
        self.rb_fromto_polar.blockSignals(False)
        self._fromto_cart_box.setVisible(not is_polar)
        self._fromto_polar_box.setVisible(is_polar)

        self._loaded_fromto_state = {
            "x1": self.edit_start_x.text().strip(),
            "y1": self.edit_start_y.text().strip(),
            "x2": self.edit_end_x.text().strip(),
            "y2": self.edit_end_y.text().strip(),
            "len": self.edit_length.text().strip(),
            "ang": self.edit_end_angle.text().strip(),
            "polar": is_polar,
            "raw_fx": fx, "raw_fy": fy,
            "raw_tx": tx, "raw_ty": ty,
            "raw_len": length, "raw_ang": ang_rad,
        }

        _owner = self.get_owner()
        _w = getattr(_owner, "widget", None) if _owner else None
        if self._dual_mode and _w is not None and hasattr(_w, "effective_pos_source"):
            initial_source = _w.effective_pos_source()
        else:
            initial_source = POS_SOURCE_POINTS
        self._initial_pos_source = initial_source
        self.set_pos_source(initial_source, sync_refit=False)
        self._update_coordsys_badge(frame)

    def _save_fromto_formula(self, model: WidgetModel):
        """Lưu công thức & toạ độ từ trang Formula của vật 2 điểm mút."""
        model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
        for ed in (
            self.edit_start_x, self.edit_start_y,
            self.edit_end_x, self.edit_end_y,
            self.edit_length, self.edit_end_angle,
        ):
            ed.normalize_self_refs()

        st = getattr(self, "_loaded_fromto_state", None) or {}
        frame = self.active_coord_frame()
        pt_from = model.get_point(ATTR_FROM, (0.0, 0.0)) or (0.0, 0.0)
        pt_to = model.get_point(ATTR_TO, (100.0, 0.0)) or (100.0, 0.0)
        fx, fy = float(pt_from[0]), float(pt_from[1])
        tx, ty = float(pt_to[0]), float(pt_to[1])

        # 1. Điểm đầu P1 (X1, Y1)
        s_x1 = self.edit_start_x.text().strip()
        try:
            v = float(s_x1.replace(",", "."))
            fx = float(st["raw_fx"]) if (s_x1 == st.get("x1") and "raw_fx" in st) else frame.to_scene(v, 0.0)[0]
            model.remove(ATTR_START_X_TERM)
        except ValueError:
            if s_x1:
                model.put(ATTR_START_X_TERM, s_x1)
            else:
                model.remove(ATTR_START_X_TERM)

        s_y1 = self.edit_start_y.text().strip()
        try:
            v = float(s_y1.replace(",", "."))
            fy = float(st["raw_fy"]) if (s_y1 == st.get("y1") and "raw_fy" in st) else frame.to_scene(0.0, v)[1]
            model.remove(ATTR_START_Y_TERM)
        except ValueError:
            if s_y1:
                model.put(ATTR_START_Y_TERM, s_y1)
            else:
                model.remove(ATTR_START_Y_TERM)

        # 2. Điểm cuối P2 (Cartesian hoặc Polar)
        is_polar = bool(self.rb_fromto_polar is not None and self.rb_fromto_polar.isChecked())
        if not is_polar:
            model.put(ATTR_IS_POLAR, 0)
            model.remove(ATTR_TERM_LENGTH)
            model.remove(ATTR_TERM_ANGLE)

            s_x2 = self.edit_end_x.text().strip()
            try:
                v = float(s_x2.replace(",", "."))
                tx = float(st["raw_tx"]) if (s_x2 == st.get("x2") and "raw_tx" in st) else frame.to_scene(v, 0.0)[0]
                model.remove(ATTR_END_X_TERM)
            except ValueError:
                if s_x2:
                    model.put(ATTR_END_X_TERM, s_x2)
                else:
                    model.remove(ATTR_END_X_TERM)

            s_y2 = self.edit_end_y.text().strip()
            try:
                v = float(s_y2.replace(",", "."))
                ty = float(st["raw_ty"]) if (s_y2 == st.get("y2") and "raw_ty" in st) else frame.to_scene(0.0, v)[1]
                model.remove(ATTR_END_Y_TERM)
            except ValueError:
                if s_y2:
                    model.put(ATTR_END_Y_TERM, s_y2)
                else:
                    model.remove(ATTR_END_Y_TERM)
        else:
            model.put(ATTR_IS_POLAR, 1)
            model.remove(ATTR_END_X_TERM)
            model.remove(ATTR_END_Y_TERM)

            use_len, use_ang = frame.polar_from_scene(tx - fx, ty - fy)
            s_len = self.edit_length.text().strip()
            try:
                v = float(s_len.replace(",", "."))
                use_len = float(st["raw_len"]) if (s_len == st.get("len") and "raw_len" in st) else v
                model.remove(ATTR_TERM_LENGTH)
            except ValueError:
                if s_len:
                    model.put(ATTR_TERM_LENGTH, s_len)
                else:
                    model.remove(ATTR_TERM_LENGTH)

            s_ang = self.edit_end_angle.text().strip()
            in_deg = bool(self.rb_fromto_deg is not None and self.rb_fromto_deg.isChecked())
            try:
                v = float(s_ang.replace(",", "."))
                if s_ang == st.get("ang") and not in_deg and "raw_ang" in st:
                    use_ang = float(st["raw_ang"])
                else:
                    use_ang = math.radians(v) if in_deg else v
                model.remove(ATTR_TERM_ANGLE)
            except ValueError:
                if s_ang:
                    model.put(ATTR_TERM_ANGLE, f"({s_ang})*pi/180" if in_deg else s_ang)
                else:
                    model.remove(ATTR_TERM_ANGLE)

            dsx, dsy = frame.polar_to_scene(use_len, use_ang)
            tx = fx + dsx
            ty = fy + dsy

        model.set_point(ATTR_FROM, fx, fy)
        model.set_point(ATTR_TO, tx, ty)
        model.put(ATTR_X, fx)
        model.put(ATTR_Y, fy)

        # Nếu có công thức XÁC ĐỊNH (vd '<Ball>.centerx'), cập nhật ngay ATTR_FROM/ATTR_TO
        # theo giá trị giải được để widget nhảy đúng vị trí ngay khi lưu (không chờ Play).
        widget = self._resolve_owner_widget()
        if widget is not None and hasattr(widget, "_finite_term_value") and hasattr(widget, "_endpoint_targets_scene"):
            ex1 = widget._finite_term_value(model.get_string(ATTR_START_X_TERM, ""), {}, True)
            ey1 = widget._finite_term_value(model.get_string(ATTR_START_Y_TERM, ""), {}, False)
            ex2 = widget._finite_term_value(model.get_string(ATTR_END_X_TERM, ""), {}, True)
            ey2 = widget._finite_term_value(model.get_string(ATTR_END_Y_TERM, ""), {}, False)
            elen = widget._finite_term_value(model.get_string(ATTR_TERM_LENGTH, ""), {}, True)
            eang = widget._finite_term_value(model.get_string(ATTR_TERM_ANGLE, ""), {}, False)
            # Đảm bảo endpoint hiện tại trùng (fx, fy)/(tx, ty) vừa nhập cho các trục hằng số.
            if hasattr(widget, "set_endpoints"):
                widget.set_endpoints(QPointF(fx, fy), QPointF(tx, ty), commit_model=False)
            pts = widget._endpoint_targets_scene(
                ex1, ey1, ex2, ey2, length=elen, angle=eang,
                polar=is_polar, coord_frame=frame,
            )
            if pts is not None:
                model.set_point(ATTR_FROM, pts[0].x(), pts[0].y())
                model.set_point(ATTR_TO, pts[1].x(), pts[1].y())
                model.put(ATTR_X, pts[0].x())
                model.put(ATTR_Y, pts[0].y())

        if self._built_point_sheets():
            for ps in self._built_point_sheets():
                ps.save_properties(model, force=False)

    # ------------------------------------------------------------------
    # Đồng bộ khi người dùng đổi Coordinate system trong PropertyDialog
    # ------------------------------------------------------------------
    def _update_coordsys_badge(self, frame: Optional[CoordFrame] = None):
        """Hiển thị nhãn gọn báo hệ trục đang dùng (ẩn khi là Screen coordinates)."""
        badge = getattr(self, "_lbl_coordsys_badge", None)
        if badge is None:
            return
        fr = frame if frame is not None else self.active_coord_frame()
        cs_name, _cs_idx = self.active_coordsys_key()
        if fr.is_screen and not cs_name:
            badge.setVisible(False)
            badge.setText("")
        else:
            lbl = fr.label or cs_name
            badge.setText(tr("dialog.coordsys_badge", "Coords: {name}", name=lbl))
            badge.setVisible(True)
        self._update_cross_coordsys_hint()

    def _update_cross_coordsys_hint(self):
        """Hiện dòng chú thích mờ khi công thức @o tham chiếu vật thuộc hệ quy chiếu khác."""
        lbl = getattr(self, "_lbl_cross_coordsys_hint", None)
        if lbl is None:
            return
        if self.is_points_only or self.current_pos_source() != POS_SOURCE_LOCATION:
            lbl.setVisible(False)
            lbl.setText("")
            return
        scene = self._resolve_scene_for_owner()
        owner_w = self._resolve_owner_widget()
        if scene is None:
            lbl.setVisible(False)
            return
        from gui.widget.widget import Widget
        names = set()
        for it in scene.items():
            if not isinstance(it, Widget) or it is owner_w:
                continue
            nm = str(getattr(it, "name", "") or "").strip()
            if nm:
                names.add(nm)
        refs = extract_refs(self._location_terms(), {n.lower() for n in names}) if names else set()
        hint = format_coordsys_cross_hint(scene, owner_w, self.active_coordsys_key(), refs)
        lbl.setText(hint)
        lbl.setVisible(bool(hint))

    def on_coordsys_changed(self, old_frame: CoordFrame, new_frame: CoordFrame):
        """Quy đổi toàn bộ ô số tĩnh từ old_frame -> scene -> new_frame; giữ nguyên công thức."""
        prev_loading = getattr(self, "_loading_sheet", False)
        self._loading_sheet = True
        has_block_formula = False
        has_size_formula = False
        has_fromto_formula = False
        try:
            # 1. Block mode
            if not self.is_points_only and not self._is_fromto and self.edit_x is not None:
                st = getattr(self, "_loaded_state", None)
                rel = self._delta_enabled()
                base_x = base_y = 0.0
                if rel:
                    tx0 = self.edit_x0.text().strip()
                    ty0 = self.edit_y0.text().strip()
                    if st is not None and tx0 == st.get("x0") and "raw_base_x" in st:
                        base_x = float(st["raw_base_x"])
                    elif tx0:
                        base_x = old_frame.to_scene(self._parse_float(tx0, 0.0), 0.0)[0]
                    if st is not None and ty0 == st.get("y0") and "raw_base_y" in st:
                        base_y = float(st["raw_base_y"])
                    elif ty0:
                        base_y = old_frame.to_scene(0.0, self._parse_float(ty0, 0.0))[1]
                    nbux, nbuy = new_frame.from_scene(base_x, base_y)
                    if tx0:
                        ntx0 = self._fmt(nbux)
                        self.edit_x0.setText(ntx0)
                        if st is not None:
                            st["x0"] = ntx0
                            st["raw_base_x"] = base_x
                    if ty0:
                        nty0 = self._fmt(nbuy)
                        self.edit_y0.setText(nty0)
                        if st is not None:
                            st["y0"] = nty0
                            st["raw_base_y"] = base_y

                tx = self.edit_x.text().strip()
                if _is_static_number(tx):
                    vx = float(tx.replace(",", "."))
                    if st is not None and tx == st.get("x") and st.get("raw_ax") is not None:
                        ax = float(st["raw_ax"])
                    elif rel:
                        ax = base_x + old_frame.delta_to_scene(vx, 0.0)[0]
                    else:
                        ax = old_frame.to_scene(vx, 0.0)[0]
                    nux = new_frame.delta_from_scene(ax - base_x, 0.0)[0] if rel else new_frame.from_scene(ax, 0.0)[0]
                    ntx = self._fmt(nux)
                    self.edit_x.blockSignals(True)
                    self.edit_x.setText(ntx)
                    self.edit_x.blockSignals(False)
                    self.edit_x.set_current_value(nux)
                    if st is not None:
                        st["x"] = ntx
                        st["raw_ax"] = ax
                elif tx:
                    has_block_formula = True

                ty = self.edit_y.text().strip()
                if _is_static_number(ty):
                    vy = float(ty.replace(",", "."))
                    if st is not None and ty == st.get("y") and st.get("raw_ay") is not None:
                        ay = float(st["raw_ay"])
                    elif rel:
                        ay = base_y + old_frame.delta_to_scene(0.0, vy)[1]
                    else:
                        ay = old_frame.to_scene(0.0, vy)[1]
                    nuy = new_frame.delta_from_scene(0.0, ay - base_y)[1] if rel else new_frame.from_scene(0.0, ay)[1]
                    nty = self._fmt(nuy)
                    self.edit_y.blockSignals(True)
                    self.edit_y.setText(nty)
                    self.edit_y.blockSignals(False)
                    self.edit_y.set_current_value(nuy)
                    if st is not None:
                        st["y"] = nty
                        st["raw_ay"] = ay
                elif ty:
                    has_block_formula = True

                if self.edit_w is not None:
                    tw = self.edit_w.text().strip()
                    if _is_static_number(tw):
                        vw = float(tw.replace(",", "."))
                        sw = float(st["raw_w"]) if (st is not None and tw == st.get("w") and "raw_w" in st) else old_frame.size_to_scene(vw, 0.0)[0]
                        nuw = new_frame.size_from_scene(sw, 0.0)[0]
                        ntw = self._fmt(nuw)
                        self.edit_w.blockSignals(True)
                        self.edit_w.setText(ntw)
                        self.edit_w.blockSignals(False)
                        self.edit_w.set_current_value(nuw)
                        if st is not None:
                            st["w"] = ntw
                            st["raw_w"] = sw
                    elif tw:
                        has_size_formula = True

                if self.edit_h is not None:
                    th = self.edit_h.text().strip()
                    if _is_static_number(th):
                        vh = float(th.replace(",", "."))
                        sh = float(st["raw_h"]) if (st is not None and th == st.get("h") and "raw_h" in st) else old_frame.size_to_scene(0.0, vh)[1]
                        nuh = new_frame.size_from_scene(0.0, sh)[1]
                        nth = self._fmt(nuh)
                        self.edit_h.blockSignals(True)
                        self.edit_h.setText(nth)
                        self.edit_h.blockSignals(False)
                        self.edit_h.set_current_value(nuh)
                        if st is not None:
                            st["h"] = nth
                            st["raw_h"] = sh
                    elif th:
                        has_size_formula = True

            # 2. From-to mode
            elif not self.is_points_only and self._is_fromto and self.edit_start_x is not None:
                st = getattr(self, "_loaded_fromto_state", None)
                fx = float(st["raw_fx"]) if (st and "raw_fx" in st) else 0.0
                fy = float(st["raw_fy"]) if (st and "raw_fy" in st) else 0.0
                tx = float(st["raw_tx"]) if (st and "raw_tx" in st) else 0.0
                ty = float(st["raw_ty"]) if (st and "raw_ty" in st) else 0.0

                def _conv_axis(ed, key_txt, key_raw, cur_raw, is_x):
                    nonlocal has_fromto_formula
                    s = ed.text().strip()
                    if _is_static_number(s):
                        v = float(s.replace(",", "."))
                        raw = float(st[key_raw]) if (st and s == st.get(key_txt) and key_raw in st) else (
                            old_frame.to_scene(v, 0.0)[0] if is_x else old_frame.to_scene(0.0, v)[1]
                        )
                        nu = new_frame.from_scene(raw, 0.0)[0] if is_x else new_frame.from_scene(0.0, raw)[1]
                        ns = self._fmt(nu)
                        ed.blockSignals(True)
                        ed.setText(ns)
                        ed.blockSignals(False)
                        ed.set_current_value(nu)
                        if st is not None:
                            st[key_txt] = ns
                            st[key_raw] = raw
                        return raw
                    if s:
                        has_fromto_formula = True
                    return cur_raw

                fx = _conv_axis(self.edit_start_x, "x1", "raw_fx", fx, True)
                fy = _conv_axis(self.edit_start_y, "y1", "raw_fy", fy, False)
                tx = _conv_axis(self.edit_end_x, "x2", "raw_tx", tx, True)
                ty = _conv_axis(self.edit_end_y, "y2", "raw_ty", ty, False)

                s_len = self.edit_length.text().strip()
                s_ang = self.edit_end_angle.text().strip()
                in_deg = bool(self.rb_fromto_deg is not None and self.rb_fromto_deg.isChecked())
                if _is_static_number(s_len) and _is_static_number(s_ang):
                    if st and s_len == st.get("len") and s_ang == st.get("ang") and not in_deg:
                        dsx, dsy = tx - fx, ty - fy
                    else:
                        ol = float(s_len.replace(",", "."))
                        oa = float(s_ang.replace(",", "."))
                        oa_rad = math.radians(oa) if in_deg else oa
                        dsx, dsy = old_frame.polar_to_scene(ol, oa_rad)
                    nl, na_rad = new_frame.polar_from_scene(dsx, dsy)
                    na_disp = math.degrees(na_rad) if in_deg else na_rad
                    nsl, nsa = self._fmt(nl), self._fmt(na_disp)
                    self.edit_length.blockSignals(True)
                    self.edit_length.setText(nsl)
                    self.edit_length.blockSignals(False)
                    self.edit_length.set_current_value(nl)
                    self.edit_end_angle.blockSignals(True)
                    self.edit_end_angle.setText(nsa)
                    self.edit_end_angle.blockSignals(False)
                    self.edit_end_angle.set_current_value(na_rad)
                    if st is not None:
                        st["len"] = nsl
                        st["ang"] = nsa
                        st["raw_len"] = nl
                        st["raw_ang"] = na_rad
                else:
                    if s_len and not _is_static_number(s_len):
                        has_fromto_formula = True
                    if s_ang and not _is_static_number(s_ang):
                        has_fromto_formula = True

            # 3. Các sheet/panel con
            if self._poly_formula_vertices_panel is not None:
                self._poly_formula_vertices_panel.on_coordsys_changed(old_frame, new_frame)
            for ps in self._built_point_sheets():
                if hasattr(ps, "on_coordsys_changed") and callable(ps.on_coordsys_changed):
                    ps.on_coordsys_changed(old_frame, new_frame)
            if self.polygon_points_sheet is not None and hasattr(self.polygon_points_sheet, "on_coordsys_changed"):
                self.polygon_points_sheet.on_coordsys_changed(old_frame, new_frame)

            self._update_coordsys_badge(new_frame)
        finally:
            self._loading_sheet = prev_loading

        if self.current_pos_source() == POS_SOURCE_LOCATION:
            if has_block_formula:
                self._live_preview_location(force=True)
            if has_size_formula:
                self._live_preview_size(force=True)
            if has_fromto_formula:
                self._live_preview_fromto(force=True)
