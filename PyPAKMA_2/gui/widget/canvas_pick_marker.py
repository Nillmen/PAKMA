# -*- coding: utf-8 -*-
"""Điểm mốc trực quan trên Canvas khi chọn tọa độ có kéo thả + xác nhận (OK/Cancel)."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QPainter, QPen
from PyQt6.QtWidgets import QGraphicsItem


class CanvasPickMarkerItem(QGraphicsItem):
    """Tâm chữ thập nổi bật + nhãn tọa độ sống (không biến dạng theo mức zoom).

    Mọi thao tác chuột (click, kéo thả, double-click) được xử lý tập trung tại
    ``WidgetPanel`` để tránh xung đột với state machine của scene.
    """

    HIT_RADIUS_PX = 18.0

    def __init__(self, badge_text: str = "", parent=None):
        super().__init__(parent)
        self._badge_text: str = str(badge_text or "")
        self._dragging: bool = False
        self._hovered: bool = False
        self._font = QFont("Segoe UI", 9, QFont.Weight.DemiBold)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.setZValue(10000.0)
        self._is_modifier = True

    def set_badge_text(self, text: str) -> None:
        text_s = str(text or "")
        if text_s == self._badge_text:
            return
        self.prepareGeometryChange()
        self._badge_text = text_s
        self.update()

    def set_interaction_state(self, *, hovered: bool = False, dragging: bool = False) -> None:
        hovered = bool(hovered)
        dragging = bool(dragging)
        if hovered == self._hovered and dragging == self._dragging:
            return
        self._hovered = hovered
        self._dragging = dragging
        self.update()

    def _badge_rect(self) -> QRectF:
        if not self._badge_text:
            return QRectF()
        fm = QFontMetricsF(self._font)
        tw = fm.horizontalAdvance(self._badge_text)
        th = fm.height()
        return QRectF(15.0, -th - 13.0, tw + 14.0, th + 8.0)

    def boundingRect(self) -> QRectF:
        base = QRectF(-22.0, -22.0, 44.0, 44.0)
        br = self._badge_rect()
        if not br.isNull():
            base = base.united(br.adjusted(-3.0, -3.0, 3.0, 3.0))
        return base

    def paint(self, painter: QPainter, option, widget=None) -> None:
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        accent = QColor("#2563EB") if self._dragging else QColor("#EA580C")
        halo = QColor("#3B82F6") if self._dragging else QColor("#F97316")
        halo.setAlpha(72 if (self._hovered or self._dragging) else 46)

        # Vòng sáng nhẹ giúp nhận ra điểm có thể kéo thả
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(halo))
        r_halo = 15.0 if (self._hovered or self._dragging) else 12.5
        painter.drawEllipse(QPointF(0.0, 0.0), r_halo, r_halo)

        # Đường chữ thập 2 lớp (viền trắng + nét cam/xanh) rõ trên cả nền sáng lẫn nền tối
        arm_in, arm_out = 5.5, 16.5
        segments = (
            (QPointF(-arm_out, 0.0), QPointF(-arm_in, 0.0)),
            (QPointF(arm_in, 0.0), QPointF(arm_out, 0.0)),
            (QPointF(0.0, -arm_out), QPointF(0.0, -arm_in)),
            (QPointF(0.0, arm_in), QPointF(0.0, arm_out)),
        )
        white_pen = QPen(QColor("#FFFFFF"), 3.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        accent_pen = QPen(accent, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(white_pen)
        for a, b in segments:
            painter.drawLine(a, b)
        painter.setPen(accent_pen)
        for a, b in segments:
            painter.drawLine(a, b)

        # Vòng tròn tâm + chấm giữa
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#FFFFFF"), 3.4))
        painter.drawEllipse(QPointF(0.0, 0.0), 8.5, 8.5)
        painter.setPen(QPen(accent, 2.0))
        painter.drawEllipse(QPointF(0.0, 0.0), 8.5, 8.5)

        painter.setPen(QPen(QColor("#FFFFFF"), 1.2))
        painter.setBrush(QBrush(accent))
        painter.drawEllipse(QPointF(0.0, 0.0), 2.8, 2.8)

        # Nhãn tọa độ sống bám sát góc trên-phải điểm mốc
        br = self._badge_rect()
        if not br.isNull():
            bg = QColor(15, 23, 42, 232)
            painter.setBrush(QBrush(bg))
            painter.setPen(QPen(accent, 1.2))
            painter.drawRoundedRect(br, 6.0, 6.0)
            painter.setFont(self._font)
            painter.setPen(QColor("#FFFFFF"))
            painter.drawText(br, Qt.AlignmentFlag.AlignCenter, self._badge_text)

        painter.restore()
