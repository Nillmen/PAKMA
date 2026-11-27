# -*- coding: utf-8 -*-
"""Tab "Points" cho Polygon: MỘT tab chứa TẤT CẢ đỉnh P1..PN dạng bảng.

Mỗi dòng: Điểm | Chế độ | Đỉnh mốc | X | Y.
- Chế độ: Fixed / Absolute / Rel-to (đủ dùng; polygon đa đỉnh nên giữ gọn).
- Absolute: X/Y là toạ độ tuyệt đối (Y hướng LÊN khi nhập).
- Rel-to: X/Y là khoảng dời so với "đỉnh mốc" (đỉnh khác cùng đa giác).
Logic hình học dùng lại util/point_binding + adapter PolyGeometry của widget.
"""
from typing import Optional

from PyQt6.QtWidgets import (
    QComboBox, QHeaderView, QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QAbstractItemView,
)
from PyQt6.QtCore import Qt

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from util.coord_convention import y_scene_to_user, y_user_to_scene
from util.i18n import tr
from util.math_util import format_number
from util.constants import POLYGON_MIN_POINTS, POLYGON_MAX_POINTS
from util.point_binding import (
    MODE_ABSOLUTE, MODE_FIXED, MODE_RELTO, PointBinding,
    point_attr, read_binding, resolve_point_live, write_binding,
)

_MODES = (
    (MODE_FIXED, "dialog.point_mode_fixed", "Fixed"),
    (MODE_ABSOLUTE, "dialog.point_mode_abs", "Absolute"),
    (MODE_RELTO, "dialog.point_mode_relto", "Rel-to"),
)


def _clean(value: float):
    return int(value) if float(value).is_integer() else float(value)


