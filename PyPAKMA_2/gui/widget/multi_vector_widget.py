"""
Ánh xạ từ MultiVectorWidget.java & MultiVectorWidgetBase.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hệ vector lược (Vector Comb) dàn trải đồng thời trên một đường chuẩn (biểu diễn trường lực, phân bố vận tốc).
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL,
    SHAPE_PREFIX_MULTI_VECTOR, MULTI_VECTOR_DEFAULT_WIDTH, MULTI_VECTOR_DEFAULT_HEIGHT,
    ATTR_FOOT_LINE, ATTR_HEAD_LINE, ATTR_FOOT_COLOR, ATTR_HEAD_COLOR,
    MULTI_VECTOR_FOOT_COLOR, MULTI_VECTOR_HEAD_COLOR,
    VECTOR_COLOR_LINE, VECTOR_HEAD_SIZE
)


class MultiVectorWidget(Widget):
    """
    Hệ vector lược phân bố dọc theo đường gốc (Ánh xạ từ MultiVectorWidget.java / multiarrow.gif).
    """
    PREFIX = SHAPE_PREFIX_MULTI_VECTOR

    def __init__(self, name: str = f"{SHAPE_PREFIX_MULTI_VECTOR}1", parent=None,
                 width: float = MULTI_VECTOR_DEFAULT_WIDTH, height: float = MULTI_VECTOR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

        # Cấu hình mặc định trong WidgetModel
        if not self.model.contains("count"):
            self.model.put("count", 5)
            self.model.put(ATTR_FOOT_LINE, True)
            self.model.put(ATTR_HEAD_LINE, False)
            self.model.put(ATTR_FOOT_COLOR, MULTI_VECTOR_FOOT_COLOR)
            self.model.put(ATTR_HEAD_COLOR, MULTI_VECTOR_HEAD_COLOR)
            self.model.put("length", 30.0)

    def _draw_arrow(self, painter: QPainter, start: QPointF, end: QPointF, color: QColor):
        """Vẽ một vector đơn có mũi nhọn tam giác."""
        dx = end.x() - start.x()
        dy = end.y() - start.y()
        length = math.hypot(dx, dy)
        if length < 1.0:
            return

        painter.setPen(QPen(color, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(start, end)

        angle = math.atan2(dy, dx)
        head_size = min(VECTOR_HEAD_SIZE * 0.8, length * 0.35)
        arrow_p1 = QPointF(end.x() - head_size * math.cos(angle - math.pi / 6),
                           end.y() - head_size * math.sin(angle - math.pi / 6))
        arrow_p2 = QPointF(end.x() - head_size * math.cos(angle + math.pi / 6),
                           end.y() - head_size * math.sin(angle + math.pi / 6))

        arrow_head = QPolygonF([end, arrow_p1, arrow_p2])
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(arrow_head)

    def boundingRect(self) -> QRectF:
        """Khu vực bao quanh bao gồm cả chân baseline, ngọn mũi tên và các điểm neo."""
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

        # Baseline ở sát đáy của widget
        base_y = r.bottom() - 4.0
        start_x = r.left() + 4.0
        end_x = r.right() - 4.0
        count = int(self.model.get("count", 5))
        if count < 2:
            count = 2

        # 1. Vẽ đường gốc (Foot Line)
        if self.model.get(ATTR_FOOT_LINE, True):
            foot_color = QColor(self.model.get(ATTR_FOOT_COLOR, MULTI_VECTOR_FOOT_COLOR))
            painter.setPen(QPen(foot_color, 1.8))
            painter.drawLine(QPointF(start_x, base_y), QPointF(end_x, base_y))

        # 2. Vẽ dàn vector lược - chiều cao vector lấp đầy khung từ base_y lên sát mép trên
        step_x = (end_x - start_x) / (count - 1)
        vec_color = self.color if self.color else QColor(VECTOR_COLOR_LINE)
        arrow_len = max(8.0, base_y - (r.top() + 6.0))

        tips = []
        for i in range(count):
            fx = start_x + i * step_x
            foot_pt = QPointF(fx, base_y)
            tip_pt = QPointF(fx, base_y - arrow_len)
            tips.append(tip_pt)

            self._draw_arrow(painter, foot_pt, tip_pt, vec_color)

            # Chấm tròn điểm gốc
            painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
            painter.setPen(QPen(vec_color, 1.2))
            painter.drawEllipse(foot_pt, 2.0, 2.0)

        # 3. Vẽ đường nối các ngọn vector (Head Line) nếu được bật
        if self.model.get(ATTR_HEAD_LINE, False) and len(tips) >= 2:
            head_color = QColor(self.model.get(ATTR_HEAD_COLOR, MULTI_VECTOR_HEAD_COLOR))
            painter.setPen(QPen(head_color, 1.5, Qt.PenStyle.DashLine))
            for i in range(len(tips) - 1):
                painter.drawLine(tips[i], tips[i + 1])

        painter.restore()
