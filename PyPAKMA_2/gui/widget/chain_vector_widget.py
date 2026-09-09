"""
Ánh xạ từ ChainVectorWidget.java & MultiVectorWidgetBase.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Chuỗi vector nối tiếp đầu-ngọn (Vector Chain) và vector tổng hợp kết quả (Resultant Sum Vector).
"""
import math
from typing import Optional, List, Tuple
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL,
    SHAPE_PREFIX_CHAIN_VECTOR, CHAIN_VECTOR_DEFAULT_WIDTH, CHAIN_VECTOR_DEFAULT_HEIGHT,
    ATTR_SUM_VECTOR, ATTR_SUM_COLOR, CHAIN_VECTOR_SUM_COLOR,
    VECTOR_COLOR_LINE, VECTOR_HEAD_SIZE
)


class ChainVectorWidget(Widget):
    """
    Chuỗi vector nối tiếp đầu-ngọn (Ánh xạ từ ChainVectorWidget.java / chainarrow.gif).
    """
    PREFIX = SHAPE_PREFIX_CHAIN_VECTOR

    def __init__(self, name: str = f"{SHAPE_PREFIX_CHAIN_VECTOR}1", parent=None,
                 width: float = CHAIN_VECTOR_DEFAULT_WIDTH, height: float = CHAIN_VECTOR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

        # Cấu hình mặc định trong WidgetModel
        if not self.model.contains("count"):
            self.model.put("count", 3)
            self.model.put(ATTR_SUM_VECTOR, True)
            self.model.put(ATTR_SUM_COLOR, CHAIN_VECTOR_SUM_COLOR)
            # 3 vector thành phần mặc định trong hệ tọa độ cục bộ
            self.model.put("v0_dx", 40.0)
            self.model.put("v0_dy", -20.0)
            self.model.put("v1_dx", 40.0)
            self.model.put("v1_dy", 10.0)
            self.model.put("v2_dx", 30.0)
            self.model.put("v2_dy", -25.0)

    def _draw_arrow(self, painter: QPainter, start: QPointF, end: QPointF, color: QColor, line_width: float = 2.0):
        """Vẽ một vector có thân và mũi tên tam giác sắc nét."""
        dx = end.x() - start.x()
        dy = end.y() - start.y()
        length = math.hypot(dx, dy)
        if length < 1.0:
            return

        painter.setPen(QPen(color, line_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(start, end)

        # Tính toán góc mũi tên
        angle = math.atan2(dy, dx)
        head_size = min(VECTOR_HEAD_SIZE, length * 0.4)
        arrow_p1 = QPointF(end.x() - head_size * math.cos(angle - math.pi / 6),
                           end.y() - head_size * math.sin(angle - math.pi / 6))
        arrow_p2 = QPointF(end.x() - head_size * math.cos(angle + math.pi / 6),
                           end.y() - head_size * math.sin(angle + math.pi / 6))

        arrow_head = QPolygonF([end, arrow_p1, arrow_p2])
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(arrow_head)

    def boundingRect(self) -> QRectF:
        """Khung bao quanh bao phủ toàn bộ chuỗi vector và vector tổng hợp."""
        from util.constants import RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 6.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        # Điểm gốc xuất phát (bên trái phía dưới)
        pad = 6.0
        avail_w = max(10.0, r.width() - 2 * pad)
        avail_h = max(10.0, r.height() - 2 * pad)

        origin = QPointF(r.left() + pad, r.bottom() - pad)
        count = int(self.model.get("count", 3))
        if count < 1:
            count = 1

        # Tỉ lệ các bước nhảy vector theo chiều ngang và dọc để chuỗi vector lấp đầy khung r
        if count == 3:
            step_factors = [(0.35, -0.55), (0.35, +0.20), (0.30, -0.65)]
        elif count == 2:
            step_factors = [(0.5, -0.7), (0.5, -0.3)]
        else:
            step_factors = [(1.0 / count, -1.0 / count) for _ in range(count)]

        curr_pt = origin
        chain_color = self.color if self.color else QColor(VECTOR_COLOR_LINE)

        # 1. Vẽ chuỗi vector nối tiếp
        for i in range(count):
            fx, fy = step_factors[i % len(step_factors)]
            dx = fx * avail_w
            dy = fy * avail_h
            next_pt = QPointF(curr_pt.x() + dx, curr_pt.y() + dy)

            self._draw_arrow(painter, curr_pt, next_pt, chain_color, line_width=2.2)

            # Chấm tròn nhỏ tại điểm nối các vector
            painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
            painter.setPen(QPen(chain_color, 1.2))
            painter.drawEllipse(curr_pt, 2.5, 2.5)

            curr_pt = next_pt

        # Chấm tròn tại đỉnh cuối cùng
        painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
        painter.setPen(QPen(chain_color, 1.2))
        painter.drawEllipse(curr_pt, 2.5, 2.5)

        # 2. Vẽ vector tổng hợp (Resultant Vector) từ origin đến điểm ngọn cuối cùng
        if self.model.get(ATTR_SUM_VECTOR, True):
            sum_col = QColor(self.model.get(ATTR_SUM_COLOR, CHAIN_VECTOR_SUM_COLOR))
            self._draw_arrow(painter, origin, curr_pt, sum_col, line_width=2.6)

        painter.restore()
