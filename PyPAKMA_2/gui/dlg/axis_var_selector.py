# -*- coding: utf-8 -*-
"""Bộ chọn 2 bước cho nguồn trục (Fixed number / Biến mô hình / Đối tượng -> Thuộc tính).

Dùng chung cho ``PointBindingSheet`` (P1/P2/P3) và ``PolygonPointsSheet`` (P1..PN):
- Combo 1 (``source_combo``): ``Fixed number``, nhóm biến mô hình, và nhóm đối tượng
  Animation (CHỈ liệt kê tên đối tượng, tránh dropdown dài khi có nhiều đối tượng).
- Combo 2 (``prop_combo``): ẩn khi chọn ``Fixed number`` hoặc biến mô hình; chỉ hiện
  ngay bên cạnh khi chọn một đối tượng Animation, nạp đúng catalog thuộc tính số từ
  ``catalog_for_widget(widget)`` và lọc theo ngữ cảnh (toạ độ tuyệt đối vs khoảng lệch).
"""
from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Optional, Tuple

from PyQt6.QtCore import QEvent, Qt, pyqtSignal
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget

from util.constants.reference_constants import (
    REF_GROUP_LABELS,
    REF_GROUP_ORDER,
    catalog_for_widget,
)
from util.i18n import tr

# Tiền tố nội bộ trong userData của source_combo để tên đối tượng không bao giờ
# đụng tên biến mô hình trùng tên (vd biến "ball" và đối tượng "ball").
OBJ_DATA_PREFIX = "__OBJ__:"

_STRICT_ANIM_REF_RE = re.compile(
    r"^\s*<\s*([^<>]+?)\s*>\s*\.\s*([A-Za-z_][A-Za-z0-9_]*)\s*$"
)

_HELPER_WIDGET_CLASSES = frozenset({
    "ConnectionWidget",
    "PylonWidget",
    "ResizeHandle",
    "RotateModifier",
    "ArrowWidgetModifier",
})

_PROP_GROUP_I18N = {
    "anchor": ("dialog.point_prop_group_anchor", "— Anchor —"),
    "geom": ("dialog.point_prop_group_geom", "— Geometry —"),
    "size": ("dialog.point_prop_group_size", "— Size —"),
    "state": ("dialog.point_prop_group_state", "— Value —"),
    "special": ("dialog.point_prop_group_special", "— Special —"),
}


def fit_combo_popup_width(cb: QComboBox, max_width: int = 340):
    """Đảm bảo danh sách thả xuống của QComboBox đủ rộng để không cắt tên dài."""
    if cb is None:
        return
    view = cb.view()
    if view is None:
        return
    fm = view.fontMetrics()
    widest = 0
    for i in range(cb.count()):
        txt = cb.itemText(i)
        if txt:
            w = fm.horizontalAdvance(txt)
            if w > widest:
                widest = w
    if widest <= 0:
        return
    # Chừa lề trái/phải + vùng scrollbar dọc để mục dài nhất hiển thị trọn vẹn.
    need = min(max_width, max(cb.minimumWidth(), widest + 48))
    if view.minimumWidth() != need:
        view.setMinimumWidth(need)


def add_combo_section_header(cb: QComboBox, title: str):
    """Thêm dòng tiêu đề phân nhóm (không cho chọn) vào QComboBox."""
    cb.addItem(title, None)
    idx = cb.count() - 1
    model = cb.model()
    item = model.item(idx) if hasattr(model, "item") else None
    if item is not None:
        item.setFlags(
            item.flags() & ~Qt.ItemFlag.ItemIsEnabled & ~Qt.ItemFlag.ItemIsSelectable
        )


def parse_anim_ref_expr(expr: str) -> Optional[Tuple[str, str]]:
    """Tách chuỗi ``'<Obj>.prop'`` thành ``(obj_name, prop_name)``, hoặc None."""
    if not expr:
        return None
    m = _STRICT_ANIM_REF_RE.match(str(expr))
    if not m:
        return None
    obj = m.group(1).strip()
    prop = m.group(2).strip()
    if not obj or not prop:
        return None
    return (obj, prop)


