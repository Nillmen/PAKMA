# -*- coding: utf-8 -*-
"""Tab P1 / P2 kiểu PAKMA cho hình chữ nhật.

Mỗi tab xác định MỘT điểm chéo của hình bằng 5 chế độ như hộp thoại
"Attributes" của PAKMA: Absolute / Relative / Fixed / Const. form / Following.
Hai tab P1 + P2 cùng mô tả hộp bao: x/y/width/height được suy ra từ 2 điểm.

Thiết kế:
- Logic hình học thuần nằm ở ``util/point_binding.py`` (test headless được).
- Sheet chỉ đọc/ghi property bag (``p1_mode``, ``p1_x``...) và gọi resolver.
- Giữ nguyên tab Geometry + Formula hiện có; P1/P2 là tab bổ sung.
"""
from __future__ import annotations

from typing import List, Optional, Tuple

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import NumberLineEdit
from util.constants import (
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_DRAW_BACKGROUND,
)
from util.i18n import tr
from util.math_util import format_number
from util.point_binding import (
    MODE_ABSOLUTE, MODE_RELATIVE, MODE_FIXED, MODE_CONST_FORM, MODE_FOLLOWING,
    POINT_MODES, REF_POINTS, PointBinding, point_attr, rect_from_points,
    resolve_point,
)

_MODE_LABELS = {
    MODE_ABSOLUTE: ("dialog.point_mode_abs", "Absolute"),
    MODE_RELATIVE: ("dialog.point_mode_rel", "Relative"),
    MODE_FIXED: ("dialog.point_mode_fixed", "Fixed"),
    MODE_CONST_FORM: ("dialog.point_mode_const", "Const. form"),
    MODE_FOLLOWING: ("dialog.point_mode_follow", "Following"),
}


