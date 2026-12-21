# -*- coding: utf-8 -*-
"""Sơ đồ đa giác tương tác dùng chung (chọn đỉnh P1..PN hoặc điểm neo Center) kèm cửa sổ Phóng to (Zoom/Pan).

Dùng cho cả:
- Trang Points (P1..PN) của Polygon (`PolygonPointsSheet`)
- Trang Location (Formula) -> Whole shape (chọn điểm neo Anchor: Center hoặc P1..PN)
- Trang Location (Formula) -> Vertices (P1..PN)
"""
import math
from typing import List, Optional, Sequence, Tuple

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QIcon, QPainter, QPen, QPixmap, QPolygonF
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
)

from util.constants import (
    COLOR_POLY_CENTER_FILL,
    COLOR_POLY_CENTER_HALO,
    COLOR_POLY_CENTER_SELECTED,
    COLOR_POLY_LABEL_PILL_BG,
    COLOR_POLY_LABEL_PILL_BORDER,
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
    POLY_ZOOM_DIALOG_HEIGHT,
    POLY_ZOOM_DIALOG_WIDTH,
)
from util.coord_convention import y_scene_to_user
from util.i18n import tr
from util.math_util import format_number


def _build_zoom_expand_icon() -> QIcon:
    """Tạo icon kính lúp có dấu `+` rõ nét (render 2x HiDPI) cho nút phóng to sơ đồ."""
    pm = QPixmap(32, 32)
    pm.setDevicePixelRatio(2.0)
    pm.fill(Qt.GlobalColor.transparent)

    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    lens_fill = QColor(COLOR_POLY_PICKER_FILL)
    lens_fill.setAlpha(220)
    p.setBrush(QBrush(lens_fill))
    p.setPen(QPen(QColor(COLOR_POLY_PICKER_SELECTED), 1.6))
    p.drawEllipse(QPointF(6.5, 6.5), 4.7, 4.7)

    # Dấu + phóng to ở tâm thấu kính
    plus_pen = QPen(QColor(COLOR_POLY_PICKER_LABEL_SEL), 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    p.setPen(plus_pen)
    p.drawLine(QPointF(4.4, 6.5), QPointF(8.6, 6.5))
    p.drawLine(QPointF(6.5, 4.4), QPointF(6.5, 8.6))

    # Tay cầm kính lúp rõ hướng chéo xuống phải
    handle_pen = QPen(QColor(COLOR_POLY_PICKER_LABEL), 2.3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    p.setPen(handle_pen)
    p.drawLine(QPointF(10.1, 10.1), QPointF(14.2, 14.2))
    p.end()

    return QIcon(pm)


def _normalize_anchor_key(anchor: str) -> str:
    s = (anchor or "").strip().lower()
    if s == "center":
        return "center"
    if s.startswith("p") and s[1:].isdigit():
        return f"p{int(s[1:])}"
    return s


def _anchor_display_label(anchor: str) -> str:
    norm = _normalize_anchor_key(anchor)
    if norm == "center":
        return tr("dialog.self_anchor_center", "Center")
    if norm.startswith("p") and norm[1:].isdigit():
        return f"P{int(norm[1:])}"
    return norm or "P1"


def _anchor_coords_tooltip(anchor: str, scene_pt: Optional[Tuple[float, float]]) -> str:
    label = _anchor_display_label(anchor)
    if scene_pt is None:
        return label
    ux = format_number(float(scene_pt[0]))
    uy = format_number(y_scene_to_user(float(scene_pt[1])))
    return f"{label}: ({ux}, {uy})"


class PolygonVertexPicker(QFrame):
    """Sơ đồ đa giác tương tác: hỗ trợ chọn đỉnh P1..PN (và tùy chọn Center), zoom chuột & pan."""

    vertex_selected = pyqtSignal(int)
    anchor_selected = pyqtSignal(str)
    point_hovered = pyqtSignal(str, object)
    point_activated = pyqtSignal(str)
    zoom_changed = pyqtSignal(float)

    _ZOOM_MIN = 1.0
    _ZOOM_MAX = 12.0

    def __init__(
        self,
        parent=None,
        *,
        include_center: bool = False,
        show_expand_button: bool = True,
        show_footer_tip: bool = True,
        show_all_labels: bool = False,
        width: Optional[int] = POLY_PICKER_WIDTH,
        height: Optional[int] = POLY_PICKER_HEIGHT,
        interactive_zoom: bool = True,
    ):
        super().__init__(parent)
        self.setObjectName("polygonVertexPicker")
        if width is not None and height is not None:
            self.setFixedSize(int(width), int(height))
        else:
            self.setMinimumSize(180, 140)
            self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMouseTracking(True)

        self._include_center = bool(include_center)
        self._show_expand_button = bool(show_expand_button)
        self._show_footer_tip = bool(show_footer_tip)
        self._show_all_labels = bool(show_all_labels)
        self._interactive_zoom = bool(interactive_zoom)

        self._points: List[Tuple[float, float]] = []
        self._center_src: Optional[Tuple[float, float]] = None
        self._screen_pts: List[QPointF] = []
        self._screen_center: Optional[QPointF] = None
        self._selected_anchor: str = "center" if include_center else "p1"
        self._selected_index: int = -1 if include_center else 0
        self._hover_anchor: str = ""
        self._hover_index: int = -1
        self._closed: bool = True

        self._zoom: float = 1.0
        self._pan: QPointF = QPointF(0.0, 0.0)
        self._press_pos: Optional[QPointF] = None
        self._pan_start: QPointF = QPointF(0.0, 0.0)
        self._dragging_pan: bool = False
        self._zoom_dialog: Optional["PolygonZoomPickerDialog"] = None

        self.btn_reset = QToolButton(self)
        self.btn_reset.setObjectName("polyPickerToolBtn")
        self.btn_reset.setText("1:1")
        self.btn_reset.setToolTip(tr("sheets.polygon_zoom_reset", "Reset zoom (1:1)"))
        self.btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reset.setFixedSize(28, 24)
        self.btn_reset.hide()
        self.btn_reset.clicked.connect(self.reset_view)

        self.btn_expand = None
        if self._show_expand_button:
            self.btn_expand = QToolButton(self)
            self.btn_expand.setObjectName("polyPickerZoomBtn")
            self.btn_expand.setIcon(_build_zoom_expand_icon())
            self.btn_expand.setIconSize(QSize(16, 16))
            self.btn_expand.setToolTip(tr("sheets.polygon_zoom_open", "Enlarge diagram (zoom & pan)"))
            self.btn_expand.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_expand.setFixedSize(26, 24)
            self.btn_expand.clicked.connect(self.open_zoom_dialog)

        self._layout_corner_buttons()

    # ------------------------------------------------------------------
    def _layout_corner_buttons(self):
        pad = 4
        x_right = self.width() - pad
        if self.btn_expand is not None:
            x_right -= self.btn_expand.width()
            self.btn_expand.move(x_right, pad)
            x_right -= 3
        self.btn_reset.move(x_right - self.btn_reset.width(), pad)
        self.btn_reset.setVisible(self._interactive_zoom and self._show_expand_button and self._zoom > 1.02)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._layout_corner_buttons()
        self._recompute_screen_points()
        self.update()

    # ------------------------------------------------------------------
    def set_state(
        self,
        points: Sequence[Tuple[float, float]],
        selected_index: int = 0,
        closed: bool = True,
        *,
        selected_anchor: Optional[str] = None,
        center_point: Optional[Tuple[float, float]] = None,
    ):
        self._points = [(float(x), float(y)) for x, y in points]
        self._closed = bool(closed)
        if center_point is not None:
            self._center_src = (float(center_point[0]), float(center_point[1]))
        elif self._points:
            xs = [p[0] for p in self._points]
            ys = [p[1] for p in self._points]
            self._center_src = ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
        else:
            self._center_src = None

        if selected_anchor is not None:
            self._apply_selected_anchor_internal(selected_anchor)
        elif self._include_center and self._selected_anchor == "center" and selected_index < 0:
            self._apply_selected_anchor_internal("center")
        else:
            self._apply_selected_index_internal(selected_index)

        self._recompute_screen_points()
        self.update()
        if self._zoom_dialog is not None and self._zoom_dialog.isVisible():
            self._zoom_dialog.sync_from_source()

    def _apply_selected_index_internal(self, index: int):
        if not self._points:
            self._selected_index = -1 if self._include_center else 0
            self._selected_anchor = "center" if self._include_center else "p1"
            return
        idx = max(0, min(len(self._points) - 1, int(index)))
        self._selected_index = idx
        self._selected_anchor = f"p{idx + 1}"

    def _apply_selected_anchor_internal(self, anchor: str):
        norm = _normalize_anchor_key(anchor)
        if norm == "center" and self._include_center:
            self._selected_anchor = "center"
            self._selected_index = -1
            return
        if norm.startswith("p") and norm[1:].isdigit():
            idx = int(norm[1:]) - 1
            if self._points:
                idx = max(0, min(len(self._points) - 1, idx))
            else:
                idx = max(0, idx)
            self._selected_index = idx
            self._selected_anchor = f"p{idx + 1}"
            return
        if self._include_center:
            self._selected_anchor = "center"
            self._selected_index = -1
        else:
            self._apply_selected_index_internal(0)

    def set_selected_index(self, index: int):
        self._apply_selected_index_internal(index)
        self.update()
        if self._zoom_dialog is not None and self._zoom_dialog.isVisible():
            self._zoom_dialog.picker.set_selected_anchor(self._selected_anchor)
            self._zoom_dialog.refresh_readout()

    def set_selected_anchor(self, anchor: str):
        self._apply_selected_anchor_internal(anchor)
        self.update()
        if self._zoom_dialog is not None and self._zoom_dialog.isVisible():
            self._zoom_dialog.picker.set_selected_anchor(self._selected_anchor)
            self._zoom_dialog.refresh_readout()

    def selected_anchor(self) -> str:
        return self._selected_anchor

    def set_closed(self, closed: bool):
        self._closed = bool(closed)
        self.update()
        if self._zoom_dialog is not None and self._zoom_dialog.isVisible():
            self._zoom_dialog.picker.set_closed(closed)

    def reset_view(self):
        self._zoom = 1.0
        self._pan = QPointF(0.0, 0.0)
        self._layout_corner_buttons()
        self._recompute_screen_points()
        self.update()
        self.zoom_changed.emit(self._zoom)

    def set_zoom_factor(self, new_zoom: float, focal: Optional[QPointF] = None):
        if not self._interactive_zoom:
            return
        old_zoom = self._zoom
        clamped = max(self._ZOOM_MIN, min(self._ZOOM_MAX, float(new_zoom)))
        if clamped <= 1.02:
            self.reset_view()
            return
        area = self._draw_area()
        center = area.center()
        if focal is None:
            focal = center
        scale_ratio = clamped / max(old_zoom, 1e-6)
        self._pan = QPointF(
            focal.x() - center.x() - (focal.x() - center.x() - self._pan.x()) * scale_ratio,
            focal.y() - center.y() - (focal.y() - center.y() - self._pan.y()) * scale_ratio,
        )
        self._zoom = clamped
        self._clamp_pan()
        self._layout_corner_buttons()
        self._recompute_screen_points()
        self.update()
        self.zoom_changed.emit(self._zoom)

    def zoom_factor(self) -> float:
        return self._zoom

    def _clamp_pan(self):
        if self._zoom <= 1.0:
            self._pan = QPointF(0.0, 0.0)
            return
        area = self._draw_area()
        max_px = max(20.0, area.width() * 0.55 * (self._zoom - 1.0) + 24.0)
        max_py = max(20.0, area.height() * 0.55 * (self._zoom - 1.0) + 24.0)
        self._pan = QPointF(
            max(-max_px, min(max_px, self._pan.x())),
            max(-max_py, min(max_py, self._pan.y())),
        )

    def _draw_area(self) -> QRectF:
        r = QRectF(self.rect())
        bottom_pad = 30.0 if self._show_footer_tip else 22.0
        right_pad = 32.0 if self._show_expand_button else 22.0
        return r.adjusted(24.0, 22.0, -right_pad, -bottom_pad)

    def _clip_area(self) -> QRectF:
        r = QRectF(self.rect())
        bottom_cut = 18.0 if self._show_footer_tip else 3.0
        return r.adjusted(2.0, 2.0, -2.0, -bottom_cut)

    def _recompute_screen_points(self):
        self._screen_pts = []
        self._screen_center = None
        if not self._points:
            return
        area = self._draw_area()
        xs = [p[0] for p in self._points]
        ys = [p[1] for p in self._points]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        cx_src = (min_x + max_x) / 2.0
        cy_src = (min_y + max_y) / 2.0
        cx_dst = area.center().x()
        cy_dst = area.center().y()

        if (max_x - min_x) < 1e-6 and (max_y - min_y) < 1e-6:
            scale = 1.0
        else:
            span_x = max(1e-6, max_x - min_x)
            span_y = max(1e-6, max_y - min_y)
            scale = min(area.width() / span_x, area.height() / span_y) * self._zoom

        def _map(px: float, py: float) -> QPointF:
            return QPointF(
                cx_dst + (px - cx_src) * scale + self._pan.x(),
                cy_dst + (py - cy_src) * scale + self._pan.y(),
            )

        self._screen_pts = [_map(px, py) for px, py in self._points]
        if self._include_center and self._center_src is not None:
            self._screen_center = _map(self._center_src[0], self._center_src[1])

    def _scene_pt_for_target(self, target: str) -> Optional[Tuple[float, float]]:
        norm = _normalize_anchor_key(target)
        if norm == "center":
            return self._center_src
        if norm.startswith("p") and norm[1:].isdigit():
            idx = int(norm[1:]) - 1
            if 0 <= idx < len(self._points):
                return self._points[idx]
        return None

    def _hit_target(self, pos: QPointF) -> Tuple[str, int]:
        """Trả về `(anchor_key, vertex_idx)` gần con trỏ nhất, hoặc `("", -1)`."""
        best_key = ""
        best_idx = -1
        best_d2 = 16.0 * 16.0
        if self._include_center and self._screen_center is not None:
            dx = pos.x() - self._screen_center.x()
            dy = pos.y() - self._screen_center.y()
            d2 = dx * dx + dy * dy
            if d2 <= best_d2:
                best_d2 = d2
                best_key = "center"
                best_idx = -1
        for idx, pt in enumerate(self._screen_pts):
            dx = pos.x() - pt.x()
            dy = pos.y() - pt.y()
            d2 = dx * dx + dy * dy
            if d2 <= best_d2:
                best_d2 = d2
                best_key = f"p{idx + 1}"
                best_idx = idx
        return best_key, best_idx

    # ------------------------------------------------------------------
    def wheelEvent(self, event):
        if self._interactive_zoom and self._points:
            delta = event.angleDelta().y()
            if delta != 0:
                factor = 1.25 if delta > 0 else (1.0 / 1.25)
                self.set_zoom_factor(self._zoom * factor, focal=event.position())
                event.accept()
                return
        super().wheelEvent(event)

    def mouseMoveEvent(self, event):
        pos = event.position()
        if self._dragging_pan and (event.buttons() & (Qt.MouseButton.LeftButton | Qt.MouseButton.RightButton)):
            delta = pos - self._press_pos if self._press_pos is not None else QPointF()
            self._pan = self._pan_start + delta
            self._clamp_pan()
            self._recompute_screen_points()
            self.update()
            event.accept()
            return

        if (
            self._interactive_zoom
            and self._zoom > 1.02
            and self._press_pos is not None
            and (event.buttons() & Qt.MouseButton.LeftButton)
            and math.hypot(pos.x() - self._press_pos.x(), pos.y() - self._press_pos.y()) > 4.0
        ):
            self._dragging_pan = True
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self._pan = self._pan_start + (pos - self._press_pos)
            self._clamp_pan()
            self._recompute_screen_points()
            self.update()
            event.accept()
            return

        hit_key, hit_idx = self._hit_target(pos)
        if hit_key != self._hover_anchor or hit_idx != self._hover_index:
            self._hover_anchor = hit_key
            self._hover_index = hit_idx
            if hit_key:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
                self.setToolTip(_anchor_coords_tooltip(hit_key, self._scene_pt_for_target(hit_key)))
                self.point_hovered.emit(hit_key, self._scene_pt_for_target(hit_key))
            else:
                self.setCursor(
                    Qt.CursorShape.OpenHandCursor if (self._interactive_zoom and self._zoom > 1.02)
                    else Qt.CursorShape.ArrowCursor
                )
                self.setToolTip("")
                self.point_hovered.emit("", None)
            self.update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        if self._hover_anchor or self._hover_index != -1:
            self._hover_anchor = ""
            self._hover_index = -1
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.point_hovered.emit("", None)
            self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        pos = event.position()
        if event.button() == Qt.MouseButton.RightButton and self._interactive_zoom and self._zoom > 1.02:
            self._press_pos = pos
            self._pan_start = QPointF(self._pan)
            self._dragging_pan = True
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_pos = pos
            self._pan_start = QPointF(self._pan)
            self._dragging_pan = False
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        pos = event.position()
        was_drag = self._dragging_pan
        self._dragging_pan = False
        self._press_pos = None
        if event.button() == Qt.MouseButton.RightButton and was_drag:
            self.setCursor(Qt.CursorShape.OpenHandCursor if self._zoom > 1.02 else Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton:
            if was_drag:
                self.setCursor(Qt.CursorShape.OpenHandCursor if self._zoom > 1.02 else Qt.CursorShape.ArrowCursor)
                event.accept()
                return
            hit_key, hit_idx = self._hit_target(pos)
            if hit_key:
                self.set_selected_anchor(hit_key)
                self.anchor_selected.emit(hit_key)
                if hit_idx >= 0:
                    self.vertex_selected.emit(hit_idx)
                event.accept()
                return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._show_expand_button:
                self.open_zoom_dialog()
                event.accept()
                return
            hit_key, hit_idx = self._hit_target(event.position())
            if hit_key:
                self.set_selected_anchor(hit_key)
                self.anchor_selected.emit(hit_key)
                if hit_idx >= 0:
                    self.vertex_selected.emit(hit_idx)
                self.point_activated.emit(hit_key)
                event.accept()
                return
        super().mouseDoubleClickEvent(event)

    def open_zoom_dialog(self):
        """Mở cửa sổ phóng to đa giác để soi và chọn chính xác đỉnh hoặc điểm Center."""
        if self._zoom_dialog is None:
            self._zoom_dialog = PolygonZoomPickerDialog(
                parent=self.window(),
                source_picker=self,
            )
        else:
            self._zoom_dialog.sync_from_source()
        self._zoom_dialog.show()
        self._zoom_dialog.raise_()
        self._zoom_dialog.activateWindow()

    # ------------------------------------------------------------------
    def _draw_point_label(self, painter: QPainter, anchor_pt: QPointF, center_pt: QPointF,
                          text: str, is_sel: bool, clip: QRectF, use_pill: bool):
        vx = anchor_pt.x() - center_pt.x()
        vy = anchor_pt.y() - center_pt.y()
        dist = math.hypot(vx, vy)
        if dist < 1e-3:
            ux, uy = 0.0, -1.0
        else:
            ux, uy = vx / dist, vy / dist

        font = QFont("Segoe UI", 8 if use_pill else (7 if len(self._screen_pts) > 8 else 8))
        font.setBold(is_sel)
        painter.setFont(font)
        fm = QFontMetricsF(font)
        w_box = max(24.0, fm.horizontalAdvance(text) + 8.0)
        h_box = 15.0 if use_pill else 14.0

        offset = 17.0 if use_pill else 13.5
        lx = max(clip.left() + w_box * 0.5 + 2.0, min(clip.right() - w_box * 0.5 - 2.0, anchor_pt.x() + ux * offset))
        ly = max(clip.top() + h_box * 0.5 + 2.0, min(clip.bottom() - h_box * 0.5 - 2.0, anchor_pt.y() + uy * offset))
        box = QRectF(lx - w_box / 2.0, ly - h_box / 2.0, w_box, h_box)

        if use_pill:
            pill_col = QColor(COLOR_POLY_LABEL_PILL_BG)
            pill_col.setAlpha(228)
            painter.setBrush(QBrush(pill_col))
            painter.setPen(QPen(QColor(COLOR_POLY_PICKER_SELECTED if is_sel else COLOR_POLY_LABEL_PILL_BORDER), 0.9))
            painter.drawRoundedRect(box, 4.0, 4.0)

        painter.setPen(QPen(QColor(COLOR_POLY_PICKER_LABEL_SEL if is_sel else COLOR_POLY_PICKER_LABEL)))
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, text)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.setBrush(QBrush(QColor(COLOR_POLY_PICKER_BG)))
        painter.setPen(QPen(QColor(COLOR_POLY_PICKER_BORDER), 1.0))
        painter.drawRoundedRect(r, 6.0, 6.0)

        if self._show_footer_tip:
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

        clip = self._clip_area()
        painter.save()
        painter.setClipRect(clip)

        poly = QPolygonF(self._screen_pts)
        if self._closed and n >= 3:
            fill_col = QColor(COLOR_POLY_PICKER_FILL)
            fill_col.setAlpha(210)
            painter.setBrush(QBrush(fill_col))
            painter.setPen(QPen(QColor(COLOR_POLY_PICKER_STROKE), 1.6, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawPolygon(poly)
        else:
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.setPen(QPen(QColor(COLOR_POLY_PICKER_STROKE), 1.6, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawPolyline(poly)

        cx = sum(p.x() for p in self._screen_pts) / float(n)
        cy = sum(p.y() for p in self._screen_pts) / float(n)
        ref_center = self._screen_center if self._screen_center is not None else QPointF(cx, cy)

        # Vẽ điểm neo Center (khi ở chế độ chọn Anchor)
        if self._include_center and self._screen_center is not None:
            c_sel = (self._selected_anchor == "center")
            c_hov = (self._hover_anchor == "center")
            cp = self._screen_center
            if c_sel:
                halo = QColor(COLOR_POLY_CENTER_HALO)
                halo.setAlpha(180)
                painter.setBrush(QBrush(halo))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(cp, 9.5, 9.5)
                painter.setBrush(QBrush(QColor(COLOR_POLY_CENTER_SELECTED)))
                painter.setPen(QPen(QColor(COLOR_TEXT_WHITE), 1.5))
                painter.drawEllipse(cp, 5.5, 5.5)
            elif c_hov:
                painter.setBrush(QBrush(QColor(COLOR_POLY_CENTER_HALO)))
                painter.setPen(QPen(QColor(COLOR_POLY_CENTER_SELECTED), 1.5))
                painter.drawEllipse(cp, 5.5, 5.5)
            else:
                painter.setBrush(QBrush(QColor(COLOR_POLY_CENTER_FILL)))
                painter.setPen(QPen(QColor(COLOR_TEXT_WHITE), 1.3))
                painter.drawEllipse(cp, 4.4, 4.4)

            c_font = QFont("Segoe UI", 7 if not self._show_all_labels else 8)
            c_font.setBold(c_sel)
            painter.setFont(c_font)
            c_lbl = "Center" if self._show_all_labels else "C"
            c_box = QRectF(cp.x() - 22.0, cp.y() - 21.0, 44.0, 14.0)
            painter.setPen(QPen(QColor(COLOR_POLY_CENTER_SELECTED if c_sel else COLOR_POLY_PICKER_LABEL)))
            painter.drawText(c_box, Qt.AlignmentFlag.AlignCenter, c_lbl)

        show_every = self._show_all_labels or self._zoom >= 1.75 or n <= 10
        label_stride = 1 if show_every else max(2, n // 8)
        use_pill = self._show_all_labels or self._zoom >= 1.75

        for idx, pt in enumerate(self._screen_pts):
            is_sel = (self._selected_anchor == f"p{idx + 1}")
            is_hov = (self._hover_anchor == f"p{idx + 1}")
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
                self._draw_point_label(
                    painter, pt, ref_center, f"P{idx + 1}", is_sel, clip, use_pill
                )

        painter.restore()
        painter.end()


class PolygonZoomPickerDialog(QDialog):
    """Cửa sổ phóng to sơ đồ đa giác với Zoom/Pan mượt giúp chọn chính xác khi nhiều đỉnh."""

    def __init__(self, parent=None, source_picker: Optional[PolygonVertexPicker] = None):
        super().__init__(parent)
        self.setObjectName("polyZoomDialog")
        self.setWindowTitle(tr("sheets.polygon_zoom_title", "Polygon point selector (Zoom & Pan)"))
        self.setMinimumSize(400, 340)
        self.resize(POLY_ZOOM_DIALOG_WIDTH, POLY_ZOOM_DIALOG_HEIGHT)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_COMPACT
        configure_dialog_window(self, mode=WINDOW_MODE_COMPACT, modal=True)
        self._source_picker = source_picker

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(8)

        # Thanh công cụ Zoom
        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 0)
        bar.setSpacing(6)

        self.btn_zoom_out = QToolButton(self)
        self.btn_zoom_out.setObjectName("polyPickerToolBtn")
        self.btn_zoom_out.setText("-")
        self.btn_zoom_out.setFixedSize(26, 24)
        self.btn_zoom_out.setToolTip(tr("sheets.polygon_zoom_out", "Zoom out"))
        self.btn_zoom_out.clicked.connect(lambda: self._step_zoom(1.0 / 1.35))

        self.btn_zoom_fit = QToolButton(self)
        self.btn_zoom_fit.setObjectName("polyPickerToolBtn")
        self.btn_zoom_fit.setText(tr("sheets.polygon_zoom_fit", "Fit (1:1)"))
        self.btn_zoom_fit.setMinimumHeight(24)
        self.btn_zoom_fit.clicked.connect(self._reset_zoom)

        self.btn_zoom_in = QToolButton(self)
        self.btn_zoom_in.setObjectName("polyPickerToolBtn")
        self.btn_zoom_in.setText("+")
        self.btn_zoom_in.setFixedSize(26, 24)
        self.btn_zoom_in.setToolTip(tr("sheets.polygon_zoom_in", "Zoom in"))
        self.btn_zoom_in.clicked.connect(lambda: self._step_zoom(1.35))

        self.lbl_zoom = QLabel("100%", self)
        self.lbl_zoom.setObjectName("geometryModeLabel")

        self.lbl_hint = QLabel(
            tr("sheets.polygon_zoom_hint", "Scroll to zoom • Drag to pan • Click a point to select"),
            self,
        )
        self.lbl_hint.setObjectName("pointPolyDesc")

        bar.addWidget(self.btn_zoom_out)
        bar.addWidget(self.btn_zoom_fit)
        bar.addWidget(self.btn_zoom_in)
        bar.addWidget(self.lbl_zoom)
        bar.addSpacing(8)
        bar.addWidget(self.lbl_hint, 1)
        lay.addLayout(bar)

        include_center = bool(source_picker._include_center) if source_picker is not None else False
        self.picker = PolygonVertexPicker(
            self,
            include_center=include_center,
            show_expand_button=False,
            show_footer_tip=False,
            show_all_labels=True,
            width=None,
            height=None,
            interactive_zoom=True,
        )
        self.picker.anchor_selected.connect(self._on_zoom_anchor_selected)
        self.picker.point_hovered.connect(self._on_point_hovered)
        self.picker.point_activated.connect(self._on_point_activated)
        self.picker.zoom_changed.connect(self._on_zoom_changed)
        lay.addWidget(self.picker, 1)

        footer = QHBoxLayout()
        footer.setContentsMargins(0, 0, 0, 0)
        footer.setSpacing(8)
        self.lbl_readout = QLabel("", self)
        self.lbl_readout.setObjectName("polyZoomReadout")
        self.btn_done = QPushButton(tr("dialog.btn_ok", "OK"), self)
        self.btn_done.clicked.connect(self.accept)
        footer.addWidget(self.lbl_readout, 1)
        footer.addWidget(self.btn_done)
        lay.addLayout(footer)

        self.sync_from_source()

    def _step_zoom(self, factor: float):
        self.picker.set_zoom_factor(self.picker.zoom_factor() * factor)
        self.lbl_zoom.setText(f"{int(round(self.picker.zoom_factor() * 100))}%")

    def _reset_zoom(self):
        self.picker.reset_view()
        self.lbl_zoom.setText("100%")

    def sync_from_source(self):
        src = self._source_picker
        if src is None:
            return
        self.picker.set_state(
            src._points,
            selected_index=src._selected_index,
            closed=src._closed,
            selected_anchor=src.selected_anchor(),
            center_point=src._center_src,
        )
        self.lbl_zoom.setText(f"{int(round(self.picker.zoom_factor() * 100))}%")
        self.refresh_readout()

    def refresh_readout(self, anchor: Optional[str] = None):
        target = anchor or self.picker.selected_anchor()
        self.lbl_readout.setText(_anchor_coords_tooltip(target, self.picker._scene_pt_for_target(target)))

    def _on_zoom_changed(self, zoom: float):
        self.lbl_zoom.setText(f"{int(round(zoom * 100))}%")

    def _on_point_hovered(self, anchor: str, _pt):
        self.lbl_zoom.setText(f"{int(round(self.picker.zoom_factor() * 100))}%")
        self.refresh_readout(anchor if anchor else None)

    def _on_zoom_anchor_selected(self, anchor: str):
        self.refresh_readout(anchor)
        src = self._source_picker
        if src is None:
            return
        if src.selected_anchor() != anchor:
            src._apply_selected_anchor_internal(anchor)
            src.update()
            src.anchor_selected.emit(anchor)
            if src._selected_index >= 0:
                src.vertex_selected.emit(src._selected_index)

    def _on_point_activated(self, anchor: str):
        self._on_zoom_anchor_selected(anchor)
        self.accept()