class PolygonPointsSheet(PropertyDialogSheet):
    """Một tab chứa bảng tất cả đỉnh của Polygon."""

    def __init__(self, owner=None, title: Optional[str] = None, parent=None):
        super().__init__(owner=owner,
                         title=title or tr("dialog.point_tab_points", "Points"),
                         parent=parent)
        self.widget = getattr(owner, "widget", None)
        self.geometry = self.widget.point_adapter() if self.widget else None
        self.model = None
        self._rows = []  # [(point_name, mode_combo, ref_combo, x_edit, y_edit)]

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(8)
        self._desc = QLabel(tr(
            "dialog.point_poly_desc",
            "Each row is one vertex. Absolute = coordinate; Rel-to = offset "
            "from another vertex."), self)
        self._desc.setWordWrap(True)
        self._desc.setStyleSheet("font-style: italic; color: #64748B;")
        root.addWidget(self._desc)

        self.table = QTableWidget(0, 5, self)
        self.table.setHorizontalHeaderLabels([
            tr("dialog.point_col_point", "Point"),
            tr("dialog.point_col_mode", "Mode"),
            tr("dialog.point_col_ref", "Ref"),
            tr("dialog.point_col_x", "X"),
            tr("dialog.point_col_y", "Y"),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hh.setStretchLastSection(True)
        root.addWidget(self.table, 1)

    # ------------------------------------------------------------------
    def _points(self):
        return tuple(getattr(self.widget, "point_names", ()) or ())

    def _owner_widget(self):
        return self.widget

    def _lookup(self, target: str, ref_point: str):
        t = (target or "").strip().lower()
        if not t:
            return None
        w = self._owner_widget()
        scene = w.scene() if w is not None and hasattr(w, "scene") else None
        if scene is None:
            return None
        for it in scene.items():
            if (getattr(it, "name", "") or "").strip().lower() != t:
                continue
            wm = getattr(it, "model", None)
            if wm is not None:
                return it.point_adapter().read_point(wm, ref_point)
        return None

    def _make_row(self, row: int, point: str, others, binding):
        self.table.setItem(row, 0, QTableWidgetItem(point))

        mode_combo = QComboBox(self.table)
        for mode, key, default in _MODES:
            mode_combo.addItem(tr(key, default), mode)
        self.table.setCellWidget(row, 1, mode_combo)

        ref_combo = QComboBox(self.table)
        for p in others:
            ref_combo.addItem(p, p)
        self.table.setCellWidget(row, 2, ref_combo)

        x_edit = QLineEdit(self.table)
        y_edit = QLineEdit(self.table)
        self.table.setCellWidget(row, 3, x_edit)
        self.table.setCellWidget(row, 4, y_edit)

        mode = binding.mode if binding.mode in (MODE_FIXED, MODE_ABSOLUTE, MODE_RELTO) \
            else MODE_ABSOLUTE
        idx = mode_combo.findData(mode)
        if idx >= 0:
            mode_combo.setCurrentIndex(idx)
        if binding.ref_point:
            ridx = ref_combo.findData(binding.ref_point)
            if ridx >= 0:
                ref_combo.setCurrentIndex(ridx)
        if mode == MODE_RELTO:
            x_edit.setText(format_number(binding.dx))
            y_edit.setText(format_number(y_scene_to_user(binding.dy)))
        elif mode == MODE_ABSOLUTE:
            x_edit.setText(format_number(binding.x))
            y_edit.setText(format_number(y_scene_to_user(binding.y)))

        mode_combo.currentIndexChanged.connect(
            lambda _i, r=row: self._sync_row_enabled(r))
        self._rows.append((point, mode_combo, ref_combo, x_edit, y_edit))
        self._sync_row_enabled(row)

    def _sync_row_enabled(self, row: int):
        _, mode_combo, ref_combo, x_edit, y_edit = self._rows[row]
        mode = mode_combo.currentData()
        active = mode in (MODE_ABSOLUTE, MODE_RELTO)
        x_edit.setEnabled(active)
        y_edit.setEnabled(active)
        ref_combo.setEnabled(mode == MODE_RELTO)

    # ------------------------------------------------------------------
    def load_properties(self, model):
        self.model = model
        points = self._points()
        if not points and self.widget is not None:
            self.widget.point_names = tuple(
                f"P{i + 1}" for i in range(self.widget._point_count()))
            points = self.widget.point_names

        self.table.setRowCount(len(points))
        self._rows = []
        for i, point in enumerate(points):
            others = [p for p in points if p != point]
            binding = read_binding(model, point, self.geometry)
            self._make_row(i, point, others, binding)
        # Lưu ảnh chụp bảng lúc nạp để dirty-check (tránh ghi đè Geometry khi
        # người dùng không sửa tab Points).
        self._loaded_snapshot = self._ui_snapshot()

    def _ui_snapshot(self):
        return tuple(
            (point, mode_combo.currentData(), ref_combo.currentData(),
             x_edit.text().strip(), y_edit.text().strip())
            for point, mode_combo, ref_combo, x_edit, y_edit in self._rows
        )

    def is_dirty(self) -> bool:
        snap = getattr(self, "_loaded_snapshot", None)
        if snap is None:
            return True
        return snap != self._ui_snapshot()

    def save_properties(self, model):
        points = self._points()
        if not self.is_dirty():
            if self.geometry is not None:
                for p in points:
                    if model.contains(point_attr(p, "x")) or model.contains(point_attr(p, "y")):
                        b = read_binding(model, p, self.geometry)
                        if b.mode == MODE_ABSOLUTE and not b.polar and not b.displace:
                            cur = self.geometry.read_point(model, p)
                            if cur is not None:
                                model.put(point_attr(p, "x"), _clean(cur[0]))
                                model.put(point_attr(p, "y"), _clean(cur[1]))
            return

        for i, (point, mode_combo, ref_combo, x_edit, y_edit) in enumerate(self._rows):
            mode = mode_combo.currentData() or MODE_ABSOLUTE
            if mode == MODE_FIXED:
                binding = PointBinding(mode=MODE_FIXED)
            elif mode == MODE_RELTO:
                binding = PointBinding(
                    mode=MODE_RELTO,
                    ref_point=str(ref_combo.currentData() or ""),
                    dx=self._num(x_edit, 0.0),
                    dy=y_user_to_scene(self._num(y_edit, 0.0)))
            else:
                binding = PointBinding(
                    mode=MODE_ABSOLUTE,
                    x=self._num(x_edit, 0.0),
                    y=y_user_to_scene(self._num(y_edit, 0.0)))
            write_binding(model, point, binding)

        if self.geometry is not None and points:
            visiting = set()
            coords = {p: resolve_point_live(model, p, self._lookup, visiting, self.geometry)
                      for p in points}
            self.geometry.apply(model, [coords[p] for p in points])
            for p in points:
                model.put(point_attr(p, "x"), _clean(coords[p][0]))
                model.put(point_attr(p, "y"), _clean(coords[p][1]))

    # ------------------------------------------------------------------
    def _num(self, editor: QLineEdit, default: float) -> float:
        text = editor.text().strip().replace(",", ".")
        try:
            return float(text)
        except (TypeError, ValueError):
            return default

    def validate_all_inputs(self):
        ok, wid, msg = super().validate_all_inputs()
        if not ok:
            return ok, wid, msg

        n = len(self._rows)
        if n < POLYGON_MIN_POINTS:
            return False, self.table, tr(
                "dialog.point_poly_min",
                "A polygon needs at least {n} vertices.", n=POLYGON_MIN_POINTS)
        if n > POLYGON_MAX_POINTS:
            return False, self.table, tr(
                "dialog.point_poly_max",
                "A polygon supports at most {n} vertices.", n=POLYGON_MAX_POINTS)

        edges = {}
        self_points = {r[0] for r in self._rows}
        for point, mode_combo, ref_combo, x_edit, y_edit in self._rows:
            mode = mode_combo.currentData()
            if mode == MODE_FIXED:
                continue
            for ed in (x_edit, y_edit):
                if not self._is_number(ed.text()):
                    return False, ed, tr(
                        "dialog.point_invalid_number",
                        "Enter a valid number.")
            if mode == MODE_RELTO:
                ref = str(ref_combo.currentData() or "")
                if not ref or ref == point or ref not in self_points:
                    return False, ref_combo, tr(
                        "dialog.point_invalid_ref",
                        "Choose a different reference vertex.")
                edges[point] = ref

        cycle = self._find_cycle(edges)
        if cycle:
            return False, self.table, tr(
                "dialog.point_cycle_ref",
                "Circular P1/P2 reference: {path}. Two elements cannot "
                "reference each other's points.", path=" -> ".join(cycle))
        return True, None, ""

    @staticmethod
    def _is_number(text: str) -> bool:
        try:
            v = float((text or "").strip().replace(",", "."))
            return v == v and abs(v) != float("inf")
        except (TypeError, ValueError):
            return False

    @staticmethod
    def _find_cycle(edges):
        for start in list(edges):
            seen = []
            cur = start
            while cur and cur not in seen:
                seen.append(cur)
                cur = edges.get(cur)
            if cur and cur in seen:
                return seen[seen.index(cur):] + [cur]
        return None