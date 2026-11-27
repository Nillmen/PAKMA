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
    QHBoxLayout,
    QLabel,
    QRadioButton,
    QSizePolicy,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import NumberLineEdit
from util.coord_convention import y_scene_to_user, y_user_to_scene
from util.constants import (
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_DRAW_BACKGROUND,
    ATTR_NULL_MODE, ATTR_NULL_X, ATTR_NULL_Y, ATTR_NULL_TARGET, ATTR_NULL_POINT,
)
from util.i18n import tr
from util.math_util import format_number
from util.ref_graph import find_cycle
from util.point_binding import (
    MODE_ABSOLUTE, MODE_RELATIVE, MODE_FIXED, MODE_CONST_FORM, MODE_FOLLOWING,
    MODE_RELTO, NULL_MODE_ABSOLUTE, NULL_MODE_NONE, NULL_MODE_RELATIVE,
    REF_POINTS, PointBinding, null_point_value, point_attr, read_binding,
    read_null, resolve_point_live, write_binding,
)
from util.point_geometry import BBOX, get_geometry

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

_NULL_MODE_LABELS = (
    (NULL_MODE_NONE, "dialog.point_null_none", "None (origin)"),
    (NULL_MODE_ABSOLUTE, "dialog.point_null_abs", "Absolute null point"),
    (NULL_MODE_RELATIVE, "dialog.point_null_rel", "Relative null point"),
)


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

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(10)

        box = self.create_sub_panel(point_name)
        self._box = box

        # Cột chọn chế độ xếp DỌC bên trái như PAKMA (frpktver.dfm: các nút
        # Fixed/Relative/Absolute/... nằm dọc, panel chi tiết ở bên phải, ngăn
        # cách bằng một đường kẻ dọc).
        mode_col = QWidget(box)
        mode_col.setFixedWidth(150)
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
            btn.setToolTip(tip)
            btn.setStyleSheet(
                "QToolButton{border:1px solid #CBD5E1;background:#F8FAFC;"
                "border-radius:3px;padding:2px 8px;text-align:left;color:#0F172A;}"
                "QToolButton:hover{background:#E2E8F0;}"
                "QToolButton:checked{background:#2563EB;border:1px solid #1D4ED8;"
                "border-left:4px solid #F59E0B;color:#FFFFFF;font-weight:bold;}"
            )
            btn.clicked.connect(self._on_mode_clicked)
            self._mode_group.addButton(btn)
            self._mode_buttons[mode] = btn
            self._mode_text[mode] = btn.text()
            mode_lay.addWidget(btn)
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
        abs_desc.setWordWrap(True)
        abs_desc.setStyleSheet("font-style: italic; color: #64748B;")
        abs_lay.addWidget(abs_desc)

        # Hệ toạ độ (Cartesian / Polar) — PAKMA: rKartesisch / rPolar.
        coord_row = QWidget(page_abs)
        coord_lay = QHBoxLayout(coord_row)
        coord_lay.setContentsMargins(0, 0, 0, 0)
        coord_lay.setSpacing(10)
        self.r_abs_cartesian = QRadioButton(
            tr("dialog.point_coord_cartesian", "Cartesian (x, y)"), coord_row)
        self.r_abs_polar = QRadioButton(
            tr("dialog.point_coord_polar", "Polar (r, phi)"), coord_row)
        self.r_abs_cartesian.setChecked(True)
        self._abs_coord_group = QButtonGroup(self)
        self._abs_coord_group.addButton(self.r_abs_cartesian)
        self._abs_coord_group.addButton(self.r_abs_polar)
        lbl_coord = QLabel(tr("dialog.point_coord_system", "Input coordinates:"), coord_row)
        lbl_coord.setMinimumWidth(120)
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
        kind_lay.setSpacing(10)
        self.combo_abs_kind = QComboBox(kind_row)
        self.combo_abs_kind.addItem(tr("dialog.point_abs_const", "Constant"), "const")
        self.combo_abs_kind.addItem(tr("dialog.point_abs_displace", "Displace"), "versatz")
        self.combo_abs_kind.setToolTip(tr(
            "dialog.point_abs_kind",
            "Constant = absolute coordinate; Displace = offset from null point."))
        lbl_kind = QLabel(tr("dialog.point_abs_kind", "Type:"), kind_row)
        lbl_kind.setMinimumWidth(120)
        kind_lay.addWidget(lbl_kind)
        kind_lay.addWidget(self.combo_abs_kind)
        kind_lay.addStretch(1)
        abs_lay.addWidget(kind_row)

        self.r_abs_cartesian.toggled.connect(self._on_abs_coord_changed)
        self.r_abs_polar.toggled.connect(self._on_abs_coord_changed)
        self.combo_abs_kind.currentIndexChanged.connect(self._on_abs_coord_changed)

        form_abs = QFormLayout()
        form_abs.setContentsMargins(0, 2, 0, 0)
        self.edit_x = NumberLineEdit(page_abs, "0")
        self.edit_y = NumberLineEdit(page_abs, "0")
        self.lbl_abs_x = QLabel("x:", page_abs)
        self.lbl_abs_y = QLabel("y:", page_abs)
        form_abs.addRow(self.lbl_abs_x, self.edit_x)
        form_abs.addRow(self.lbl_abs_y, self.edit_y)
        abs_lay.addLayout(form_abs)

        # Mốc quy chiếu (Null point) — riêng cho từng điểm. Để PHẲNG trong nhóm
        # Absolute (không lồng thêm QGroupBox) đúng như PAKMA: các điều khiển
        # null nằm trực tiếp trong nhóm "Link: absolute", chỉ có 1 lớp viền.
        self.null_box = QWidget(page_abs)
        null_lay = QVBoxLayout(self.null_box)
        null_lay.setContentsMargins(0, 4, 0, 0)
        null_lay.setSpacing(6)
        null_hdr = QLabel(tr("dialog.point_null_group", "Null point"), self.null_box)
        null_hdr.setStyleSheet("font-weight:bold;")
        null_lay.addWidget(null_hdr)

        mode_null_row = QWidget(self.null_box)
        mode_null_lay = QHBoxLayout(mode_null_row)
        mode_null_lay.setContentsMargins(0, 0, 0, 0)
        mode_null_lay.setSpacing(8)
        mode_null_lay.addWidget(QLabel(tr("dialog.point_null_mode", "Mốc:"), mode_null_row))
        self.combo_null_mode = QComboBox(mode_null_row)
        for value, key, default in _NULL_MODE_LABELS:
            self.combo_null_mode.addItem(tr(key, default), value)
        self.combo_null_mode.setToolTip(tr(
            "dialog.point_tip_null",
            "Reference frame for Displace/Polar: origin, an absolute point, "
            "or a P1/P2 point of another object."))
        mode_null_lay.addWidget(self.combo_null_mode)
        mode_null_lay.addStretch(1)
        null_lay.addWidget(mode_null_row)

        self.null_abs_row = QWidget(self.null_box)
        null_abs_lay = QFormLayout(self.null_abs_row)
        null_abs_lay.setContentsMargins(0, 0, 0, 0)
        self.edit_null_x = NumberLineEdit(self.null_abs_row, "0")
        self.edit_null_y = NumberLineEdit(self.null_abs_row, "0")
        self.lbl_null_x = QLabel("x:", self.null_abs_row)
        self.lbl_null_y = QLabel("y:", self.null_abs_row)
        null_abs_lay.addRow(self.lbl_null_x, self.edit_null_x)
        null_abs_lay.addRow(self.lbl_null_y, self.edit_null_y)
        null_lay.addWidget(self.null_abs_row)

        self.null_rel_row = QWidget(self.null_box)
        null_rel_lay = QFormLayout(self.null_rel_row)
        null_rel_lay.setContentsMargins(0, 0, 0, 0)
        self.combo_null_object = QComboBox(self.null_rel_row)
        self.combo_null_point = QComboBox(self.null_rel_row)
        for ref_point in self.points:
            self.combo_null_point.addItem(ref_point, ref_point)
        self.lbl_null_object = QLabel(tr("dialog.point_null_object", "Vật"), self.null_rel_row)
        self.lbl_null_point = QLabel(tr("dialog.point_null_point", "Điểm"), self.null_rel_row)
        null_rel_lay.addRow(self.lbl_null_object, self.combo_null_object)
        null_rel_lay.addRow(self.lbl_null_point, self.combo_null_point)
        null_lay.addWidget(self.null_rel_row)

        self.combo_null_mode.currentIndexChanged.connect(self._on_null_mode_changed)
        abs_lay.addWidget(self.null_box)

        # Nút "Show element names" nằm trong nhóm Absolute như PAKMA
        # (bAbsolutElementnamenZeigen).
        self.cb_show_names = QCheckBox(
            tr("dialog.point_show_names", "Show element name"), page_abs)
        self.cb_show_names.setToolTip(tr(
            "dialog.point_tip_show_names",
            "Temporarily show the name of every element on the canvas."))
        self.cb_show_names.toggled.connect(self._on_show_names_toggled)
        abs_lay.addWidget(self.cb_show_names)

        # ------------------------------- Trang Relative / Following
        page_ref = QWidget(self._stack)
        form_ref = QFormLayout(page_ref)
        form_ref.setContentsMargins(0, 6, 0, 0)
        ref_desc = QLabel(tr(
            "dialog.point_desc_relative",
            "Place the point relative to a point of another object, plus an "
            "offset."), page_ref)
        ref_desc.setWordWrap(True)
        ref_desc.setStyleSheet("font-style: italic; color: #64748B;")
        form_ref.addRow(ref_desc)
        self.combo_object = QComboBox(page_ref)
        self.combo_point = QComboBox(page_ref)
        for ref_point in self.points:
            self.combo_point.addItem(ref_point, ref_point)
        self.edit_dx = NumberLineEdit(page_ref, "0")
        self.edit_dy = NumberLineEdit(page_ref, "0")
        self.r_cartesian = QRadioButton("Cartesian (dx, dy)", page_ref)
        self.r_polar = QRadioButton("Polar (r, phi)", page_ref)
        self.r_cartesian.setChecked(True)
        self._coord_group = QButtonGroup(self)
        self._coord_group.addButton(self.r_cartesian)
        self._coord_group.addButton(self.r_polar)
        coord_row2 = QWidget(page_ref)
        coord_lay2 = QHBoxLayout(coord_row2)
        coord_lay2.setContentsMargins(0, 0, 0, 0)
        coord_lay2.setSpacing(10)
        coord_lay2.addWidget(self.r_cartesian)
        coord_lay2.addWidget(self.r_polar)
        coord_lay2.addStretch(1)
        form_ref.addRow(tr("dialog.point_coord_system", "Hệ toạ độ:"), coord_row2)

        form_ref.addRow(tr("dialog.point_null_object", "Object") + ":", self.combo_object)
        form_ref.addRow(tr("dialog.point_null_point", "Point") + ":", self.combo_point)
        self.lbl_dx = QLabel("dx:", page_ref)
        self.lbl_dy = QLabel("dy:", page_ref)
        form_ref.addRow(self.lbl_dx, self.edit_dx)
        form_ref.addRow(self.lbl_dy, self.edit_dy)
        self.r_cartesian.toggled.connect(self._on_coord_changed)
        self.r_polar.toggled.connect(self._on_coord_changed)
        self._on_coord_changed()
        self.combo_object.currentIndexChanged.connect(self._on_object_changed)

        # ------------------------------- Trang Fixed
        page_fixed = QWidget(self._stack)
        fixed_lay = QVBoxLayout(page_fixed)
        fixed_lay.setContentsMargins(0, 6, 0, 0)
        fixed_lay.setSpacing(6)
        # Dòng mô tả ngắn: trang Fixed vốn tối giản, thêm 1 câu cho đỡ trống.
        fixed_desc = QLabel(tr(
            "dialog.point_fixed_hint",
            "The point stays at its current position."), page_fixed)
        fixed_desc.setWordWrap(True)
        fixed_desc.setStyleSheet("font-style: italic; color: #64748B;")
        fixed_lay.addWidget(fixed_desc)
        # "Display in background" đã chuyển ra FOOTER chung của PropertyDialog
        # (một checkbox duy nhất, hiển thị cho mọi tab) — không còn ở đây.
        fixed_lay.addStretch(1)  # giữ nội dung bám TRÊN (mô tả ở đầu trang)

        # ------------------------------- Trang Const. form
        page_const = QWidget(self._stack)
        const_lay = QVBoxLayout(page_const)
        const_lay.setContentsMargins(0, 6, 0, 0)
        const_lbl = QLabel(tr("dialog.point_no_param", "No additional parameters."), page_const)
        const_lbl.setWordWrap(True)
        const_lay.addWidget(const_lbl)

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
        relto_hint.setWordWrap(True)
        relto_hint.setStyleSheet("font-style: italic; color: #64748B;")
        relto_lay.addWidget(relto_hint)

        # Chọn ĐỈNH MỐC cho Rel-to (triangle có nhiều lựa chọn P1/P2/P3;
        # rect/oval/circle chỉ có 1 đỉnh kia nên combo chỉ 1 mục).
        self.combo_relto_point = QComboBox(page_relto)
        for _p in self.points:
            if _p != point_name:
                self.combo_relto_point.addItem(_p, _p)
        relto_ref_row = QWidget(page_relto)
        relto_ref_lay = QHBoxLayout(relto_ref_row)
        relto_ref_lay.setContentsMargins(0, 0, 0, 0)
        relto_ref_lay.setSpacing(8)
        relto_ref_lay.addWidget(QLabel(
            tr("dialog.point_relto_ref", "Reference point:"), relto_ref_row))
        relto_ref_lay.addWidget(self.combo_relto_point)
        relto_ref_lay.addStretch(1)
        relto_lay.addWidget(relto_ref_row)

        # Nhãn "Coordinates:" cho đồng bộ với Absolute/Relative.
        relto_lay.addWidget(QLabel(
            tr("dialog.point_coord_system", "Coordinates:"), page_relto))
        relto_coord_row = QWidget(page_relto)
        relto_coord_lay = QHBoxLayout(relto_coord_row)
        relto_coord_lay.setContentsMargins(0, 0, 0, 0)
        relto_coord_lay.setSpacing(10)
        # Rel-to là OFFSET (dx/dy) -> nhãn Cartesian (dx, dy) cho khớp Relative.
        self.r_relto_cartesian = QRadioButton(
            tr("dialog.point_coord_cartesian_dxdy", "Cartesian (dx, dy)"), relto_coord_row)
        self.r_relto_polar = QRadioButton(
            tr("dialog.point_coord_polar", "Polar (r, phi)"), relto_coord_row)
        self.r_relto_cartesian.setChecked(True)
        self._relto_coord_group = QButtonGroup(self)
        self._relto_coord_group.addButton(self.r_relto_cartesian)
        self._relto_coord_group.addButton(self.r_relto_polar)
        relto_coord_lay.addWidget(self.r_relto_cartesian)
        relto_coord_lay.addWidget(self.r_relto_polar)
        relto_coord_lay.addStretch(1)
        relto_lay.addWidget(relto_coord_row)
        form_relto = QFormLayout()
        form_relto.setContentsMargins(0, 2, 0, 0)
        self.edit_relto_x = NumberLineEdit(page_relto, "0")
        self.edit_relto_y = NumberLineEdit(page_relto, "0")
        self.lbl_relto_x = QLabel("dx:", page_relto)
        self.lbl_relto_y = QLabel("dy:", page_relto)
        form_relto.addRow(self.lbl_relto_x, self.edit_relto_x)
        form_relto.addRow(self.lbl_relto_y, self.edit_relto_y)
        relto_lay.addLayout(form_relto)
        self.r_relto_cartesian.toggled.connect(self._on_relto_coord_changed)
        self.r_relto_polar.toggled.connect(self._on_relto_coord_changed)
        self._on_relto_coord_changed()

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
        root.addStretch(1)

        self._mode_buttons[MODE_ABSOLUTE].setChecked(True)
        self._sync_page()
        self._on_abs_coord_changed()
        self._on_null_mode_changed()

    # ------------------------------------------------------------------ UI
    def _on_mode_clicked(self):
        self._sync_page()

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
        # Dấu ✓ cho nút đang chọn (ngoài nền xanh + thanh accent).
        for m, b in getattr(self, "_mode_buttons", {}).items():
            base = self._mode_text.get(m, b.text())
            b.setText(("\u2713 " + base) if m == mode else base)

    def _link_title(self, mode: str) -> str:
        label = getattr(self, "_mode_text", {}).get(mode, mode)
        return f"{tr('dialog.point_link_prefix', 'Link')}: {label}"

    def _on_object_changed(self, *args):
        """Ở Relative/Following mà chưa chọn vật -> khoá Point/dx/dy.

        Các trường này chỉ có nghĩa khi bám theo vật khác; ở Absolute chúng
        không dùng nên để nguyên (tránh ảnh hưởng Save Guard/validation).
        """
        on_ref = self._selected_mode() in (MODE_RELATIVE, MODE_FOLLOWING)
        enabled = (not on_ref) or bool(self.combo_object.currentData())
        self.combo_point.setEnabled(enabled)
        self.edit_dx.setEnabled(enabled)
        self.edit_dy.setEnabled(enabled)

    def _on_coord_changed(self):
        """Nhãn ô nhập của trang Relative/Following theo hệ toạ độ."""
        polar = self.r_polar.isChecked()
        self.lbl_dx.setText(tr("dialog.point_lbl_r" if polar else "dialog.point_lbl_dx",
                               "r:" if polar else "dx:"))
        self.lbl_dy.setText(tr("dialog.point_lbl_phi" if polar else "dialog.point_lbl_dy",
                               "phi:" if polar else "dy:"))

    def _on_relto_coord_changed(self):
        """Nhãn ô nhập của trang Rel. to theo hệ toạ độ."""
        polar = self.r_relto_polar.isChecked()
        self.lbl_relto_x.setText(tr("dialog.point_lbl_r" if polar else "dialog.point_lbl_dx",
                                    "r:" if polar else "dx:"))
        self.lbl_relto_y.setText(tr("dialog.point_lbl_phi" if polar else "dialog.point_lbl_dy",
                                    "phi:" if polar else "dy:"))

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

    def _on_null_mode_changed(self):
        mode = self.combo_null_mode.currentData() or NULL_MODE_NONE
        abs_vis = mode == NULL_MODE_ABSOLUTE
        rel_vis = mode == NULL_MODE_RELATIVE
        self.null_abs_row.setVisible(abs_vis)
        self.null_rel_row.setVisible(rel_vis)

    def _on_show_names_toggled(self, checked: bool):
        panel = self._panel()
        if panel is not None and hasattr(panel, "show_names"):
            panel.show_names = bool(checked)
            # Chỉ hiện tên phần tử đang sửa (không hiện tên mọi phần tử).
            panel.name_owner = self._owner_name()
            panel.update()
        # Đồng bộ hai hộp kiểm (Absolute + Following) mà không phát lại tín hiệu.
        for cb in (self.cb_show_names, getattr(self, "cb_show_names_ref", None)):
            if cb is None:
                continue
            cb.blockSignals(True)
            cb.setChecked(bool(checked))
            cb.blockSignals(False)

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
        self._refresh_objects()
        binding = self._read_binding(model, self.point_name)
        self._apply_binding(binding)
        self._apply_null(self._read_null(model, self.point_name))
        panel = self._panel()
        if panel is not None:
            panel.name_owner = self._owner_name()
            state = bool(getattr(panel, "show_names", False))
            for cb in (self.cb_show_names, getattr(self, "cb_show_names_ref", None)):
                if cb is None:
                    continue
                cb.blockSignals(True)
                cb.setChecked(state)
                cb.blockSignals(False)
        # Ghi nhận trạng thái UI lúc nạp để dirty-check (tránh ghi đè Geometry
        # khi người dùng không chỉnh gì bên các tab P1/P2/P3).
        self._loaded_snapshot = self._ui_snapshot()

    def _ui_snapshot(self):
        """Ảnh chụp trạng thái UI hiện tại (binding + null) cho dirty-check."""
        return (self._binding_from_ui(), self._null_from_ui())

    def is_dirty(self) -> bool:
        """True nếu người dùng đã thay đổi bất kỳ giá trị nào trên tab P này."""
        snap = getattr(self, "_loaded_snapshot", None)
        if snap is None:
            return True
        return snap != self._ui_snapshot()

    def _any_point_sheet_dirty(self) -> bool:
        """True nếu tab P này hoặc bất kỳ tab P cùng hộp thoại nào đã được sửa."""
        if self.is_dirty():
            return True
        owner = self.get_owner()
        sheets = getattr(owner, "sheets", None) if owner else None
        if not sheets:
            return False
        for sheet in sheets:
            if isinstance(sheet, PointBindingSheet) and sheet is not self:
                if sheet.is_dirty():
                    return True
        return False

    def save_properties(self, model):
        this_point = self.point_name

        # Không có tab P nào bị chỉnh sửa -> KHÔNG ghi đè hình học/term vừa
        # lưu từ tab Geometry (OrtSheet). Chỉ đồng bộ lại toạ độ cache p*_x/y
        # nếu model vốn đã lưu trước đó ở chế độ Absolute hằng số.
        if not self._any_point_sheet_dirty():
            if model.contains(point_attr(this_point, "x")) or model.contains(point_attr(this_point, "y")):
                b = self._read_binding(model, this_point)
                if b.mode == MODE_ABSOLUTE and not b.polar and not b.displace:
                    cur = self.geometry.read_point(model, this_point)
                    if cur is not None:
                        model.put(point_attr(this_point, "x"), _clean(cur[0]))
                        model.put(point_attr(this_point, "y"), _clean(cur[1]))
            return

        binding = self._binding_from_ui()
        write_binding(model, this_point, binding)
        is_abs = binding.mode == MODE_ABSOLUTE
        self._write_null(model, this_point, is_abs)

        # Giải TẤT CẢ điểm từ property bag (đọc lại sau khi ghi). Resolver tự
        # xử lý "Rel. to" (đỉnh mốc) và mốc quy chiếu/null point.
        visiting = set()
        coords = {p: resolve_point_live(model, p, self._lookup, visiting, self.geometry)
                  for p in self.points}
        # Adapter ghi hình học theo loại widget (bbox -> x/y/w/h; from/to ->
        # from/to; tri3 -> 3 đỉnh) và xoá term vị trí tương ứng.
        self.geometry.apply(model, [coords[p] for p in self.points])
        # Ghi toạ độ tuyệt đối từng điểm để các tab ổn định qua mỗi lần lưu.
        for p in self.points:
            model.put(point_attr(p, "x"), _clean(coords[p][0]))
            model.put(point_attr(p, "y"), _clean(coords[p][1]))

    def _binding_from_ui(self) -> PointBinding:
        mode = self._selected_mode()
        if mode == MODE_ABSOLUTE:
            # Ô Y hiển thị theo Y hướng LÊN -> quy về Y-scene (Y xuống) khi lưu.
            if self.r_abs_polar.isChecked():
                return PointBinding(
                    mode=mode, polar=True,
                    r=self.edit_x.value(0.0),
                    phi=y_user_to_scene(self.edit_y.value(0.0)))
            vx = self.edit_x.value(0.0)
            vy = y_user_to_scene(self.edit_y.value(0.0))
            if self.combo_abs_kind.currentData() == "versatz":
                # Displace: giá trị là khoảng dời (dx, dy) so với mốc quy chiếu.
                return PointBinding(
                    mode=mode, x=vx, y=vy, dx=vx, dy=vy, displace=True)
            return PointBinding(mode=mode, x=vx, y=vy)
        if mode in (MODE_RELATIVE, MODE_FOLLOWING):
            polar = self.r_polar.isChecked()
            if polar:
                r = self.edit_dx.value(0.0)
                phi = y_user_to_scene(self.edit_dy.value(0.0))
                dx = r * math.cos(phi)
                dy = r * math.sin(phi)
            else:
                r = phi = 0.0
                dx = self.edit_dx.value(0.0)
                dy = y_user_to_scene(self.edit_dy.value(0.0))
            return PointBinding(
                mode=mode,
                target=str(self.combo_object.currentData() or ""),
                ref_point=str(self.combo_point.currentData() or "P1"),
                dx=dx, dy=dy, polar=polar, r=r, phi=phi,
            )
        if mode == MODE_RELTO:
            # Đỉnh mốc: chọn trong combo (triangle nhiều lựa chọn); mặc định
            # "điểm kia" cho rect/oval/circle.
            other = str(self.combo_relto_point.currentData() or "")
            if not other:
                other = "P2" if self.point_name == "P1" else "P1"
            polar = self.r_relto_polar.isChecked()
            if polar:
                r = self.edit_relto_x.value(0.0)
                phi = y_user_to_scene(self.edit_relto_y.value(0.0))
                dx = r * math.cos(phi)
                dy = r * math.sin(phi)
            else:
                r = phi = 0.0
                dx = self.edit_relto_x.value(0.0)
                dy = y_user_to_scene(self.edit_relto_y.value(0.0))
            return PointBinding(
                mode=mode, ref_point=other,
                dx=dx, dy=dy, polar=polar, r=r, phi=phi,
            )
        return PointBinding(mode=mode)

    def _apply_binding(self, binding: PointBinding):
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
            self._on_abs_coord_changed()
            # Ô Y hiển thị Y hướng LÊN (scene Y xuống -> đảo dấu).
            if binding.polar:
                self.edit_x.setText(format_number(binding.r))
                self.edit_y.setText(format_number(y_scene_to_user(binding.phi)))
            elif binding.displace:
                self.edit_x.setText(format_number(binding.dx))
                self.edit_y.setText(format_number(y_scene_to_user(binding.dy)))
            else:
                self.edit_x.setText(format_number(binding.x))
                self.edit_y.setText(format_number(y_scene_to_user(binding.y)))
            return
        if mode == MODE_RELTO:
            self.r_relto_polar.setChecked(binding.polar)
            self.r_relto_cartesian.setChecked(not binding.polar)
            idx = self.combo_relto_point.findData(binding.ref_point)
            if idx >= 0:
                self.combo_relto_point.setCurrentIndex(idx)
            self._on_relto_coord_changed()
            if binding.polar:
                self.edit_relto_x.setText(format_number(binding.r))
                self.edit_relto_y.setText(format_number(y_scene_to_user(binding.phi)))
            else:
                self.edit_relto_x.setText(format_number(binding.dx))
                self.edit_relto_y.setText(format_number(y_scene_to_user(binding.dy)))
            return
        self.edit_x.setText(format_number(binding.x))
        self.edit_y.setText(format_number(binding.y))
        self.r_polar.setChecked(binding.polar)
        self.r_cartesian.setChecked(not binding.polar)
        self._on_coord_changed()
        if binding.uses_reference and binding.polar:
            self.edit_dx.setText(format_number(binding.r))
            self.edit_dy.setText(format_number(y_scene_to_user(binding.phi)))
        else:
            self.edit_dx.setText(format_number(binding.dx))
            self.edit_dy.setText(format_number(y_scene_to_user(binding.dy)))
        idx = self.combo_object.findData(binding.target)
        if idx >= 0:
            self.combo_object.setCurrentIndex(idx)
        idx = self.combo_point.findData(binding.ref_point)
        if idx >= 0:
            self.combo_point.setCurrentIndex(idx)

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

    def _apply_null(self, spec):
        mode, nx, ny, target, ref = spec
        idx = self.combo_null_mode.findData(mode)
        if idx >= 0:
            self.combo_null_mode.setCurrentIndex(idx)
        self.edit_null_x.setText(format_number(nx))
        self.edit_null_y.setText(format_number(y_scene_to_user(ny)))
        idx = self.combo_null_object.findData(target)
        if idx >= 0:
            self.combo_null_object.setCurrentIndex(idx)
        idx = self.combo_null_point.findData(ref)
        if idx >= 0:
            self.combo_null_point.setCurrentIndex(idx)
        self._on_null_mode_changed()

    def _null_from_ui(self):
        mode = self.combo_null_mode.currentData() or NULL_MODE_NONE
        if mode == NULL_MODE_ABSOLUTE:
            return (mode, self.edit_null_x.value(0.0),
                    y_user_to_scene(self.edit_null_y.value(0.0)), "", "P1")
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

    def _lookup(self, target: str, ref_point: str) -> Optional[Tuple[float, float]]:
        """Toạ độ tuyệt đối của điểm P1/P2 của vật tham chiếu (None nếu không có)."""
        target = (target or "").strip().lower()
        if not target:
            return None
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        scene = widget.scene() if widget and hasattr(widget, "scene") else None
        if scene is None:
            return None
        for item in scene.items():
            name = (getattr(item, "name", "") or "").strip().lower()
            if name != target or item is widget:
                continue
            wm = getattr(item, "model", None)
            if wm is None:
                continue
            # Dùng đúng adapter của VẬT ĐÍCH (rect: góc bbox; circle: tâm/vành).
            geom = get_geometry(getattr(item, "point_geometry_kind", "bbox"))
            pt = geom.read_point(wm, ref_point or "P1")
            return pt
        return None

    # --------------------------------------------------- chặn vòng (Save Guard)
    def _point_refs(self, wm, is_self: bool) -> set:
        """Tập tên vật mà một widget tham chiếu qua P1/P2 (target + null target)."""
        refs = set()
        if wm is not None:
            for pt in self.points:
                for key in (point_attr(pt, "target"), point_attr(pt, ATTR_NULL_TARGET)):
                    v = (wm.get_string(key, "") or "").strip().lower()
                    if v:
                        refs.add(v)
        if is_self:
            mode = self._selected_mode()
            if mode in (MODE_RELATIVE, MODE_FOLLOWING):
                v = str(self.combo_object.currentData() or "").strip().lower()
                if v:
                    refs.add(v)
            if self.combo_null_mode.currentData() == NULL_MODE_RELATIVE:
                v = str(self.combo_null_object.currentData() or "").strip().lower()
                if v:
                    refs.add(v)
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
            edges[nm] = self._point_refs(wm, it is widget)
        names.add(my_name)
        edges[my_name] = self._point_refs(getattr(widget, "model", None), True)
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

    def _object_names(self) -> List[str]:
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        scene = widget.scene() if widget and hasattr(widget, "scene") else None
        if scene is None:
            return []
        own_name = (getattr(widget, "name", "") or "").strip().lower()
        names = set()
        for item in scene.items():
            if item is widget:
                continue
            if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
                continue
            name = (getattr(item, "name", "") or "").strip()
            if name and name.lower() != own_name and getattr(item, "model", None) is not None:
                names.add(name)
        return sorted(names, key=str.lower)


def _clean(value: float):
    """Số nguyên -> int (đẹp khi lưu), còn lại giữ float."""
    return int(value) if float(value).is_integer() else float(value)
