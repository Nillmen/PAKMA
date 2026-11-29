# -*- coding: utf-8 -*-
"""Sơ đồ mini chọn nhanh điểm P1 / P2 / P3 trong tab Geometry (chế độ Đa điểm).

Vẽ hình khối minh họa nhẹ (hình chữ nhật, hình tròn, đoạn thẳng, tam giác)
kèm các nút chấm P1, P2 (, P3) để bấm chuyển trực tiếp điểm đang chỉnh mà
không cần mở nhiều tab rời. Toàn bộ style nút nằm ở resources/style/dialog.qss
(#pointPickerBtn).
"""
from typing import Dict, Iterable

from PyQt6.QtCore import QPointF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QButtonGroup, QToolButton, QWidget

from util.constants import (
    POINT_PICKER_WIDTH, POINT_PICKER_HEIGHT,
    POINT_PICKER_BTN_WIDTH, POINT_PICKER_BTN_HEIGHT,
    COLOR_POINT_PICKER_STROKE, POINT_PICKER_STROKE_WIDTH,
    POINT_PICKER_LAYOUTS,
)


class PointPickerWidget(QWidget):
    """Sơ đồ chấm chọn điểm (P1/P2/P3) đồng bộ theo hình dạng widget."""

    point_selected = pyqtSignal(str)

    def __init__(self, points: Iterable[str] = ("P1", "P2"),
                 shape_kind: str = "bbox", parent=None):
        super().__init__(parent)
        self.setObjectName("pointPickerWidget")
        self._points = tuple(points)
        self._shape_kind = (shape_kind or "bbox").strip().lower()
        self.setFixedSize(POINT_PICKER_WIDTH, POINT_PICKER_HEIGHT)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self.buttons: Dict[str, QToolButton] = {}

        for name in self._points:
            btn = QToolButton(self)
            btn.setObjectName("pointPickerBtn")
            btn.setText(name)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedSize(POINT_PICKER_BTN_WIDTH, POINT_PICKER_BTN_HEIGHT)
            btn.clicked.connect(lambda _checked=False, p=name: self._on_btn_clicked(p))
            self._group.addButton(btn)
            self.buttons[name] = btn

        self._place_buttons()
        if self._points:
            self.buttons[self._points[0]].setChecked(True)

    def _coords_for(self, name: str) -> tuple:
        layout = POINT_PICKER_LAYOUTS.get(self._shape_kind, POINT_PICKER_LAYOUTS["bbox"])
        if name in layout:
            return layout[name]
        # Fallback: xếp đều theo hàng ngang.
        idx = self._points.index(name) if name in self._points else 0
        total = max(len(self._points), 1)
        return ((idx + 0.5) / total, 0.5)

    def _place_buttons(self):
        w, h = self.width(), self.height()
        for name, btn in self.buttons.items():
            u, v = self._coords_for(name)
            bx = int(round(u * w - btn.width() / 2.0))
            by = int(round(v * h - btn.height() / 2.0))
            bx = max(2, min(w - btn.width() - 2, bx))
            by = max(2, min(h - btn.height() - 2, by))
            btn.move(bx, by)

    def _on_btn_clicked(self, name: str):
        self.point_selected.emit(name)

    def current_point(self) -> str:
        for name, btn in self.buttons.items():
            if btn.isChecked():
                return name
        return self._points[0] if self._points else "P1"

    def set_current_point(self, name: str):
        btn = self.buttons.get(name)
        if btn is not None:
            btn.setChecked(True)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor(COLOR_POINT_PICKER_STROKE), POINT_PICKER_STROKE_WIDTH, Qt.PenStyle.DashLine)
        painter.setPen(pen)

        w, h = float(self.width()), float(self.height())
        kind = self._shape_kind

        if kind == "circle":
            cx, cy = 0.50 * w, 0.50 * h
            rx, ry = 0.34 * w, 0.34 * h
            r = min(rx, ry)
            painter.drawEllipse(QPointF(cx, cy), r, r)
            p2u, p2v = self._coords_for("P2")
            painter.drawLine(QPointF(cx, cy), QPointF(p2u * w, p2v * h))
        elif kind == "oval":
            painter.drawEllipse(int(0.18 * w), int(0.22 * h), int(0.64 * w), int(0.56 * h))
        elif kind == "tri3":
            pts = [QPointF(u * w, v * h) for u, v in (
                self._coords_for("P1"),
                self._coords_for("P2"),
                self._coords_for("P3"),
            )]
            painter.drawPolygon(QPolygonF(pts))
        elif kind in ("fromto", "fromto_xy"):
            p1u, p1v = self._coords_for("P1")
            p2u, p2v = self._coords_for("P2")
            painter.drawLine(QPointF(p1u * w, p1v * h), QPointF(p2u * w, p2v * h))
        else:
            # bbox (rect, clock, scale...)
            painter.drawRect(int(0.18 * w), int(0.22 * h), int(0.64 * w), int(0.56 * h))
            painter.drawLine(
                QPointF(0.18 * w, 0.22 * h),
                QPointF(0.82 * w, 0.78 * h),
            )
        painter.end()
