# -*- coding: utf-8 -*-
"""Giao diện cấu hình đỉnh P1..PN cho Polygon theo bố cục Master–Detail + sơ đồ trực quan.

Bố cục không thanh cuộn ngang:
- Hàng trên (2 cột):
  * Trái: Bảng tóm tắt 3 cột gọn (Point | Mode | Position / Binding), bấm 1 dòng để chọn đỉnh.
  * Phải: Sơ đồ đa giác tương tác (`PolygonVertexPicker`) vẽ đúng hình hiện tại kèm nhãn P1..PN,
    bấm trực tiếp lên đỉnh để chọn.
- Khung dưới (`Selected vertex: P<i>`): Form 3 hàng rộng rãi chỉnh Mode, Reference vertex,
  X var + X / Factor, Y var + Y / Factor cho đỉnh đang chọn.

Logic hình học dùng lại `util/point_binding` + `util/polygon_geometry` + adapter `PolyGeometry`.
"""
import math
from typing import List, Optional, Sequence, Tuple

from PyQt6.QtCore import Qt, QPointF, QRectF, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from gui.dlg.point_binding_sheet import (
    add_combo_section_header,
    collect_anim_ref_entries,
    collect_target_object_names,
    collect_widget_outgoing_refs,
    lookup_widget_point,
    populate_ref_point_combo,
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from util import polygon_geometry as pg
from util.constants import (
    ATTR_IS_CLOSED,
    ATTR_POINTS_COUNT,
    COLOR_POLY_PICKER_BG,
    COLOR_POLY_PICKER_BORDER,
    COLOR_POLY_PICKER_FILL,
    COLOR_POLY_PICKER_HALO,
    COLOR_POLY_PICKER_HOVER_FILL,
    COLOR_POLY_PICKER_LABEL,
    COLOR_POLY_PICKER_LABEL_SEL,
    COLOR_POLY_PICKER_SELECTED,
    COLOR_POLY_PICKER_STROKE,
    COLOR_POLY_PICKER_TIP,
    COLOR_TEXT_WHITE,
    POLY_PICKER_HEIGHT,
    POLY_PICKER_WIDTH,
    POLYGON_COLLINEAR_TOL,
    POLYGON_MAX_POINTS,
    POLYGON_MIN_POINTS,
)
from util.coord_convention import y_scene_to_user, y_user_to_scene
from util.i18n import tr
from util.math_util import format_number
from util.point_binding import (
    MODE_ABSOLUTE,
    MODE_CONST_FORM,
    MODE_FIXED,
    MODE_FOLLOWING,
    MODE_RELATIVE,
    MODE_RELTO,
    REF_POINTS,
    PointBinding,
    extract_anim_ref_targets,
    is_anim_ref_expr,
    point_attr,
    point_binding_targets,
    read_binding,
    resolve_point_live,
    write_binding,
)
from util.ref_graph import find_cycle

_MODES = (
    (MODE_FIXED, "dialog.point_mode_fixed", "Fixed"),
    (MODE_ABSOLUTE, "dialog.point_mode_abs", "Absolute"),
    (MODE_RELATIVE, "dialog.point_mode_rel", "Relative"),
    (MODE_RELTO, "sheets.polygon_mode_relto", "Rel. to vertex"),
)


def _clean(value: float):
    return int(value) if float(value).is_integer() else float(value)


class _ReadOnlyPolyGeometry:
    """Adapter chỉ-đọc từ ảnh chụp toạ độ Scene các đỉnh, tránh bị lệch bởi live preview của widget."""

    kind = "poly"

    def __init__(self, scene_points: Sequence[Tuple[float, float]]):
        self._pts = [(float(x), float(y)) for x, y in scene_points]

    def read_point(self, model, point):
        s = (point or "").strip().upper()
        if len(s) >= 2 and s[0] == "P" and s[1:].isdigit():
            idx = int(s[1:]) - 1
            if 0 <= idx < len(self._pts):
                return self._pts[idx]
        return None


class PolygonVertexPicker(QFrame):
    """Sơ đồ đa giác thu nhỏ tương tác: vẽ đúng hình hiện tại với nhãn P1..PN và cho bấm chọn đỉnh."""

    vertex_selected = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("polygonVertexPicker")
        self.setFixedSize(POLY_PICKER_WIDTH, POLY_PICKER_HEIGHT)
        self.setMouseTracking(True)
        self._points: List[Tuple[float, float]] = []
        self._screen_pts: List[QPointF] = []
        self._selected_index: int = 0
        self._hover_index: int = -1
        self._closed: bool = True

    def set_state(self, points: Sequence[Tuple[float, float]],
                  selected_index: int = 0, closed: bool = True):
        self._points = [(float(x), float(y)) for x, y in points]
        self._closed = bool(closed)
        if self._points:
            self._selected_index = max(0, min(len(self._points) - 1, int(selected_index)))
        else:
            self._selected_index = 0
        self._recompute_screen_points()
        self.update()

    def set_selected_index(self, index: int):
        if not self._points:
            self._selected_index = 0
        else:
            self._selected_index = max(0, min(len(self._points) - 1, int(index)))
        self.update()

    def set_closed(self, closed: bool):
        self._closed = bool(closed)
        self.update()

    def _draw_area(self) -> QRectF:
        r = QRectF(self.rect())
        return r.adjusted(24.0, 22.0, -24.0, -30.0)

    def _recompute_screen_points(self):
        self._screen_pts = []
        if not self._points:
            return
        area = self._draw_area()
        xs = [p[0] for p in self._points]
        ys = [p[1] for p in self._points]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        span_x = max(1e-6, max_x - min_x)
        span_y = max(1e-6, max_y - min_y)
        if (max_x - min_x) < 1e-6 and (max_y - min_y) < 1e-6:
            cx, cy = area.center().x(), area.center().y()
            self._screen_pts = [QPointF(cx, cy) for _ in self._points]
            return
        scale = min(area.width() / span_x, area.height() / span_y)
        cx_src = (min_x + max_x) / 2.0
        cy_src = (min_y + max_y) / 2.0
        cx_dst = area.center().x()
        cy_dst = area.center().y()
        for px, py in self._points:
            sx = cx_dst + (px - cx_src) * scale
            sy = cy_dst + (py - cy_src) * scale
            self._screen_pts.append(QPointF(sx, sy))

    def _hit_vertex(self, pos: QPointF) -> int:
        best = -1
        best_d2 = 17.0 * 17.0
        for idx, pt in enumerate(self._screen_pts):
            dx = pos.x() - pt.x()
            dy = pos.y() - pt.y()
            d2 = dx * dx + dy * dy
            if d2 <= best_d2:
                best_d2 = d2
                best = idx
        return best

    def mouseMoveEvent(self, event):
        hit = self._hit_vertex(event.position())
        if hit != self._hover_index:
            self._hover_index = hit
            self.setCursor(
                Qt.CursorShape.PointingHandCursor if hit >= 0 else Qt.CursorShape.ArrowCursor
            )
            self.update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        if self._hover_index != -1:
            self._hover_index = -1
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            hit = self._hit_vertex(event.position())
            if hit >= 0:
                self._selected_index = hit
                self.update()
                self.vertex_selected.emit(hit)
                event.accept()
                return
        super().mousePressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.setBrush(QBrush(QColor(COLOR_POLY_PICKER_BG)))
        painter.setPen(QPen(QColor(COLOR_POLY_PICKER_BORDER), 1.0))
        painter.drawRoundedRect(r, 6.0, 6.0)

        # Chú thích ngắn phía dưới sơ đồ
        tip_font = QFont("Segoe UI", 7)
        painter.setFont(tip_font)
        painter.setPen(QPen(QColor(COLOR_POLY_PICKER_TIP)))
        painter.drawText(
            QRectF(r.left() + 4.0, r.bottom() - 16.0, r.width() - 8.0, 14.0),
            Qt.AlignmentFlag.AlignCenter,
            tr("sheets.polygon_preview_tip", "Click a vertex to select"),
        )

        n = len(self._screen_pts)
        if n == 0:
            painter.end()
            return

        poly = QPolygonF(self._screen_pts)
        if self._closed and n >= 3:
            fill_col = QColor(COLOR_POLY_PICKER_FILL)
            fill_col.setAlpha(210)
            painter.setBrush(QBrush(fill_col))
            painter.setPen(QPen(QColor(COLOR_POLY_PICKER_STROKE), 1.6, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawPolygon(poly)
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(COLOR_POLY_PICKER_STROKE), 1.6, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawPolyline(poly)

        # Tính tâm khối để đẩy nhãn P1..PN ra ngoài hình tránh đè cạnh
        cx = sum(p.x() for p in self._screen_pts) / float(n)
        cy = sum(p.y() for p in self._screen_pts) / float(n)
        label_stride = 1 if n <= 10 else max(2, n // 8)

        lbl_font = QFont("Segoe UI", 7 if n > 8 else 8)
        for idx, pt in enumerate(self._screen_pts):
            is_sel = (idx == self._selected_index)
            is_hov = (idx == self._hover_index)
            if is_sel:
                halo = QColor(COLOR_POLY_PICKER_HALO)
                halo.setAlpha(150)
                painter.setBrush(QBrush(halo))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(pt, 9.0, 9.0)
                painter.setBrush(QBrush(QColor(COLOR_POLY_PICKER_SELECTED)))
                painter.setPen(QPen(QColor(COLOR_TEXT_WHITE), 1.5))
                painter.drawEllipse(pt, 5.5, 5.5)
            elif is_hov:
                painter.setBrush(QBrush(QColor(COLOR_POLY_PICKER_HOVER_FILL)))
                painter.setPen(QPen(QColor(COLOR_POLY_PICKER_SELECTED), 1.5))
                painter.drawEllipse(pt, 5.5, 5.5)
            else:
                painter.setBrush(QBrush(QColor(COLOR_TEXT_WHITE)))
                painter.setPen(QPen(QColor(COLOR_POLY_PICKER_STROKE), 1.3))
                painter.drawEllipse(pt, 4.2, 4.2)

            if is_sel or is_hov or (idx % label_stride == 0):
                vx = pt.x() - cx
                vy = pt.y() - cy
                dist = math.hypot(vx, vy)
                if dist < 1e-3:
                    ux, uy = 0.0, -1.0
                else:
                    ux, uy = vx / dist, vy / dist
                lx = max(r.left() + 14.0, min(r.right() - 14.0, pt.x() + ux * 14.0))
                ly = max(r.top() + 9.0, min(r.bottom() - 20.0, pt.y() + uy * 13.0))
                lbl_font.setBold(is_sel)
                painter.setFont(lbl_font)
                painter.setPen(QPen(QColor(COLOR_POLY_PICKER_LABEL_SEL if is_sel else COLOR_POLY_PICKER_LABEL)))
                painter.drawText(
                    QRectF(lx - 14.0, ly - 7.0, 28.0, 14.0),
                    Qt.AlignmentFlag.AlignCenter,
                    f"P{idx + 1}",
                )

        painter.end()


class PolygonPointsSheet(PropertyDialogSheet):
    """Bảng tóm tắt gọn + sơ đồ đỉnh tương tác + khung chi tiết cho từng đỉnh Polygon."""

    def __init__(self, owner=None, title: Optional[str] = None, parent=None,
                 show_closed_checkbox: bool = True):
        super().__init__(
            owner=owner,
            title=title or tr("dialog.point_tab_points", "Points"),
            parent=parent,
        )
        self.widget = getattr(owner, "widget", None)
        self.geometry = self.widget.point_adapter() if self.widget else None
        self.model = None
        self._rows = []       # [(point_name, mode_combo, ref_combo, x_edit, y_edit)]
        self._var_rows = []   # [(var_x_combo, var_y_combo)]
        self._target_rows = []  # [(obj_combo, target_pt_combo, btn_snap, rel_obj_w, rel_pt_w, relto_ref_w, lbl_x, lbl_y)]
        self._saved_nums = [] # [(orig_x_scene, orig_y_scene)]
        self._row_scene_points: List[Tuple[float, float]] = []
        self._user_snapped_zero: List[bool] = []
        self._selected_index = 0
        self._loading = False
        self._loaded_once = False
        self._vertex_count_changed = False
        self._initial_scene_points: List[Tuple[float, float]] = []
        self._pending_scene_points: Optional[List[Tuple[float, float]]] = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)

        # Hàng trên: Bảng tóm tắt 3 cột (trái) + Sơ đồ đa giác tương tác (phải)
        top_row = QHBoxLayout()
        top_row.setContentsMargins(0, 0, 0, 0)
        top_row.setSpacing(10)

        self.table = QTableWidget(0, 3, self)
        self.table.setHorizontalHeaderLabels([
            tr("dialog.point_col_point", "Point"),
            tr("dialog.point_col_mode", "Mode"),
            tr("sheets.polygon_col_summary", "Position / Binding"),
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
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.currentCellChanged.connect(self._on_table_row_changed)
        top_row.addWidget(self.table, 1)

        self.vertex_picker = PolygonVertexPicker(self)
        self.vertex_picker.vertex_selected.connect(self._select_vertex)
        top_row.addWidget(self.vertex_picker, 0, Qt.AlignmentFlag.AlignTop)

        root.addLayout(top_row)

        # Khung chi tiết đỉnh đang chọn (3 hàng form thoáng, 0 cuộn ngang)
        self._detail_box = self.create_sub_panel(
            tr("sheets.polygon_selected_vertex", "Selected vertex: {point}", point="P1")
        )
        v_det = QVBoxLayout(self._detail_box)
        v_det.setContentsMargins(10, 12, 10, 8)
        v_det.setSpacing(4)
        self._detail_stack = QStackedWidget(self._detail_box)
        v_det.addWidget(self._detail_stack)
        root.addWidget(self._detail_box)

        # Checkbox Closed polygon (OrtSheet có thể đưa lên thanh Polygon trên cùng;
        # bản standalone vẫn gắn ngay dưới khung chi tiết để tương thích mọi test).
        self.chk_closed = QCheckBox(
            tr("sheets.polygon_closed", "Closed polygon"), self)
        self.chk_closed.setChecked(True)
        self.chk_closed.toggled.connect(self._on_closed_toggled)
        if show_closed_checkbox:
            root.addWidget(self.chk_closed)

    # ------------------------------------------------------------------
    def _points(self):
        if self._rows:
            return tuple(r[0] for r in self._rows)
        return tuple(getattr(self.widget, "point_names", ()) or ())

    def _owner_widget(self):
        return self.widget

    def _lookup(self, target: str, ref_point: str):
        return lookup_widget_point(self._owner_widget(), target, ref_point)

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

    def _build_var_combo(self, available_vars, selected: str, parent) -> QComboBox:
        cb = QComboBox(parent)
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

    def _on_closed_toggled(self, checked: bool):
        self.vertex_picker.set_closed(checked)
        if not getattr(self, "_loading", False) and self.widget is not None:
            self.widget._preview_is_closed = bool(checked)
            self.widget.update()
            sc = self.widget.scene() if hasattr(self.widget, "scene") else None
            if sc is not None:
                sc.update()

    def _on_table_row_changed(self, row: int, _col: int, _prev_row: int, _prev_col: int):
        if row >= 0 and row < len(self._rows):
            self._select_vertex(row)

    def _sync_detail_stack_policies(self):
        cur = self._detail_stack.currentWidget()
        for i in range(self._detail_stack.count()):
            w = self._detail_stack.widget(i)
            if w is cur:
                w.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
            else:
                w.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self._detail_stack.adjustSize()

    def _select_vertex(self, index: int):
        if not self._rows:
            return
        idx = max(0, min(len(self._rows) - 1, int(index)))
        self._selected_index = idx
        pt_name = self._rows[idx][0]
        if idx < self._detail_stack.count():
            self._detail_stack.setCurrentIndex(idx)
            self._sync_detail_stack_policies()
        self._detail_box.setTitle(
            tr("sheets.polygon_selected_vertex", "Selected vertex: {point}", point=pt_name)
        )
        self.table.blockSignals(True)
        try:
            self.table.selectRow(idx)
        finally:
            self.table.blockSignals(False)
        self.vertex_picker.set_selected_index(idx)

    def _clear_detail_stack(self):
        while self._detail_stack.count() > 0:
            w = self._detail_stack.widget(0)
            self._detail_stack.removeWidget(w)
            w.deleteLater()

    def _format_axis_summary(self, var_cb: QComboBox, edit: QLineEdit) -> str:
        var_name = str(var_cb.currentData() or "").strip()
        txt = edit.text().strip() or "0"
        if not var_name:
            return txt
        try:
            fac = float(txt.replace(",", "."))
            if abs(fac - 1.0) < 1e-9:
                return var_name
        except ValueError:
            pass
        return f"{var_name}*{txt}"

    def _refresh_summary_row(self, row: int):
        if row < 0 or row >= len(self._rows) or row >= self.table.rowCount():
            return
        point, mode_combo, ref_combo, x_edit, y_edit = self._rows[row]
        var_x_cb, var_y_cb = self._var_rows[row]
        obj_combo, target_pt_combo, _btn_snap, _w1, _w2, _w3, _lx, _ly = self._target_rows[row]
        mode = mode_combo.currentData() or MODE_ABSOLUTE
        mode_txt = mode_combo.currentText()

        if mode == MODE_FIXED:
            orig_x, orig_y = self._saved_nums[row]
            summary = f"({format_number(orig_x)}, {format_number(y_scene_to_user(orig_y))})"
        elif mode == MODE_RELATIVE:
            target = str(obj_combo.currentData() or "").strip()
            ref_p = str(target_pt_combo.currentData() or "P1").strip() or "P1"
            if not target:
                summary = tr("sheets.polygon_no_target", "(no object)")
            else:
                sx = self._format_axis_summary(var_x_cb, x_edit)
                sy = self._format_axis_summary(var_y_cb, y_edit)
                no_var = not (var_x_cb.currentData() or var_y_cb.currentData())
                is_zero = (no_var and abs(self._num(x_edit, 0.0)) < 1e-9
                           and abs(self._num(y_edit, 0.0)) < 1e-9)
                summary = f"{target}.{ref_p}" if is_zero else f"{target}.{ref_p} + ({sx}, {sy})"
        else:
            sx = self._format_axis_summary(var_x_cb, x_edit)
            sy = self._format_axis_summary(var_y_cb, y_edit)
            if mode == MODE_RELTO:
                ref_p = str(ref_combo.currentData() or "")
                summary = f"{ref_p} + ({sx}, {sy})" if ref_p else f"({sx}, {sy})"
            else:
                summary = f"({sx}, {sy})"

        it_pt = QTableWidgetItem(point)
        it_pt.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        f = it_pt.font()
        f.setBold(True)
        it_pt.setFont(f)
        self.table.setItem(row, 0, it_pt)

        it_mode = QTableWidgetItem(mode_txt)
        it_mode.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table.setItem(row, 1, it_mode)

        it_sum = QTableWidgetItem(summary)
        it_sum.setToolTip(summary)
        self.table.setItem(row, 2, it_sum)

    def _make_row(self, row: int, point: str, others, binding, available_vars,
                  target_names=None, cur_scene_pt=None):
        page = QWidget(self._detail_stack)
        grid = QGridLayout(page)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(6)

        # Hàng 0: Mode + contextual target/reference (Object cho Relative, Reference cho Rel-to)
        lbl_mode = QLabel(f"{tr('dialog.point_col_mode', 'Mode')}:", page)
        mode_combo = QComboBox(page)
        mode_combo.setMinimumWidth(104)
        for m_val, key, default in _MODES:
            mode_combo.addItem(tr(key, default), m_val)

        relto_ref_box = QWidget(page)
        relto_ref_lay = QHBoxLayout(relto_ref_box)
        relto_ref_lay.setContentsMargins(0, 0, 0, 0)
        relto_ref_lay.setSpacing(6)
        lbl_ref = QLabel(tr("sheets.polygon_ref_vertex", "Reference:"), relto_ref_box)
        ref_combo = QComboBox(relto_ref_box)
        ref_combo.setMinimumWidth(68)
        for p in others:
            ref_combo.addItem(p, p)
        relto_ref_lay.addWidget(lbl_ref)
        relto_ref_lay.addWidget(ref_combo, 1)

        rel_obj_box = QWidget(page)
        rel_obj_lay = QHBoxLayout(rel_obj_box)
        rel_obj_lay.setContentsMargins(0, 0, 0, 0)
        rel_obj_lay.setSpacing(6)
        lbl_obj = QLabel(tr("dialog.point_null_object", "Object") + ":", rel_obj_box)
        obj_combo = QComboBox(rel_obj_box)
        obj_combo.setMinimumWidth(120)
        obj_combo.addItem(tr("dialog.point_select_object", "— Select object —"), "")
        for nm in (target_names or ()):
            obj_combo.addItem(nm, nm)
        rel_obj_lay.addWidget(lbl_obj)
        rel_obj_lay.addWidget(obj_combo, 1)

        row_mode = QHBoxLayout()
        row_mode.setContentsMargins(0, 0, 0, 0)
        row_mode.setSpacing(8)
        row_mode.addWidget(mode_combo, 1)
        row_mode.addWidget(relto_ref_box, 1)
        row_mode.addWidget(rel_obj_box, 2)

        grid.addWidget(lbl_mode, 0, 0)
        grid.addLayout(row_mode, 0, 1, 1, 2)

        # Hàng 1: Điểm mốc của vật đích + nút Snap (0, 0) (chỉ hiện khi mode == Relative)
        lbl_tgt_pt = QLabel(tr("dialog.point_null_point", "Point") + ":", page)
        rel_pt_box = QWidget(page)
        rel_pt_lay = QHBoxLayout(rel_pt_box)
        rel_pt_lay.setContentsMargins(0, 0, 0, 0)
        rel_pt_lay.setSpacing(8)
        target_pt_combo = QComboBox(rel_pt_box)
        target_pt_combo.setMinimumWidth(96)
        btn_snap = QToolButton(rel_pt_box)
        btn_snap.setText(tr("dialog.point_snap_zero", "Snap (0, 0)"))
        btn_snap.setToolTip(tr(
            "dialog.point_snap_zero_tip",
            "Set offset to (0, 0) to snap directly onto the reference point.",
        ))
        btn_snap.setCursor(Qt.CursorShape.PointingHandCursor)
        rel_pt_lay.addWidget(target_pt_combo, 1)
        rel_pt_lay.addWidget(btn_snap)
        grid.addWidget(lbl_tgt_pt, 1, 0)
        grid.addWidget(rel_pt_box, 1, 1, 1, 2)

        # Hàng 2: X / dx variable + value / factor
        lbl_x = QLabel("X:", page)
        var_x_combo = self._build_var_combo(available_vars, binding.var_x, page)
        var_x_combo.setMinimumWidth(140)
        x_edit = QLineEdit(page)
        x_edit.setFixedWidth(96)
        grid.addWidget(lbl_x, 2, 0)
        grid.addWidget(var_x_combo, 2, 1)
        grid.addWidget(x_edit, 2, 2)

        # Hàng 3: Y / dy variable + value / factor
        lbl_y = QLabel("Y:", page)
        var_y_combo = self._build_var_combo(available_vars, binding.var_y, page)
        var_y_combo.setMinimumWidth(140)
        y_edit = QLineEdit(page)
        y_edit.setFixedWidth(96)
        grid.addWidget(lbl_y, 3, 0)
        grid.addWidget(var_y_combo, 3, 1)
        grid.addWidget(y_edit, 3, 2)
        grid.setColumnStretch(1, 1)

        self._detail_stack.addWidget(page)

        mode = binding.mode
        if mode == MODE_CONST_FORM:
            mode = MODE_FIXED
        elif mode == MODE_FOLLOWING:
            mode = MODE_RELATIVE
        if mode not in (MODE_FIXED, MODE_ABSOLUTE, MODE_RELATIVE, MODE_RELTO):
            mode = MODE_ABSOLUTE
        idx = mode_combo.findData(mode)
        if idx >= 0:
            mode_combo.setCurrentIndex(idx)
        if binding.ref_point and mode == MODE_RELTO:
            ridx = ref_combo.findData(binding.ref_point)
            if ridx >= 0:
                ref_combo.setCurrentIndex(ridx)

        target_str = (binding.target or "").strip() if mode == MODE_RELATIVE else ""
        if target_str:
            t_idx = obj_combo.findData(target_str)
            if t_idx < 0:
                obj_combo.addItem(target_str, target_str)
                t_idx = obj_combo.findData(target_str)
            obj_combo.setCurrentIndex(max(t_idx, 0))
        populate_ref_point_combo(
            target_pt_combo,
            self._owner_widget(),
            str(obj_combo.currentData() or ""),
            preferred=binding.ref_point or "P1",
            fallback_points=REF_POINTS,
        )

        orig_x = binding.dx if mode in (MODE_RELTO, MODE_RELATIVE) else binding.x
        orig_y = binding.dy if mode in (MODE_RELTO, MODE_RELATIVE) else binding.y
        x_edit.setText(format_number(binding.factor_x if binding.var_x else orig_x))
        y_edit.setText(format_number(
            binding.factor_y if binding.var_y else y_scene_to_user(orig_y)))
        if binding.var_x:
            var_x_combo.setProperty("_saved_val_text", format_number(orig_x))
        if binding.var_y:
            var_y_combo.setProperty("_saved_val_text", format_number(y_scene_to_user(orig_y)))

        mode_combo.currentIndexChanged.connect(
            lambda _i, r=row: self._on_mode_changed(r))
        ref_combo.currentIndexChanged.connect(
            lambda _i, r=row: self._on_relto_ref_changed(r))
        obj_combo.currentIndexChanged.connect(
            lambda _i, r=row: self._on_target_object_changed(r))
        target_pt_combo.currentIndexChanged.connect(
            lambda _i, r=row: self._on_target_point_changed(r))
        btn_snap.clicked.connect(
            lambda _checked=False, r=row: self._on_snap_zero_clicked(r))
        var_x_combo.currentIndexChanged.connect(
            lambda _i, r=row, cb=var_x_combo, ed=x_edit: (
                self._on_var_changed(cb, ed), self._on_row_edited(r)))
        var_y_combo.currentIndexChanged.connect(
            lambda _i, r=row, cb=var_y_combo, ed=y_edit: (
                self._on_var_changed(cb, ed), self._on_row_edited(r)))
        x_edit.textChanged.connect(lambda _t, r=row: self._on_row_edited(r))
        y_edit.textChanged.connect(lambda _t, r=row: self._on_row_edited(r))

        rel_obj_w = (rel_obj_box,)
        rel_pt_w = (lbl_tgt_pt, rel_pt_box)
        self._rows.append((point, mode_combo, ref_combo, x_edit, y_edit))
        self._var_rows.append((var_x_combo, var_y_combo))
        self._target_rows.append((
            obj_combo, target_pt_combo, btn_snap, rel_obj_w, rel_pt_w, relto_ref_box, lbl_x, lbl_y
        ))
        self._saved_nums.append((orig_x, orig_y))
        self._row_scene_points.append(
            (float(cur_scene_pt[0]), float(cur_scene_pt[1]))
            if cur_scene_pt is not None else (float(binding.x), float(binding.y))
        )
        self._user_snapped_zero.append(False)
        self._sync_row_enabled(row)
        self._refresh_summary_row(row)

    def _current_vertex_scene_pos(self, row: int) -> Tuple[float, float]:
        if 0 <= row < len(self._row_scene_points):
            return self._row_scene_points[row]
        base = self._base_scene_points()
        if 0 <= row < len(base):
            return base[row]
        return (0.0, 0.0)

    def _set_row_numeric_values(self, row: int, sx: float, sy_scene: float):
        """Ghi nhanh toạ độ/khoảng lệch (sx, sy_scene) vào ô Fixed number của đỉnh `row` mà không phát preview kép."""
        _pt, _mc, _rc, x_edit, y_edit = self._rows[row]
        var_x_cb, var_y_cb = self._var_rows[row]
        self._saved_nums[row] = (float(sx), float(sy_scene))
        ux_txt = format_number(sx)
        uy_txt = format_number(y_scene_to_user(sy_scene))
        if var_x_cb.currentData():
            var_x_cb.setProperty("_saved_val_text", ux_txt)
        else:
            x_edit.blockSignals(True)
            x_edit.setText(ux_txt)
            x_edit.blockSignals(False)
        if var_y_cb.currentData():
            var_y_cb.setProperty("_saved_val_text", uy_txt)
        else:
            y_edit.blockSignals(True)
            y_edit.setText(uy_txt)
            y_edit.blockSignals(False)

    def _fill_relto_offset_from_current(self, row: int):
        """Tính (dx, dy) = P_this - P_ref từ vị trí hiện tại để chuyển Rel-to/Reference không làm nhảy hình."""
        _pt, _mc, ref_combo, _xe, _ye = self._rows[row]
        ref_p = str(ref_combo.currentData() or "").strip().upper()
        ref_idx = next((idx for idx, r in enumerate(self._rows) if r[0].upper() == ref_p), -1)
        if ref_idx < 0 or ref_idx == row:
            return
        cur_pt = self._current_vertex_scene_pos(row)
        ref_pt = self._current_vertex_scene_pos(ref_idx)
        self._set_row_numeric_values(row, cur_pt[0] - ref_pt[0], cur_pt[1] - ref_pt[1])

    def _fill_relative_offset_from_current(self, row: int):
        """Tính (dx, dy) = P_this - Target.Point từ vị trí hiện tại để chọn vật/điểm đích không làm nhảy đỉnh."""
        obj_combo, target_pt_combo, _btn_snap, _w1, _w2, _w3, _lx, _ly = self._target_rows[row]
        target = str(obj_combo.currentData() or "").strip()
        if not target:
            self._set_row_numeric_values(row, 0.0, 0.0)
            return
        ref_p = str(target_pt_combo.currentData() or "P1").strip() or "P1"
        tgt_pt = self._lookup(target, ref_p)
        if tgt_pt is None:
            return
        cur_pt = self._current_vertex_scene_pos(row)
        self._set_row_numeric_values(row, cur_pt[0] - tgt_pt[0], cur_pt[1] - tgt_pt[1])

    def _on_mode_changed(self, row: int):
        if getattr(self, "_loading", False):
            self._sync_row_enabled(row)
            return
        _pt, mode_combo, _rc, _xe, _ye = self._rows[row]
        mode = mode_combo.currentData() or MODE_ABSOLUTE
        self._user_snapped_zero[row] = False
        cur_pt = self._current_vertex_scene_pos(row)
        if mode in (MODE_ABSOLUTE, MODE_FIXED):
            self._set_row_numeric_values(row, cur_pt[0], cur_pt[1])
        elif mode == MODE_RELTO:
            self._fill_relto_offset_from_current(row)
        elif mode == MODE_RELATIVE:
            self._fill_relative_offset_from_current(row)
        self._sync_row_enabled(row)
        self._sync_detail_stack_policies()
        self._refresh_summary_row(row)
        self._on_live_preview_trigger()

    def _on_relto_ref_changed(self, row: int):
        if not getattr(self, "_loading", False):
            mode = self._rows[row][1].currentData()
            if mode == MODE_RELTO:
                self._fill_relto_offset_from_current(row)
        self._refresh_summary_row(row)
        self._on_live_preview_trigger()

    def _on_target_object_changed(self, row: int):
        obj_combo, target_pt_combo, _btn_snap, _w1, _w2, _w3, _lx, _ly = self._target_rows[row]
        target = str(obj_combo.currentData() or "").strip()
        if not target:
            self._user_snapped_zero[row] = False
        populate_ref_point_combo(
            target_pt_combo, self._owner_widget(), target, fallback_points=REF_POINTS
        )
        if not getattr(self, "_loading", False):
            mode = self._rows[row][1].currentData()
            if mode == MODE_RELATIVE and not self._user_snapped_zero[row]:
                self._fill_relative_offset_from_current(row)
        self._sync_row_enabled(row)
        self._refresh_summary_row(row)
        self._on_live_preview_trigger()

    def _on_target_point_changed(self, row: int):
        if not getattr(self, "_loading", False):
            mode = self._rows[row][1].currentData()
            if mode == MODE_RELATIVE and not self._user_snapped_zero[row]:
                self._fill_relative_offset_from_current(row)
        self._refresh_summary_row(row)
        self._on_live_preview_trigger()

    def _on_snap_zero_clicked(self, row: int):
        self._user_snapped_zero[row] = True
        var_x_cb, var_y_cb = self._var_rows[row]
        for cb in (var_x_cb, var_y_cb):
            cb.blockSignals(True)
            cb.setCurrentIndex(0)
            cb.setProperty("_was_var", False)
            cb.blockSignals(False)
        self._set_row_numeric_values(row, 0.0, 0.0)
        self._sync_row_enabled(row)
        self._refresh_summary_row(row)
        self._on_live_preview_trigger()

    def _on_row_edited(self, row: int, sync_enabled: bool = False):
        if sync_enabled:
            self._sync_row_enabled(row)
        self._refresh_summary_row(row)
        self._on_live_preview_trigger()

    def _on_live_preview_trigger(self, *_args):
        if getattr(self, "_loading", False) or not getattr(self, "_loaded_once", False):
            return
        self.preview_live()

    def _read_widget_scene_points(self) -> List[Tuple[float, float]]:
        """Đọc trực tiếp toạ độ Scene hiện tại của các đỉnh trên widget (trước khi preview dời)."""
        if self.widget is not None and hasattr(self.widget, "_raw_points"):
            pts = self.widget._raw_points()
            if pts:
                return [(float(self.widget.mapToScene(p).x()), float(self.widget.mapToScene(p).y()))
                        for p in pts]
        if self.model is not None and self.geometry is not None:
            out = []
            for p in self._points():
                pt = self.geometry.read_point(self.model, p)
                if pt is not None:
                    out.append((float(pt[0]), float(pt[1])))
            if out:
                return out
        return [(float(x), float(y)) for x, y in self._saved_nums]

    def _base_scene_points(self) -> List[Tuple[float, float]]:
        """Ảnh chụp toạ độ Scene bất biến cho live preview & đổi số đỉnh (không bị lệch bởi tab Location)."""
        if self._pending_scene_points is not None:
            return list(self._pending_scene_points)
        if self._initial_scene_points:
            return list(self._initial_scene_points)
        return self._read_widget_scene_points()

    def _current_scene_points(self) -> List[Tuple[float, float]]:
        """Lấy tọa độ scene hiện tại của tất cả các đỉnh (ưu tiên ảnh chụp chuẩn thay vì trạng thái preview tạm)."""
        return self._base_scene_points()

    def restore_location_preview_base(self):
        """Khôi phục hình dạng cơ sở (đỉnh & khung bao gốc, hoặc _pending_scene_points nếu đã đổi số đỉnh)
        trước khi áp live preview chế độ Location (Formula), tránh sót biến dạng từ tab Points."""
        if self.widget is None or self.model is None:
            return
        if self._pending_scene_points is not None:
            if hasattr(self.widget, "preview_polygon_scene_points"):
                self.widget.preview_polygon_scene_points(
                    self._pending_scene_points,
                    closed=self.chk_closed.isChecked(),
                )
            return
        prev_no_write = getattr(self.widget, "_preview_no_model_write", False)
        prev_ign = getattr(self.widget, "_ignore_position_change", False)
        prev_scale = getattr(self.widget, "_scaling_points", False)
        self.widget._preview_no_model_write = True
        self.widget._ignore_position_change = True
        self.widget._scaling_points = True
        try:
            self.widget._preview_points = None
            self.widget._preview_is_closed = bool(self.chk_closed.isChecked())
            w0 = float(self.model.get("width", self.widget._rect.width()))
            h0 = float(self.model.get("height", self.widget._rect.height()))
            self.widget.setRect(QRectF(-w0 / 2.0, -h0 / 2.0, w0, h0), update_pivot=False)
            if self.model.contains("x") and self.model.contains("y"):
                self.widget.setPos(self.widget.pos_from_model_xy(
                    float(self.model.get("x")), float(self.model.get("y"))
                ))
        finally:
            self.widget._scaling_points = prev_scale
            self.widget._ignore_position_change = prev_ign
            self.widget._preview_no_model_write = prev_no_write
        if hasattr(self.widget, "_layout_handles"):
            self.widget._layout_handles()
        self.widget.prepareGeometryChange()
        self.widget.update()

    def _refresh_picker(self, coords: Optional[dict] = None):
        points = self._points()
        if coords:
            pts = [coords[p] for p in points if p in coords]
        else:
            pts = self._current_scene_points()
        self.vertex_picker.set_state(
            pts,
            selected_index=self._selected_index,
            closed=self.chk_closed.isChecked(),
        )

    def change_vertex_count(self, new_count: int, preview: bool = True) -> bool:
        """Đổi số đỉnh đa giác mà không phá hình (giống PolygonWidget.set_vertex_count).
        Giữ model sạch cho tới khi bấm OK; Cancel khôi phục nguyên vẹn."""
        new_count = int(new_count)
        if new_count < POLYGON_MIN_POINTS or new_count > POLYGON_MAX_POINTS:
            return False
        cur_pts = self._base_scene_points()
        cur_count = len(cur_pts)
        if cur_count == 0 or new_count == cur_count:
            return True

        closed = self.chk_closed.isChecked()
        if new_count > cur_count:
            resized = pg.add_vertices_to_count(cur_pts, new_count, closed=closed)
        else:
            resized, ok = pg.reduce_to_count(
                cur_pts, new_count, closed=closed, tolerance=POLYGON_COLLINEAR_TOL
            )
            if not ok:
                return False

        # Lưu lại cấu hình binding đang có của các đỉnh còn lại
        old_bindings = {self._rows[i][0]: self._binding_from_row(i) for i in range(len(self._rows))}

        new_names = tuple(f"P{i + 1}" for i in range(new_count))
        extra = [v for b in old_bindings.values() for v in (b.var_x, b.var_y) if v]
        available_vars = self._available_variables(extra_vars=extra)
        target_names = collect_target_object_names(self._owner_widget())

        self._loading = True
        try:
            self._pending_scene_points = [(float(x), float(y)) for x, y in resized]
            self._vertex_count_changed = True
            self._clear_detail_stack()
            self.table.setRowCount(new_count)
            self._rows = []
            self._var_rows = []
            self._target_rows = []
            self._saved_nums = []
            self._row_scene_points = []
            self._user_snapped_zero = []
            for i, (pt_name, (sx, sy)) in enumerate(zip(new_names, self._pending_scene_points)):
                others = [p for p in new_names if p != pt_name]
                b = old_bindings.get(pt_name)
                if b is None:
                    b = PointBinding(mode=MODE_ABSOLUTE, x=sx, y=sy)
                elif b.mode == MODE_RELTO and b.ref_point not in others:
                    b = PointBinding(mode=MODE_ABSOLUTE, x=sx, y=sy)
                else:
                    # Cập nhật tọa độ tĩnh mới cho đỉnh đã dịch chuyển chỉ số sau khi chèn/bớt
                    if b.mode == MODE_ABSOLUTE:
                        b = PointBinding(
                            mode=b.mode,
                            x=sx if not b.var_x else b.x,
                            y=sy if not b.var_y else b.y,
                            var_x=b.var_x, var_y=b.var_y,
                            factor_x=b.factor_x, factor_y=b.factor_y,
                        )
                self._make_row(
                    i, pt_name, others, b, available_vars,
                    target_names=target_names, cur_scene_pt=(sx, sy),
                )
            self._select_vertex(min(self._selected_index, new_count - 1))
        finally:
            self._loading = False

        if preview:
            self.preview_live()
        else:
            self._refresh_picker()
        return True

    def preview_live(self):
        """Xem trước SỐNG hình học các đỉnh Polygon trên Canvas và sơ đồ mini mà KHÔNG ghi model."""
        if self.model is None or self.geometry is None or self.widget is None:
            self._refresh_picker()
            return
        if not hasattr(self.widget, "preview_points_visual"):
            self._refresh_picker()
            return
        points = self._points()
        if not points:
            return
        from model.widget_model import WidgetModel
        tmp = WidgetModel(getattr(self.model, "name", ""))
        tmp.data = dict(self.model.data)
        base_pts = self._base_scene_points()
        if self._pending_scene_points is not None:
            tmp.put(ATTR_POINTS_COUNT, len(self._pending_scene_points))
        self._write_rows_to_model(tmp)
        ro_geom = _ReadOnlyPolyGeometry(base_pts) if base_pts else self.geometry
        try:
            visiting = set()
            coords = {
                p: resolve_point_live(
                    tmp, p, self._lookup, visiting, ro_geom,
                    eval_var=self._eval_var_design,
                )
                for p in points
            }
        except Exception:
            self._refresh_picker()
            return
        if len(coords) == len(points):
            self._row_scene_points = [coords[p] for p in points]
        self._refresh_picker(coords)
        if hasattr(self.widget, "preview_polygon_scene_points"):
            pts_list = [coords[p] for p in points if p in coords and coords[p] is not None]
            if pts_list:
                self.widget.preview_polygon_scene_points(
                    pts_list, closed=self.chk_closed.isChecked()
                )
                if self.widget.scene():
                    self.widget.scene().update()
        else:
            self.widget.preview_points_visual(coords)

    def _binding_from_row(self, row: int) -> PointBinding:
        _, mode_combo, ref_combo, x_edit, y_edit = self._rows[row]
        var_x_cb, var_y_cb = self._var_rows[row]
        obj_combo, target_pt_combo, _btn_snap, _w1, _w2, _w3, _lx, _ly = self._target_rows[row]
        orig_x, orig_y = self._saved_nums[row]
        mode = mode_combo.currentData() or MODE_ABSOLUTE
        vx = str(var_x_cb.currentData() or "").strip()
        vy = str(var_y_cb.currentData() or "").strip()
        if mode == MODE_FIXED:
            return PointBinding(mode=MODE_FIXED)
        if mode == MODE_RELATIVE:
            return PointBinding(
                mode=MODE_RELATIVE,
                target=str(obj_combo.currentData() or "").strip(),
                ref_point=str(target_pt_combo.currentData() or "P1").strip() or "P1",
                dx=orig_x if vx else self._num(x_edit, 0.0),
                dy=orig_y if vy else y_user_to_scene(self._num(y_edit, 0.0)),
                var_x=vx, var_y=vy,
                factor_x=self._num(x_edit, 1.0) if vx else 1.0,
                factor_y=self._num(y_edit, 1.0) if vy else 1.0,
            )
        if mode == MODE_RELTO:
            return PointBinding(
                mode=MODE_RELTO,
                ref_point=str(ref_combo.currentData() or ""),
                dx=orig_x if vx else self._num(x_edit, 0.0),
                dy=orig_y if vy else y_user_to_scene(self._num(y_edit, 0.0)),
                var_x=vx, var_y=vy,
                factor_x=self._num(x_edit, 1.0) if vx else 1.0,
                factor_y=self._num(y_edit, 1.0) if vy else 1.0,
            )
        return PointBinding(
            mode=MODE_ABSOLUTE,
            x=orig_x if vx else self._num(x_edit, 0.0),
            y=orig_y if vy else y_user_to_scene(self._num(y_edit, 0.0)),
            var_x=vx, var_y=vy,
            factor_x=self._num(x_edit, 1.0) if vx else 1.0,
            factor_y=self._num(y_edit, 1.0) if vy else 1.0,
        )

    def _write_rows_to_model(self, target_model):
        for i, row_data in enumerate(self._rows):
            write_binding(target_model, row_data[0], self._binding_from_row(i))

    def _sync_row_enabled(self, row: int):
        _, mode_combo, ref_combo, x_edit, y_edit = self._rows[row]
        var_x_combo, var_y_combo = self._var_rows[row]
        obj_combo, target_pt_combo, btn_snap, rel_obj_w, rel_pt_w, relto_ref_box, lbl_x, lbl_y = (
            self._target_rows[row]
        )
        mode = mode_combo.currentData()
        is_rel = (mode == MODE_RELATIVE)
        is_relto = (mode == MODE_RELTO)
        has_target = bool(str(obj_combo.currentData() or "").strip())

        for w in rel_obj_w:
            w.setVisible(is_rel)
        for w in rel_pt_w:
            w.setVisible(is_rel)
        relto_ref_box.setVisible(is_relto)

        obj_combo.setEnabled(is_rel)
        target_pt_combo.setEnabled(is_rel and has_target)
        btn_snap.setEnabled(is_rel and has_target)
        ref_combo.setEnabled(is_relto)

        active = mode in (MODE_ABSOLUTE, MODE_RELTO) or (is_rel and has_target)
        var_x_combo.setEnabled(active)
        var_y_combo.setEnabled(active)
        x_edit.setEnabled(active)
        y_edit.setEnabled(active)
        x_edit.setReadOnly(not bool(var_x_combo.currentData()))
        y_edit.setReadOnly(not bool(var_y_combo.currentData()))

        if mode in (MODE_RELATIVE, MODE_RELTO):
            lbl_x.setText(tr("dialog.point_lbl_dx", "dx:"))
            lbl_y.setText(tr("dialog.point_lbl_dy", "dy:"))
        else:
            lbl_x.setText("X:")
            lbl_y.setText("Y:")

    # ------------------------------------------------------------------
    def load_properties(self, model):
        self._loading = True
        try:
            self.model = model
            self._vertex_count_changed = False
            self._pending_scene_points = None
            self._rows = []
            self._var_rows = []
            self._target_rows = []
            self._saved_nums = []
            self._row_scene_points = []
            self._user_snapped_zero = []
            points = tuple(getattr(self.widget, "point_names", ()) or ())
            if (not points or (self.widget is not None and len(points) != self.widget._point_count())) and self.widget is not None:
                self.widget.point_names = tuple(
                    f"P{i + 1}" for i in range(self.widget._point_count()))
                points = self.widget.point_names
            self._initial_scene_points = self._read_widget_scene_points()

            bindings = [read_binding(model, p, self.geometry) for p in points]
            extra = [v for b in bindings for v in (b.var_x, b.var_y) if v]
            available_vars = self._available_variables(extra_vars=extra)
            target_names = collect_target_object_names(self._owner_widget())

            self._clear_detail_stack()
            self.table.setRowCount(len(points))
            for i, (point, binding) in enumerate(zip(points, bindings)):
                others = [p for p in points if p != point]
                scene_pt = (self._initial_scene_points[i]
                            if i < len(self._initial_scene_points) else None)
                self._make_row(
                    i, point, others, binding, available_vars,
                    target_names=target_names, cur_scene_pt=scene_pt,
                )
            self._loaded_closed = bool(model.get_int(ATTR_IS_CLOSED, 1))
            self.chk_closed.setChecked(self._loaded_closed)
            if points:
                self._select_vertex(min(self._selected_index, len(points) - 1))
            self._refresh_picker()
            # Lưu ảnh chụp bảng lúc nạp để dirty-check (tránh ghi đè Geometry khi
            # người dùng không sửa tab Points).
            self._loaded_snapshot = self._ui_snapshot()
            self._loaded_once = True
        finally:
            self._loading = False

    def _ui_snapshot(self):
        return tuple(
            (point, mode_combo.currentData(), ref_combo.currentData(),
             tgt_row[0].currentData(), tgt_row[1].currentData(),
             var_x_cb.currentData(), x_edit.text().strip(),
             var_y_cb.currentData(), y_edit.text().strip())
            for (point, mode_combo, ref_combo, x_edit, y_edit), (var_x_cb, var_y_cb), tgt_row
            in zip(self._rows, self._var_rows, self._target_rows)
        )

    def is_dirty(self) -> bool:
        if self._vertex_count_changed:
            return True
        snap = getattr(self, "_loaded_snapshot", None)
        if snap is None:
            return True
        return snap != self._ui_snapshot()

    def save_shape_options(self, model):
        """Lưu các thuộc tính hình dạng dùng chung ở mọi chế độ (Closed polygon & số đỉnh)."""
        closed = self.chk_closed.isChecked()
        if closed != getattr(self, "_loaded_closed", True) or model.contains(ATTR_IS_CLOSED):
            model.put(ATTR_IS_CLOSED, 1 if closed else 0)
        if self._vertex_count_changed and self._pending_scene_points is not None:
            new_n = len(self._pending_scene_points)
            old_n = int(model.get(ATTR_POINTS_COUNT, 0) or 0)
            model.put(ATTR_POINTS_COUNT, new_n)
            for k in range(new_n, old_n):
                model.remove(f"p{k:02d}")
            if self.widget is not None:
                self.widget.point_names = tuple(f"P{i + 1}" for i in range(new_n))
            if self.geometry is not None:
                self.geometry.apply(model, self._pending_scene_points)

    def save_properties(self, model, force: bool = False):
        self.save_shape_options(model)
        points = self._points()
        if not force and not self.is_dirty():
            if self.widget is not None:
                if hasattr(self.widget, "_preview_points"):
                    self.widget._preview_points = None
                if hasattr(self.widget, "_preview_is_closed"):
                    self.widget._preview_is_closed = None
            base_pts = self._base_scene_points()
            ro_geom = _ReadOnlyPolyGeometry(base_pts) if base_pts else self.geometry
            if ro_geom is not None:
                for p in points:
                    if model.contains(point_attr(p, "x")) or model.contains(point_attr(p, "y")):
                        b = read_binding(model, p, ro_geom)
                        if (b.mode == MODE_ABSOLUTE and not b.polar
                                and not b.displace and not b.has_variable):
                            cur = ro_geom.read_point(model, p)
                            if cur is not None:
                                model.put(point_attr(p, "x"), _clean(cur[0]))
                                model.put(point_attr(p, "y"), _clean(cur[1]))
            return

        from util.constants import ATTR_POS_SOURCE, POS_SOURCE_POINTS
        model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
        self._write_rows_to_model(model)

        if self.geometry is not None and points:
            if self.widget is not None:
                if hasattr(self.widget, "_preview_points"):
                    self.widget._preview_points = None
                if hasattr(self.widget, "_preview_is_closed"):
                    self.widget._preview_is_closed = None
            base_pts = self._base_scene_points()
            ro_geom = _ReadOnlyPolyGeometry(base_pts) if base_pts else self.geometry
            visiting = set()
            coords = {
                p: resolve_point_live(
                    model, p, self._lookup, visiting, ro_geom,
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
        for idx, (point, mode_combo, ref_combo, x_edit, y_edit) in enumerate(self._rows):
            mode = mode_combo.currentData()
            if mode == MODE_FIXED:
                continue
            for ed in (x_edit, y_edit):
                if not self._is_number(ed.text()):
                    self._select_vertex(idx)
                    return False, ed, tr(
                        "dialog.point_invalid_number",
                        "Enter a valid number.")
            if mode == MODE_RELTO:
                ref = str(ref_combo.currentData() or "")
                if not ref or ref == point or ref not in self_points:
                    self._select_vertex(idx)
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

        # Chặn vòng tham chiếu chéo đối tượng qua Relative target hoặc <Obj>.prop trong X/Y.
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
        for idx, ((point, mode_combo, _ref_c, _xe, _ye), (vxc, vyc)) in enumerate(
            zip(self._rows, self._var_rows)
        ):
            mode = mode_combo.currentData()
            if mode == MODE_FIXED:
                continue
            if mode == MODE_RELATIVE and idx < len(self._target_rows):
                tgt = str(self._target_rows[idx][0].currentData() or "").strip().lower()
                if tgt:
                    my_refs.add(tgt)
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
            graph[nm] = collect_widget_outgoing_refs(wm, it)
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