def collect_scene_anim_objects(owner_widget) -> List[Tuple[str, Any]]:
    """Liệt kê cặp ``(name, widget)`` của các vật Animation khác trên cùng scene."""
    if owner_widget is None or not hasattr(owner_widget, "scene"):
        return []
    scene = owner_widget.scene()
    if scene is None:
        return []
    own_name = (getattr(owner_widget, "name", "") or "").strip().lower()
    widgets: List[Tuple[str, Any]] = []
    seen_names = set()
    for item in scene.items():
        if item is owner_widget:
            continue
        if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
            continue
        if item.__class__.__name__ in _HELPER_WIDGET_CLASSES:
            continue
        if getattr(item, "model", None) is None:
            continue
        nm = (getattr(item, "name", "") or "").strip()
        if not nm or nm.lower() == own_name or nm.lower() in seen_names:
            continue
        seen_names.add(nm.lower())
        widgets.append((nm, item))
    widgets.sort(key=lambda pair: pair[0].lower())
    return widgets


def catalog_entries_for_context(
    widget, *, allow_anchors: bool = True
) -> List[Tuple[str, str]]:
    """Danh sách ``(token, group)`` hợp lệ cho ``widget`` theo ngữ cảnh trục.

    - ``allow_anchors=True`` (toạ độ tuyệt đối Cartesian + Constant): lấy đầy đủ
      catalog số từ ``catalog_for_widget(widget)`` (gồm cả anchor lẫn kích thước/giá trị).
    - ``allow_anchors=False`` (khoảng lệch Relative / Rel. to / Displace / Polar):
      loại nhóm ``"anchor"`` để tránh cộng nhầm toạ độ tuyệt đối lên điểm mốc.
    """
    raw = catalog_for_widget(widget) if widget is not None else ()
    out: List[Tuple[str, str]] = []
    seen = set()
    for tok, grp in raw:
        if not allow_anchors and grp == "anchor":
            continue
        low = tok.lower()
        if low in seen:
            continue
        seen.add(low)
        out.append((tok, grp))
    return out


def _preferred_default_prop(
    entries: List[Tuple[str, str]], *, axis: str, allow_anchors: bool
) -> str:
    if not entries:
        return ""
    tok_by_low = {tok.lower(): tok for tok, _grp in entries}
    if allow_anchors:
        prefs = (
            ("centerx", "startx", "middlex", "p0x", "p1x", "leftx")
            if axis == "x"
            else ("centery", "starty", "middley", "p0y", "p1y", "topy")
        )
    else:
        prefs = (
            ("valuex", "value", "width", "length", "radius", "duration", "angle")
            if axis == "x"
            else ("valuey", "value", "height", "angle", "radius", "length", "duration")
        )
    for key in prefs:
        if key in tok_by_low:
            return tok_by_low[key]
    return entries[0][0]


