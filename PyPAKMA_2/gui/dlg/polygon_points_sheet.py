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
    QVBoxLayout,
    QWidget,
)

from gui.dlg.point_binding_sheet import (
    add_combo_section_header,
    collect_anim_ref_entries,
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
    MODE_FIXED,
    MODE_RELTO,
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
    (MODE_RELTO, "dialog.point_mode_relto", "Rel-to"),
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
        return r.adjusted(24.0, 19.0, -24.0, -30.0)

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
        self._saved_nums = [] # [(orig_x_scene, orig_y_scene)]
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

    def _select_vertex(self, index: int):
        if not self._rows:
            return
        idx = max(0, min(len(self._rows) - 1, int(index)))
        self._selected_index = idx
        pt_name = self._rows[idx][0]
        if idx < self._detail_stack.count():
            self._detail_stack.setCurrentIndex(idx)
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
        mode = mode_combo.currentData() or MODE_ABSOLUTE
        mode_txt = mode_combo.currentText()

        if mode == MODE_FIXED:
            orig_x, orig_y = self._saved_nums[row]
            summary = f"({format_number(orig_x)}, {format_number(y_scene_to_user(orig_y))})"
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

    def _make_row(self, row: int, point: str, others, binding, available_vars):
        page = QWidget(self._detail_stack)
        grid = QGridLayout(page)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(6)

        # Hàng 0: Mode + Reference vertex
        lbl_mode = QLabel(f"{tr('dialog.point_col_mode', 'Mode')}:", page)
        mode_combo = QComboBox(page)
        mode_combo.setMinimumWidth(90)
        for mode, key, default in _MODES:
            mode_combo.addItem(tr(key, default), mode)

        lbl_ref = QLabel(tr("sheets.polygon_ref_vertex", "Reference:"), page)
        ref_combo = QComboBox(page)
        ref_combo.setMinimumWidth(68)
        for p in others:
            ref_combo.addItem(p, p)

        row_mode = QHBoxLayout()
        row_mode.setContentsMargins(0, 0, 0, 0)
        row_mode.setSpacing(6)
        row_mode.addWidget(mode_combo, 1)
        row_mode.addSpacing(6)
        row_mode.addWidget(lbl_ref)
        row_mode.addWidget(ref_combo, 1)

        grid.addWidget(lbl_mode, 0, 0)
        grid.addLayout(row_mode, 0, 1, 1, 2)

        # Hàng 1: X variable + X / Factor
        lbl_x = QLabel("X:", page)
        var_x_combo = self._build_var_combo(available_vars, binding.var_x, page)
        var_x_combo.setMinimumWidth(140)
        x_edit = QLineEdit(page)
        x_edit.setFixedWidth(96)
        grid.addWidget(lbl_x, 1, 0)
        grid.addWidget(var_x_combo, 1, 1)
        grid.addWidget(x_edit, 1, 2)

        # Hàng 2: Y variable + Y / Factor
        lbl_y = QLabel("Y:", page)
        var_y_combo = self._build_var_combo(available_vars, binding.var_y, page)
        var_y_combo.setMinimumWidth(140)
        y_edit = QLineEdit(page)
        y_edit.setFixedWidth(96)
        grid.addWidget(lbl_y, 2, 0)
        grid.addWidget(var_y_combo, 2, 1)
        grid.addWidget(y_edit, 2, 2)
        grid.setColumnStretch(1, 1)

        self._detail_stack.addWidget(page)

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
            lambda _i, r=row: self._on_row_edited(r, sync_enabled=True))
        ref_combo.currentIndexChanged.connect(
            lambda _i, r=row: self._on_row_edited(r))
        var_x_combo.currentIndexChanged.connect(
            lambda _i, r=row, cb=var_x_combo, ed=x_edit: (
                self._on_var_changed(cb, ed), self._on_row_edited(r)))
        var_y_combo.currentIndexChanged.connect(
            lambda _i, r=row, cb=var_y_combo, ed=y_edit: (
                self._on_var_changed(cb, ed), self._on_row_edited(r)))
        x_edit.textChanged.connect(lambda _t, r=row: self._on_row_edited(r))
        y_edit.textChanged.connect(lambda _t, r=row: self._on_row_edited(r))

        self._rows.append((point, mode_combo, ref_combo, x_edit, y_edit))
        self._var_rows.append((var_x_combo, var_y_combo))
        self._saved_nums.append((orig_x, orig_y))
        self._sync_row_enabled(row)
        self._refresh_summary_row(row)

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
        old_bindings = {}
        for i, (point, mode_combo, ref_combo, x_edit, y_edit) in enumerate(self._rows):
            var_x_cb, var_y_cb = self._var_rows[i]
            orig_x, orig_y = self._saved_nums[i]
            mode = mode_combo.currentData() or MODE_ABSOLUTE
            vx = str(var_x_cb.currentData() or "").strip()
            vy = str(var_y_cb.currentData() or "").strip()
            if mode == MODE_FIXED:
                old_bindings[point] = PointBinding(mode=MODE_FIXED, x=orig_x, y=orig_y)
            elif mode == MODE_RELTO:
                old_bindings[point] = PointBinding(
                    mode=MODE_RELTO,
                    ref_point=str(ref_combo.currentData() or ""),
                    dx=orig_x if vx else self._num(x_edit, 0.0),
                    dy=orig_y if vy else y_user_to_scene(self._num(y_edit, 0.0)),
                    var_x=vx, var_y=vy,
                    factor_x=self._num(x_edit, 1.0) if vx else 1.0,
                    factor_y=self._num(y_edit, 1.0) if vy else 1.0,
                )
            else:
                old_bindings[point] = PointBinding(
                    mode=MODE_ABSOLUTE,
                    x=orig_x if vx else self._num(x_edit, 0.0),
                    y=orig_y if vy else y_user_to_scene(self._num(y_edit, 0.0)),
                    var_x=vx, var_y=vy,
                    factor_x=self._num(x_edit, 1.0) if vx else 1.0,
                    factor_y=self._num(y_edit, 1.0) if vy else 1.0,
                )

        new_names = tuple(f"P{i + 1}" for i in range(new_count))
        extra = [v for b in old_bindings.values() for v in (b.var_x, b.var_y) if v]
        available_vars = self._available_variables(extra_vars=extra)

        self._loading = True
        try:
            self._pending_scene_points = [(float(x), float(y)) for x, y in resized]
            self._vertex_count_changed = True
            self._clear_detail_stack()
            self.table.setRowCount(new_count)
            self._rows = []
            self._var_rows = []
            self._saved_nums = []
            for i, (pt_name, (sx, sy)) in enumerate(zip(new_names, self._pending_scene_points)):
                others = [p for p in new_names if p != pt_name]
                b = old_bindings.get(pt_name)
                if b is None:
                    b = PointBinding(mode=MODE_ABSOLUTE, x=sx, y=sy)
                elif b.mode == MODE_RELTO and b.ref_point not in others:
                    b = PointBinding(mode=MODE_ABSOLUTE, x=sx, y=sy)
                else:
                    # Cập nhật tọa độ tĩnh mới cho đỉnh đã dịch chuyển chỉ số sau khi chèn/bớt
                    if b.mode == MODE_ABSOLUTE and not b.var_x:
                        b = PointBinding(
                            mode=b.mode, x=sx, y=sy if not b.var_y else b.y,
                            var_x=b.var_x, var_y=b.var_y,
                            factor_x=b.factor_x, factor_y=b.factor_y,
                        )
                self._make_row(i, pt_name, others, b, available_vars)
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
            self._vertex_count_changed = False
            self._pending_scene_points = None
            self._rows = []
            self._var_rows = []
            self._saved_nums = []
            points = tuple(getattr(self.widget, "point_names", ()) or ())
            if (not points or (self.widget is not None and len(points) != self.widget._point_count())) and self.widget is not None:
                self.widget.point_names = tuple(
                    f"P{i + 1}" for i in range(self.widget._point_count()))
                points = self.widget.point_names
            self._initial_scene_points = self._read_widget_scene_points()

            bindings = [read_binding(model, p, self.geometry) for p in points]
            extra = [v for b in bindings for v in (b.var_x, b.var_y) if v]
            available_vars = self._available_variables(extra_vars=extra)

            self._clear_detail_stack()
            self.table.setRowCount(len(points))
            for i, (point, binding) in enumerate(zip(points, bindings)):
                others = [p for p in points if p != point]
                self._make_row(i, point, others, binding, available_vars)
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
             var_x_cb.currentData(), x_edit.text().strip(),
             var_y_cb.currentData(), y_edit.text().strip())
            for (point, mode_combo, ref_combo, x_edit, y_edit), (var_x_cb, var_y_cb)
            in zip(self._rows, self._var_rows)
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
