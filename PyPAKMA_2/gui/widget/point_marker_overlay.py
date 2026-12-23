# -*- coding: utf-8 -*-
"""Top-level Canvas overlay for P1/P2/P3/P1..PN point markers (`PointMarkerOverlayItem`).

Replaces painting point marker pills inside individual widget `paint()` calls,
which suffered from Z-order occlusion whenever another connected widget sat
above the selected widget.

Key properties:
  - Top-level `QGraphicsItem` (no parent) with `zValue = POINT_MARKER_Z_VALUE`
    (99950.0 — always above all animation widgets, right below element name tags).
  - Click-through (`setAcceptedMouseButtons(NoButton)`) so dragging handles or
    selecting shapes underneath is never blocked.
  - Global anti-overlap pill placement across all selected widgets on the scene
    so joined endpoints (e.g. Spring P2 connected to Circle P1) stay clearly readable.
  - Exact `boundingRect()` + `prepareGeometryChange()` -> zero ghosting artifacts.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Tuple

from PyQt6 import sip
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget

from util.constants import (
    COLOR_POLY_PICKER_FILL,
    COLOR_POLY_PICKER_SELECTED,
    COLOR_TEXT_WHITE,
    POINT_MARKER_BG,
    POINT_MARKER_BORDER_ALPHA,
    POINT_MARKER_CORNER_RADIUS,
    POINT_MARKER_DOT_RADIUS,
    POINT_MARKER_FONT_SIZE,
    POINT_MARKER_FONT_SIZE_COMPACT,
    POINT_MARKER_GAP,
    POINT_MARKER_LEADER_ALPHA,
    POINT_MARKER_PAD_X,
    POINT_MARKER_PAD_Y,
    POINT_MARKER_Z_VALUE,
    SHAPE_FONT_FAMILY,
)


@dataclass
class PointMarkerSpec:
    anchor: QPointF
    label: str
    outward: Tuple[float, float]
    color: QColor
    preferred_center: Optional[QPointF] = None
    compact: bool = False
    highlighted: bool = False
    draw_dot: bool = True
    draw_leader: bool = True
    priority: bool = True


def _measure_pill(label: str, compact: bool = False) -> Tuple[QFont, float, float]:
    font = QFont(
        SHAPE_FONT_FAMILY,
        POINT_MARKER_FONT_SIZE_COMPACT if compact else POINT_MARKER_FONT_SIZE,
        QFont.Weight.Bold,
    )
    fm = QFontMetricsF(font)
    px = POINT_MARKER_PAD_X - (1.0 if compact else 0.0)
    py = POINT_MARKER_PAD_Y - (0.5 if compact else 0.0)
    tw = max(fm.horizontalAdvance(label), 12.0 if not compact else 10.0)
    th = fm.height()
    return font, tw * 0.5 + px, th * 0.5 + py


def _unit_vec(dx: float, dy: float, fallback: Tuple[float, float] = (0.0, -1.0)) -> Tuple[float, float]:
    d = math.hypot(dx, dy)
    if d < 1e-4 or math.isnan(d) or not math.isfinite(d):
        return fallback
    return (dx / d, dy / d)


def bbox_marker_specs(widget, rect: QRectF, *, p1_side: str = "top") -> List[PointMarkerSpec]:
    """Build Scene-coordinate P1 (top-left) & P2 (bottom-right) marker specs for a bbox widget."""
    p1 = widget.mapToScene(rect.topLeft())
    p2 = widget.mapToScene(rect.bottomRight())
    center = widget.mapToScene(rect.center())
    col = widget.point_marker_color()
    rot = float(widget.rotation() or 0.0) if hasattr(widget, "rotation") else 0.0

    _, hw1, hh1 = _measure_pill("P1")
    _, hw2, hh2 = _measure_pill("P2")

    if abs(rot) < 1e-2:
        if p1_side == "left":
            out1 = (-1.0, 0.0)
            c1 = QPointF(p1.x() - hw1 - POINT_MARKER_GAP, p1.y())
        else:
            out1 = (0.0, -1.0)
            c1 = QPointF(p1.x() + hw1 + 4.0, p1.y() - hh1 - POINT_MARKER_GAP)
        out2 = (0.0, 1.0)
        c2 = QPointF(p2.x() - hw2 - 4.0, p2.y() + hh2 + POINT_MARKER_GAP)
    else:
        out1 = _unit_vec(p1.x() - center.x(), p1.y() - center.y(), (-0.7, -0.7))
        out2 = _unit_vec(p2.x() - center.x(), p2.y() - center.y(), (0.7, 0.7))
        c1 = QPointF(p1.x() + out1[0] * (POINT_MARKER_GAP + hw1), p1.y() + out1[1] * (POINT_MARKER_GAP + hh1))
        c2 = QPointF(p2.x() + out2[0] * (POINT_MARKER_GAP + hw2), p2.y() + out2[1] * (POINT_MARKER_GAP + hh2))

    return [
        PointMarkerSpec(anchor=p1, label="P1", outward=out1, color=col, preferred_center=c1, draw_dot=True),
        PointMarkerSpec(anchor=p2, label="P2", outward=out2, color=col, preferred_center=c2, draw_dot=True),
    ]


def segment_marker_specs(widget, p_from: QPointF, p_to: QPointF) -> List[PointMarkerSpec]:
    """Build Scene-coordinate P1 (start) & P2 (end) marker specs pushed outward along the segment."""
    if (
        math.isnan(p_from.x()) or math.isnan(p_from.y())
        or math.isnan(p_to.x()) or math.isnan(p_to.y())
    ):
        return []
    p1 = widget.mapToScene(p_from)
    p2 = widget.mapToScene(p_to)
    ux, uy = _unit_vec(p2.x() - p1.x(), p2.y() - p1.y(), (1.0, 0.0))
    col = widget.point_marker_color()

    _, hw1, hh1 = _measure_pill("P1")
    _, hw2, hh2 = _measure_pill("P2")
    c1 = QPointF(p1.x() - ux * (POINT_MARKER_GAP + hw1), p1.y() - uy * (POINT_MARKER_GAP + hh1))
    c2 = QPointF(p2.x() + ux * (POINT_MARKER_GAP + hw2), p2.y() + uy * (POINT_MARKER_GAP + hh2))

    return [
        PointMarkerSpec(anchor=p1, label="P1", outward=(-ux, -uy), color=col, preferred_center=c1, draw_dot=True),
        PointMarkerSpec(anchor=p2, label="P2", outward=(ux, uy), color=col, preferred_center=c2, draw_dot=True),
    ]


def circle_marker_specs(widget, p_center: QPointF, p_rim: QPointF) -> List[PointMarkerSpec]:
    """Build Scene-coordinate P1 (center) & P2 (rim) marker specs for CircleWidget."""
    return segment_marker_specs(widget, p_center, p_rim)


def polygon_marker_specs(
    widget,
    points: list,
    *,
    closed: bool = True,
    highlight_index: int = -1,
    draw_dots: bool = True,
) -> List[PointMarkerSpec]:
    """Build Scene-coordinate P1..PN marker specs with concave-aware outward bisectors."""
    n = len(points)
    if n == 0:
        return []
    scene_pts = [widget.mapToScene(pt) for pt in points]
    col = widget.point_marker_color()
    if n == 1:
        pt = scene_pts[0]
        _, hw, hh = _measure_pill("P1")
        return [
            PointMarkerSpec(
                anchor=pt,
                label="P1",
                outward=(0.0, -1.0),
                color=col,
                preferred_center=QPointF(pt.x(), pt.y() - (POINT_MARKER_GAP + hh)),
                highlighted=(highlight_index == 0),
                draw_dot=draw_dots,
                priority=True,
            )
        ]
    if n == 2:
        return segment_marker_specs(widget, points[0], points[1])

    cx = sum(p.x() for p in scene_pts) / float(n)
    cy = sum(p.y() for p in scene_pts) / float(n)

    poly_path = None
    if closed:
        poly_path = QPainterPath()
        poly_path.addPolygon(QPolygonF(scene_pts))
        poly_path.closeSubpath()

    compact = n > 10
    specs: List[PointMarkerSpec] = []
    for i, pt in enumerate(scene_pts):
        ux, uy = 0.0, -1.0
        if not closed and i == 0:
            ux, uy = _unit_vec(pt.x() - scene_pts[1].x(), pt.y() - scene_pts[1].y())
        elif not closed and i == n - 1:
            ux, uy = _unit_vec(pt.x() - scene_pts[n - 2].x(), pt.y() - scene_pts[n - 2].y())
        else:
            prev_pt = scene_pts[(i - 1) % n]
            next_pt = scene_pts[(i + 1) % n]
            v1x, v1y = _unit_vec(prev_pt.x() - pt.x(), prev_pt.y() - pt.y(), (0.0, 0.0))
            v2x, v2y = _unit_vec(next_pt.x() - pt.x(), next_pt.y() - pt.y(), (0.0, 0.0))
            if (v1x or v1y) and (v2x or v2y):
                bx, by = -(v1x + v2x), -(v1y + v2y)
                bd = math.hypot(bx, by)
                if bd > 1e-3:
                    ux, uy = bx / bd, by / bd
                else:
                    nx, ny = -v2y, v2x
                    if nx * (pt.x() - cx) + ny * (pt.y() - cy) < 0:
                        nx, ny = -nx, -ny
                    ux, uy = _unit_vec(nx, ny)
            else:
                ux, uy = _unit_vec(pt.x() - cx, pt.y() - cy)

        if poly_path is not None:
            probe_in = QPointF(pt.x() + ux * 7.0, pt.y() + uy * 7.0)
            if poly_path.contains(probe_in):
                probe_flip = QPointF(pt.x() - ux * 7.0, pt.y() - uy * 7.0)
                if not poly_path.contains(probe_flip):
                    ux, uy = -ux, -uy
                else:
                    ux, uy = _unit_vec(pt.x() - cx, pt.y() - cy)

        label = f"P{i + 1}"
        _, hw, hh = _measure_pill(label, compact=compact)
        pref = QPointF(pt.x() + ux * (POINT_MARKER_GAP + hw), pt.y() + uy * (POINT_MARKER_GAP + hh))
        specs.append(
            PointMarkerSpec(
                anchor=pt,
                label=label,
                outward=(ux, uy),
                color=col,
                preferred_center=pref,
                compact=compact,
                highlighted=(i == highlight_index),
                draw_dot=draw_dots,
                priority=(i == highlight_index) or (i in (0, 1)) or (n <= 6),
            )
        )
    return specs


class PointMarkerOverlayItem(QGraphicsItem):
    """Top-level scene overlay drawing all selected widgets' P1/P2/P3/P1..PN pills above all shapes."""

    _is_modifier = True
    _is_point_marker_overlay = True

    def __init__(self):
        super().__init__(None)
        self.setZValue(POINT_MARKER_Z_VALUE)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self._bounds = QRectF()
        # List of (spec, font, center_pt, pill_rect, draw_pill_bool)
        self._placed: List[Tuple[PointMarkerSpec, QFont, QPointF, QRectF, bool]] = []

    def boundingRect(self) -> QRectF:
        return self._bounds

    def shape(self) -> QPainterPath:
        """Lớp phủ chỉ để hiển thị: trả về path rỗng để 100% xuyên chuột, itemAt và menu chuột phải."""
        return QPainterPath()

    def contains(self, point: QPointF) -> bool:
        return False

    def clear_markers(self) -> None:
        if not self._placed and self._bounds.isEmpty():
            return
        self.prepareGeometryChange()
        self._placed = []
        self._bounds = QRectF()
        self.update()

    def sync_from_scene(self, scene) -> None:
        if scene is None or sip.isdeleted(scene):
            self.clear_markers()
            return
        try:
            selected = scene.selectedItems()
        except RuntimeError:
            self.clear_markers()
            return

        from gui.widget.widget import Widget

        widgets = [
            it for it in selected
            if isinstance(it, Widget)
            and not sip.isdeleted(it)
            and it.isVisible()
            and not getattr(it, "_is_handle", False)
            and not getattr(it, "_is_modifier", False)
        ]
        if not widgets:
            self.clear_markers()
            return

        # Higher Z widgets get priority for preferred pill slots
        widgets.sort(key=lambda w: float(w.zValue()), reverse=True)

        raw_specs: List[PointMarkerSpec] = []
        for w in widgets:
            if hasattr(w, "collect_point_marker_specs"):
                try:
                    raw_specs.extend(w.collect_point_marker_specs() or ())
                except Exception:
                    pass

        if not raw_specs:
            self.clear_markers()
            return

        # Place highlighted items first, then priority items, then remaining
        ordered = sorted(
            raw_specs,
            key=lambda s: (0 if s.highlighted else (1 if s.priority else 2)),
        )

        placed: List[Tuple[PointMarkerSpec, QFont, QPointF, QRectF, bool]] = []
        placed_rects: List[QRectF] = []
        bounds = QRectF()

        for spec in ordered:
            font, hw, hh = _measure_pill(spec.label, compact=spec.compact)
            ux, uy = spec.outward
            px, py = -uy, ux
            pt = spec.anchor
            base = (
                spec.preferred_center
                if spec.preferred_center is not None
                else QPointF(pt.x() + ux * (POINT_MARKER_GAP + hw), pt.y() + uy * (POINT_MARKER_GAP + hh))
            )

            step_x = hw * 2.0 + 4.0
            step_y = hh * 2.0 + 4.0
            step_diag = math.hypot(hw, hh) + 8.0
            candidates = [
                base,
                QPointF(base.x() + px * step_x, base.y() + py * step_y),
                QPointF(base.x() - px * step_x, base.y() - py * step_y),
                QPointF(base.x() + ux * step_diag, base.y() + uy * step_diag),
                QPointF(base.x() + ux * step_diag + px * step_x, base.y() + uy * step_diag + py * step_y),
                QPointF(base.x() + ux * step_diag - px * step_x, base.y() + uy * step_diag - py * step_y),
                QPointF(pt.x() - ux * (POINT_MARKER_GAP + hw), pt.y() - uy * (POINT_MARKER_GAP + hh)),
                QPointF(pt.x() + px * (POINT_MARKER_GAP + hw + 4.0), pt.y() + py * (POINT_MARKER_GAP + hh + 4.0)),
                QPointF(pt.x() - px * (POINT_MARKER_GAP + hw + 4.0), pt.y() - py * (POINT_MARKER_GAP + hh + 4.0)),
                QPointF(base.x(), base.y() - step_y),
                QPointF(base.x(), base.y() + step_y),
            ]

            chosen = None
            chosen_rect = None
            for cand in candidates:
                r = QRectF(cand.x() - hw, cand.y() - hh, hw * 2.0, hh * 2.0)
                padded = r.adjusted(-1.5, -1.5, 1.5, 1.5)
                if not any(padded.intersects(pr) for pr in placed_rects):
                    chosen = cand
                    chosen_rect = r
                    break

            draw_pill = True
            if chosen is None:
                if spec.priority:
                    chosen = base
                    chosen_rect = QRectF(chosen.x() - hw, chosen.y() - hh, hw * 2.0, hh * 2.0)
                else:
                    draw_pill = False
                    chosen = base
                    chosen_rect = QRectF(pt.x() - POINT_MARKER_DOT_RADIUS, pt.y() - POINT_MARKER_DOT_RADIUS,
                                         POINT_MARKER_DOT_RADIUS * 2.0, POINT_MARKER_DOT_RADIUS * 2.0)

            placed.append((spec, font, chosen, chosen_rect, draw_pill))
            if draw_pill:
                placed_rects.append(chosen_rect.adjusted(-1.5, -1.5, 1.5, 1.5))

            dot_r = QRectF(
                pt.x() - POINT_MARKER_DOT_RADIUS - 2.0,
                pt.y() - POINT_MARKER_DOT_RADIUS - 2.0,
                (POINT_MARKER_DOT_RADIUS + 2.0) * 2.0,
                (POINT_MARKER_DOT_RADIUS + 2.0) * 2.0,
            )
            item_box = chosen_rect.united(dot_r).adjusted(-3.0, -3.0, 3.0, 3.0)
            bounds = item_box if bounds.isEmpty() else bounds.united(item_box)

        self.prepareGeometryChange()
        self._placed = placed
        self._bounds = bounds
        self.update()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        if not self._placed:
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # Pass 1: Leader lines (underneath dots & pills)
        for spec, _font, center_pt, _pill_rect, draw_pill in self._placed:
            if not draw_pill or not spec.draw_leader:
                continue
            if math.hypot(center_pt.x() - spec.anchor.x(), center_pt.y() - spec.anchor.y()) <= 2.0:
                continue
            accent = QColor(COLOR_POLY_PICKER_SELECTED) if spec.highlighted else QColor(spec.color)
            accent.setAlpha(220 if spec.highlighted else POINT_MARKER_LEADER_ALPHA)
            painter.setPen(QPen(accent, 1.0))
            painter.drawLine(spec.anchor, center_pt)

        # Pass 2: Crisp anchor dots (with white halo so visible on any dark or light overlapping shape)
        for spec, _font, _center_pt, _pill_rect, _draw_pill in self._placed:
            if not spec.draw_dot:
                continue
            accent = QColor(COLOR_POLY_PICKER_SELECTED) if spec.highlighted else QColor(spec.color)
            painter.setBrush(QBrush(accent))
            painter.setPen(QPen(QColor(COLOR_TEXT_WHITE), 1.2))
            painter.drawEllipse(spec.anchor, POINT_MARKER_DOT_RADIUS, POINT_MARKER_DOT_RADIUS)

        # Pass 3: Pill backgrounds & upright text on very top
        for spec, font, _center_pt, pill_rect, draw_pill in self._placed:
            if not draw_pill:
                continue
            accent = QColor(COLOR_POLY_PICKER_SELECTED) if spec.highlighted else QColor(spec.color)
            border_col = QColor(accent)
            border_col.setAlpha(240 if spec.highlighted else POINT_MARKER_BORDER_ALPHA)
            bg_col = QColor(COLOR_POLY_PICKER_FILL) if spec.highlighted else QColor(*POINT_MARKER_BG)
            if spec.highlighted:
                bg_col.setAlpha(245)

            painter.setBrush(QBrush(bg_col))
            painter.setPen(QPen(border_col, 1.2 if spec.highlighted else 1.0))
            painter.drawRoundedRect(pill_rect, POINT_MARKER_CORNER_RADIUS, POINT_MARKER_CORNER_RADIUS)

            painter.setFont(font)
            painter.setPen(QPen(accent, 1.0))
            painter.drawText(pill_rect, Qt.AlignmentFlag.AlignCenter, spec.label)

        painter.restore()
