# -*- coding: utf-8 -*-
"""Tab P1 / P2 kiểu PAKMA cho hình chữ nhật.

Mỗi tab xác định MỘT điểm chéo của hình bằng các chế độ như hộp thoại
"Attributes" của PAKMA (unit frpktver): Absolute / Relative / Fixed /
Const. form / Following. Hai tab P1 + P2 cùng mô tả hộp bao: x/y/width/height
được suy ra từ 2 điểm.

Bám sát PAKMA (frpktver.dfm / frpktver.pas / elemente.pas):
- Tab Absolute có:
    * hệ toạ độ Cartesian (x, y) hoặc Polar (r, phi);
    * hai kiểu Hằng số (Constant) / Khoảng dời (Displace) như hai mục
      '[ konstant ]' (cfest) và '[ Versatz ]' (cversatz);
    * mốc quy chiếu (Null point) riêng cho TỪNG điểm, có thể đặt tuyệt đối
      hoặc tương đối theo điểm P1/P2 của vật khác (s_nullpunkt / e_nullpunkt).
- Ô "Display in background" (in_hintergrund_zeichnen) thuộc nhóm Fixed.
- Nút "Show element names" bật/tắt hiển thị tên phần tử trên canvas (tạm thời,
  không lưu vào model — giống PAKMA).

Thiết kế:
- Logic hình học thuần nằm ở ``util/point_binding.py`` (test headless được).
- Sheet chỉ đọc/ghi property bag (``p1_mode``, ``p1_x``...) và gọi resolver.
- Giữ nguyên tab Geometry + Formula hiện có; P1/P2 là tab bổ sung.
"""
from __future__ import annotations

