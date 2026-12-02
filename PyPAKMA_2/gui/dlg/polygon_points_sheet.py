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
    QCheckBox, QComboBox, QHeaderView, QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QAbstractItemView,
)
from PyQt6.QtCore import Qt

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from util.coord_convention import y_scene_to_user, y_user_to_scene
from util.i18n import tr
from util.math_util import format_number
from util.constants import ATTR_IS_CLOSED, POLYGON_MIN_POINTS, POLYGON_MAX_POINTS
from util.point_binding import (
    MODE_ABSOLUTE, MODE_FIXED, MODE_RELTO, PointBinding,
    extract_anim_ref_targets, is_anim_ref_expr, point_attr,
    point_binding_targets, read_binding, resolve_point_live, write_binding,
)
from util.ref_graph import find_cycle
from gui.dlg.point_binding_sheet import (
    add_combo_section_header, collect_anim_ref_entries,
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
        self._rows = []       # [(point_name, mode_combo, ref_combo, x_edit, y_edit)]
        self._var_rows = []   # [(var_x_combo, var_y_combo)]
        self._saved_nums = [] # [(orig_x_scene, orig_y_scene)]
        self._loading = False
        self._loaded_once = False

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(8)
        self._desc = QLabel(tr(
            "dialog.point_poly_desc",
            "Each row is one vertex. Absolute = coordinate; Rel-to = offset "
            "from another vertex."), self)
        self._desc.setObjectName("pointPolyDesc")
        self._desc.setWordWrap(True)
        root.addWidget(self._desc)

        self.table = QTableWidget(0, 7, self)
        self.table.setHorizontalHeaderLabels([
            tr("dialog.point_col_point", "Point"),
            tr("dialog.point_col_mode", "Mode"),
            tr("dialog.point_col_ref", "Ref"),
            tr("dialog.point_col_var_x", "X var"),
            tr("dialog.point_col_x_val", "X / Factor"),
            tr("dialog.point_col_var_y", "Y var"),
            tr("dialog.point_col_y_val", "Y / Factor"),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        root.addWidget(self.table, 1)

        self.chk_closed = QCheckBox(
            tr("sheets.polygon_closed", "Closed polygon"), self)
        self.chk_closed.setChecked(True)
        root.addWidget(self.chk_closed)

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
            if hasattr(it, "read_point_live") and callable(it.read_point_live):
                pt = it.read_point_live(ref_point or "P1")
                if pt is not None:
                    return pt
            wm = getattr(it, "model", None)
            if wm is not None:
                return it.point_adapter().read_point(wm, ref_point)
        return None

    def _eval_var_design(self, expr: str):
        if not expr or not is_anim_ref_expr(expr):
            return None
        w = self._owner_widget()
        if w is not None and hasattr(w, "_eval_bound_term"):
            try:
                return w._eval_bound_term(str(expr).strip(), {}, is_x=True)
            except Exception:
                return None
        return None

    def _available_variables(self, extra_vars=()):
        try:
            exported = list(self.get_exported_variables() or [])
        except Exception:
            exported = []
        anim_refs = collect_anim_ref_entries(self._owner_widget())
        model_vars = []
        seen_model = set()
        for nm in exported:
            s = str(nm or "").strip()
            if s and s.lower() not in seen_model:
                seen_model.add(s.lower())
                model_vars.append(s)
        seen_anim = {s.lower() for s in anim_refs}
        for v in extra_vars:
            s = str(v or "").strip()
            if not s:
                continue
            if is_anim_ref_expr(s):
                if s.lower() not in seen_anim:
                    seen_anim.add(s.lower())
                    anim_refs.append(s)
            elif s.lower() not in seen_model:
                seen_model.add(s.lower())
                model_vars.append(s)
        return model_vars, anim_refs

    def _build_var_combo(self, available_vars, selected: str) -> QComboBox:
        cb = QComboBox(self.table)
        cb.addItem(tr("dialog.point_var_const", "Fixed number"), "")
        if isinstance(available_vars, tuple) and len(available_vars) == 2:
            model_vars, anim_refs = available_vars
        else:
            model_vars, anim_refs = list(available_vars), []
        if model_vars:
            add_combo_section_header(cb, tr("dialog.point_var_group_model", "— Model variables —"))
            for nm in model_vars:
                cb.addItem(nm, nm)
        if anim_refs:
            add_combo_section_header(cb, tr("dialog.point_var_group_anim", "— Animation objects —"))
            for ref in anim_refs:
                cb.addItem(ref, ref)
        sel = (selected or "").strip()
        if sel:
            idx = cb.findData(sel)
            if idx < 0:
                cb.addItem(sel, sel)
                idx = cb.findData(sel)
            cb.setCurrentIndex(max(idx, 0))
        else:
            cb.setCurrentIndex(0)
        cb.setProperty("_was_var", bool(sel))
        return cb

    def _on_var_changed(self, cb: QComboBox, edit: QLineEdit):
        is_var = bool(cb.currentData())
        was_var = bool(cb.property("_was_var"))
        edit.setReadOnly(not is_var)
        if is_var == was_var:
            return
        if is_var:
            cb.setProperty("_saved_val_text", edit.text())
            edit.setText("1")
        else:
            saved = cb.property("_saved_val_text")
            if saved is not None and str(saved).strip() != "":
                edit.setText(str(saved))
        cb.setProperty("_was_var", is_var)

    def _make_row(self, row: int, point: str, others, binding, available_vars):
        self.table.setItem(row, 0, QTableWidgetItem(point))

        mode_combo = QComboBox(self.table)
        for mode, key, default in _MODES:
            mode_combo.addItem(tr(key, default), mode)
        self.table.setCellWidget(row, 1, mode_combo)

        ref_combo = QComboBox(self.table)
        for p in others:
            ref_combo.addItem(p, p)
        self.table.setCellWidget(row, 2, ref_combo)

        var_x_combo = self._build_var_combo(available_vars, binding.var_x)
        x_edit = QLineEdit(self.table)
        var_y_combo = self._build_var_combo(available_vars, binding.var_y)
        y_edit = QLineEdit(self.table)
        self.table.setCellWidget(row, 3, var_x_combo)
        self.table.setCellWidget(row, 4, x_edit)
        self.table.setCellWidget(row, 5, var_y_combo)
        self.table.setCellWidget(row, 6, y_edit)

        mode = binding.mode if binding.mode in (MODE_FIXED, MODE_ABSOLUTE, MODE_RELTO) \
            else MODE_ABSOLUTE
        idx = mode_combo.findData(mode)
        if idx >= 0:
            mode_combo.setCurrentIndex(idx)
        if binding.ref_point:
            ridx = ref_combo.findData(binding.ref_point)
            if ridx >= 0:
                ref_combo.setCurrentIndex(ridx)

        orig_x = binding.dx if mode == MODE_RELTO else binding.x
        orig_y = binding.dy if mode == MODE_RELTO else binding.y
        if mode in (MODE_RELTO, MODE_ABSOLUTE):
            x_edit.setText(format_number(binding.factor_x if binding.var_x else orig_x))
            y_edit.setText(format_number(
                binding.factor_y if binding.var_y else y_scene_to_user(orig_y)))
            if binding.var_x:
                var_x_combo.setProperty("_saved_val_text", format_number(orig_x))
            if binding.var_y:
                var_y_combo.setProperty("_saved_val_text", format_number(y_scene_to_user(orig_y)))

        mode_combo.currentIndexChanged.connect(
            lambda _i, r=row: (self._sync_row_enabled(r), self._on_live_preview_trigger()))
        ref_combo.currentIndexChanged.connect(self._on_live_preview_trigger)
        var_x_combo.currentIndexChanged.connect(
            lambda _i, cb=var_x_combo, ed=x_edit: (self._on_var_changed(cb, ed), self._on_live_preview_trigger()))
        var_y_combo.currentIndexChanged.connect(
            lambda _i, cb=var_y_combo, ed=y_edit: (self._on_var_changed(cb, ed), self._on_live_preview_trigger()))
        x_edit.textChanged.connect(self._on_live_preview_trigger)
        y_edit.textChanged.connect(self._on_live_preview_trigger)
        self._rows.append((point, mode_combo, ref_combo, x_edit, y_edit))
        self._var_rows.append((var_x_combo, var_y_combo))
        self._saved_nums.append((orig_x, orig_y))
        self._sync_row_enabled(row)

    def _on_live_preview_trigger(self, *_args):
        if getattr(self, "_loading", False) or not getattr(self, "_loaded_once", False):
            return
        self.preview_live()

    def preview_live(self):
        """Xem trước SỐNG hình học các đỉnh Polygon trên Canvas mà không ghi model."""
        if self.model is None or self.geometry is None or self.widget is None:
            return
        if not hasattr(self.widget, "preview_points_visual"):
            return
        points = self._points()
        if not points:
            return
        from model.widget_model import WidgetModel
        tmp = WidgetModel(getattr(self.model, "name", ""))
        tmp.data = dict(self.model.data)
        self._write_rows_to_model(tmp)
        # Đọc tọa độ gốc từ model (bỏ qua _preview_points tạm) để đỉnh Fixed không trôi khi preview lặp.
        prev_pts = getattr(self.widget, "_preview_points", None)
        self.widget._preview_points = None
        try:
            visiting = set()
            coords = {
                p: resolve_point_live(
                    tmp, p, self._lookup, visiting, self.geometry,
                    eval_var=self._eval_var_design,
                )
                for p in points
            }
        except Exception:
            self.widget._preview_points = prev_pts
            return
        self.widget.preview_points_visual(coords)

    def _write_rows_to_model(self, target_model):
        for i, (point, mode_combo, ref_combo, x_edit, y_edit) in enumerate(self._rows):
            var_x_cb, var_y_cb = self._var_rows[i]
            orig_x, orig_y = self._saved_nums[i]
            mode = mode_combo.currentData() or MODE_ABSOLUTE
            vx = str(var_x_cb.currentData() or "").strip()
            vy = str(var_y_cb.currentData() or "").strip()
            if mode == MODE_FIXED:
                binding = PointBinding(mode=MODE_FIXED)
            elif mode == MODE_RELTO:
                binding = PointBinding(
                    mode=MODE_RELTO,
                    ref_point=str(ref_combo.currentData() or ""),
                    dx=orig_x if vx else self._num(x_edit, 0.0),
                    dy=orig_y if vy else y_user_to_scene(self._num(y_edit, 0.0)),
                    var_x=vx, var_y=vy,
                    factor_x=self._num(x_edit, 1.0) if vx else 1.0,
                    factor_y=self._num(y_edit, 1.0) if vy else 1.0,
                )
            else:
                binding = PointBinding(
                    mode=MODE_ABSOLUTE,
                    x=orig_x if vx else self._num(x_edit, 0.0),
                    y=orig_y if vy else y_user_to_scene(self._num(y_edit, 0.0)),
                    var_x=vx, var_y=vy,
                    factor_x=self._num(x_edit, 1.0) if vx else 1.0,
                    factor_y=self._num(y_edit, 1.0) if vy else 1.0,
                )
            write_binding(target_model, point, binding)

    def _sync_row_enabled(self, row: int):
        _, mode_combo, ref_combo, x_edit, y_edit = self._rows[row]
        var_x_combo, var_y_combo = self._var_rows[row]
        mode = mode_combo.currentData()
        active = mode in (MODE_ABSOLUTE, MODE_RELTO)
        var_x_combo.setEnabled(active)
        var_y_combo.setEnabled(active)
        x_edit.setEnabled(active)
        y_edit.setEnabled(active)
        x_edit.setReadOnly(not bool(var_x_combo.currentData()))
        y_edit.setReadOnly(not bool(var_y_combo.currentData()))
        ref_combo.setEnabled(mode == MODE_RELTO)

    # ------------------------------------------------------------------
    def load_properties(self, model):
        self._loading = True
        try:
            self.model = model
            points = self._points()
            if not points and self.widget is not None:
                self.widget.point_names = tuple(
                    f"P{i + 1}" for i in range(self.widget._point_count()))
                points = self.widget.point_names

            bindings = [read_binding(model, p, self.geometry) for p in points]
            extra = [v for b in bindings for v in (b.var_x, b.var_y) if v]
            available_vars = self._available_variables(extra_vars=extra)

            self.table.setRowCount(len(points))
            self._rows = []
            self._var_rows = []
            self._saved_nums = []
            for i, (point, binding) in enumerate(zip(points, bindings)):
                others = [p for p in points if p != point]
                self._make_row(i, point, others, binding, available_vars)
            self._loaded_closed = bool(model.get_int(ATTR_IS_CLOSED, 1))
            self.chk_closed.setChecked(self._loaded_closed)
            # Lưu ảnh chụp bảng lúc nạp để dirty-check (tránh ghi đè Geometry khi
            # người dùng không sửa tab Points).
            self._loaded_snapshot = self._ui_snapshot()
            self._loaded_once = True
        finally:
            self._loading = False

    def _ui_snapshot(self):
        return tuple(
            (point, mode_combo.currentData(), ref_combo.currentData(),
             var_x_cb.currentData(), x_edit.text().strip(),
             var_y_cb.currentData(), y_edit.text().strip())
            for (point, mode_combo, ref_combo, x_edit, y_edit), (var_x_cb, var_y_cb)
            in zip(self._rows, self._var_rows)
        )

    def is_dirty(self) -> bool:
        snap = getattr(self, "_loaded_snapshot", None)
        if snap is None:
            return True
        return snap != self._ui_snapshot()

    def save_properties(self, model, force: bool = False):
        closed = self.chk_closed.isChecked()
        if closed != getattr(self, "_loaded_closed", True) or model.contains(ATTR_IS_CLOSED):
            model.put(ATTR_IS_CLOSED, 1 if closed else 0)
        points = self._points()
        if not force and not self.is_dirty():
            if self.geometry is not None:
                for p in points:
                    if model.contains(point_attr(p, "x")) or model.contains(point_attr(p, "y")):
                        b = read_binding(model, p, self.geometry)
                        if (b.mode == MODE_ABSOLUTE and not b.polar
                                and not b.displace and not b.has_variable):
                            cur = self.geometry.read_point(model, p)
                            if cur is not None:
                                model.put(point_attr(p, "x"), _clean(cur[0]))
                                model.put(point_attr(p, "y"), _clean(cur[1]))
            return

        from util.constants import ATTR_POS_SOURCE, POS_SOURCE_POINTS
        model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
        self._write_rows_to_model(model)

        if self.geometry is not None and points:
            if self.widget is not None and hasattr(self.widget, "_preview_points"):
                self.widget._preview_points = None
            visiting = set()
            coords = {
                p: resolve_point_live(
                    model, p, self._lookup, visiting, self.geometry,
                    eval_var=self._eval_var_design,
                )
                for p in points
            }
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

        # Chặn vòng tham chiếu chéo đối tượng qua <Obj>.prop trong X var / Y var.
        cross_cycle = self._detect_cross_object_cycle()
        if cross_cycle:
            return False, self.table, tr(
                "dialog.point_cycle_ref",
                "Circular P1/P2 reference: {path}. Two elements cannot "
                "reference each other's points.", path=" -> ".join(cross_cycle))
        return True, None, ""

    def _detect_cross_object_cycle(self):
        w = self._owner_widget()
        if w is None or not hasattr(w, "scene"):
            return None
        scene = w.scene()
        if scene is None:
            return None
        from gui.widget.widget import Widget
        my_name = (getattr(w, "name", "") or "").strip().lower()
        if not my_name:
            return None
        my_refs = set()
        for (point, mode_combo, _ref_c, _xe, _ye), (vxc, vyc) in zip(self._rows, self._var_rows):
            if mode_combo.currentData() == MODE_FIXED:
                continue
            my_refs.update(extract_anim_ref_targets(str(vxc.currentData() or "")))
            my_refs.update(extract_anim_ref_targets(str(vyc.currentData() or "")))
        if not my_refs:
            return None
        names, graph = {my_name}, {my_name: my_refs}
        for it in scene.items():
            if it is w or not isinstance(it, Widget):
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
            graph[nm] = point_binding_targets(wm, getattr(it, "point_names", ("P1", "P2")))
        for nm in list(graph):
            graph[nm] = (graph[nm] & names) - {nm}
        return find_cycle(graph, my_name)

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