class AxisVarSelector(QWidget):
    """Bộ chọn 2 bước: [Nguồn (Fixed / Model var / Object)] + [Thuộc tính (ẩn trừ khi chọn Object)].

    Trả về chuỗi biểu thức chuẩn qua ``current_expr()`` / ``currentData()``:
    - ``""`` khi chọn ``Fixed number``
    - ``"varName"`` khi chọn biến mô hình
    - ``"<Obj>.prop"`` khi chọn đối tượng Animation + thuộc tính
    """

    currentIndexChanged = pyqtSignal(int)

    def __init__(
        self,
        parent=None,
        *,
        axis: str = "x",
        allow_anchors: bool = True,
        min_source_width: int = 84,
        min_prop_width: int = 92,
        stacked: bool = False,
    ):
        super().__init__(parent)
        self._axis = "y" if str(axis).lower() == "y" else "x"
        self._allow_anchors = bool(allow_anchors)
        self._stacked = bool(stacked)
        self._model_vars: List[str] = []
        self._objects: List[Tuple[str, Any]] = []
        self._obj_by_low: Dict[str, Tuple[str, Any]] = {}
        self._signals_blocked = False

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred if self._stacked else QSizePolicy.Policy.Fixed,
        )

        lay = QVBoxLayout(self) if self._stacked else QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        self.source_combo = QComboBox(self)
        self.source_combo.setObjectName("axisSourceCombo")
        self.source_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.source_combo.setMinimumContentsLength(8)
        self.source_combo.setMinimumWidth(min_source_width)
        self.source_combo.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.source_combo.addItem(tr("dialog.point_var_const", "Fixed number"), "")

        self.prop_combo = QComboBox(self)
        self.prop_combo.setObjectName("axisPropCombo")
        self.prop_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.prop_combo.setMinimumContentsLength(7)
        self.prop_combo.setMinimumWidth(min_prop_width)
        self.prop_combo.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.prop_combo.setVisible(False)

        if self._stacked:
            lay.addWidget(self.source_combo)
            lay.addWidget(self.prop_combo)
        else:
            lay.addWidget(self.source_combo, 10)
            lay.addWidget(self.prop_combo, 11)

        fit_combo_popup_width(self.source_combo)
        self.source_combo.currentIndexChanged.connect(self._on_source_changed)
        self.prop_combo.currentIndexChanged.connect(self._on_prop_changed)
        self._sync_tooltips()

    # -------------------------------------------------------------- cấu hình
    def allow_anchors(self) -> bool:
        return self._allow_anchors

    def set_allow_anchors(self, allow: bool):
        allow = bool(allow)
        if allow == self._allow_anchors:
            return
        cur_expr = self.current_expr()
        self._allow_anchors = allow
        self._rebuild_source_combo(preserve_expr=cur_expr)
        self.set_expr(cur_expr, emit=False)

    def refresh(
        self,
        model_vars: Iterable[str],
        scene_objects: Iterable[Tuple[str, Any]],
        *,
        extra_vars: Iterable[str] = (),
    ):
        """Nạp danh sách biến mô hình và các đối tượng Animation hiện có trên scene."""
        cur_expr = self.current_expr()

        clean_vars: List[str] = []
        seen_vars = set()
        for nm in model_vars:
            s = str(nm or "").strip()
            if s and s.lower() not in seen_vars:
                seen_vars.add(s.lower())
                clean_vars.append(s)

        clean_objs: List[Tuple[str, Any]] = []
        obj_by_low: Dict[str, Tuple[str, Any]] = {}
        for nm, wid in scene_objects:
            s = str(nm or "").strip()
            if s and s.lower() not in obj_by_low:
                obj_by_low[s.lower()] = (s, wid)
                clean_objs.append((s, wid))

        for raw in extra_vars:
            s = str(raw or "").strip()
            if not s:
                continue
            parsed = parse_anim_ref_expr(s)
            if parsed is not None:
                obj_nm, _prop = parsed
                if obj_nm.lower() not in obj_by_low:
                    obj_by_low[obj_nm.lower()] = (obj_nm, None)
                    clean_objs.append((obj_nm, None))
            elif s.lower() not in seen_vars:
                seen_vars.add(s.lower())
                clean_vars.append(s)

        self._model_vars = clean_vars
        self._objects = clean_objs
        self._obj_by_low = obj_by_low

        self._rebuild_source_combo(preserve_expr=cur_expr)
        self.set_expr(cur_expr, emit=False)

    def _rebuild_source_combo(self, preserve_expr: str = ""):
        parsed = parse_anim_ref_expr(preserve_expr)
        preserve_obj_low = parsed[0].lower() if parsed is not None else ""

        const_label = tr("dialog.point_var_const", "Fixed number")
        hdr_model = tr("dialog.point_var_group_model", "— Model variables —")
        hdr_anim = tr("dialog.point_var_group_anim", "— Animation objects —")

        eligible_objs: List[Tuple[str, Any]] = []
        for nm, wid in self._objects:
            if nm.lower() == preserve_obj_low:
                eligible_objs.append((nm, wid))
                continue
            if wid is None:
                continue
            if catalog_entries_for_context(wid, allow_anchors=self._allow_anchors):
                eligible_objs.append((nm, wid))

        self.source_combo.blockSignals(True)
        try:
            self.source_combo.clear()
            self.source_combo.addItem(const_label, "")
            if self._model_vars:
                add_combo_section_header(self.source_combo, hdr_model)
                for nm in self._model_vars:
                    self.source_combo.addItem(nm, nm)
            if eligible_objs:
                add_combo_section_header(self.source_combo, hdr_anim)
                for nm, _wid in eligible_objs:
                    self.source_combo.addItem(nm, f"{OBJ_DATA_PREFIX}{nm}")
            self.source_combo.setCurrentIndex(0)
        finally:
            self.source_combo.blockSignals(False)
        fit_combo_popup_width(self.source_combo)

    # ------------------------------------------------------------ đọc / ghi
    def current_expr(self) -> str:
        raw = self.source_combo.currentData()
        if not raw:
            return ""
        s = str(raw).strip()
        if s.startswith(OBJ_DATA_PREFIX):
            obj_name = s[len(OBJ_DATA_PREFIX):].strip()
            prop = str(self.prop_combo.currentData() or "").strip()
            if obj_name and prop:
                return f"<{obj_name}>.{prop}"
            return ""
        return s

    def currentData(self) -> str:
        """Tương thích QComboBox.currentData(): trả về biểu thức '' / 'var' / '<Obj>.prop'."""
        return self.current_expr()

    def set_expr(self, expr: str, *, emit: bool = False):
        """Đặt giá trị hiện tại từ chuỗi ``''``, ``'varName'``, hoặc ``'<Obj>.prop'``."""
        s = str(expr or "").strip()
        self.source_combo.blockSignals(True)
        self.prop_combo.blockSignals(True)
        try:
            if not s:
                self.source_combo.setCurrentIndex(0)
                self.prop_combo.clear()
                self._set_prop_visible(False)
            else:
                parsed = parse_anim_ref_expr(s)
                if parsed is not None:
                    obj_name, prop_name = parsed
                    idx = self.find_object(obj_name)
                    if idx < 0:
                        canon_name = self._obj_by_low.get(obj_name.lower(), (obj_name, None))[0]
                        if obj_name.lower() not in self._obj_by_low:
                            self._obj_by_low[obj_name.lower()] = (canon_name, None)
                            self._objects.append((canon_name, None))
                        self.source_combo.addItem(
                            canon_name, f"{OBJ_DATA_PREFIX}{canon_name}"
                        )
                        fit_combo_popup_width(self.source_combo)
                        idx = self.source_combo.count() - 1
                    self.source_combo.setCurrentIndex(idx)
                    raw_sel = str(self.source_combo.currentData() or "")
                    canon = raw_sel[len(OBJ_DATA_PREFIX):] if raw_sel.startswith(OBJ_DATA_PREFIX) else obj_name
                    self._populate_props_for_object(
                        canon, preferred_prop=prop_name, preserve_prop=prop_name
                    )
                    self._set_prop_visible(True)
                else:
                    idx = self._find_model_var(s)
                    if idx < 0:
                        self.source_combo.addItem(s, s)
                        fit_combo_popup_width(self.source_combo)
                        idx = self.source_combo.count() - 1
                    self.source_combo.setCurrentIndex(idx)
                    self.prop_combo.clear()
                    self._set_prop_visible(False)
        finally:
            self.source_combo.blockSignals(False)
            self.prop_combo.blockSignals(False)

        self._sync_tooltips()
        if emit and not self._signals_blocked:
            self.currentIndexChanged.emit(self.source_combo.currentIndex())

    def select_object(
        self, obj_name: str, prop_name: Optional[str] = None
    ) -> bool:
        """Chọn đối tượng Animation ở Combo 1 và (tuỳ chọn) thuộc tính ở Combo 2."""
        idx = self.find_object(obj_name)
        if idx < 0:
            return False
        self.source_combo.blockSignals(True)
        self.prop_combo.blockSignals(True)
        ok = True
        try:
            self.source_combo.setCurrentIndex(idx)
            raw = str(self.source_combo.currentData() or "")
            canon = raw[len(OBJ_DATA_PREFIX):] if raw.startswith(OBJ_DATA_PREFIX) else obj_name
            self._populate_props_for_object(
                canon, preferred_prop=prop_name or ""
            )
            self._set_prop_visible(True)
            if prop_name:
                p_idx = self.find_prop(prop_name)
                if p_idx >= 0:
                    self.prop_combo.setCurrentIndex(p_idx)
                else:
                    ok = False
        finally:
            self.source_combo.blockSignals(False)
            self.prop_combo.blockSignals(False)
        self._sync_tooltips()
        if not self._signals_blocked:
            self.currentIndexChanged.emit(self.source_combo.currentIndex())
        return ok

    # ------------------------------------------------ tìm kiếm & tương thích
    def _find_model_var(self, var_name: str) -> int:
        low = (var_name or "").strip().lower()
        for i in range(self.source_combo.count()):
            data = self.source_combo.itemData(i)
            if not isinstance(data, str) or not data or data.startswith(OBJ_DATA_PREFIX):
                continue
            if data.strip().lower() == low:
                return i
        return -1

    def find_object(self, obj_name: str) -> int:
        """Tìm chỉ số của đối tượng Animation trong ``source_combo`` (không phân biệt hoa/thường)."""
        low = (obj_name or "").strip().lower()
        if not low:
            return -1
        for i in range(self.source_combo.count()):
            data = self.source_combo.itemData(i)
            if isinstance(data, str) and data.startswith(OBJ_DATA_PREFIX):
                if data[len(OBJ_DATA_PREFIX):].strip().lower() == low:
                    return i
        return -1

    def find_prop(self, prop_name: str) -> int:
        """Tìm chỉ số của thuộc tính trong ``prop_combo`` (không phân biệt hoa/thường)."""
        low = (prop_name or "").strip().lower()
        if not low:
            return -1
        for i in range(self.prop_combo.count()):
            data = self.prop_combo.itemData(i)
            if isinstance(data, str) and data.strip().lower() == low:
                return i
        return -1

    def findData(self, data) -> int:
        """Tương thích QComboBox.findData() cho ``""`` và biến mô hình."""
        return self.source_combo.findData(data)

    def addItem(self, text: str, userData=None):
        """Tương thích QComboBox.addItem() khi test/caller bổ sung biến mô hình."""
        val = text if userData is None else userData
        self.source_combo.addItem(text, val)
        fit_combo_popup_width(self.source_combo)

    def count(self) -> int:
        return self.source_combo.count()

    def itemData(self, index: int):
        return self.source_combo.itemData(index)

    def setCurrentIndex(self, index: int):
        """Tương thích QComboBox.setCurrentIndex() — luôn đồng bộ ``prop_combo`` kể cả khi chặn signal."""
        was_blocked = self._signals_blocked
        prev_idx = self.source_combo.currentIndex()
        prev_expr = self.current_expr()
        self.source_combo.blockSignals(True)
        try:
            self.source_combo.setCurrentIndex(index)
        finally:
            self.source_combo.blockSignals(was_blocked)
        self._sync_prop_for_current_source()
        if not was_blocked and (
            self.source_combo.currentIndex() != prev_idx
            or self.current_expr() != prev_expr
        ):
            self.currentIndexChanged.emit(self.source_combo.currentIndex())

    def blockSignals(self, block: bool) -> bool:
        prev = self._signals_blocked
        self._signals_blocked = bool(block)
        super().blockSignals(bool(block))
        self.source_combo.blockSignals(bool(block))
        self.prop_combo.blockSignals(bool(block))
        return prev

    def setEnabled(self, enabled: bool):
        super().setEnabled(enabled)
        self.source_combo.setEnabled(enabled)
        self.prop_combo.setEnabled(enabled)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event is not None and event.type() == QEvent.Type.FontChange:
            fit_combo_popup_width(self.source_combo)
            fit_combo_popup_width(self.prop_combo)

    def _set_prop_visible(self, visible: bool):
        visible = bool(visible)
        changed = self.prop_combo.isHidden() == visible
        self.prop_combo.setVisible(visible)
        if changed:
            self.updateGeometry()
            lay = self.layout()
            if lay is not None:
                lay.activate()
            pw = self.parentWidget()
            if pw is not None:
                pw.updateGeometry()

    # ------------------------------------------------------------ nội bộ
    def _populate_props_for_object(
        self,
        obj_name: str,
        preferred_prop: str = "",
        preserve_prop: str = "",
    ):
        entry = self._obj_by_low.get((obj_name or "").strip().lower())
        widget = entry[1] if entry is not None else None
        entries = catalog_entries_for_context(
            widget, allow_anchors=self._allow_anchors
        )

        # Nhóm thuộc tính theo REF_GROUP_ORDER để Combo 2 gọn và dễ quét mắt.
        grouped: List[Tuple[str, List[str]]] = []
        by_grp: Dict[str, List[str]] = {}
        for tok, grp in entries:
            by_grp.setdefault(grp, []).append(tok)
        for grp in REF_GROUP_ORDER:
            toks = by_grp.get(grp)
            if toks:
                grouped.append((grp, toks))

        self.prop_combo.blockSignals(True)
        try:
            self.prop_combo.clear()
            show_headers = len(grouped) >= 2
            for grp, toks in grouped:
                if show_headers:
                    i18n_key, fallback = _PROP_GROUP_I18N.get(
                        grp, ("", f"— {REF_GROUP_LABELS.get(grp, grp)} —")
                    )
                    header = tr(i18n_key, fallback) if i18n_key else fallback
                    add_combo_section_header(self.prop_combo, header)
                for tok in toks:
                    self.prop_combo.addItem(tok, tok)

            # Giữ nguyên thuộc tính legacy (vd file .pap cũ dùng anchor trong Relative,
            # hoặc đối tượng đã bị xoá khỏi scene) để mở/lưu không mất dữ liệu.
            keep = (preserve_prop or "").strip()
            if keep and self.find_prop(keep) < 0:
                self.prop_combo.addItem(keep, keep)

            target_prop = (preferred_prop or "").strip()
            sel_idx = self.find_prop(target_prop) if target_prop else -1
            if sel_idx < 0:
                default_tok = _preferred_default_prop(
                    entries, axis=self._axis, allow_anchors=self._allow_anchors
                )
                sel_idx = self.find_prop(default_tok) if default_tok else -1
            if sel_idx < 0:
                # Chọn mục hợp lệ đầu tiên (tránh đứng vào tiêu đề nhóm userData=None).
                for i in range(self.prop_combo.count()):
                    if self.prop_combo.itemData(i) is not None:
                        sel_idx = i
                        break
            if sel_idx >= 0:
                self.prop_combo.setCurrentIndex(sel_idx)
        finally:
            self.prop_combo.blockSignals(False)
        fit_combo_popup_width(self.prop_combo)

    def _sync_prop_for_current_source(self):
        raw = self.source_combo.currentData()
        if isinstance(raw, str) and raw.startswith(OBJ_DATA_PREFIX):
            obj_name = raw[len(OBJ_DATA_PREFIX):].strip()
            self._populate_props_for_object(obj_name)
            self._set_prop_visible(True)
        else:
            self.prop_combo.blockSignals(True)
            self.prop_combo.clear()
            self.prop_combo.blockSignals(False)
            self._set_prop_visible(False)
        self._sync_tooltips()

    def _on_source_changed(self, _index: int):
        self._sync_prop_for_current_source()
        if not self._signals_blocked:
            self.currentIndexChanged.emit(self.source_combo.currentIndex())

    def _on_prop_changed(self, _index: int):
        self._sync_tooltips()
        if not self._signals_blocked:
            self.currentIndexChanged.emit(self.prop_combo.currentIndex())

    def _sync_tooltips(self):
        expr = self.current_expr()
        if expr and parse_anim_ref_expr(expr) is not None:
            tip = tr(
                "dialog.point_prop_tip_bound",
                "Bound property: {expr}",
                expr=expr,
            )
            self.source_combo.setToolTip(tip)
            self.prop_combo.setToolTip(tip)
        else:
            self.source_combo.setToolTip(
                tr(
                    "dialog.point_source_tip",
                    "Choose a fixed number, a model variable, or an animation object.",
                )
            )
            self.prop_combo.setToolTip(
                tr(
                    "dialog.point_prop_tip",
                    "Choose a numeric property of the selected object.",
                )
            )