import math
from typing import List, Optional, Tuple

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QRadioButton,
    QSizePolicy,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from gui.dlg.axis_var_selector import (
    AxisVarSelector,
    add_combo_section_header,
    catalog_entries_for_context,
    collect_scene_anim_objects,
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet, format_coordsys_cross_hint
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import NumberLineEdit, parse_number
from util.coord_convention import CoordFrame, y_scene_to_user, y_user_to_scene
from util.constants import (
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_NULL_MODE, ATTR_NULL_X, ATTR_NULL_Y, ATTR_NULL_TARGET, ATTR_NULL_POINT,
)
from util.i18n import tr
from util.math_util import format_number
from util.ref_graph import find_cycle
from util.point_binding import (
    ANCHOR_REF_POINTS, ANCHOR_REF_POINTS_LOWER,
    MODE_ABSOLUTE, MODE_RELATIVE, MODE_FIXED, MODE_CONST_FORM, MODE_FOLLOWING,
    MODE_RELTO, NULL_MODE_ABSOLUTE, NULL_MODE_NONE, NULL_MODE_RELATIVE,
    REF_POINTS, PointBinding, extract_anim_ref_targets, is_anim_ref_expr,
    null_point_value, point_attr, point_binding_targets, read_binding,
    read_null, resolve_point_live, write_binding,
)
from util.point_geometry import BBOX, get_geometry


def find_scene_widget(owner_widget, target_name: str):
    """Tìm widget đích trên scene theo tên (bỏ qua chính `owner_widget` và handle)."""
    target = (target_name or "").strip().lower()
    if not target or owner_widget is None or not hasattr(owner_widget, "scene"):
        return None
    scene = owner_widget.scene()
    if scene is None:
        return None
    for item in scene.items():
        if item is owner_widget:
            continue
        if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
            continue
        if (getattr(item, "name", "") or "").strip().lower() == target:
            return item
    return None


def collect_target_object_names(owner_widget) -> List[str]:
    """Liệt kê tên các đối tượng có model khác trên cùng scene (phục vụ combo chọn vật)."""
    if owner_widget is None or not hasattr(owner_widget, "scene"):
        return []
    scene = owner_widget.scene()
    if scene is None:
        return []
    own_name = (getattr(owner_widget, "name", "") or "").strip().lower()
    names = set()
    for item in scene.items():
        if item is owner_widget:
            continue
        if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
            continue
        name = (getattr(item, "name", "") or "").strip()
        if name and name.lower() != own_name and getattr(item, "model", None) is not None:
            names.add(name)
    return sorted(names, key=str.lower)


def ref_point_entries_for_target(owner_widget, target_name: str, fallback_points=REF_POINTS) -> List[Tuple[str, str]]:
    """Danh sách (stored_key, display_label) chuẩn hóa, không trùng lặp của vật đích."""
    target_w = find_scene_widget(owner_widget, target_name)
    choices: List[Tuple[str, str]] = []
    seen = set()

    def _add(key: str, label: Optional[str] = None):
        k = (key or "").strip()
        low = k.lower()
        if low and low not in seen:
            seen.add(low)
            choices.append((k, (label or k).strip()))

    if target_w is None:
        for p in (fallback_points if len(fallback_points) >= 2 else REF_POINTS):
            _add(p)
        for a in ANCHOR_REF_POINTS:
            if a.lower() != "end":
                _add(a)
        return choices

    if hasattr(target_w, "relative_ref_points") and callable(target_w.relative_ref_points):
        for entry in target_w.relative_ref_points():
            if isinstance(entry, tuple) and len(entry) >= 2:
                _add(entry[0], entry[1])
            else:
                _add(str(entry))
        if choices:
            return choices

    if getattr(target_w, "supports_point_binding", False):
        for p in getattr(target_w, "point_names", REF_POINTS):
            _add(p)
    if hasattr(target_w, "get_anchor_scene_pos"):
        for a in ANCHOR_REF_POINTS:
            alow = a.lower()
            try:
                if target_w.get_anchor_scene_pos(alow) is not None:
                    _add(a)
            except Exception:
                pass
    if not choices:
        for p in REF_POINTS:
            _add(p)
    return choices


def ref_points_for_target(owner_widget, target_name: str, fallback_points=REF_POINTS) -> List[str]:
    """Danh sách khóa điểm mốc hợp lệ (không trùng lặp) của vật đích."""
    return [key for key, _label in ref_point_entries_for_target(owner_widget, target_name, fallback_points=fallback_points)]


def populate_ref_point_combo(combo: QComboBox, owner_widget, target_name: str,
                             preferred: Optional[str] = None, fallback_points=REF_POINTS):
    """Cập nhật danh sách điểm mốc (không trùng, nhãn rõ ràng) theo vật đích được chọn."""
    keep = preferred if preferred is not None else str(combo.currentData() or "P1")
    target_w = find_scene_widget(owner_widget, target_name)
    if target_w is not None and hasattr(target_w, "canonical_ref_point") and callable(target_w.canonical_ref_point):
        keep = target_w.canonical_ref_point(keep)
    entries = ref_point_entries_for_target(owner_widget, target_name, fallback_points=fallback_points)
    combo.blockSignals(True)
    combo.clear()
    for key, label in entries:
        combo.addItem(label, key)
    sel_idx = -1
    keep_low = (keep or "").strip().lower()
    for i in range(combo.count()):
        if str(combo.itemData(i) or "").strip().lower() == keep_low:
            sel_idx = i
            break
    if sel_idx < 0 and keep and preferred is not None:
        combo.addItem(keep, keep)
        sel_idx = combo.count() - 1
    combo.setCurrentIndex(max(sel_idx, 0))
    combo.blockSignals(False)


def lookup_widget_point(owner_widget, target_name: str, ref_point: str) -> Optional[Tuple[float, float]]:
    """Tra cứu toạ độ Scene hiện tại của điểm mốc (P1..PN hoặc Center/Top/...) trên vật đích."""
    item = find_scene_widget(owner_widget, target_name)
    if item is None:
        return None
    ref = (ref_point or "P1").strip() or "P1"
    if hasattr(item, "read_point_live") and callable(item.read_point_live):
        pt = item.read_point_live(ref)
        if pt is not None:
            return pt
    wm = getattr(item, "model", None)
    if wm is None:
        return None
    if hasattr(item, "point_adapter") and callable(item.point_adapter):
        geom = item.point_adapter()
    else:
        geom = get_geometry(getattr(item, "point_geometry_kind", "bbox"))
    return geom.read_point(wm, ref)


def collect_widget_outgoing_refs(wm, item, fallback_pts=REF_POINTS) -> set:
    """Gom toàn bộ tên đối tượng đích mà `item` tham chiếu (Points lẫn chế độ Formula)."""
    pts = getattr(item, "point_names", fallback_pts) if item is not None else fallback_pts
    refs = point_binding_targets(wm, pts) if wm is not None else set()
    if item is not None and wm is not None and hasattr(item, "effective_pos_source"):
        from util.constants import (
            POS_SOURCE_LOCATION, ATTR_START_X_TERM, ATTR_START_Y_TERM,
            ATTR_END_X_TERM, ATTR_END_Y_TERM, ATTR_TERM_LENGTH, ATTR_TERM_ANGLE,
        )
        if item.effective_pos_source() == POS_SOURCE_LOCATION:
            keys = [
                ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
                ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM,
                ATTR_END_Y_TERM, ATTR_TERM_LENGTH, ATTR_TERM_ANGLE,
            ]
            if (hasattr(item, "uses_vertex_formulas") and callable(item.uses_vertex_formulas)
                    and item.uses_vertex_formulas()):
                for p in getattr(item, "point_names", ()) or ():
                    keys.append(point_attr(p, "term_x"))
                    keys.append(point_attr(p, "term_y"))
            for key in keys:
                val = wm.get_string(key, "") or ""
                if "<" in val:
                    refs.update(extract_anim_ref_targets(val))
    return refs


def collect_anim_ref_entries(owner_widget, *, allow_anchors: bool = True) -> List[str]:
    """Liệt kê thuộc tính trực tiếp dạng '<Obj>.prop' của các vật Animation khác trên scene.

    Dùng chung nguồn sự thật ``catalog_for_widget`` (đủ 37/37 loại đối tượng) để đồng bộ
    1-1 với popup ``@o`` và bộ chọn 2 bước ``AxisVarSelector``.
    """
    entries: List[str] = []
    for nm, item in collect_scene_anim_objects(owner_widget):
        for tok, _grp in catalog_entries_for_context(item, allow_anchors=allow_anchors):
            entries.append(f"<{nm}>.{tok}")
    return entries

_MODE_LABELS = {
    MODE_ABSOLUTE: ("dialog.point_mode_abs", "Absolute"),
    MODE_RELATIVE: ("dialog.point_mode_rel", "Relative"),
    MODE_FIXED: ("dialog.point_mode_fixed", "Fixed"),
    MODE_CONST_FORM: ("dialog.point_mode_const", "Const. form"),
    MODE_FOLLOWING: ("dialog.point_mode_follow", "Following"),
}

# Thứ tự hiển thị nút dọc theo PAKMA (frpktver.dfm): Fixed, Relative, Absolute,
# Const. form, Following. (PAKMA ẩn nút "Relative" và có thêm "Relative to" —
# PyPAKMA2 chưa có "Relative to" nên giữ "Relative".)
# Chỉ hiển thị 4 chế độ CÓ NGHĨA. "Const. form" (≡ Fixed) và "Following"
# (≡ Relative+offset) đã được ẩn cho gọn (vẫn giữ hằng số để đọc file cũ).
_MODE_DISPLAY_ORDER = (
    MODE_FIXED, MODE_RELATIVE, MODE_ABSOLUTE, MODE_RELTO,
)

# Tooltip giải thích từng chế độ (PAKMA không có; đây là cải tiến UX).
_MODE_TIPS = {
    MODE_ABSOLUTE: ("dialog.point_tip_abs",
                    "Place this point at an absolute coordinate (optional null point)."),
    MODE_RELATIVE: ("dialog.point_tip_rel",
                    "Place this point relative to a point of another object, plus an offset."),
    MODE_FIXED: ("dialog.point_tip_fixed",
                 "Keep this point at its current position."),
    MODE_CONST_FORM: ("dialog.point_tip_const",
                      "Keep the shape: the distance to the opposite point stays constant."),
    MODE_FOLLOWING: ("dialog.point_tip_follow",
                     "Follow a point of another object."),
}

_NULL_MODE_DEFAULT_LABELS = (
    (NULL_MODE_NONE, "dialog.point_null_none", "None (origin)"),
    (NULL_MODE_ABSOLUTE, "dialog.point_null_abs", "Absolute null point"),
)
_NULL_MODE_LEGACY_RELATIVE = (
    NULL_MODE_RELATIVE, "dialog.point_null_rel", "Relative null point"
)
_NULL_MODE_LABELS = _NULL_MODE_DEFAULT_LABELS + (_NULL_MODE_LEGACY_RELATIVE,)


class PointBindingSheet(PropertyDialogSheet):
    """Tab xác định một điểm chéo P1 hoặc P2 của hình chữ nhật."""

    def __init__(self, owner=None, point_name: str = "P1", title: Optional[str] = None,
                 parent=None, geometry=None, points=None):
        super().__init__(owner=owner, title=title or point_name, parent=parent)
        self.point_name = point_name
        # Danh sách điểm của phần tử: 2 (rect/oval/circle) hoặc 3 (triangle).
        self.points = tuple(points) if points else REF_POINTS
        # Adapter hình học: bbox (rect/oval) mặc định; from/to (circle...).
        self.geometry = geometry or BBOX
        self.model = None
        self._objects: List[str] = []
        self._loading = False
        self._loaded_once = False
        self._user_snapped_zero = False

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(10)

        box = self.create_sub_panel(point_name)
        self._box = box

        # Cột chọn chế độ xếp DỌC bên trái như PAKMA (frpktver.dfm: các nút
        # Fixed/Relative/Absolute/... nằm dọc, panel chi tiết ở bên phải, ngăn
        # cách bằng một đường kẻ dọc).
        mode_col = QWidget(box)
        mode_col.setFixedWidth(122)
        mode_lay = QVBoxLayout(mode_col)
        mode_lay.setContentsMargins(0, 0, 0, 0)
        mode_lay.setSpacing(4)
        self._mode_group = QButtonGroup(self)
        self._mode_buttons = {}
        self._mode_text = {}  # nhãn gốc (không kèm dấu ✓) để dựng lại khi đổi chọn
        for mode in _MODE_DISPLAY_ORDER:
            btn = QToolButton(mode_col)
            if mode == MODE_RELTO:
                other = "P2" if point_name == "P1" else "P1"
                btn.setText(tr("dialog.point_mode_relto",
                               "Rel. to {point}", point=other))
                tip = tr("dialog.point_tip_relto",
                         "Reference the opposite point ({point}) of this element.",
                         point=other)
            else:
                key, default = _MODE_LABELS[mode]
                btn.setText(tr(key, default))
                tip = tr(*_MODE_TIPS[mode])
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(24)
            # Mọi nút cùng bề rộng (lấp đầy cột) -> hàng nút đều nhau như PAKMA.
            btn.setSizePolicy(QSizePolicy.Policy.Expanding,
                              QSizePolicy.Policy.Fixed)
            btn.setObjectName("pointModeBtn")
            btn.setToolTip(tip)
            btn.clicked.connect(self._on_mode_clicked)
            self._mode_group.addButton(btn)
            self._mode_buttons[mode] = btn
            self._mode_text[mode] = btn.text()
            mode_lay.addWidget(btn)
        # Widget 1 điểm (P1-only như Text/Image/Video/ChainVector) không có điểm
        # đối diện -> ẩn nút 'Rel. to' đúng như PAKMA (feigen.pas:2019).
        if len(self.points) <= 1 and MODE_RELTO in self._mode_buttons:
            self._mode_buttons[MODE_RELTO].setVisible(False)
        mode_lay.addStretch(1)

        # Đường kẻ dọc ngăn cách cột nút với panel chi tiết (Bevel1 của PAKMA).
        sep = QFrame(box)
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        sep.setFixedWidth(2)

        self._stack = QStackedWidget(box)

        # ---------------- Trang Absolute: Constant / Displace + Polar + null
        page_abs = QWidget(self._stack)
        abs_lay = QVBoxLayout(page_abs)
        abs_lay.setContentsMargins(0, 6, 0, 0)
        abs_lay.setSpacing(8)
        # Mô tả chế độ (in nghiêng, ở ĐẦU trang).
        abs_desc = QLabel(tr(
            "dialog.point_desc_absolute",
            "Place the point at an absolute coordinate (constant, or an offset "
            "from a null point)."), page_abs)
        abs_desc.setObjectName("pointModeDesc")
        abs_desc.setWordWrap(True)
        abs_desc.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        abs_desc.setMinimumWidth(260)
        abs_lay.addWidget(abs_desc)

        # Độ rộng thống nhất cho cột nhãn trái trên cả 3 trang (thẳng hàng 1 trục dọc).
        self._label_col_w = 82

        # Hệ toạ độ (Cartesian / Polar) — PAKMA: rKartesisch / rPolar.
        coord_row = QWidget(page_abs)
        coord_lay = QHBoxLayout(coord_row)
        coord_lay.setContentsMargins(0, 0, 0, 0)
        coord_lay.setSpacing(8)
        self.r_abs_cartesian = QRadioButton(
            tr("dialog.point_coord_cartesian", "Cartesian (x, y)"), coord_row)
        self.r_abs_polar = QRadioButton(
            tr("dialog.point_coord_polar", "Polar (r, phi)"), coord_row)
        self.r_abs_cartesian.setChecked(True)
        self._abs_coord_group = QButtonGroup(self)
        self._abs_coord_group.addButton(self.r_abs_cartesian)
        self._abs_coord_group.addButton(self.r_abs_polar)
        lbl_coord = QLabel(tr("dialog.point_coord_system", "Coordinates:"), coord_row)
        lbl_coord.setMinimumWidth(self._label_col_w)
        coord_lay.addWidget(lbl_coord)
        coord_lay.addWidget(self.r_abs_cartesian)
        coord_lay.addWidget(self.r_abs_polar)
        coord_lay.addStretch(1)
        abs_lay.addWidget(coord_row)

        # Kiểu giá trị: Hằng số / Khoảng dời — 1 COMBO gọn như PAKMA
        # ([ konstant ] / [ Versatz ]), thay cho 2 radio "Kind".
        kind_row = QWidget(page_abs)
        kind_lay = QHBoxLayout(kind_row)
        kind_lay.setContentsMargins(0, 0, 0, 0)
        kind_lay.setSpacing(8)
        self.combo_abs_kind = QComboBox(kind_row)
        self.combo_abs_kind.addItem(tr("dialog.point_abs_const", "Constant"), "const")
        self.combo_abs_kind.addItem(tr("dialog.point_abs_displace", "Displace"), "versatz")
        self.combo_abs_kind.setToolTip(tr(
            "dialog.point_abs_kind",
            "Constant = absolute coordinate; Displace = offset from null point."))
        lbl_kind = QLabel(tr("dialog.point_abs_kind", "Type:"), kind_row)
        lbl_kind.setMinimumWidth(self._label_col_w)
        kind_lay.addWidget(lbl_kind)
        kind_lay.addWidget(self.combo_abs_kind)
        kind_lay.addStretch(1)
        abs_lay.addWidget(kind_row)

        self.r_abs_cartesian.toggled.connect(self._on_abs_coord_changed)
        self.r_abs_polar.toggled.connect(self._on_abs_coord_changed)
        self.combo_abs_kind.currentIndexChanged.connect(self._on_abs_coord_changed)

        # Bố cục 4 cột thẳng hàng: [Nhãn trục] [Nguồn biến 2 bước] [Giá trị/Hệ số] [Ô số]
        (abs_grid, self.lbl_abs_x, self.lbl_abs_y,
         self.combo_abs_var_x, self.combo_abs_var_y,
         self._lbl_abs_vx, self._lbl_abs_vy,
         self._stack_abs_x, self._stack_abs_y,
         self.edit_x, self.edit_y,
         self.edit_abs_factor_x, self.edit_abs_factor_y,
         self._lbl_abs_phi0, self.edit_abs_phi0) = self._build_axis_grid(
            page_abs, "x:", "y:", self._sync_abs_axis_rows, allow_anchors=True)
        abs_lay.addLayout(abs_grid)

        # Mốc quy chiếu (Null point) — chỉ hiện khi có tác dụng (Polar / Displace / gắn biến).
        self.null_box = QWidget(page_abs)
        null_lay = QVBoxLayout(self.null_box)
        null_lay.setContentsMargins(0, 4, 0, 0)
        null_lay.setSpacing(6)
        null_sep = QFrame(self.null_box)
        null_sep.setObjectName("pointSectionSep")
        null_sep.setFrameShape(QFrame.Shape.HLine)
        null_lay.addWidget(null_sep)

        mode_null_row = QWidget(self.null_box)
        mode_null_lay = QHBoxLayout(mode_null_row)
        mode_null_lay.setContentsMargins(0, 0, 0, 0)
        mode_null_lay.setSpacing(8)
        lbl_null_mode = QLabel(tr("dialog.point_null_mode", "Null point:"), mode_null_row)
        lbl_null_mode.setMinimumWidth(self._label_col_w)
        mode_null_lay.addWidget(lbl_null_mode)
        self.combo_null_mode = QComboBox(mode_null_row)
        # Chỉ hiển thị None và Absolute null point (Relative null point trùng chức năng
        # với chế độ Relative ở cột trái; chỉ hiện lại nếu mở file .pap cũ đã lưu nó).
        for value, key, default in _NULL_MODE_DEFAULT_LABELS:
            self.combo_null_mode.addItem(tr(key, default), value)
        self.combo_null_mode.setToolTip(tr(
            "dialog.point_tip_null",
            "Reference origin for Displace, Polar, or variable coordinates."))
        self.btn_pick_null = QToolButton(mode_null_row)
        self.btn_pick_null.setObjectName("pointNullPickBtn")
        self.btn_pick_null.setText(tr("dialog.point_null_pick", "Pick..."))
        self.btn_pick_null.setToolTip(tr(
            "dialog.point_null_pick_tip",
            "Click on the workspace to pick null point coordinates (Right-click / Esc to cancel).",
        ))
        self.btn_pick_null.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pick_null.clicked.connect(self._on_pick_null_clicked)
        self.btn_pick_null.setVisible(False)
        mode_null_lay.addWidget(self.combo_null_mode)
        mode_null_lay.addWidget(self.btn_pick_null)
        mode_null_lay.addStretch(1)
        null_lay.addWidget(mode_null_row)

        self.null_abs_row = QWidget(self.null_box)
        null_abs_lay = QFormLayout(self.null_abs_row)
        null_abs_lay.setContentsMargins(0, 0, 0, 0)
        null_abs_lay.setHorizontalSpacing(8)
        null_ph = tr("dialog.point_null_ph", "Number or @o / @v...")
        null_tip = tr(
            "dialog.point_null_tip",
            "Enter a number, or type @o (animation object property) / @v (model value) "
            "to extract an exact numeric coordinate.",
        )
        self.edit_null_x = FormulaLineEdit(
            self.null_abs_row, scope="animation", object_ref_mode="static", var_ref_mode="static"
        )
        self.edit_null_y = FormulaLineEdit(
            self.null_abs_row, scope="animation", object_ref_mode="static", var_ref_mode="static"
        )
        for _ned in (self.edit_null_x, self.edit_null_y):
            _ned.setText("0")
            _ned.setPlaceholderText(null_ph)
            _ned.setToolTip(null_tip)
        self.lbl_null_x = QLabel("x:", self.null_abs_row)
        self.lbl_null_y = QLabel("y:", self.null_abs_row)
        self.lbl_null_x.setMinimumWidth(self._label_col_w)
        self.lbl_null_y.setMinimumWidth(self._label_col_w)
        null_abs_lay.addRow(self.lbl_null_x, self.edit_null_x)
        null_abs_lay.addRow(self.lbl_null_y, self.edit_null_y)
        null_lay.addWidget(self.null_abs_row)

        self.null_rel_row = QWidget(self.null_box)
        null_rel_lay = QFormLayout(self.null_rel_row)
        null_rel_lay.setContentsMargins(0, 0, 0, 0)
        null_rel_lay.setHorizontalSpacing(8)
        self.combo_null_object = QComboBox(self.null_rel_row)
        self.combo_null_object.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.combo_null_object.setMinimumContentsLength(10)
        self.combo_null_point = QComboBox(self.null_rel_row)
        _ref_choices = self.points if len(self.points) >= 2 else REF_POINTS
        for ref_point in _ref_choices:
            self.combo_null_point.addItem(ref_point, ref_point)
        self.lbl_null_object = QLabel(tr("dialog.point_null_object", "Object"), self.null_rel_row)
        self.lbl_null_point = QLabel(tr("dialog.point_null_point", "Point"), self.null_rel_row)
        self.lbl_null_object.setMinimumWidth(self._label_col_w)
        self.lbl_null_point.setMinimumWidth(self._label_col_w)
        null_rel_lay.addRow(self.lbl_null_object, self.combo_null_object)
        null_rel_lay.addRow(self.lbl_null_point, self.combo_null_point)
        null_lay.addWidget(self.null_rel_row)

        self.combo_null_mode.currentIndexChanged.connect(self._on_null_mode_changed)
        self.combo_null_object.currentIndexChanged.connect(self._on_null_object_changed)
        self.combo_null_point.currentIndexChanged.connect(self._on_live_preview_trigger)
        self.edit_null_x.textChanged.connect(self._on_live_preview_trigger)
        self.edit_null_y.textChanged.connect(self._on_live_preview_trigger)
        abs_lay.addWidget(self.null_box)
        abs_lay.addStretch(1)

        # ------------------------------- Trang Relative / Following
        page_ref = QWidget(self._stack)
        ref_lay = QVBoxLayout(page_ref)
        ref_lay.setContentsMargins(0, 6, 0, 0)
        ref_lay.setSpacing(8)
        ref_desc = QLabel(tr(
            "dialog.point_desc_relative",
            "Place the point relative to a point of another object, plus an "
            "offset."), page_ref)
        ref_desc.setObjectName("pointModeDesc")
        ref_desc.setWordWrap(True)
        ref_desc.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        ref_desc.setMinimumWidth(260)
        ref_lay.addWidget(ref_desc)

        self.r_cartesian = QRadioButton(
            tr("dialog.point_coord_cartesian_dxdy", "Cartesian (dx, dy)"), page_ref)
        self.r_polar = QRadioButton(
            tr("dialog.point_coord_polar", "Polar (r, phi)"), page_ref)
        self.r_cartesian.setChecked(True)
        self._coord_group = QButtonGroup(self)
        self._coord_group.addButton(self.r_cartesian)
        self._coord_group.addButton(self.r_polar)
        coord_row2 = QWidget(page_ref)
        coord_lay2 = QHBoxLayout(coord_row2)
        coord_lay2.setContentsMargins(0, 0, 0, 0)
        coord_lay2.setSpacing(8)
        lbl_ref_coord = QLabel(tr("dialog.point_coord_system", "Coordinates:"), coord_row2)
        lbl_ref_coord.setMinimumWidth(self._label_col_w)
        coord_lay2.addWidget(lbl_ref_coord)
        coord_lay2.addWidget(self.r_cartesian)
        coord_lay2.addWidget(self.r_polar)
        coord_lay2.addStretch(1)
        ref_lay.addWidget(coord_row2)

        self.combo_object = QComboBox(page_ref)
        self.combo_object.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.combo_object.setMinimumContentsLength(10)
        self.combo_point = QComboBox(page_ref)
        for ref_point in _ref_choices:
            self.combo_point.addItem(ref_point, ref_point)
        obj_row = QWidget(page_ref)
        obj_lay = QHBoxLayout(obj_row)
        obj_lay.setContentsMargins(0, 0, 0, 0)
        obj_lay.setSpacing(8)
        lbl_ref_obj = QLabel(tr("dialog.point_null_object", "Object") + ":", obj_row)
        lbl_ref_obj.setMinimumWidth(self._label_col_w)
        obj_lay.addWidget(lbl_ref_obj)
        obj_lay.addWidget(self.combo_object, 1)
        ref_lay.addWidget(obj_row)

        pt_row = QWidget(page_ref)
        pt_lay = QHBoxLayout(pt_row)
        pt_lay.setContentsMargins(0, 0, 0, 0)
        pt_lay.setSpacing(8)
        lbl_ref_pt = QLabel(tr("dialog.point_null_point", "Point") + ":", pt_row)
        lbl_ref_pt.setMinimumWidth(self._label_col_w)
        self.btn_ref_snap_zero = QToolButton(pt_row)
        self.btn_ref_snap_zero.setText(tr("dialog.point_snap_zero", "Snap (0, 0)"))
        self.btn_ref_snap_zero.setToolTip(tr(
            "dialog.point_snap_zero_tip",
            "Set offset to (0, 0) to snap directly onto the reference point.",
        ))
        self.btn_ref_snap_zero.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_ref_snap_zero.clicked.connect(self._on_snap_zero_clicked)
        pt_lay.addWidget(lbl_ref_pt)
        pt_lay.addWidget(self.combo_point, 1)
        pt_lay.addWidget(self.btn_ref_snap_zero)
        ref_lay.addWidget(pt_row)

        (ref_grid, self.lbl_dx, self.lbl_dy,
         self.combo_ref_var_x, self.combo_ref_var_y,
         self._lbl_ref_vx, self._lbl_ref_vy,
         self._stack_ref_x, self._stack_ref_y,
         self.edit_dx, self.edit_dy,
         self.edit_ref_factor_x, self.edit_ref_factor_y,
         self._lbl_ref_phi0, self.edit_ref_phi0) = self._build_axis_grid(
            page_ref, "dx:", "dy:", self._sync_ref_axis_rows, allow_anchors=False)
        ref_lay.addLayout(ref_grid)
        ref_lay.addStretch(1)

        self.r_cartesian.toggled.connect(self._on_coord_changed)
        self.r_polar.toggled.connect(self._on_coord_changed)
        self._on_coord_changed()
        self.combo_object.currentIndexChanged.connect(self._on_object_changed)
        self.combo_point.currentIndexChanged.connect(self._on_ref_point_changed)

        # ------------------------------- Trang Fixed
        page_fixed = QWidget(self._stack)
        fixed_lay = QVBoxLayout(page_fixed)
        fixed_lay.setContentsMargins(0, 6, 0, 0)
        fixed_lay.setSpacing(6)
        # Dòng mô tả ngắn: trang Fixed vốn tối giản, thêm 1 câu cho đỡ trống.
        fixed_desc = QLabel(tr(
            "dialog.point_fixed_hint",
            "The point stays at its current position."), page_fixed)
        fixed_desc.setObjectName("pointModeDesc")
        fixed_desc.setWordWrap(True)
        fixed_desc.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        fixed_desc.setMinimumWidth(260)
        fixed_lay.addWidget(fixed_desc)
        fixed_lay.addStretch(1)  # giữ nội dung bám TRÊN (mô tả ở đầu trang)

        # ------------------------------- Trang Const. form
        page_const = QWidget(self._stack)
        const_lay = QVBoxLayout(page_const)
        const_lay.setContentsMargins(0, 6, 0, 0)
        const_lbl = QLabel(tr("dialog.point_no_param", "No additional parameters."), page_const)
        const_lbl.setWordWrap(True)
        const_lay.addWidget(const_lbl)
        const_lay.addStretch(1)

        # ------------------------------- Trang Rel. to <điểm kia>
        page_relto = QWidget(self._stack)
        relto_lay = QVBoxLayout(page_relto)
        relto_lay.setContentsMargins(0, 6, 0, 0)
        relto_lay.setSpacing(8)
        _other = "P2" if point_name == "P1" else "P1"
        relto_hint = QLabel(tr(
            "dialog.point_relto_hint",
            "Place this point relative to {point} of this element, plus an offset.",
            point=_other), page_relto)
        relto_hint.setObjectName("pointModeDesc")
        relto_hint.setWordWrap(True)
        relto_hint.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        relto_hint.setMinimumWidth(260)
        relto_lay.addWidget(relto_hint)

        # Chọn ĐỈNH MỐC cho Rel-to: chỉ hiện khi có >= 2 lựa chọn (Triangle 3 đỉnh);
        # hình 2 điểm (Rect/Oval/Circle/Arrow) đã nêu rõ trên nút 'Rel. to P2'.
        self.combo_relto_point = QComboBox(page_relto)
        for _p in self.points:
            if _p != point_name:
                self.combo_relto_point.addItem(_p, _p)
        self._relto_ref_row = QWidget(page_relto)
        relto_ref_lay = QHBoxLayout(self._relto_ref_row)
        relto_ref_lay.setContentsMargins(0, 0, 0, 0)
        relto_ref_lay.setSpacing(8)
        lbl_relto_ref = QLabel(
            tr("dialog.point_relto_ref", "Reference point:"), self._relto_ref_row)
        lbl_relto_ref.setMinimumWidth(self._label_col_w)
        relto_ref_lay.addWidget(lbl_relto_ref)
        relto_ref_lay.addWidget(self.combo_relto_point)
        relto_ref_lay.addStretch(1)
        self._relto_ref_row.setVisible(self.combo_relto_point.count() > 1)
        relto_lay.addWidget(self._relto_ref_row)

        # Nhãn "Coordinates:" nằm CÙNG MỘT HÀNG với radio (đồng bộ Absolute/Relative).
        relto_coord_row = QWidget(page_relto)
        relto_coord_lay = QHBoxLayout(relto_coord_row)
        relto_coord_lay.setContentsMargins(0, 0, 0, 0)
        relto_coord_lay.setSpacing(8)
        lbl_relto_coord = QLabel(
            tr("dialog.point_coord_system", "Coordinates:"), relto_coord_row)
        lbl_relto_coord.setMinimumWidth(self._label_col_w)
        # Rel-to là OFFSET (dx/dy) -> nhãn Cartesian (dx, dy) cho khớp Relative.
        self.r_relto_cartesian = QRadioButton(
            tr("dialog.point_coord_cartesian_dxdy", "Cartesian (dx, dy)"), relto_coord_row)
        self.r_relto_polar = QRadioButton(
            tr("dialog.point_coord_polar", "Polar (r, phi)"), relto_coord_row)
        self.r_relto_cartesian.setChecked(True)
        self._relto_coord_group = QButtonGroup(self)
        self._relto_coord_group.addButton(self.r_relto_cartesian)
        self._relto_coord_group.addButton(self.r_relto_polar)
        relto_coord_lay.addWidget(lbl_relto_coord)
        relto_coord_lay.addWidget(self.r_relto_cartesian)
        relto_coord_lay.addWidget(self.r_relto_polar)
        relto_coord_lay.addStretch(1)
        relto_lay.addWidget(relto_coord_row)
        (relto_grid, self.lbl_relto_x, self.lbl_relto_y,
         self.combo_relto_var_x, self.combo_relto_var_y,
         self._lbl_relto_vx, self._lbl_relto_vy,
         self._stack_relto_x, self._stack_relto_y,
         self.edit_relto_x, self.edit_relto_y,
         self.edit_relto_factor_x, self.edit_relto_factor_y,
         self._lbl_relto_phi0, self.edit_relto_phi0) = self._build_axis_grid(
            page_relto, "dx:", "dy:", self._sync_relto_axis_rows, allow_anchors=False)
        relto_lay.addLayout(relto_grid)
        relto_lay.addStretch(1)
        self.r_relto_cartesian.toggled.connect(self._on_relto_coord_changed)
        self.r_relto_polar.toggled.connect(self._on_relto_coord_changed)
        self.combo_relto_point.currentIndexChanged.connect(self._on_live_preview_trigger)
        self._on_relto_coord_changed()

        # Kết nối live preview cho các ô Factor / Phi0 của cả 3 trang Absolute / Relative / Rel. to
        for _ed in (
            self.edit_abs_factor_x, self.edit_abs_factor_y, self.edit_abs_phi0,
            self.edit_ref_factor_x, self.edit_ref_factor_y, self.edit_ref_phi0,
            self.edit_relto_factor_x, self.edit_relto_factor_y, self.edit_relto_phi0,
        ):
            _ed.textChanged.connect(self._on_live_preview_trigger)

        self._stack.addWidget(page_abs)     # 0
        self._stack.addWidget(page_ref)     # 1
        self._stack.addWidget(page_fixed)   # 2
        self._stack.addWidget(page_const)   # 3
        self._stack.addWidget(page_relto)   # 4

        # Bố cục PAKMA: cột nút chế độ (trái) | đường kẻ dọc | panel chi tiết (phải).
        outer = QHBoxLayout()
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(10)
        outer.addWidget(mode_col, 0, Qt.AlignmentFlag.AlignTop)
        outer.addWidget(sep)
        outer.addWidget(self._stack, 1)

        box_lay = QVBoxLayout(box)
        box_lay.setContentsMargins(12, 12, 12, 12)
        box_lay.setSpacing(8)
        box_lay.addLayout(outer)
        root.addWidget(box)
        self._lbl_cross_hint = QLabel("", self)
        self._lbl_cross_hint.setObjectName("pointPolyDesc")
        self._lbl_cross_hint.setWordWrap(True)
        self._lbl_cross_hint.setVisible(False)
        root.addWidget(self._lbl_cross_hint)
        root.addStretch(1)

        self._mode_buttons[MODE_ABSOLUTE].setChecked(True)
        self._sync_page()
        self._on_abs_coord_changed()
        self._on_null_mode_changed()

    # ------------------------------------------------------------------ UI
    def _build_axis_grid(
        self, parent, x_text: str, y_text: str, on_change, *, allow_anchors: bool = True
    ):
        """Bố cục 4 cột thẳng hàng dùng chung cho 3 trang Absolute/Relative/Rel-to:
        [Nhãn trục] | [Bộ chọn nguồn 2 bước] | [Giá trị:/Hệ số:] | [Ô số (Stacked)].
        """
        grid = QGridLayout()
        grid.setContentsMargins(0, 2, 0, 0)
        grid.setHorizontalSpacing(6)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(1, 1)

        lbl_x = QLabel(x_text, parent)
        lbl_y = QLabel(y_text, parent)
        for lbl in (lbl_x, lbl_y):
            lbl.setMinimumWidth(self._label_col_w)
            lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        # Xếp dọc prop_combo ngay dưới source_combo để không bao giờ tràn ngang
        # QScrollArea (ScrollBarAlwaysOff) hay làm nhảy bề rộng PropertyDialog.
        cb_x = AxisVarSelector(
            parent,
            axis="x",
            allow_anchors=allow_anchors,
            min_source_width=116,
            min_prop_width=116,
            stacked=True,
        )
        cb_y = AxisVarSelector(
            parent,
            axis="y",
            allow_anchors=allow_anchors,
            min_source_width=116,
            min_prop_width=116,
            stacked=True,
        )
        cb_x.currentIndexChanged.connect(on_change)
        cb_y.currentIndexChanged.connect(on_change)

        lbl_vx = QLabel(tr("dialog.point_lbl_value", "Value:"), parent)
        lbl_vy = QLabel(tr("dialog.point_lbl_value", "Value:"), parent)
        for lbl in (lbl_vx, lbl_vy):
            lbl.setMinimumWidth(44)
            lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        stack_x = QStackedWidget(parent)
        stack_y = QStackedWidget(parent)
        edit_x = NumberLineEdit(stack_x, "0")
        edit_y = NumberLineEdit(stack_y, "0")
        fac_x = NumberLineEdit(stack_x, "1")
        fac_y = NumberLineEdit(stack_y, "1")
        ro_tip = tr(
            "dialog.point_value_readonly_tip",
            "Read-only in Points mode — drag on canvas, choose a Model variable, "
            "or switch to Formula mode.",
        )
        for st, ed_v, ed_f in ((stack_x, edit_x, fac_x), (stack_y, edit_y, fac_y)):
            st.setFixedWidth(76)
            # Khoá Fixed cả ngang lẫn dọc -> nhường không gian tối đa cho bộ chọn 2 bước.
            st.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            ed_v.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            ed_f.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            # Giá trị điểm cố định chỉ đọc (muốn đổi vị trí thì kéo trên canvas,
            # chọn biến Model từ combo, hoặc chuyển sang chế độ Công thức).
            ed_v.setReadOnly(True)
            ed_v.setToolTip(ro_tip)
            st.addWidget(ed_v)
            st.addWidget(ed_f)
            st.setCurrentIndex(0)

        lbl_phi0 = QLabel(tr("dialog.point_lbl_phi0", "Phi0 (°):"), parent)
        lbl_phi0.setMinimumWidth(44)
        lbl_phi0.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        phi0_box = QWidget(parent)
        phi0_lay = QHBoxLayout(phi0_box)
        phi0_lay.setContentsMargins(0, 0, 0, 0)
        edit_phi0 = NumberLineEdit(phi0_box, "0")
        edit_phi0.setFixedWidth(76)
        edit_phi0.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        phi0_lay.addWidget(edit_phi0)
        lbl_phi0.setVisible(False)
        phi0_box.setVisible(False)

        row_top_h = max(28, cb_x.source_combo.sizeHint().height(), stack_x.sizeHint().height())
        for lbl in (lbl_x, lbl_y, lbl_vx, lbl_vy):
            lbl.setMinimumHeight(row_top_h)

        grid.addWidget(lbl_x, 0, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        grid.addWidget(cb_x, 0, 1)
        grid.addWidget(lbl_vx, 0, 2, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        grid.addWidget(stack_x, 0, 3, Qt.AlignmentFlag.AlignTop)

        grid.addWidget(lbl_y, 1, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        grid.addWidget(cb_y, 1, 1)
        grid.addWidget(lbl_vy, 1, 2, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        grid.addWidget(stack_y, 1, 3, Qt.AlignmentFlag.AlignTop)

        grid.addWidget(lbl_phi0, 2, 2)
        grid.addWidget(phi0_box, 2, 3)

        return (grid, lbl_x, lbl_y, cb_x, cb_y, lbl_vx, lbl_vy,
                stack_x, stack_y, edit_x, edit_y, fac_x, fac_y,
                lbl_phi0, edit_phi0)

    def _sync_axis_pair(self, cb_x, cb_y, lbl_vx, lbl_vy, stack_x, stack_y,
                        lbl_phi0, edit_phi0, polar: bool):
        val_txt = tr("dialog.point_lbl_value", "Value:")
        fac_txt = tr("dialog.point_lbl_factor", "Factor:")
        has_vx = bool(cb_x.currentData())
        has_vy = bool(cb_y.currentData())
        lbl_vx.setText(fac_txt if has_vx else val_txt)
        lbl_vy.setText(fac_txt if has_vy else val_txt)
        stack_x.setCurrentIndex(1 if has_vx else 0)
        stack_y.setCurrentIndex(1 if has_vy else 0)
        show_phi0 = bool(polar and has_vy)
        lbl_phi0.setVisible(show_phi0)
        if edit_phi0.parentWidget() is not None:
            edit_phi0.parentWidget().setVisible(show_phi0)

    def _sync_abs_allow_anchors(self):
        """Toạ độ tuyệt đối Cartesian + Constant cho phép chọn cả anchor lẫn kích thước/giá trị;
        Polar (r, phi) và Displace (dx, dy) chỉ chọn đại lượng kích thước/giá trị (lọc bỏ anchor)."""
        polar = self.r_abs_polar.isChecked()
        displace = (not polar) and (self.combo_abs_kind.currentData() == "versatz")
        allow = (not polar) and (not displace)
        self.combo_abs_var_x.set_allow_anchors(allow)
        self.combo_abs_var_y.set_allow_anchors(allow)

    def _sync_abs_null_visibility(self):
        """Ẩn khối Null point khi Absolute ở Cartesian + Constant + cả 2 trục Fixed number
        (vì resolver bỏ qua hoàn toàn null_point trong trạng thái đó)."""
        polar = self.r_abs_polar.isChecked()
        displace = (not polar) and (self.combo_abs_kind.currentData() == "versatz")
        has_vx = bool(self.combo_abs_var_x.currentData())
        has_vy = bool(self.combo_abs_var_y.currentData())
        self.null_box.setVisible(bool(polar or displace or has_vx or has_vy))

    def _sync_abs_axis_rows(self, *args):
        self._sync_axis_pair(
            self.combo_abs_var_x, self.combo_abs_var_y,
            self._lbl_abs_vx, self._lbl_abs_vy,
            self._stack_abs_x, self._stack_abs_y,
            self._lbl_abs_phi0, self.edit_abs_phi0,
            self.r_abs_polar.isChecked())
        self._sync_abs_null_visibility()
        self._on_live_preview_trigger()

    def _sync_ref_axis_rows(self, *args):
        self._sync_axis_pair(
            self.combo_ref_var_x, self.combo_ref_var_y,
            self._lbl_ref_vx, self._lbl_ref_vy,
            self._stack_ref_x, self._stack_ref_y,
            self._lbl_ref_phi0, self.edit_ref_phi0,
            self.r_polar.isChecked())
        self._on_live_preview_trigger()

    def _sync_relto_axis_rows(self, *args):
        self._sync_axis_pair(
            self.combo_relto_var_x, self.combo_relto_var_y,
            self._lbl_relto_vx, self._lbl_relto_vy,
            self._stack_relto_x, self._stack_relto_y,
            self._lbl_relto_phi0, self.edit_relto_phi0,
            self.r_relto_polar.isChecked())
        self._on_live_preview_trigger()

    def _refresh_variables(self, extra_vars=()):
        """Nạp biến mô hình và danh sách đối tượng Animation (2 bước) vào 6 bộ chọn trục."""
        try:
            exported = list(self.get_exported_variables() or [])
        except Exception:
            exported = []
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        scene_objects = collect_scene_anim_objects(widget)

        for sel in (self.combo_abs_var_x, self.combo_abs_var_y,
                    self.combo_ref_var_x, self.combo_ref_var_y,
                    self.combo_relto_var_x, self.combo_relto_var_y):
            sel.refresh(exported, scene_objects, extra_vars=extra_vars)

    @staticmethod
    def _select_var(cb, var_name: str):
        if isinstance(cb, AxisVarSelector):
            cb.set_expr(var_name, emit=False)
            return
        v = (var_name or "").strip()
        cb.blockSignals(True)
        if not v:
            cb.setCurrentIndex(0)
        else:
            idx = cb.findData(v)
            if idx < 0:
                cb.addItem(v, v)
                idx = cb.findData(v)
            cb.setCurrentIndex(max(idx, 0))
        cb.blockSignals(False)

    def _on_mode_clicked(self):
        if self._selected_mode() == MODE_RELTO:
            self._prefill_relto_offset_if_empty()
        elif self._selected_mode() in (MODE_RELATIVE, MODE_FOLLOWING):
            self._prefill_relative_offset_if_empty()
        self._sync_page()
        self._on_live_preview_trigger()

    def _update_cross_coordsys_hint(self):
        """Hiện dòng chú thích mờ khi điểm mốc / @o thuộc hệ quy chiếu khác."""
        lbl = getattr(self, "_lbl_cross_hint", None)
        if lbl is None:
            return
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner is not None else None
        scene = self._resolve_scene_for_owner() if hasattr(self, "_resolve_scene_for_owner") else None
        if scene is None and widget is not None and hasattr(widget, "scene"):
            try:
                scene = widget.scene()
            except Exception:
                scene = None
        hint = format_coordsys_cross_hint(scene, widget, self.active_coordsys_key(), self._ui_point_refs())
        lbl.setText(hint)
        lbl.setVisible(bool(hint))

    def _on_live_preview_trigger(self, *_args):
        """Gọi live preview chỉ-hiển-thị khi người dùng tương tác UI (bỏ qua lúc đang nạp)."""
        self._update_cross_coordsys_hint()
        if getattr(self, "_loading", False) or not getattr(self, "_loaded_once", False):
            return
        self.preview_live()

    def preview_live(self):
        """Xem trước SỐNG hình học theo cấu hình P1/P2/P3 hiện tại mà KHÔNG ghi ngược vào model."""
        if self.model is None or self.geometry is None:
            return
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is None or not hasattr(widget, "preview_points_visual"):
            return
        # Nếu đang nhúng trong OrtSheet và người dùng đang ở trang Formula thì không preview Points.
        if owner is not None:
            from util.constants import POS_SOURCE_POINTS
            for sh in getattr(owner, "sheets", []) or []:
                if hasattr(sh, "current_pos_source") and hasattr(sh, "point_sheets"):
                    if sh.current_pos_source() != POS_SOURCE_POINTS:
                        return
                    break

        from model.widget_model import WidgetModel
        tmp = WidgetModel(getattr(self.model, "name", ""))
        tmp.data = dict(self.model.data)

        siblings = []
        if owner is not None:
            if hasattr(owner, "all_point_sheets") and callable(owner.all_point_sheets):
                try:
                    siblings = list(owner.all_point_sheets(built_only=True))
                except TypeError:
                    siblings = list(owner.all_point_sheets())
            else:
                siblings = list(getattr(owner, "sheets", None) or [])
        if self not in siblings:
            siblings.append(self)

        for ps in siblings:
            if isinstance(ps, PointBindingSheet):
                b = ps._binding_from_ui()
                write_binding(tmp, ps.point_name, b)
                ps._write_null(tmp, ps.point_name, b.mode == MODE_ABSOLUTE)

        try:
            visiting = set()
            frame = self.active_coord_frame()
            coords = {
                p: resolve_point_live(
                    tmp, p, self._lookup, visiting, self.geometry,
                    eval_var=self._eval_var_design, coord_frame=frame,
                )
                for p in self.points
            }
        except Exception:
            return
        widget.preview_points_visual(coords)

    def _on_snap_zero_clicked(self):
        """Đặt khoảng lệch dx/dy (hoặc r/phi) về (0, 0) để gắn sát ngay vào điểm mốc."""
        self._user_snapped_zero = True
        self.combo_ref_var_x.set_expr("", emit=False)
        self.combo_ref_var_y.set_expr("", emit=False)
        self.edit_dx.setText("0")
        self.edit_dy.setText("0")
        self._sync_ref_axis_rows()

    def _on_ref_point_changed(self, *args):
        """Đổi điểm mốc (P1/P2/Center/Top/...): tự điền khoảng lệch nếu trống (trừ khi đã Snap 0), rồi preview."""
        self._prefill_relative_offset_if_empty()
        self._on_live_preview_trigger()

    def _prefill_relative_offset_if_empty(self, *args):
        """Relative/Following: ô dx/dy chỉ đọc nên tự điền khoảng lệch thực tế
        (điểm này - điểm mốc của vật đích) khi 2 ô vẫn đang là 0/trống và chưa
        gắn biến -> giữ nguyên vị trí hiện tại thay vì nhảy dính vào vật đích.
        Không chạy trong lúc nạp dữ liệu hoặc khi người dùng vừa chủ động bấm Snap (0, 0)."""
        if getattr(self, "_loading", False) or getattr(self, "_user_snapped_zero", False):
            return
        if self.model is None or self.geometry is None:
            return
        if self._selected_mode() not in (MODE_RELATIVE, MODE_FOLLOWING):
            return
        target = str(self.combo_object.currentData() or "")
        if not target:
            return
        if self.combo_ref_var_x.currentData() or self.combo_ref_var_y.currentData():
            return
        tx = self.edit_dx.text().strip()
        ty = self.edit_dy.text().strip()
        if tx not in ("", "0", "0.0", "-0", "-0.0") or ty not in ("", "0", "0.0", "-0", "-0.0"):
            return
        ref = str(self.combo_point.currentData() or "P1")
        p_this = self.geometry.read_point(self.model, self.point_name)
        p_ref = self._lookup(target, ref)
        if p_this is None or p_ref is None:
            return
        dx = p_this[0] - p_ref[0]
        dy_scene = p_this[1] - p_ref[1]
        frame = self.active_coord_frame()
        if self.r_polar.isChecked():
            if frame.is_screen:
                r_u = math.hypot(dx, dy_scene)
                phi_u = y_scene_to_user(math.atan2(dy_scene, dx))
            else:
                r_u, phi_u = frame.polar_from_scene(dx, dy_scene)
            self.edit_dx.setText(format_number(r_u))
            self.edit_dy.setText(format_number(phi_u))
        else:
            dux, duy = frame.delta_from_scene(dx, dy_scene)
            self.edit_dx.setText(format_number(dux))
            self.edit_dy.setText(format_number(duy))

    def _prefill_relto_offset_if_empty(self):
        """Học PAKMA: bấm sang Rel. to tự điền khoảng lệch thực tế (this - other)
        khi 2 ô vẫn đang là 0/trống (và chưa gắn biến) -> tránh hình bị bẹp về 0."""
        if self.model is None or self.geometry is None:
            return
        if self.combo_relto_var_x.currentData() or self.combo_relto_var_y.currentData():
            return
        tx = self.edit_relto_x.text().strip()
        ty = self.edit_relto_y.text().strip()
        if tx not in ("", "0", "0.0", "-0", "-0.0") or ty not in ("", "0", "0.0", "-0", "-0.0"):
            return
        other = str(self.combo_relto_point.currentData() or "")
        if not other:
            other = "P2" if self.point_name == "P1" else "P1"
        p_this = self.geometry.read_point(self.model, self.point_name)
        p_other = self.geometry.read_point(self.model, other)
        if p_this is None or p_other is None:
            return
        dx = p_this[0] - p_other[0]
        dy_scene = p_this[1] - p_other[1]
        frame = self.active_coord_frame()
        if self.r_relto_polar.isChecked():
            if frame.is_screen:
                r = math.hypot(dx, dy_scene)
                phi_user = y_scene_to_user(math.atan2(dy_scene, dx))
            else:
                r, phi_user = frame.polar_from_scene(dx, dy_scene)
            self.edit_relto_x.setText(format_number(r))
            self.edit_relto_y.setText(format_number(phi_user))
        else:
            dux, duy = frame.delta_from_scene(dx, dy_scene)
            self.edit_relto_x.setText(format_number(dux))
            self.edit_relto_y.setText(format_number(duy))

    def _sync_page(self):
        mode = self._selected_mode()
        if mode in (MODE_RELATIVE, MODE_FOLLOWING):
            self._stack.setCurrentIndex(1)
        elif mode == MODE_FIXED:
            self._stack.setCurrentIndex(2)
        elif mode == MODE_CONST_FORM:
            self._stack.setCurrentIndex(3)
        elif mode == MODE_RELTO:
            self._stack.setCurrentIndex(4)
        else:
            self._stack.setCurrentIndex(0)
        # Tiêu đề khung đổi theo chế độ, kiểu PAKMA: "Link: absolute", ...
        # (bỏ groupbox "P1" trùng tên với tab).
        if hasattr(self, "_box"):
            self._box.setTitle(self._link_title(mode))
        if hasattr(self, "combo_object"):
            self._on_object_changed()
        if mode == MODE_ABSOLUTE and hasattr(self, "null_box"):
            self._sync_abs_null_visibility()
        # Dấu ✓ cho nút đang chọn (ngoài nền xanh + thanh accent).
        for m, b in getattr(self, "_mode_buttons", {}).items():
            base = self._mode_text.get(m, b.text())
            b.setText(("\u2713 " + base) if m == mode else base)

    def _link_title(self, mode: str) -> str:
        label = getattr(self, "_mode_text", {}).get(mode, mode)
        return f"{tr('dialog.point_link_prefix', 'Link')}: {label}"

    def _find_scene_widget(self, target_name: str):
        """Tìm widget đích trên scene theo tên (bỏ qua chính widget đang sửa và handle)."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        return find_scene_widget(widget, target_name)

    def _ref_points_for_target(self, target_name: str) -> List[str]:
        """Danh sách điểm mốc hợp lệ (P1/P2/P3 + neo Center/Top/Bottom/Left/Right) của vật đích."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        return ref_points_for_target(widget, target_name, fallback_points=self.points)

    def _populate_ref_point_combo(self, combo: QComboBox, target_name: str, preferred: Optional[str] = None):
        """Cập nhật danh sách điểm mốc (P1/P2/Center/Top/...) theo vật đích được chọn."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        populate_ref_point_combo(combo, widget, target_name, preferred=preferred, fallback_points=self.points)

    def _on_null_object_changed(self, *args):
        """Khi đổi vật mốc Null point -> nạp lại danh sách điểm mốc của vật đó."""
        self._populate_ref_point_combo(
            self.combo_null_point, str(self.combo_null_object.currentData() or "")
        )
        self._on_live_preview_trigger()

    def _on_object_changed(self, *args):
        """Ở Relative/Following mà chưa chọn vật -> khoá Point/dx/dy.

        Các trường này chỉ có nghĩa khi bám theo vật khác; ở Absolute chúng
        không dùng nên để nguyên (tránh ảnh hưởng Save Guard/validation).
        """
        target_name = str(self.combo_object.currentData() or "")
        if not target_name:
            self._user_snapped_zero = False
        self._populate_ref_point_combo(self.combo_point, target_name)
        on_ref = self._selected_mode() in (MODE_RELATIVE, MODE_FOLLOWING)
        enabled = (not on_ref) or bool(target_name)
        self.combo_point.setEnabled(enabled)
        if hasattr(self, "btn_ref_snap_zero"):
            self.btn_ref_snap_zero.setEnabled(enabled and bool(target_name))
        for w in (self.combo_ref_var_x, self.combo_ref_var_y,
                  self.edit_dx, self.edit_dy,
                  self.edit_ref_factor_x, self.edit_ref_factor_y,
                  self.edit_ref_phi0):
            w.setEnabled(enabled)
        self._prefill_relative_offset_if_empty()
        self._on_live_preview_trigger()

    def _on_coord_changed(self):
        """Nhãn ô nhập của trang Relative/Following theo hệ toạ độ."""
        polar = self.r_polar.isChecked()
        self.lbl_dx.setText(tr("dialog.point_lbl_r" if polar else "dialog.point_lbl_dx",
                               "r:" if polar else "dx:"))
        self.lbl_dy.setText(tr("dialog.point_lbl_phi" if polar else "dialog.point_lbl_dy",
                               "phi:" if polar else "dy:"))
        self._sync_ref_axis_rows()

    def _on_relto_coord_changed(self):
        """Nhãn ô nhập của trang Rel. to theo hệ toạ độ."""
        polar = self.r_relto_polar.isChecked()
        self.lbl_relto_x.setText(tr("dialog.point_lbl_r" if polar else "dialog.point_lbl_dx",
                                    "r:" if polar else "dx:"))
        self.lbl_relto_y.setText(tr("dialog.point_lbl_phi" if polar else "dialog.point_lbl_dy",
                                    "phi:" if polar else "dy:"))
        self._sync_relto_axis_rows()

    def _on_abs_coord_changed(self):
        """Nhãn ô nhập của trang Absolute theo hệ toạ độ / combo Constant-Displace."""
        polar = self.r_abs_polar.isChecked()
        self.combo_abs_kind.setEnabled(not polar)
        if polar:
            self.lbl_abs_x.setText(tr("dialog.point_lbl_r", "r:"))
            self.lbl_abs_y.setText(tr("dialog.point_lbl_phi", "phi:"))
        elif self.combo_abs_kind.currentData() == "versatz":
            self.lbl_abs_x.setText(tr("dialog.point_lbl_dx", "dx:"))
            self.lbl_abs_y.setText(tr("dialog.point_lbl_dy", "dy:"))
        else:
            self.lbl_abs_x.setText(tr("dialog.point_lbl_x", "x:"))
            self.lbl_abs_y.setText(tr("dialog.point_lbl_y", "y:"))
        self._sync_abs_allow_anchors()
        self._sync_abs_axis_rows()

    def _ensure_null_mode_options(self, *, include_legacy_relative: bool):
        """Chỉ chèn mục 'Relative null point' khi mở file .pap cũ đã lưu null_mode='relative'."""
        rel_idx = self.combo_null_mode.findData(NULL_MODE_RELATIVE)
        if include_legacy_relative:
            if rel_idx < 0:
                val, key, default = _NULL_MODE_LEGACY_RELATIVE
                self.combo_null_mode.blockSignals(True)
                self.combo_null_mode.addItem(tr(key, default), val)
                self.combo_null_mode.blockSignals(False)
        elif rel_idx >= 0 and self.combo_null_mode.currentData() != NULL_MODE_RELATIVE:
            self.combo_null_mode.blockSignals(True)
            self.combo_null_mode.removeItem(rel_idx)
            self.combo_null_mode.blockSignals(False)

    def _on_null_mode_changed(self):
        mode = self.combo_null_mode.currentData() or NULL_MODE_NONE
        if not getattr(self, "_loading", False) and mode != NULL_MODE_RELATIVE:
            self._ensure_null_mode_options(include_legacy_relative=False)
        abs_vis = mode == NULL_MODE_ABSOLUTE
        rel_vis = mode == NULL_MODE_RELATIVE
        self.null_abs_row.setVisible(abs_vis)
        self.null_rel_row.setVisible(rel_vis)
        if hasattr(self, "btn_pick_null"):
            self.btn_pick_null.setVisible(abs_vis)
        self._on_live_preview_trigger()

    @property
    def cb_show_names(self):
        """Checkbox dùng chung 'Show element names' nằm ở footer PropertyDialog."""
        owner = self.get_owner()
        return getattr(owner, "cb_show_names", None) if owner is not None else None

    def _selected_mode(self) -> str:
        for mode, btn in self._mode_buttons.items():
            if btn.isChecked():
                return mode
        return MODE_ABSOLUTE

    def _set_mode(self, mode: str):
        btn = self._mode_buttons.get(mode, self._mode_buttons[MODE_ABSOLUTE])
        btn.setChecked(True)
        self._sync_page()

    # --------------------------------------------------------------- dữ liệu
    def load_properties(self, model):
        self.model = model
        self._loading = True
        self._user_snapped_zero = False
        try:
            self._refresh_objects()
            binding = self._read_binding(model, self.point_name)
            self._refresh_variables(extra_vars=(binding.var_x, binding.var_y))
            self._apply_binding(binding)
            self._apply_null(self._read_null(model, self.point_name))
            if self.owner is not None:
                self.bind_formula_contexts()
            # Ghi nhận trạng thái UI lúc nạp để dirty-check (tránh ghi đè Geometry
            # khi người dùng không chỉnh gì bên các tab P1/P2/P3).
            self._loaded_snapshot = self._ui_snapshot()
            self._loaded_once = True
            self._update_cross_coordsys_hint()
        finally:
            self._loading = False

    def _ui_snapshot(self, frame=None):
        """Ảnh chụp trạng thái UI hiện tại (binding + null) cho dirty-check."""
        return (self._binding_from_ui(frame=frame), self._null_from_ui(frame=frame))

    def on_coordsys_changed(self, old_frame: CoordFrame, new_frame: CoordFrame):
        """Quy đổi toàn bộ số tĩnh của PointBinding & Null point từ old_frame -> scene -> new_frame."""
        if not getattr(self, "_loaded_once", False):
            return
        was_clean = (getattr(self, "_loaded_snapshot", None) is not None
                     and self._loaded_snapshot == self._ui_snapshot(frame=old_frame))
        if was_clean:
            binding, null_spec = self._loaded_snapshot
        else:
            binding = self._binding_from_ui(frame=old_frame)
            null_spec = self._null_from_ui(frame=old_frame)
        prev = self._loading
        self._loading = True
        try:
            self._apply_binding(binding, frame=new_frame)
            self._apply_null(null_spec, frame=new_frame)
            if was_clean:
                self._loaded_snapshot = self._ui_snapshot(frame=new_frame)
            self._update_cross_coordsys_hint()
        finally:
            self._loading = prev

    def is_dirty(self) -> bool:
        """True nếu người dùng đã thay đổi bất kỳ giá trị nào trên tab P này."""
        snap = getattr(self, "_loaded_snapshot", None)
        if snap is None:
            return True
        return snap != self._ui_snapshot()

    def _any_point_sheet_dirty(self) -> bool:
        """True nếu tab P này hoặc bất kỳ sheet P cùng hộp thoại nào đã được sửa."""
        if self.is_dirty():
            return True
        owner = self.get_owner()
        if owner is None:
            return False
        if hasattr(owner, "all_point_sheets") and callable(owner.all_point_sheets):
            try:
                siblings = owner.all_point_sheets(built_only=True)
            except TypeError:
                siblings = owner.all_point_sheets()
        else:
            siblings = getattr(owner, "sheets", None) or []
        for sheet in siblings:
            if isinstance(sheet, PointBindingSheet) and sheet is not self:
                if sheet.is_dirty():
                    return True
        return False

    def save_properties(self, model, force: bool = False):
        this_point = self.point_name

        # Không có sheet P nào bị chỉnh sửa (và không bị ép lưu khi chuyển chế độ)
        # -> KHÔNG ghi đè hình học/term đang có. Chỉ đồng bộ lại cache p*_x/y nếu
        # model vốn đang ở chế độ Absolute hằng số.
        if not force and not self._any_point_sheet_dirty():
            if model.contains(point_attr(this_point, "x")) or model.contains(point_attr(this_point, "y")):
                b = self._read_binding(model, this_point)
                if b.mode == MODE_ABSOLUTE and not b.polar and not b.displace:
                    cur = self.geometry.read_point(model, this_point)
                    if cur is not None:
                        model.put(point_attr(this_point, "x"), _clean(cur[0]))
                        model.put(point_attr(this_point, "y"), _clean(cur[1]))
            return

        from util.constants import ATTR_POS_SOURCE, POS_SOURCE_POINTS
        model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)

        binding = self._binding_from_ui()
        write_binding(model, this_point, binding)
        is_abs = binding.mode == MODE_ABSOLUTE
        self._write_null(model, this_point, is_abs)

        # Giải TẤT CẢ điểm từ property bag (đọc lại sau khi ghi). Resolver tự
        # xử lý "Rel. to" (đỉnh mốc), mốc quy chiếu/null point, và trục <Obj>.prop.
        visiting = set()
        frame = self.active_coord_frame()
        coords = {
            p: resolve_point_live(
                model, p, self._lookup, visiting, self.geometry,
                eval_var=self._eval_var_design, coord_frame=frame,
            )
            for p in self.points
        }
        # Adapter ghi hình học theo loại widget (bbox -> x/y/w/h; from/to ->
        # from/to; tri3 -> 3 đỉnh) và xoá term vị trí tương ứng.
        self.geometry.apply(model, [coords[p] for p in self.points])
        # Ghi toạ độ tuyệt đối từng điểm để các tab ổn định qua mỗi lần lưu.
        for p in self.points:
            model.put(point_attr(p, "x"), _clean(coords[p][0]))
            model.put(point_attr(p, "y"), _clean(coords[p][1]))

    def _binding_from_ui(self, frame=None) -> PointBinding:
        fr = frame if frame is not None else self.active_coord_frame()
        mode = self._selected_mode()

        def _polar_ui_to_scene(ur: float, uphi: float):
            if fr.is_screen:
                phi_s = y_user_to_scene(uphi)
                return ur, phi_s, ur * math.cos(phi_s), ur * math.sin(phi_s)
            dx_s, dy_s = fr.polar_to_scene(ur, uphi)
            return math.hypot(dx_s, dy_s), math.atan2(dy_s, dx_s), dx_s, dy_s

        if mode == MODE_ABSOLUTE:
            var_x = str(self.combo_abs_var_x.currentData() or "")
            var_y = str(self.combo_abs_var_y.currentData() or "")
            fac_x = self.edit_abs_factor_x.value(1.0) if var_x else 1.0
            fac_y = self.edit_abs_factor_y.value(1.0) if var_y else 1.0
            phi0 = self.edit_abs_phi0.value(0.0) if (var_y and self.r_abs_polar.isChecked()) else 0.0
            if self.r_abs_polar.isChecked():
                r_s, phi_s, _dx, _dy = _polar_ui_to_scene(self.edit_x.value(0.0), self.edit_y.value(0.0))
                return PointBinding(
                    mode=mode, polar=True,
                    r=r_s, phi=phi_s,
                    var_x=var_x, var_y=var_y,
                    factor_x=fac_x, factor_y=fac_y, phi0=phi0)
            ux = self.edit_x.value(0.0)
            uy = self.edit_y.value(0.0)
            if self.combo_abs_kind.currentData() == "versatz":
                # Displace: giá trị là khoảng dời (dx, dy) so với mốc quy chiếu.
                vx, vy = fr.delta_to_scene(ux, uy)
                return PointBinding(
                    mode=mode, x=vx, y=vy, dx=vx, dy=vy, displace=True,
                    var_x=var_x, var_y=var_y,
                    factor_x=fac_x, factor_y=fac_y)
            vx, vy = fr.to_scene(ux, uy)
            return PointBinding(
                mode=mode, x=vx, y=vy,
                var_x=var_x, var_y=var_y,
                factor_x=fac_x, factor_y=fac_y)
        if mode in (MODE_RELATIVE, MODE_FOLLOWING):
            polar = self.r_polar.isChecked()
            var_x = str(self.combo_ref_var_x.currentData() or "")
            var_y = str(self.combo_ref_var_y.currentData() or "")
            fac_x = self.edit_ref_factor_x.value(1.0) if var_x else 1.0
            fac_y = self.edit_ref_factor_y.value(1.0) if var_y else 1.0
            phi0 = self.edit_ref_phi0.value(0.0) if (var_y and polar) else 0.0
            if polar:
                r, phi, dx, dy = _polar_ui_to_scene(self.edit_dx.value(0.0), self.edit_dy.value(0.0))
            else:
                r = phi = 0.0
                dx, dy = fr.delta_to_scene(self.edit_dx.value(0.0), self.edit_dy.value(0.0))
            return PointBinding(
                mode=mode,
                target=str(self.combo_object.currentData() or ""),
                ref_point=str(self.combo_point.currentData() or "P1"),
                dx=dx, dy=dy, polar=polar, r=r, phi=phi,
                var_x=var_x, var_y=var_y,
                factor_x=fac_x, factor_y=fac_y, phi0=phi0,
            )
        if mode == MODE_RELTO:
            other = str(self.combo_relto_point.currentData() or "")
            if not other:
                other = "P2" if self.point_name == "P1" else "P1"
            polar = self.r_relto_polar.isChecked()
            var_x = str(self.combo_relto_var_x.currentData() or "")
            var_y = str(self.combo_relto_var_y.currentData() or "")
            fac_x = self.edit_relto_factor_x.value(1.0) if var_x else 1.0
            fac_y = self.edit_relto_factor_y.value(1.0) if var_y else 1.0
            phi0 = self.edit_relto_phi0.value(0.0) if (var_y and polar) else 0.0
            if polar:
                r, phi, dx, dy = _polar_ui_to_scene(self.edit_relto_x.value(0.0), self.edit_relto_y.value(0.0))
            else:
                r = phi = 0.0
                dx, dy = fr.delta_to_scene(self.edit_relto_x.value(0.0), self.edit_relto_y.value(0.0))
            return PointBinding(
                mode=mode, ref_point=other,
                dx=dx, dy=dy, polar=polar, r=r, phi=phi,
                var_x=var_x, var_y=var_y,
                factor_x=fac_x, factor_y=fac_y, phi0=phi0,
            )
        return PointBinding(mode=mode)

    def _apply_binding(self, binding: PointBinding, frame=None):
        fr = frame if frame is not None else self.active_coord_frame()

        def _polar_scene_to_ui(r_s: float, phi_s: float):
            if fr.is_screen:
                return r_s, y_scene_to_user(phi_s)
            return fr.polar_from_scene(r_s * math.cos(phi_s), r_s * math.sin(phi_s))

        # 2 chế độ dư đã bỏ khỏi UI -> map về hành vi tương đương (file cũ vẫn mở được).
        mode = binding.mode
        if mode == MODE_CONST_FORM:
            mode = MODE_FIXED
        elif mode == MODE_FOLLOWING:
            mode = MODE_RELATIVE
        self._set_mode(mode)
        if mode == MODE_ABSOLUTE:
            self.r_abs_polar.setChecked(binding.polar)
            self.r_abs_cartesian.setChecked(not binding.polar)
            _kind = "versatz" if (binding.displace and not binding.polar) else "const"
            _idx = self.combo_abs_kind.findData(_kind)
            if _idx >= 0:
                self.combo_abs_kind.setCurrentIndex(_idx)
            self._sync_abs_allow_anchors()
            self._select_var(self.combo_abs_var_x, binding.var_x)
            self._select_var(self.combo_abs_var_y, binding.var_y)
            self.edit_abs_factor_x.setText(format_number(binding.factor_x))
            self.edit_abs_factor_y.setText(format_number(binding.factor_y))
            self.edit_abs_phi0.setText(format_number(binding.phi0))
            self._on_abs_coord_changed()
            if binding.polar:
                ur, uphi = _polar_scene_to_ui(binding.r, binding.phi)
                self.edit_x.setText(format_number(ur))
                self.edit_y.setText(format_number(uphi))
            elif binding.displace:
                ux, uy = fr.delta_from_scene(binding.dx, binding.dy)
                self.edit_x.setText(format_number(ux))
                self.edit_y.setText(format_number(uy))
            else:
                ux, uy = fr.from_scene(binding.x, binding.y)
                self.edit_x.setText(format_number(ux))
                self.edit_y.setText(format_number(uy))
            return
        if mode == MODE_RELTO:
            ux, uy = fr.from_scene(binding.x, binding.y)
            self.edit_x.setText(format_number(ux))
            self.edit_y.setText(format_number(uy))
            self.r_relto_polar.setChecked(binding.polar)
            self.r_relto_cartesian.setChecked(not binding.polar)
            idx = self.combo_relto_point.findData(binding.ref_point)
            if idx >= 0:
                self.combo_relto_point.setCurrentIndex(idx)
            self._select_var(self.combo_relto_var_x, binding.var_x)
            self._select_var(self.combo_relto_var_y, binding.var_y)
            self.edit_relto_factor_x.setText(format_number(binding.factor_x))
            self.edit_relto_factor_y.setText(format_number(binding.factor_y))
            self.edit_relto_phi0.setText(format_number(binding.phi0))
            self._on_relto_coord_changed()
            if binding.polar:
                ur, uphi = _polar_scene_to_ui(binding.r, binding.phi)
                self.edit_relto_x.setText(format_number(ur))
                self.edit_relto_y.setText(format_number(uphi))
            else:
                dux, duy = fr.delta_from_scene(binding.dx, binding.dy)
                self.edit_relto_x.setText(format_number(dux))
                self.edit_relto_y.setText(format_number(duy))
            return
        ux, uy = fr.from_scene(binding.x, binding.y)
        self.edit_x.setText(format_number(ux))
        self.edit_y.setText(format_number(uy))
        self.r_polar.setChecked(binding.polar)
        self.r_cartesian.setChecked(not binding.polar)
        self._select_var(self.combo_ref_var_x, binding.var_x)
        self._select_var(self.combo_ref_var_y, binding.var_y)
        self.edit_ref_factor_x.setText(format_number(binding.factor_x))
        self.edit_ref_factor_y.setText(format_number(binding.factor_y))
        self.edit_ref_phi0.setText(format_number(binding.phi0))
        self._on_coord_changed()
        if binding.uses_reference and binding.polar:
            ur, uphi = _polar_scene_to_ui(binding.r, binding.phi)
            self.edit_dx.setText(format_number(ur))
            self.edit_dy.setText(format_number(uphi))
        else:
            dux, duy = fr.delta_from_scene(binding.dx, binding.dy)
            self.edit_dx.setText(format_number(dux))
            self.edit_dy.setText(format_number(duy))
        idx = self.combo_object.findData(binding.target)
        if idx >= 0:
            self.combo_object.setCurrentIndex(idx)
        self._populate_ref_point_combo(
            self.combo_point, str(self.combo_object.currentData() or ""),
            preferred=binding.ref_point or "P1",
        )

    # ------------------------------------------------------- property bag
    # Đọc/ghi property bag + giải điểm: logic nằm ở util/point_binding.py
    # (nguồn sự thật duy nhất, dùng chung với engine) — sheet chỉ điều phối UI.
    def _read_binding(self, model, point: str) -> PointBinding:
        return read_binding(model, point, self.geometry)

    def _write_binding(self, model, point: str, binding: PointBinding):
        write_binding(model, point, binding)

    # ------------------------------------------------------ null point
    def _read_null(self, model, point: str):
        return read_null(model, point)

    def _apply_null(self, spec, frame=None):
        fr = frame if frame is not None else self.active_coord_frame()
        mode, nx, ny, target, ref = spec
        self._ensure_null_mode_options(include_legacy_relative=(mode == NULL_MODE_RELATIVE))
        idx = self.combo_null_mode.findData(mode)
        if idx >= 0:
            self.combo_null_mode.setCurrentIndex(idx)
        else:
            self.combo_null_mode.setCurrentIndex(0)
        unx, uny = fr.from_scene(nx, ny)
        self.edit_null_x.setText(format_number(unx))
        self.edit_null_y.setText(format_number(uny))
        idx = self.combo_null_object.findData(target)
        if idx >= 0:
            self.combo_null_object.setCurrentIndex(idx)
        self._populate_ref_point_combo(
            self.combo_null_point, str(self.combo_null_object.currentData() or ""),
            preferred=ref or "P1",
        )
        self._on_null_mode_changed()

    def bind_formula_contexts(self):
        """Gắn ngữ cảnh @o/@v cho 2 ô Null point (cho phép trích xuất cả biến Model chưa export)."""
        super().bind_formula_contexts()
        exported_vars = set(self.get_exported_variables())
        all_vars = set(self.get_all_model_variables())
        scene = self._resolve_scene_for_owner()
        owner_widget = getattr(self.owner, "widget", None) if self.owner else None
        doc = self.get_document()
        for ed in (self.edit_null_x, self.edit_null_y):
            if isinstance(ed, FormulaLineEdit):
                ed.configure_context(
                    exported_vars | all_vars,
                    model_variables=all_vars,
                    scene=scene,
                    excluded_widget=owner_widget,
                    doc=doc,
                    widget=owner_widget,
                )

    def _parse_null_coord(self, edit, default: float = 0.0) -> float:
        """Đọc giá trị số của ô Null point (hỗ trợ số thuần hoặc biểu thức/hằng Model xác định)."""
        raw = (edit.text() or "").strip() if edit is not None else ""
        if not raw:
            return default
        num = parse_number(raw, None)
        if num is not None:
            return float(num)
        try:
            from gui.input.formula_state_classifier import classify_formula, FormulaState
            owner = self.get_owner()
            widget = getattr(owner, "widget", None) if owner else None
            scene = widget.scene() if widget is not None and hasattr(widget, "scene") else None
            doc = self.get_document() if hasattr(self, "get_document") else None
            st, val = classify_formula(raw, doc=doc, scene=scene, widget=widget, expect_number=True)
            if st == FormulaState.DETERMINED and val is not None:
                return float(val)
        except Exception:
            pass
        return default

    def _on_pick_null_clicked(self):
        """Mở chế độ đặt / kéo thả trực tiếp điểm mốc Null point trên workspace kèm nút OK/Hủy."""
        panel = self._panel()
        if panel is None or not callable(getattr(panel, "request_canvas_pick", None)):
            return

        from PyQt6.QtCore import QPointF

        fr = self.active_coord_frame()
        # Điểm neo của P1/P2 trên vật đang chỉnh để vẽ đường dẫn nét đứt nối từ Null point
        anchor_scene = None
        w = getattr(self.owner, "widget", None) if self.owner else None
        if w is not None:
            try:
                if hasattr(w, "read_point_live"):
                    pt = w.read_point_live(self.point_name)
                    if pt is not None:
                        anchor_scene = QPointF(float(pt[0]), float(pt[1]))
                if anchor_scene is None and hasattr(w, "scenePos"):
                    anchor_scene = QPointF(w.scenePos())
            except Exception:
                anchor_scene = None

        has_existing = bool(self.edit_null_x.text().strip() or self.edit_null_y.text().strip())
        if has_existing:
            nx = self._parse_null_coord(self.edit_null_x, 0.0)
            ny = self._parse_null_coord(self.edit_null_y, 0.0)
            sx0, sy0 = fr.to_scene(nx, ny)
            init_scene = QPointF(sx0, sy0)
        elif anchor_scene is not None:
            init_scene = QPointF(anchor_scene)
        else:
            sx0, sy0 = fr.to_scene(0.0, 0.0)
            init_scene = QPointF(sx0, sy0)

        pick_kwargs = {
            "confirm": True,
            "initial_scene_pos": init_scene,
            "anchor_scene_pos": anchor_scene,
            "coord_frame": fr,
            "label": tr("dialog.point_null_pick_label", "Null point"),
        }

        def _apply_picked(result):
            if result is None or not isinstance(result, (tuple, list)) or len(result) < 2:
                return
            try:
                px = float(result[0])
                py = float(result[1])
            except (TypeError, ValueError):
                return
            # request_canvas_pick trả (x, y) ở hệ Screen user (Y hướng lên) -> quy về active_coord_frame()
            sx, sy = CoordFrame.screen().to_scene(px, py)
            ux, uy = self.active_coord_frame().from_scene(sx, sy)
            self.edit_null_x.blockSignals(True)
            try:
                self.edit_null_x.setText(format_number(ux))
            finally:
                self.edit_null_x.blockSignals(False)
            self.edit_null_y.setText(format_number(uy))

        win = self.window()
        if win is not None and callable(getattr(win, "run_canvas_pick", None)):
            win.run_canvas_pick(panel, "point", _apply_picked, **pick_kwargs)
        else:
            try:
                panel.request_canvas_pick("point", _apply_picked, **pick_kwargs)
            except TypeError:
                panel.request_canvas_pick("point", _apply_picked)

    def _null_from_ui(self, frame=None):
        fr = frame if frame is not None else self.active_coord_frame()
        mode = self.combo_null_mode.currentData() or NULL_MODE_NONE
        if mode == NULL_MODE_ABSOLUTE:
            sx, sy = fr.to_scene(
                self._parse_null_coord(self.edit_null_x, 0.0),
                self._parse_null_coord(self.edit_null_y, 0.0),
            )
            return (mode, sx, sy, "", "P1")
        if mode == NULL_MODE_RELATIVE:
            return (mode, 0.0, 0.0,
                    str(self.combo_null_object.currentData() or ""),
                    str(self.combo_null_point.currentData() or "P1"))
        return (NULL_MODE_NONE, 0.0, 0.0, "", "P1")

    def _write_null(self, model, point: str, active: bool):
        if not active:
            mode, nx, ny, target, ref = NULL_MODE_NONE, 0.0, 0.0, "", "P1"
        else:
            mode, nx, ny, target, ref = self._null_from_ui()
        model.put(point_attr(point, ATTR_NULL_MODE), mode)
        model.put(point_attr(point, ATTR_NULL_X), _clean(nx))
        model.put(point_attr(point, ATTR_NULL_Y), _clean(ny))
        model.put(point_attr(point, ATTR_NULL_TARGET), target)
        model.put(point_attr(point, ATTR_NULL_POINT), ref)

    def _null_ui_value(self, active: bool):
        if not active:
            return None
        mode, nx, ny, target, ref = self._null_from_ui()
        if mode == NULL_MODE_ABSOLUTE:
            return nx, ny
        if mode == NULL_MODE_RELATIVE:
            return self._lookup(target, ref)
        return None

    def _null_value_from_model(self, model, point: str):
        return null_point_value(model, point, self._lookup)

    # ------------------------------------------------------------ hình học
    def _current_point(self, model, point: str) -> Tuple[float, float]:
        return self.geometry.read_point(model, point) or (0.0, 0.0)

    def _panel(self):
        """WidgetPanel (QGraphicsScene) chứa widget đang sửa, nếu có.

        WidgetPanel vừa là Scene vừa mang cờ ``show_names``; nếu scene không phải
        WidgetPanel (vd QGraphicsScene trần trong test) thì lấy view đầu tiên.
        """
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        scene = widget.scene() if widget is not None and hasattr(widget, "scene") else None
        if scene is None:
            return None
        if hasattr(scene, "show_names"):
            return scene
        views = scene.views()
        return views[0] if views else None

    def _owner_name(self) -> str:
        """Tên widget đang sửa (để 'Show element name' chỉ hiện tên nó)."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        return (getattr(widget, "name", "") or "").strip()

    def _eval_var_design(self, expr: str, is_x: bool = True) -> Optional[float]:
        """Đánh giá tức thì tham chiếu thuộc tính vật Animation (<Obj>.prop) khi lưu."""
        if not expr or not is_anim_ref_expr(expr):
            return None
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is not None and hasattr(widget, "_eval_bound_term"):
            try:
                return widget._eval_bound_term(
                    str(expr).strip(), {}, is_x=is_x,
                    receiver_frame=self.active_coord_frame(),
                )
            except Exception:
                return None
        return None
    _eval_var_design._accepts_axis = True

    def _lookup(self, target: str, ref_point: str) -> Optional[Tuple[float, float]]:
        """Toạ độ tuyệt đối của điểm P1/P2/P3 hoặc điểm neo (Center/Top/Bottom/Left/Right) của vật đích."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        return lookup_widget_point(widget, target, ref_point)

    # --------------------------------------------------- chặn vòng (Save Guard)
    def _ui_point_refs(self) -> set:
        """Tập tên vật (chữ thường) đang được chọn trên UI của chính sheet điểm này."""
        refs = set()
        mode = self._selected_mode()
        if mode in (MODE_RELATIVE, MODE_FOLLOWING):
            v = str(self.combo_object.currentData() or "").strip().lower()
            if v:
                refs.add(v)
            for cb in (self.combo_ref_var_x, self.combo_ref_var_y):
                refs.update(extract_anim_ref_targets(str(cb.currentData() or "")))
        elif mode == MODE_ABSOLUTE:
            if self.combo_null_mode.currentData() == NULL_MODE_RELATIVE:
                v = str(self.combo_null_object.currentData() or "").strip().lower()
                if v:
                    refs.add(v)
            for cb in (self.combo_abs_var_x, self.combo_abs_var_y):
                refs.update(extract_anim_ref_targets(str(cb.currentData() or "")))
        elif mode == MODE_RELTO:
            for cb in (self.combo_relto_var_x, self.combo_relto_var_y):
                refs.update(extract_anim_ref_targets(str(cb.currentData() or "")))
        return refs

    def _point_refs(self, wm, is_self: bool, item=None) -> set:
        """Tập tên vật mà một widget tham chiếu qua P1/P2 (target, null target, var_x/y <Obj>.prop)."""
        pts = getattr(item, "point_names", self.points) if item is not None else self.points
        if not is_self:
            return collect_widget_outgoing_refs(wm, item, fallback_pts=self.points)

        # Chính widget đang sửa: lấy UI hiện tại của các sheet điểm đã mở, phần chưa mở đọc từ model.
        owner = self.get_owner()
        siblings = []
        if owner is not None:
            if hasattr(owner, "all_point_sheets") and callable(owner.all_point_sheets):
                try:
                    siblings = list(owner.all_point_sheets(built_only=True))
                except TypeError:
                    siblings = list(owner.all_point_sheets())
            else:
                siblings = list(getattr(owner, "sheets", None) or [])
        sheet_by_pt = {self.point_name.strip().upper(): self}
        for sh in siblings:
            if isinstance(sh, PointBindingSheet):
                sheet_by_pt[sh.point_name.strip().upper()] = sh

        refs = set()
        for pt in pts:
            pt_u = pt.strip().upper()
            if pt_u in sheet_by_pt:
                refs.update(sheet_by_pt[pt_u]._ui_point_refs())
            elif wm is not None:
                refs.update(point_binding_targets(wm, [pt_u]))
        return refs

    def _detect_point_cycle(self):
        """Phát hiện vòng tham chiếu P1/P2 cross-object (A->B->A) khi lưu.

        Tái dùng đồ thị phụ thuộc ``util.ref_graph`` (như OrtSheet cho xterm/yterm).
        Tự tham chiếu cùng vật (Rel. to) KHÔNG tính là vòng.
        """
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is None or not hasattr(widget, "scene"):
            return None
        scene = widget.scene()
        if scene is None:
            return None
        from gui.widget.widget import Widget
        my_name = (getattr(widget, "name", "")
                   or getattr(getattr(widget, "model", None), "name", "") or "").strip().lower()
        if not my_name:
            return None
        names, edges = set(), {}
        for it in scene.items():
            if not isinstance(it, Widget):
                continue
            if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                continue
            wm = getattr(it, "model", None)
            if wm is None:
                continue
            nm = (getattr(it, "name", "") or getattr(wm, "name", "") or "").strip().lower()
            if not nm:
                continue
            names.add(nm)
            edges[nm] = self._point_refs(wm, it is widget, item=it)
        names.add(my_name)
        edges[my_name] = self._point_refs(getattr(widget, "model", None), True, item=widget)
        for nm in list(edges):
            edges[nm] = (edges[nm] & names) - {nm}
        return find_cycle(edges, my_name)

    def validate_all_inputs(self):
        """Save Guard: cú pháp từng ô (lớp cha) + chặn vòng P1/P2 cross-object."""
        ok, wid, msg = super().validate_all_inputs()
        if not ok:
            return ok, wid, msg
        cycle = self._detect_point_cycle()
        if cycle:
            path = " -> ".join(cycle)
            return False, self.edit_x, tr(
                'dialog.point_cycle_ref',
                "Circular P1/P2 reference: {path}. Two elements cannot reference "
                "each other's points.", path=path)
        return True, None, ""

    def _refresh_objects(self):
        names = self._object_names()
        placeholder = tr("dialog.point_select_object", "— Select object —")
        current = self.combo_object.currentData()
        self.combo_object.clear()
        self.combo_object.addItem(placeholder, "")
        for name in names:
            self.combo_object.addItem(name, name)
        idx = self.combo_object.findData(current) if current else 0
        self.combo_object.setCurrentIndex(max(idx, 0))

        current_null = self.combo_null_object.currentData()
        self.combo_null_object.clear()
        self.combo_null_object.addItem(placeholder, "")
        for name in names:
            self.combo_null_object.addItem(name, name)
        idx = self.combo_null_object.findData(current_null) if current_null else 0
        self.combo_null_object.setCurrentIndex(max(idx, 0))
        self._on_object_changed()
        self._on_null_object_changed()

    def _object_names(self) -> List[str]:
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        return collect_target_object_names(widget)


def _clean(value: float):
    """Số nguyên -> int (đẹp khi lưu), còn lại giữ float."""
    return int(value) if float(value).is_integer() else float(value)
