# -*- coding: utf-8 -*-
"""Bảng cấu hình công thức tự do cho từng đỉnh P1..PN của Polygon trong chế độ Location (Formula).

Bố cục Master–Detail đồng bộ với PolygonPointsSheet:
- Hàng trên: Bảng tóm tắt 3 cột (Point | X | Y) + sơ đồ PolygonVertexPicker (có nút phóng to Zoom/Pan).
- Khung dưới: Selected vertex: P<i> với 2 FormulaLineEdit (hỗ trợ biến, hàm, @o <Obj>.prop,
  nhãn kết quả `= ...` và Input assistance).
"""
from typing import List, Optional, Sequence, Tuple

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QSizePolicy,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from gui.dlg.polygon_vertex_picker import PolygonVertexPicker
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.status_feedback import install_validation_feedback
from util.constants import (
    ATTR_POINTS_COUNT,
    LBL_COORD_X,
    LBL_COORD_Y,
    POLYGON_MAX_POINTS,
    POLYGON_MIN_POINTS,
)
from util.coord_convention import CoordFrame
from util.i18n import tr
from util.math_util import format_number
from util.point_binding import point_attr


def _is_plain_number(text: str) -> Optional[float]:
    s = (text or "").strip().replace(",", ".")
    if not s:
        return None
    try:
        v = float(s)
        return v if (v == v and abs(v) != float("inf")) else None
    except ValueError:
        return None


