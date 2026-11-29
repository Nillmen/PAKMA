"""
Ánh xạ từ OrtSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.

0.7.6: tab này gộp vị trí + kích thước + góc xoay thành MỘT tab "Geometry"
(Position / Anchor / Size / Rotation), thay cho hai tab Location + Angle
trước đây. Vị trí tương đối (Δ), gốc X₀/Y₀ và góc xiên (shear) được đưa vào
mục "Advanced" thu gọn — cơ chế backend giữ nguyên, chỉ đổi chỗ hiển thị.
"""
import math
from typing import Optional
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox,
    QToolButton, QWidget, QCheckBox, QRadioButton, QButtonGroup, QStackedWidget,
    QSizePolicy,
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.dlg.simple_location_panel import SimpleLocationPanel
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
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_SELF_ANCHOR, SELF_ANCHOR_GRID, SELF_ANCHOR_DEFAULT,
    ATTR_POS_RELATIVE, ATTR_BASE_X, ATTR_BASE_Y,
    ATTR_TERM_ANGLE, ATTR_TERM_SHEAR_ANGLE, ATTR_SHEAR_ANGLE, ATTR_ANGLE,
    LBL_INPUT_MODE, LBL_MODE_SIMPLE, LBL_MODE_FORMULA, LBL_LOCATION_REDUCE_HINT,
    LOCATION_MODE_SIMPLE, LOCATION_MODE_FORMULA, ATTR_LOCATION_MODE,
    ATTR_POS_SOURCE, POS_SOURCE_POINTS, POS_SOURCE_LOCATION,
    LBL_POS_SOURCE, LBL_POS_SOURCE_POINTS, LBL_POS_SOURCE_POINTS_TRI,
    LBL_POS_SOURCE_POINTS_POLY, LBL_POS_SOURCE_POINT_SINGLE,
    LBL_POS_SOURCE_LOCATION, LBL_SELECT_POINT,
)
from util import scene_index
from util.coord_convention import y_scene_to_user, y_user_to_scene
from util.i18n import tr
from util.math_util import format_number, wrap_shear_deg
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
            self.edit_angle.setText(angleterm)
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
            val = float(ta)
            if (ta == getattr(self, "_loaded_angle_text", None)
                    and self.rad_deg.isChecked() == getattr(self, "_loaded_angle_is_deg", None)
                    and hasattr(self, "_loaded_angle_rad")):
                model.put(ATTR_ANGLE, self._loaded_angle_rad)
            else:
                model.put(ATTR_ANGLE, math.radians(val) if self.rad_deg.isChecked() else val)
            model.remove(ATTR_TERM_ANGLE)
        except ValueError:
            if ta:
                model.put(ATTR_TERM_ANGLE, ta)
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
        self._supports_points = bool(getattr(owner_widget, "supports_point_binding", False))
        self.is_points_only = bool(
            points_only
            or (owner_widget is not None
                and hasattr(owner_widget, "is_point_only_widget")
                and owner_widget.is_point_only_widget())
        )
        self._dual_mode = self._supports_points and not self.is_points_only
        self._initial_pos_source = POS_SOURCE_POINTS if self._supports_points else POS_SOURCE_LOCATION

        self.point_sheets = {}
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
        self._simple_page = None
        self._input_stack = None
        self._formula_page = None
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
        self._syncing_simple = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # Thanh chuyển chế độ nguồn điều khiển duy nhất (chỉ hiện với widget hỗ trợ cả 2)
        if self._dual_mode:
            self._pos_source_row = self._build_pos_source_row(self, owner_widget)
            layout.addWidget(self._pos_source_row)

        self._pos_source_stack = QStackedWidget(self)
        if self._supports_points:
            self._points_page = self._build_points_page(owner_widget)
            self._pos_source_stack.addWidget(self._points_page)

        if not self.is_points_only:
            self._location_page = self._build_location_page(owner_widget)
            self._pos_source_stack.addWidget(self._location_page)

        layout.addWidget(self._pos_source_stack)

        # Khung Góc xoay + mục "Advanced" thu gọn (giữ nguyên 100% cho widget khối)
        if not self.is_points_only:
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
            _adv_v.addWidget(QLabel(tr(
                "dialog.advanced_tip",
                "Relative position (Δ) and shear angle — rarely needed, hidden by default."),
                self._adv_panel))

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
            self.register_input_target(self.edit_w)
            self.register_input_target(self.edit_h)
            if self.angles is not None:
                self.register_input_target(self.angles.edit_angle)
                if self.angles.edit_shear is not None:
                    self.register_input_target(self.angles.edit_shear)

            self.edit_x.validation_changed.connect(self._live_preview_location)
            self.edit_y.validation_changed.connect(self._live_preview_location)

            self.edit_x.set_result_label(self.res_x)
            self.edit_y.set_result_label(self.res_y)
            self.edit_w.set_result_label(self.res_w)
            self.edit_h.set_result_label(self.res_h)

        layout.addStretch()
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
            self.polygon_points_sheet = PolygonPointsSheet(owner=self.owner, parent=page)
            lay.addWidget(self.polygon_points_sheet, 1)
            return page

        from gui.dlg.point_binding_sheet import PointBindingSheet
        pts = tuple(getattr(owner_widget, "point_names", ("P1", "P2")) or ("P1", "P2"))
        geom = owner_widget.point_adapter() if (owner_widget is not None and hasattr(owner_widget, "point_adapter")) else None

        self._point_stack = QStackedWidget(page)
        for p_name in pts:
            ps = PointBindingSheet(
                owner=self.owner,
                point_name=p_name,
                geometry=geom,
                points=pts,
                parent=self._point_stack,
            )
            # Bỏ lề ngoài thừa vì OrtSheet đã có lề chung.
            if ps.layout() is not None:
                ps.layout().setContentsMargins(0, 0, 0, 0)
            self.point_sheets[p_name] = ps
            self._point_stack.addWidget(ps)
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

    def _build_location_page(self, owner_widget) -> QWidget:
        """Trang 1 điểm & Kích thước (Position + Anchor 3x3 + Size)."""
        page = QWidget(self._pos_source_stack)
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)

        # 1. Khung Vị trí (Position: X, Y + neo 3x3)
        box_loc = self.create_sub_panel(tr('dialog.grp_position', GRP_POSITION))
        grid_loc = QGridLayout(box_loc)
        grid_loc.setContentsMargins(12, 16, 12, 12)
        grid_loc.setHorizontalSpacing(10)
        grid_loc.setVerticalSpacing(8)

        grid_loc.addWidget(self._build_mode_row(box_loc), 0, 0, 1, 3)

        self._input_stack = QStackedWidget(box_loc)
        self._formula_page = QWidget(self._input_stack)
        grid_f = QGridLayout(self._formula_page)
        grid_f.setContentsMargins(0, 0, 0, 0)
        grid_f.setHorizontalSpacing(10)
        grid_f.setVerticalSpacing(8)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), self._formula_page)
        self.edit_x = FormulaLineEdit(self._formula_page, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="100, x(t)..."))
        self.res_x = QLabel("", self._formula_page)
        self.res_x.setObjectName("formulaResultLabel")
        grid_f.addWidget(lbl_x, 0, 0)
        grid_f.addWidget(self.edit_x, 0, 1)
        grid_f.addWidget(self.res_x, 0, 2)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), self._formula_page)
        self.edit_y = FormulaLineEdit(self._formula_page, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="150, y(t)..."))
        self.res_y = QLabel("", self._formula_page)
        self.res_y.setObjectName("formulaResultLabel")
        grid_f.addWidget(lbl_y, 1, 0)
        grid_f.addWidget(self.edit_y, 1, 1)
        grid_f.addWidget(self.res_y, 1, 2)

        self._simple_page = SimpleLocationPanel(self._input_stack)
        self._simple_page.changed.connect(self._on_simple_changed)
        self._simple_page.set_anchors(
            bool(getattr(owner_widget, "uses_corner_location_anchors", False)))
        self._input_stack.addWidget(self._formula_page)
        self._input_stack.addWidget(self._simple_page)
        grid_loc.addWidget(self._input_stack, 1, 0, 2, 3)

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
        _abox.addWidget(self._lbl_anchor)
        _abox.addWidget(self._anchor_panel, 0, Qt.AlignmentFlag.AlignHCenter)
        grid_loc.addWidget(self._anchor_box, 1, 3, 2, 1,
                           Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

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
        grid_dim = QGridLayout(box_dim)
        grid_dim.setContentsMargins(12, 16, 12, 12)
        grid_dim.setHorizontalSpacing(10)
        grid_dim.setVerticalSpacing(8)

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

        v.addWidget(box_dim)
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
        if is_pts and self._points_page is not None:
            self._pos_source_stack.setCurrentWidget(self._points_page)
        elif not is_pts and self._location_page is not None:
            self._pos_source_stack.setCurrentWidget(self._location_page)

        if self._points_page is not None:
            self._points_page.setEnabled(is_pts)
        if self._location_page is not None:
            self._location_page.setEnabled(not is_pts)

        # Mục Advanced: Delta chỉ có nghĩa ở chế độ Location; Shear dùng được ở cả hai.
        if self._rel_row is not None:
            self._rel_row.setVisible(not is_pts)
        if self.btn_advanced is not None:
            has_shear = self.angles is not None and self.angles.shear_row is not None
            adv_available = (not is_pts) or has_shear
            self.btn_advanced.setVisible(adv_available)
            if not adv_available and self._adv_panel is not None:
                self._adv_panel.setVisible(False)

        self._update_stack_policies()
        if sync_refit:
            owner = self.get_owner()
            if owner is not None:
                if hasattr(owner, "_update_input_assistance_state"):
                    owner._update_input_assistance_state()
                if hasattr(owner, "_refit_width_to_content"):
                    owner._refit_width_to_content()

    def select_point(self, point_name: str):
        """Chuyển nhanh tới điểm P1/P2/P3 trong trang Đa điểm."""
        if self._point_stack is None or not self.point_sheets:
            return
        ps = self.point_sheets.get(point_name)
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
                    w.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
                else:
                    w.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
            stack.adjustSize()

    def bind_formula_contexts(self):
        super().bind_formula_contexts()
        for ps in self.point_sheets.values():
            if hasattr(ps, "bind_formula_contexts"):
                ps.bind_formula_contexts()
        if self.polygon_points_sheet is not None and hasattr(self.polygon_points_sheet, "bind_formula_contexts"):
            self.polygon_points_sheet.bind_formula_contexts()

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
        base_x = base_y = 0.0
        if self._delta_enabled():
            base_x = self._parse_float(self.edit_x0.text(), 0.0)
            base_y = y_user_to_scene(self._parse_float(self.edit_y0.text(), 0.0))
        widget.preview_location_from_text(self.edit_x.text(), self.edit_y.text(),
                                          anchor_name=self._selected_anchor(),
                                          base_x=base_x, base_y=base_y)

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
                rel = self._delta_enabled()
                base_x = self._parse_float(self.edit_x0.text(), 0.0) if rel else 0.0
                base_y = y_user_to_scene(self._parse_float(self.edit_y0.text(), 0.0)) if rel else 0.0
                self._syncing_simple = True
                try:
                    if x_static:
                        disp_x = self._fmt(new_ax - base_x if rel else new_ax)
                        self.edit_x.setText(disp_x)
                        self.edit_x.set_current_value(new_ax - base_x if rel else new_ax)
                        if st is not None:
                            st["x"] = disp_x
                            st["raw_ax"] = new_ax
                    if y_static:
                        disp_y = self._fmt(y_scene_to_user(new_ay - base_y if rel else new_ay))
                        self.edit_y.setText(disp_y)
                        self.edit_y.set_current_value(y_scene_to_user(new_ay - base_y if rel else new_ay))
                        if st is not None:
                            st["y"] = disp_y
                            st["raw_ay"] = new_ay
                finally:
                    self._syncing_simple = False
                if st is not None:
                    st["anchor"] = new_anchor
                if self._simple_page is not None and self.current_input_mode() == LOCATION_MODE_SIMPLE:
                    self.set_input_mode(LOCATION_MODE_SIMPLE, show_hint=False)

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
            if not self.edit_x0.text().strip():
                self.edit_x0.setText(self._fmt(base_x))
            if not self.edit_y0.text().strip():
                # 0.8.11: ô Y₀ hiển thị Y-hướng-lên -> lật từ scene sang user.
                self.edit_y0.setText(self._fmt(y_scene_to_user(base_y)))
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

    # ---------------------------------------- cách nhập vị trí (0.7.17)
    def current_input_mode(self) -> str:
        """Chế độ nhập đang hiển thị: LOCATION_MODE_SIMPLE | LOCATION_MODE_FORMULA."""
        return (LOCATION_MODE_SIMPLE if self.btn_mode_simple.isChecked()
                else LOCATION_MODE_FORMULA)

    def set_input_mode(self, mode: str, show_hint: bool = True) -> bool:
        """Đổi cách nhập X/Y.

        Sang Công thức luôn được. Sang Đơn giản chỉ được khi công thức hiện
        tại rút gọn được (mỗi trục là một số, hoặc một vật + khoảng dời);
        nếu không thì giữ nguyên Công thức - KHÔNG tự sửa công thức người
        dùng đã gõ - và (tùy chọn) báo một dòng nhắc.
        """
        if mode == LOCATION_MODE_FORMULA:
            self.btn_mode_formula.setChecked(True)
            self.lbl_mode_hint.setText("")
            self._input_stack.setCurrentWidget(self._formula_page)
            return True

        names = self._object_names()
        exported_vars = self.get_exported_variables() if hasattr(self, "get_exported_variables") else []
        all_vars = self.get_all_model_variables() if hasattr(self, "get_all_model_variables") else []
        known_vars = list(dict.fromkeys(list(exported_vars or []) + list(all_vars or [])))
        self._syncing_simple = True
        try:
            self._simple_page.set_objects(names)
            self._simple_page.set_variables(known_vars)
            converted = self._simple_page.set_terms(
                self.edit_x.text(), self.edit_y.text(), names, known_vars=known_vars)
        finally:
            self._syncing_simple = False

        if not converted:
            if show_hint:
                self.lbl_mode_hint.setText(
                    tr('dialog.location_reduce_hint', LBL_LOCATION_REDUCE_HINT))
            self.btn_mode_formula.setChecked(True)
            self._input_stack.setCurrentWidget(self._formula_page)
            return False

        self.btn_mode_simple.setChecked(True)
        self.lbl_mode_hint.setText("")
        self._input_stack.setCurrentWidget(self._simple_page)
        return True

    def _build_mode_row(self, parent) -> QWidget:
        """Hàng chọn cách nhập đặt phía trên hai ô X/Y."""
        row = QWidget(parent)
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        lbl = QLabel(tr('dialog.location_input_mode', LBL_INPUT_MODE), row)
        lbl.setObjectName("geometryModeLabel")
        lay.addWidget(lbl)

        self._mode_group = QButtonGroup(self)
        self.btn_mode_simple = self._mode_button(
            tr('dialog.location_mode_simple', LBL_MODE_SIMPLE), row)
        self.btn_mode_formula = self._mode_button(
            tr('dialog.location_mode_formula', LBL_MODE_FORMULA), row)
        self._mode_group.addButton(self.btn_mode_simple)
        self._mode_group.addButton(self.btn_mode_formula)
        # Trang mặc định của QStackedWidget là Công thức -> nút cũng vậy.
        self.btn_mode_formula.setChecked(True)
        self.btn_mode_simple.clicked.connect(
            lambda: self.set_input_mode(LOCATION_MODE_SIMPLE))
        self.btn_mode_formula.clicked.connect(
            lambda: self.set_input_mode(LOCATION_MODE_FORMULA))
        lay.addWidget(self.btn_mode_simple)
        lay.addWidget(self.btn_mode_formula)

        self.lbl_mode_hint = QLabel("", row)
        self.lbl_mode_hint.setObjectName("geometryModeHint")
        self.lbl_mode_hint.setWordWrap(True)
        lay.addWidget(self.lbl_mode_hint, 1)
        return row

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

    def _on_simple_changed(self):
        """Chế độ Đơn giản vừa đổi -> ghi ngay chuỗi công thức vào xterm/yterm."""
        if self._syncing_simple:
            return
        self._syncing_simple = True
        try:
            self.edit_x.setText(self._simple_page.term_x())
            self.edit_y.setText(self._simple_page.term_y())
        finally:
            self._syncing_simple = False

    def _sync_mode_from_terms(self):
        """Chọn chế độ hiển thị theo dữ liệu vừa nạp (mở hộp thoại: không báo lỗi)."""
        if not self.set_input_mode(LOCATION_MODE_SIMPLE, show_hint=False):
            self.set_input_mode(LOCATION_MODE_FORMULA)

    def _object_names(self) -> list:
        """Tên các vật có thể bám theo: vật khối cùng scene, trừ chính nó.

        Bỏ vật 2 điểm mút (mũi tên/vector/lò xo/thanh) vì chúng không định
        vị bằng OrtSheet - cùng bộ lọc với bảng chống vòng tham chiếu.
        """
        scene = self._resolve_scene_for_owner()
        if scene is None:
            return []
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None

        own_name = (getattr(widget, "name", "") or "").strip().lower()
        names = set()
        for item in scene_index.name_index(scene).values():
            if item is widget:
                continue
            if (getattr(item, "_is_handle", False)
                    or getattr(item, "_is_modifier", False)):
                continue
            if hasattr(item, "p_from") and hasattr(item, "p_to"):
                continue
            name = (getattr(item, "name", "")
                    or getattr(getattr(item, "model", None), "name", "") or "").strip()
            if name and name.lower() != own_name:
                names.add(name)
        return sorted(names, key=str.lower)

    def _selected_anchor(self) -> str:
        """Ten diem neo dang duoc chon: nut luoi 3x3 dang bat, neu khong co thi
        diem neo rieng cua widget (vd dinh tam giac p0/p1/p2/apex), cuoi cung
        fallback center."""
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
        """Dat diem neo dang chon. Diem thuoc luoi 3x3 -> bat nut tuong ung;
        diem rieng cua widget (ngoai luoi) -> bo chon ca 9 nut va giu ten neo
        de luu lai nguyen ven khi bam OK."""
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
        """Noi 4 term vi tri/kich thuoc HIEN TAI trong o nhap (pending, chua luu)."""
        return " ".join([self.edit_x.text(), self.edit_y.text(),
                         self.edit_w.text(), self.edit_h.text()])

    def _detect_location_cycle(self) -> Optional[list]:
        """G: dung do thi phthuoc term cua cac vhat khoi trong scene va kiem tra
        viec luu term cua widget dang sua co KHEP VONG cross-object (A<->B) khong.
        Tra duong di [A, B, A] neu co, nguoc lai None. Gia tri so va ty-quy
        (A->A, do normalize_self_refs dong bang) khong bi tinh la vong."""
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
        for it in scene.items():
            if not isinstance(it, Widget):
                continue
            if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                continue
            if hasattr(it, "p_from") and hasattr(it, "p_to"):
                continue  # widget 2 diem mut: khong dinh vi tri bang OrtSheet
            if not (hasattr(it, "model") and it.model):
                continue
            nm = (getattr(it, "name", "") or getattr(it.model, "name", "") or "").strip().lower()
            if not nm:
                continue
            names.add(nm)
            if it is widget:
                nodes[nm] = self._location_terms()  # van ban dang go (pending)
            else:
                nodes[nm] = " ".join(str(it.model.get_string(k, "") or "") for k in
                                     (ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT))
        names.add(my_name)
        nodes[my_name] = self._location_terms()  # bao dam dung term dang so
        edges = {}
        for nm, text in nodes.items():
            edges[nm] = extract_refs(text, names) - {nm}  # loai ty-quy (normalize xu ly)
        return find_cycle(edges, my_name)

    def validate_all_inputs(self):
        """Mo rong Save Guard theo nguon hinh hoc dang hoat dong."""
        if self.current_pos_source() == POS_SOURCE_POINTS:
            if self.polygon_points_sheet is not None:
                ok, wid, msg = self.polygon_points_sheet.validate_all_inputs()
                if not ok:
                    return ok, wid, msg
            for p_name, ps in self.point_sheets.items():
                ok, wid, msg = ps.validate_all_inputs()
                if not ok:
                    self.select_point(p_name)
                    return ok, wid, msg
            if self.angles is not None:
                for ed in (self.angles.edit_angle, self.angles.edit_shear):
                    if ed is not None and ed.isEnabled() and hasattr(ed, "is_valid") and not ed.is_valid():
                        return False, ed, ed.get_error_message()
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
        # Nạp các sheet Đa điểm nhúng (nếu có)
        for ps in self.point_sheets.values():
            ps.load_properties(model)
        if self.polygon_points_sheet is not None:
            self.polygon_points_sheet.load_properties(model)

        if self.is_points_only:
            self._initial_pos_source = POS_SOURCE_POINTS
            self.set_pos_source(POS_SOURCE_POINTS, sync_refit=False)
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

        # Che do Delta (vi tri tuong doi): goc (X0, Y0) nam trong model, con hai o
        # X/Y chi hien DO DOI so voi goc -> khong bi "nhay" khi chay mo phong.
        rel = bool(model.get_int(ATTR_POS_RELATIVE, 0))
        base_x = self._parse_float(model.get(ATTR_BASE_X, design_ax), design_ax) if rel else 0.0
        base_y = self._parse_float(model.get(ATTR_BASE_Y, design_ay), design_ay) if rel else 0.0
        self.chk_delta.blockSignals(True)
        self.chk_delta.setChecked(rel)
        self.chk_delta.blockSignals(False)
        self.edit_x0.setEnabled(rel)
        self.edit_y0.setEnabled(rel)
        # X₀/Y₀ là tọa độ scene đã lật sang quy ước hiển thị (0.8.11): Y₀ dương
        # nghĩa là gốc nằm PHÍA TRÊN đỉnh trên-trái, ngược với trị lưu trong model.
        self.edit_x0.setText(self._fmt(base_x) if rel else "")
        self.edit_y0.setText(self._fmt(y_scene_to_user(base_y)) if rel else "")

        # Gia tri HIEN TAI tren workspace (diem neo + kich thuoc): dung lam phuong
        # an hien thi khi term UNDETERMINED (vd tham chieu vat da bi xoa).
        self.edit_x.set_current_value(design_ax - base_x if rel else design_ax)
        self.edit_y.set_current_value(
            y_scene_to_user(design_ay - base_y if rel else design_ay))
        self.edit_w.set_current_value(w0)
        self.edit_h.set_current_value(h0)

        # 1. Nap Toa do X (ANCHOR = center + off_x; center -> off_x=0 = cu)
        #    Delta -> o nhap hien DO DOI = vi tri neo - X0.
        xterm = model.get_string(ATTR_TERM_X, "")
        if xterm:
            self.edit_x.setText(xterm)
        else:
            self.edit_x.setText(self._fmt(design_ax - base_x if rel else design_ax))

        # 2. Nap Toa do Y (ANCHOR = center + off_y; center -> off_y=0 = cu)
        #    Toan bo bieu thuc yterm va so thuan deu thong nhat theo quy uoc
        #    Y-huong-len; neu khong co yterm thi doi toa do scene sang Y-len.
        yterm = model.get_string(ATTR_TERM_Y, "")
        if yterm:
            self.edit_y.setText(yterm)
        else:
            self.edit_y.setText(self._fmt(
                y_scene_to_user(design_ay - base_y if rel else design_ay)))

        # 3. Nạp Chiều rộng Width
        wterm = model.get_string(ATTR_TERM_WIDTH, "")
        if wterm:
            self.edit_w.setText(wterm)
        else:
            self.edit_w.setText(self._fmt(w0))

        # 4. Nạp Chiều cao Height
        hterm = model.get_string(ATTR_TERM_HEIGHT, "")
        if hterm:
            self.edit_h.setText(hterm)
        else:
            self.edit_h.setText(self._fmt(h0))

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
            "raw_w": w0,
            "raw_h": h0,
            "raw_ax": design_ax if not xterm else None,
            "raw_ay": design_ay if not yterm else None,
            "raw_base_x": base_x,
            "raw_base_y": base_y,
        }

        # 0.7.17: chon cach HIEN THI trong trang Location theo du lieu vua nap.
        saved_mode = (model.get_string(ATTR_LOCATION_MODE, "") or "").strip().lower()
        if saved_mode == LOCATION_MODE_FORMULA:
            self.set_input_mode(LOCATION_MODE_FORMULA, show_hint=False)
        elif saved_mode == LOCATION_MODE_SIMPLE:
            if not self.set_input_mode(LOCATION_MODE_SIMPLE, show_hint=False):
                self.set_input_mode(LOCATION_MODE_FORMULA)
        else:
            self._sync_mode_from_terms()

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

    def _save_embedded_points(self, model: WidgetModel, force: bool = False):
        """Lưu toàn bộ cấu hình Đa điểm nhúng (PointBindingSheet / PolygonPointsSheet)."""
        if self.polygon_points_sheet is not None:
            self.polygon_points_sheet.save_properties(model, force=force)
            return
        if not self.point_sheets:
            return
        any_dirty = force or any(ps.is_dirty() for ps in self.point_sheets.values())
        if not any_dirty:
            # Không có gì thay đổi: chỉ giữ cache đồng bộ, không ghi đè hình học (0px drift).
            for ps in self.point_sheets.values():
                ps.save_properties(model, force=False)
            return

        from util.point_binding import (
            MODE_ABSOLUTE, point_attr, resolve_point_live, write_binding,
        )
        model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
        sheets_list = list(self.point_sheets.values())
        first = sheets_list[0]
        # 1. Ghi toàn bộ binding + null point của mọi điểm trước để Rel-to đọc đúng điểm kia.
        for ps in sheets_list:
            binding = ps._binding_from_ui()
            write_binding(model, ps.point_name, binding)
            ps._write_null(model, ps.point_name, binding.mode == MODE_ABSOLUTE)

        # 2. Giải tất cả điểm MỘT LẦN và áp vào hình học widget.
        visiting = set()
        coords = {
            p: resolve_point_live(model, p, first._lookup, visiting, first.geometry)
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

        # --- Chế độ 1 điểm & Kích thước (Location + Anchor + Công thức) ---
        if self._dual_mode:
            model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
        for _edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            _edit.normalize_self_refs()
        model.put(ATTR_LOCATION_MODE, self.current_input_mode())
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
        tw = self.edit_w.text().strip()
        try:
            w_val = float(tw)
            if tw == st.get("w") and "raw_w" in st:
                w_val = float(st["raw_w"])
            model.put(ATTR_WIDTH, int(w_val) if w_val.is_integer() else w_val)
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
            h_val = float(th)
            if th == st.get("h") and "raw_h" in st:
                h_val = float(st["raw_h"])
            model.put(ATTR_HEIGHT, int(h_val) if h_val.is_integer() else h_val)
            model.remove(ATTR_TERM_HEIGHT)
            h_used = h_val
        except ValueError:
            if th:
                model.put(ATTR_TERM_HEIGHT, th)
            else:
                model.remove(ATTR_TERM_HEIGHT)
            h_used = float(model.get(ATTR_HEIGHT, 50))

        _owner = self.get_owner()
        _w = getattr(_owner, "widget", None) if _owner else None
        if _w is not None and not (hasattr(_w, "p_from") and hasattr(_w, "p_to")):
            from PyQt6.QtCore import QRectF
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
        if rel and self.edit_x0.text().strip() == st.get("x0") and st.get("rel") and "raw_base_x" in st:
            base_x = float(st["raw_base_x"])
        else:
            base_x = self._parse_float(self.edit_x0.text(), fallback_ax) if rel else 0.0
        if rel and self.edit_y0.text().strip() == st.get("y0") and st.get("rel") and "raw_base_y" in st:
            base_y = float(st["raw_base_y"])
        else:
            base_y = (y_user_to_scene(self._parse_float(self.edit_y0.text(),
                                                        y_scene_to_user(fallback_ay)))
                      if rel else 0.0)
        if rel:
            model.put(ATTR_POS_RELATIVE, 1)
            model.put(ATTR_BASE_X, int(base_x) if base_x.is_integer() else base_x)
            model.put(ATTR_BASE_Y, int(base_y) if base_y.is_integer() else base_y)
        else:
            model.remove(ATTR_POS_RELATIVE)
            model.remove(ATTR_BASE_X)
            model.remove(ATTR_BASE_Y)

        # Lưu X: X = tọa độ CHÍNH điểm neo -> center = ax - off_x -> tl_x = (ax - off_x) - w/2
        tx = self.edit_x.text().strip()
        try:
            delta_x = float(tx)
            if (tx == st.get("x") and rel == st.get("rel")
                    and _anch == st.get("anchor") and st.get("raw_ax") is not None):
                ax = float(st["raw_ax"])
            else:
                ax = base_x + delta_x if rel else delta_x
            tl_x = (ax - off_x) - 0.5 * w_used
            model.put(ATTR_X, int(tl_x) if tl_x.is_integer() else tl_x)
            model.remove(ATTR_TERM_X)
        except ValueError:
            if tx:
                model.put(ATTR_TERM_X, tx)
            else:
                model.remove(ATTR_TERM_X)
            if rel:
                tl_x = (base_x - off_x) - 0.5 * w_used
                model.put(ATTR_X, int(tl_x) if tl_x.is_integer() else tl_x)

        # Lưu Y: tương tự X (quy đổi Y hướng lên -> Scene trước khi trừ off_y)
        ty = self.edit_y.text().strip()
        try:
            delta_y = float(ty)
            if (ty == st.get("y") and rel == st.get("rel")
                    and _anch == st.get("anchor") and st.get("raw_ay") is not None):
                ay = float(st["raw_ay"])
            else:
                ay = base_y - delta_y if rel else y_user_to_scene(delta_y)
            tl_y = (ay - off_y) - 0.5 * h_used
            model.put(ATTR_Y, int(tl_y) if tl_y.is_integer() else tl_y)
            model.remove(ATTR_TERM_Y)
        except ValueError:
            if ty:
                model.put(ATTR_TERM_Y, ty)
            else:
                model.remove(ATTR_TERM_Y)
            if rel:
                tl_y = (base_y - off_y) - 0.5 * h_used
                model.put(ATTR_Y, int(tl_y) if tl_y.is_integer() else tl_y)

        # Đồng bộ cache p*_x/y (nếu model từng có ở chế độ tĩnh) để chuyển sang Points không bị lệch
        if self.point_sheets:
            for ps in self.point_sheets.values():
                ps.save_properties(model, force=False)
        elif self.polygon_points_sheet is not None:
            self.polygon_points_sheet.save_properties(model, force=False)