class PointBindingSheet(PropertyDialogSheet):
    """Tab xác định một điểm chéo P1 hoặc P2 của hình chữ nhật."""

    def __init__(self, owner=None, point_name: str = "P1", title: Optional[str] = None, parent=None):
        super().__init__(owner=owner, title=title or point_name, parent=parent)
        self.point_name = point_name
        self.model = None
        self._objects: List[str] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(10)

        box = self.create_sub_panel(point_name)

        # Hàng chọn 5 chế độ (thuốc, gọn, cân đối).
        mode_row = QWidget(box)
        mode_lay = QHBoxLayout(mode_row)
        mode_lay.setContentsMargins(0, 0, 0, 0)
        mode_lay.setSpacing(4)
        self._mode_group = QButtonGroup(self)
        self._mode_buttons = {}
        for mode in POINT_MODES:
            key, default = _MODE_LABELS[mode]
            btn = QToolButton(mode_row)
            btn.setText(tr(key, default))
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(
                "QToolButton{border:1px solid #CBD5E1;background:#F8FAFC;"
                "border-radius:4px;padding:3px 9px;color:#0F172A;}"
                "QToolButton:hover{background:#E2E8F0;}"
                "QToolButton:checked{background:#2563EB;border:1px solid #1D4ED8;color:#FFFFFF;}"
            )
            btn.clicked.connect(self._on_mode_clicked)
            self._mode_group.addButton(btn)
            self._mode_buttons[mode] = btn
            mode_lay.addWidget(btn)

        self._stack = QStackedWidget(box)

        # Trang Absolute
        page_abs = QWidget(self._stack)
        form_abs = QFormLayout(page_abs)
        form_abs.setContentsMargins(0, 6, 0, 0)
        self.edit_x = NumberLineEdit(page_abs, "0")
        self.edit_y = NumberLineEdit(page_abs, "0")
        form_abs.addRow("X:", self.edit_x)
        form_abs.addRow("Y:", self.edit_y)

        # Trang Relative / Following
        page_ref = QWidget(self._stack)
        form_ref = QFormLayout(page_ref)
        form_ref.setContentsMargins(0, 6, 0, 0)
        self.combo_object = QComboBox(page_ref)
        self.combo_point = QComboBox(page_ref)
        for ref_point in REF_POINTS:
            self.combo_point.addItem(ref_point, ref_point)
        self.edit_dx = NumberLineEdit(page_ref, "0")
        self.edit_dy = NumberLineEdit(page_ref, "0")
        form_ref.addRow("Vật", self.combo_object)
        form_ref.addRow("Điểm", self.combo_point)
        form_ref.addRow("dx:", self.edit_dx)
        form_ref.addRow("dy:", self.edit_dy)

        # Trang Fixed / Const. form
        page_info = QWidget(self._stack)
        info_lay = QVBoxLayout(page_info)
        info_lay.setContentsMargins(0, 6, 0, 0)
        self.lbl_info = QLabel(tr("dialog.point_keep", "Keep current position."), page_info)
        self.lbl_info.setWordWrap(True)
        info_lay.addWidget(self.lbl_info)

        self._stack.addWidget(page_abs)
        self._stack.addWidget(page_ref)
        self._stack.addWidget(page_info)

        # "Display in background" là cờ CẤP PHẦN TỬ (in_hintergrund_zeichnen),
        # nên chỉ tab P1 sở hữu để tránh hai tab cùng ghi đè lẫn nhau.
        self.cb_background = None
        if point_name == "P1":
            self.cb_background = QCheckBox(
                tr("dialog.point_background", "Display in background"), box)

        box_lay = QVBoxLayout(box)
        box_lay.setContentsMargins(12, 12, 12, 12)
        box_lay.setSpacing(8)
        box_lay.addWidget(mode_row)
        box_lay.addWidget(self._stack)
        if self.cb_background is not None:
            box_lay.addWidget(self.cb_background)
        root.addWidget(box)
        root.addStretch(1)

        self._mode_buttons[MODE_ABSOLUTE].setChecked(True)
        self._sync_page()

    # ------------------------------------------------------------------ UI
    def _on_mode_clicked(self):
        self._sync_page()

    def _sync_page(self):
        mode = self._selected_mode()
        if mode in (MODE_RELATIVE, MODE_FOLLOWING):
            self._stack.setCurrentIndex(1)
        elif mode in (MODE_FIXED, MODE_CONST_FORM):
            self._stack.setCurrentIndex(2)
        else:
            self._stack.setCurrentIndex(0)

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
        if self.cb_background is not None:
            self.cb_background.setChecked(bool(model.get_int(ATTR_DRAW_BACKGROUND, 0)))

    def save_properties(self, model):
        this_point = self.point_name
        other_point = "P2" if this_point == "P1" else "P1"

        binding = self._binding_from_ui()
        self._write_binding(model, this_point, binding)

        p_self = resolve_point(binding, self._lookup, self._current_point(model, this_point))
        p_other = resolve_point(
            self._read_binding(model, other_point),
            self._lookup,
            self._current_point(model, other_point),
        )
        x, y, w, h = rect_from_points(p_self, p_other)
        model.put(ATTR_X, _clean(x))
        model.put(ATTR_Y, _clean(y))
        model.put(ATTR_WIDTH, _clean(w))
        model.put(ATTR_HEIGHT, _clean(h))
        # P1/P2 là nguồn hình học hiện tại -> bỏ term để không ghi đè lên x/y/w/h.
        for key in (ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT):
            model.remove(key)
        # Ghi toạ độ tuyệt đối của điểm còn lại để 2 tab ổn định qua các lần lưu.
        model.put(point_attr(other_point, "x"), _clean(p_other[0]))
        model.put(point_attr(other_point, "y"), _clean(p_other[1]))

        if self.cb_background is not None:
            model.put(ATTR_DRAW_BACKGROUND, 1 if self.cb_background.isChecked() else 0)

    def _binding_from_ui(self) -> PointBinding:
        mode = self._selected_mode()
        if mode == MODE_ABSOLUTE:
            return PointBinding(mode=mode, x=self.edit_x.value(0.0), y=self.edit_y.value(0.0))
        if mode in (MODE_RELATIVE, MODE_FOLLOWING):
            return PointBinding(
                mode=mode,
                target=str(self.combo_object.currentData() or ""),
                ref_point=str(self.combo_point.currentData() or "P1"),
                dx=self.edit_dx.value(0.0),
                dy=self.edit_dy.value(0.0),
            )
        return PointBinding(mode=mode)

    def _apply_binding(self, binding: PointBinding):
        self._set_mode(binding.mode)
        self.edit_x.setText(format_number(binding.x))
        self.edit_y.setText(format_number(binding.y))
        self.edit_dx.setText(format_number(binding.dx))
        self.edit_dy.setText(format_number(binding.dy))
        idx = self.combo_object.findData(binding.target)
        if idx >= 0:
            self.combo_object.setCurrentIndex(idx)
        idx = self.combo_point.findData(binding.ref_point)
        if idx >= 0:
            self.combo_point.setCurrentIndex(idx)

    # ------------------------------------------------------- property bag
    def _read_binding(self, model, point: str) -> PointBinding:
        current = self._current_point(model, point)
        mode = (model.get_string(point_attr(point, "mode"), "") or MODE_ABSOLUTE).strip().lower()
        if mode not in POINT_MODES:
            mode = MODE_ABSOLUTE
        binding = PointBinding(mode=mode, x=current[0], y=current[1])
        binding.target = model.get_string(point_attr(point, "target"), "")
        binding.ref_point = model.get_string(point_attr(point, "refpoint"), "P1") or "P1"
        binding.dx = float(model.get(point_attr(point, "dx"), 0.0) or 0.0)
        binding.dy = float(model.get(point_attr(point, "dy"), 0.0) or 0.0)
        if mode == MODE_ABSOLUTE:
            binding.x = float(model.get(point_attr(point, "x"), current[0]) or current[0])
            binding.y = float(model.get(point_attr(point, "y"), current[1]) or current[1])
        return binding

    def _write_binding(self, model, point: str, binding: PointBinding):
        model.put(point_attr(point, "mode"), binding.mode)
        model.put(point_attr(point, "x"), _clean(binding.x))
        model.put(point_attr(point, "y"), _clean(binding.y))
        model.put(point_attr(point, "target"), binding.target)
        model.put(point_attr(point, "refpoint"), binding.ref_point)
        model.put(point_attr(point, "dx"), _clean(binding.dx))
        model.put(point_attr(point, "dy"), _clean(binding.dy))

    # ------------------------------------------------------------ hình học
    def _current_point(self, model, point: str) -> Tuple[float, float]:
        """Điểm hiện tại suy từ x/y/w/h: P1 = góc trên-trái, P2 = góc dưới-phải."""
        x = float(model.get(ATTR_X, 0.0) or 0.0)
        y = float(model.get(ATTR_Y, 0.0) or 0.0)
        w = float(model.get(ATTR_WIDTH, 0.0) or 0.0)
        h = float(model.get(ATTR_HEIGHT, 0.0) or 0.0)
        if point == "P1":
            return x, y
        return x + w, y + h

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
            x = float(wm.get(ATTR_X, 0.0) or 0.0)
            y = float(wm.get(ATTR_Y, 0.0) or 0.0)
            w = float(wm.get(ATTR_WIDTH, 0.0) or 0.0)
            h = float(wm.get(ATTR_HEIGHT, 0.0) or 0.0)
            return (x, y) if (ref_point or "P1") == "P1" else (x + w, y + h)
        return None

    def _refresh_objects(self):
        current = self.combo_object.currentData()
        self.combo_object.clear()
        self.combo_object.addItem("", "")
        for name in self._object_names():
            self.combo_object.addItem(name, name)
        idx = self.combo_object.findData(current) if current else 0
        self.combo_object.setCurrentIndex(max(idx, 0))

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