class PolygonFormulaVerticesPanel(QWidget):
    """Khối chỉnh công thức X/Y riêng cho từng đỉnh P1..PN ở chế độ Formula -> Vertices."""

    def __init__(self, ort_sheet, parent=None):
        super().__init__(parent)
        self.ort_sheet = ort_sheet
        self._rows: List[Tuple[str, FormulaLineEdit, FormulaLineEdit, QLabel, QLabel]] = []
        self._loaded_meta: List[dict] = []  # {"tx", "ty", "raw_x", "raw_y"}
        self._base_pts: List[Tuple[float, float]] = []
        self._live_pts: List[Tuple[float, float]] = []
        self._selected_index: int = 0
        self._loading: bool = False
        self._closed: bool = True

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)

        top_row = QHBoxLayout()
        top_row.setContentsMargins(0, 0, 0, 0)
        top_row.setSpacing(10)

        self.table = QTableWidget(0, 3, self)
        self.table.setHorizontalHeaderLabels([
            tr("dialog.point_col_point", "Point"),
            tr("dialog.coord_x", LBL_COORD_X),
            tr("dialog.coord_y", LBL_COORD_Y),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(25)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setMinimumWidth(220)
        self.table.setFixedHeight(116)
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        hh = self.table.horizontalHeader()
        hh.setMinimumSectionSize(36)
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.currentCellChanged.connect(self._on_table_row_changed)
        top_row.addWidget(self.table, 1)

        self.vertex_picker = PolygonVertexPicker(self)
        self.vertex_picker.vertex_selected.connect(self.select_vertex)
        top_row.addWidget(self.vertex_picker, 0, Qt.AlignmentFlag.AlignTop)
        root.addLayout(top_row)

        self._detail_box = QGroupBox(
            tr("sheets.polygon_selected_vertex", "Selected vertex: {point}", point="P1"),
            self,
        )
        v_det = QVBoxLayout(self._detail_box)
        v_det.setContentsMargins(10, 14, 10, 8)
        v_det.setSpacing(6)
        self._detail_stack = QStackedWidget(self._detail_box)
        v_det.addWidget(self._detail_stack)

        lbl_tip = QLabel(
            tr("sheets.polygon_formula_vert_tip",
               "Enter a number, math formula (t, var), or @o (<Object>.prop) for this vertex."),
            self._detail_box,
        )
        lbl_tip.setObjectName("pointPolyDesc")
        lbl_tip.setWordWrap(True)
        v_det.addWidget(lbl_tip)
        root.addWidget(self._detail_box)

    # ------------------------------------------------------------------
    def _owner_widget(self):
        return self.ort_sheet._resolve_owner_widget() if self.ort_sheet else None

    def _active_frame(self) -> CoordFrame:
        if self.ort_sheet is not None and hasattr(self.ort_sheet, "active_coord_frame"):
            return self.ort_sheet.active_coord_frame()
        w = self._owner_widget()
        if w is not None and hasattr(w, "_coord_frame"):
            return w._coord_frame()
        return CoordFrame.screen()

    def _clear_rows(self):
        for _pt, ex, ey, _rx, _ry in self._rows:
            if hasattr(self.ort_sheet, "input_targets"):
                for ed in (ex, ey):
                    if ed in self.ort_sheet.input_targets:
                        self.ort_sheet.input_targets.remove(ed)
        while self._detail_stack.count() > 0:
            w = self._detail_stack.widget(0)
            self._detail_stack.removeWidget(w)
            w.deleteLater()
        self._rows = []
        self._loaded_meta = []

    def _sync_stack_policies(self):
        cur = self._detail_stack.currentWidget()
        for i in range(self._detail_stack.count()):
            w = self._detail_stack.widget(i)
            if w is cur:
                w.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
            else:
                w.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self._detail_stack.updateGeometry()

    def _on_table_row_changed(self, row: int, _col: int, _prev_row: int, _prev_col: int):
        if 0 <= row < len(self._rows):
            self.select_vertex(row)

    def select_vertex(self, index: int):
        if not self._rows:
            return
        idx = max(0, min(len(self._rows) - 1, int(index)))
        self._selected_index = idx
        pt_name = self._rows[idx][0]
        if idx < self._detail_stack.count():
            self._detail_stack.setCurrentIndex(idx)
            self._sync_stack_policies()
        self._detail_box.setTitle(
            tr("sheets.polygon_selected_vertex", "Selected vertex: {point}", point=pt_name)
        )
        self.table.blockSignals(True)
        try:
            self.table.selectRow(idx)
        finally:
            self.table.blockSignals(False)
        self.vertex_picker.set_selected_index(idx)

    def has_focused_input(self) -> bool:
        for _pt, ex, ey, _rx, _ry in self._rows:
            if ex.hasFocus() or ey.hasFocus():
                return True
        return False

    def input_edits(self) -> List[FormulaLineEdit]:
        out: List[FormulaLineEdit] = []
        for _pt, ex, ey, _rx, _ry in self._rows:
            out.append(ex)
            out.append(ey)
        return out

    def _refresh_summary_row(self, row: int):
        if row < 0 or row >= len(self._rows) or row >= self.table.rowCount():
            return
        pt, ex, ey, _rx, _ry = self._rows[row]
        it_pt = QTableWidgetItem(pt)
        it_pt.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        f = it_pt.font()
        f.setBold(True)
        it_pt.setFont(f)
        self.table.setItem(row, 0, it_pt)

        tx = ex.text().strip() or "0"
        ty = ey.text().strip() or "0"
        it_x = QTableWidgetItem(tx)
        it_x.setToolTip(tx)
        it_y = QTableWidgetItem(ty)
        it_y.setToolTip(ty)
        self.table.setItem(row, 1, it_x)
        self.table.setItem(row, 2, it_y)

    def _make_vertex_page(
        self,
        row: int,
        point: str,
        sx: float,
        sy: float,
        term_x: str,
        term_y: str,
    ):
        page = QWidget(self._detail_stack)
        grid = QGridLayout(page)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)

        lbl_x = QLabel(f"{tr('dialog.coord_x', LBL_COORD_X)}:", page)
        ex = FormulaLineEdit(page, scope="animation")
        ex.setPlaceholderText(
            tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Ball>.centerx")
        )
        ex._field_label_text = f"{point} {tr('dialog.coord_x', LBL_COORD_X)}"
        rx = QLabel("", page)
        rx.setObjectName("formulaResultLabel")
        ex.set_result_label(rx)
        grid.addWidget(lbl_x, 0, 0)
        grid.addWidget(ex, 0, 1)
        grid.addWidget(rx, 0, 2)

        lbl_y = QLabel(f"{tr('dialog.coord_y', LBL_COORD_Y)}:", page)
        ey = FormulaLineEdit(page, scope="animation")
        ey.setPlaceholderText(
            tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Ball>.centery")
        )
        ey._field_label_text = f"{point} {tr('dialog.coord_y', LBL_COORD_Y)}"
        ry = QLabel("", page)
        ry.setObjectName("formulaResultLabel")
        ey.set_result_label(ry)
        grid.addWidget(lbl_y, 1, 0)
        grid.addWidget(ey, 1, 1)
        grid.addWidget(ry, 1, 2)
        grid.setColumnStretch(1, 1)
        self._detail_stack.addWidget(page)

        frame = self._active_frame()
        user_x, user_y = frame.from_scene(sx, sy)
        ex.set_current_value(user_x)
        ey.set_current_value(user_y)
        ex.setText(term_x if term_x else format_number(user_x))
        ey.setText(term_y if term_y else format_number(user_y))
        ex.normalize_self_refs()
        ey.normalize_self_refs()

        self.ort_sheet.register_input_target(ex)
        self.ort_sheet.register_input_target(ey)
        ex.textChanged.connect(lambda _t, r=row: self._on_row_text_changed(r))
        ey.textChanged.connect(lambda _t, r=row: self._on_row_text_changed(r))
        ex.validation_changed.connect(lambda *_a, r=row: self._on_row_validated(r))
        ey.validation_changed.connect(lambda *_a, r=row: self._on_row_validated(r))

        self._rows.append((point, ex, ey, rx, ry))
        self._loaded_meta.append({
            "tx": ex.text().strip(),
            "ty": ey.text().strip(),
            "raw_x": float(sx),
            "raw_y": float(sy),
        })
        self._refresh_summary_row(row)
        return ex, ey

    def load_from_points(
        self,
        model,
        scene_points: Sequence[Tuple[float, float]],
        closed: bool = True,
    ):
        """Nạp công thức đỉnh từ `model` (`p{i}_term_x`/`y`) và tọa độ hiện tại `scene_points`."""
        self._loading = True
        try:
            self._closed = bool(closed)
            pts = [(float(x), float(y)) for x, y in scene_points]
            self._base_pts = list(pts)
            self._live_pts = list(pts)
            self._clear_rows()
            self.table.setRowCount(len(pts))
            for i, (sx, sy) in enumerate(pts):
                point = f"P{i + 1}"
                tx = (model.get_string(point_attr(point, "term_x"), "") or "").strip() if model else ""
                ty = (model.get_string(point_attr(point, "term_y"), "") or "").strip() if model else ""
                self._make_vertex_page(i, point, sx, sy, tx, ty)
            self.bind_formula_contexts()
            if pts:
                self.select_vertex(min(self._selected_index, len(pts) - 1))
            self.vertex_picker.set_state(pts, selected_index=self._selected_index, closed=self._closed)
        finally:
            self._loading = False

    def sync_vertex_count(self, scene_points: Sequence[Tuple[float, float]], closed: bool = True):
        """Đồng bộ khi đổi số đỉnh đa giác ở thanh Polygon trên cùng (giữ công thức các đỉnh còn lại)."""
        old_exprs = {
            pt: (ex.text().strip(), ey.text().strip())
            for pt, ex, ey, _rx, _ry in self._rows
        }
        old_meta = {self._rows[i][0]: self._loaded_meta[i] for i in range(len(self._rows))}
        self._loading = True
        try:
            self._closed = bool(closed)
            pts = [(float(x), float(y)) for x, y in scene_points]
            self._base_pts = list(pts)
            self._live_pts = list(pts)
            self._clear_rows()
            self.table.setRowCount(len(pts))
            for i, (sx, sy) in enumerate(pts):
                point = f"P{i + 1}"
                tx = ty = ""
                if point in old_exprs:
                    old_tx, old_ty = old_exprs[point]
                    prev_meta = old_meta.get(point, {})
                    if old_tx and (_is_plain_number(old_tx) is None or old_tx != prev_meta.get("tx")):
                        tx = old_tx
                    if old_ty and (_is_plain_number(old_ty) is None or old_ty != prev_meta.get("ty")):
                        ty = old_ty
                ex, ey = self._make_vertex_page(i, point, sx, sy, tx, ty)
                if point in old_meta:
                    prev_meta = old_meta[point]
                    if ex.text().strip() != prev_meta.get("tx"):
                        self._loaded_meta[i]["tx"] = prev_meta.get("tx", "")
                    if ey.text().strip() != prev_meta.get("ty"):
                        self._loaded_meta[i]["ty"] = prev_meta.get("ty", "")
            self.bind_formula_contexts()
            dlg = self.window()
            if dlg is not None and dlg.isVisible():
                install_validation_feedback(self)
            if pts:
                self.select_vertex(min(self._selected_index, len(pts) - 1))
            self.vertex_picker.set_state(pts, selected_index=self._selected_index, closed=self._closed)
        finally:
            self._loading = False

    def set_closed(self, closed: bool):
        self._closed = bool(closed)
        self.vertex_picker.set_closed(closed)

    def bind_formula_contexts(self):
        edits = self.input_edits()
        if not edits or not self.ort_sheet:
            return
        exported = self.ort_sheet.get_exported_variables()
        all_vars = self.ort_sheet.get_all_model_variables()
        scene = self.ort_sheet._resolve_scene_for_owner()
        owner_widget = self._owner_widget()
        doc = self.ort_sheet.get_document()
        for ed in edits:
            ed.configure_context(
                exported,
                model_variables=all_vars,
                scene=scene,
                excluded_widget=owner_widget,
                doc=doc,
                widget=owner_widget,
            )

    def setEnabled(self, enabled: bool):
        super().setEnabled(enabled)
        for _pt, ex, ey, _rx, _ry in self._rows:
            ex.setEnabled(enabled)
            ey.setEnabled(enabled)

    def _on_row_text_changed(self, row: int):
        self._refresh_summary_row(row)

    def _on_row_validated(self, _row: int):
        if getattr(self, "_loading", False):
            return
        if (self.ort_sheet.current_pos_source() != "location"
                or self.ort_sheet.current_poly_formula_mode() != "vertices"):
            return
        self.preview_live()

    def on_coordsys_changed(self, old_frame: CoordFrame, new_frame: CoordFrame):
        """Quy đổi tọa độ số tĩnh của các đỉnh từ old_frame -> scene -> new_frame; giữ công thức."""
        if not self._rows:
            return
        prev_loading = self._loading
        self._loading = True
        has_formula = False
        try:
            for i, (_pt, ex, ey, _rx, _ry) in enumerate(self._rows):
                meta = self._loaded_meta[i] if i < len(self._loaded_meta) else {}
                base_x, base_y = self._base_pts[i] if i < len(self._base_pts) else (0.0, 0.0)
                tx = ex.text().strip()
                ty = ey.text().strip()
                nx = _is_plain_number(tx)
                ny = _is_plain_number(ty)
                cur_ux, cur_uy = new_frame.from_scene(base_x, base_y)
                ex.set_current_value(cur_ux)
                ey.set_current_value(cur_uy)
                if nx is not None:
                    raw_x = float(meta["raw_x"]) if (tx == meta.get("tx") and "raw_x" in meta) else old_frame.to_scene(nx, 0.0)[0]
                    new_ux = new_frame.from_scene(raw_x, 0.0)[0]
                    ntx = format_number(new_ux)
                    ex.blockSignals(True)
                    ex.setText(ntx)
                    ex.blockSignals(False)
                    if i < len(self._loaded_meta):
                        self._loaded_meta[i]["tx"] = ntx
                        self._loaded_meta[i]["raw_x"] = raw_x
                elif tx:
                    has_formula = True
                if ny is not None:
                    raw_y = float(meta["raw_y"]) if (ty == meta.get("ty") and "raw_y" in meta) else old_frame.to_scene(0.0, ny)[1]
                    new_uy = new_frame.from_scene(0.0, raw_y)[1]
                    nty = format_number(new_uy)
                    ey.blockSignals(True)
                    ey.setText(nty)
                    ey.blockSignals(False)
                    if i < len(self._loaded_meta):
                        self._loaded_meta[i]["ty"] = nty
                        self._loaded_meta[i]["raw_y"] = raw_y
                elif ty:
                    has_formula = True
                self._refresh_summary_row(i)
        finally:
            self._loading = prev_loading
        if (has_formula and self.ort_sheet is not None
                and self.ort_sheet.current_pos_source() == "location"
                and self.ort_sheet.current_poly_formula_mode() == "vertices"):
            self.preview_live()

    def _evaluate_ui_points(self) -> List[Tuple[float, float]]:
        widget = self._owner_widget()
        frame = self._active_frame()
        out: List[Tuple[float, float]] = []
        for i, (_pt, ex, ey, _rx, _ry) in enumerate(self._rows):
            base_x, base_y = self._base_pts[i] if i < len(self._base_pts) else (0.0, 0.0)
            meta = self._loaded_meta[i] if i < len(self._loaded_meta) else {}
            tx = ex.text().strip()
            ty = ey.text().strip()

            num_x = _is_plain_number(tx)
            num_y = _is_plain_number(ty)
            if num_x is not None:
                if tx == meta.get("tx") and "raw_x" in meta:
                    fx = float(meta["raw_x"])
                else:
                    fx = frame.to_scene(float(num_x), 0.0)[0]
            else:
                ux = widget._finite_term_value(tx, {}, True, receiver_frame=frame) if (widget and tx) else None
                fx = frame.to_scene(float(ux), 0.0)[0] if ux is not None else base_x

            if num_y is not None:
                if ty == meta.get("ty") and "raw_y" in meta:
                    fy = float(meta["raw_y"])
                else:
                    fy = frame.to_scene(0.0, float(num_y))[1]
            else:
                uy = widget._finite_term_value(ty, {}, False, receiver_frame=frame) if (widget and ty) else None
                fy = frame.to_scene(0.0, float(uy))[1] if uy is not None else base_y

            out.append((float(fx), float(fy)))
        return out

    def preview_live(self):
        pts = self._evaluate_ui_points()
        if not pts:
            return
        self._live_pts = list(pts)
        self.vertex_picker.set_state(pts, selected_index=self._selected_index, closed=self._closed)
        widget = self._owner_widget()
        if widget is not None and hasattr(widget, "preview_polygon_scene_points"):
            widget.preview_polygon_scene_points(pts, closed=self._closed)
            if widget.scene():
                widget.scene().update()

    def all_terms_text(self) -> str:
        parts = []
        for _pt, ex, ey, _rx, _ry in self._rows:
            parts.append(ex.text())
            parts.append(ey.text())
        return " ".join(parts)

    def validate_all_inputs(self):
        n = len(self._rows)
        if n < POLYGON_MIN_POINTS:
            return False, self.table, tr(
                "dialog.point_poly_min",
                "A polygon needs at least {n} vertices.", n=POLYGON_MIN_POINTS,
            )
        if n > POLYGON_MAX_POINTS:
            return False, self.table, tr(
                "dialog.point_poly_max",
                "A polygon supports at most {n} vertices.", n=POLYGON_MAX_POINTS,
            )
        for idx, (_pt, ex, ey, _rx, _ry) in enumerate(self._rows):
            for ed in (ex, ey):
                if ed.isEnabled() and hasattr(ed, "is_valid") and not ed.is_valid():
                    self.select_vertex(idx)
                    return False, ed, ed.get_error_message()
        return True, None, ""

    def save_properties(self, model):
        old_n = int(model.get(ATTR_POINTS_COUNT, len(self._rows)) or len(self._rows))
        for _pt, ex, ey, _rx, _ry in self._rows:
            ex.normalize_self_refs()
            ey.normalize_self_refs()

        for point, ex, ey, _rx, _ry in self._rows:
            tx = ex.text().strip()
            ty = ey.text().strip()
            if _is_plain_number(tx) is None and tx:
                model.put(point_attr(point, "term_x"), tx)
            else:
                model.remove(point_attr(point, "term_x"))
            if _is_plain_number(ty) is None and ty:
                model.put(point_attr(point, "term_y"), ty)
            else:
                model.remove(point_attr(point, "term_y"))

        for k in range(len(self._rows) + 1, max(old_n, POLYGON_MAX_POINTS) + 1):
            model.remove(f"p{k}_term_x")
            model.remove(f"p{k}_term_y")

        pts = self._evaluate_ui_points()
        widget = self._owner_widget()
        if widget is not None and pts:
            if hasattr(widget, "_preview_points"):
                widget._preview_points = None
            if hasattr(widget, "_preview_is_closed"):
                widget._preview_is_closed = None
            widget.point_adapter().apply(model, pts)
            widget.update_from_model()
            widget.sync_point_binding_cache_from_geometry()
