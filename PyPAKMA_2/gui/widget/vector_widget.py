"""
Ánh xạ từ VectorWidget.java / SimpleArrowWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (simplearrow.gif).
Mũi tên vector toán học / vật lý (v, F, a) với thân mảnh thanh lịch và đầu mũi nhọn tam giác.
Kế thừa ArrowWidget và dùng ArrowWidgetModifier: kéo điểm ngọn để vừa xoay 360 độ vừa co giãn độ dài vector.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF

from gui.widget.arrow_widget import ArrowWidget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_VECTOR, VECTOR_DEFAULT_WIDTH, VECTOR_DEFAULT_HEIGHT,
    VECTOR_COLOR_LINE, VECTOR_COLOR_HEAD, VECTOR_LINE_WIDTH, VECTOR_HEAD_SIZE
)


class VectorWidget(ArrowWidget):
    """
    Mũi tên vector toán học / vật lý (v, F, a) (Ánh xạ từ VectorWidget.java / simplearrow.gif).
    Thân mảnh thanh lịch với mũi nhọn tam giác gọn gàng bám sát hướng vector 360 độ, tiền tố v1, v2...
    """
    PREFIX = SHAPE_PREFIX_VECTOR

    def __init__(self, name: str = f"{SHAPE_PREFIX_VECTOR}1", parent=None,
                 width: float = VECTOR_DEFAULT_WIDTH, height: float = VECTOR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)

        self.line_color = QColor(VECTOR_COLOR_LINE)
        self.head_color = QColor(VECTOR_COLOR_HEAD)
        self.line_width = VECTOR_LINE_WIDTH
        self.head_size = VECTOR_HEAD_SIZE
        self.fill_color = self.line_color
        self.border_color = self.head_color

        if hasattr(self, "model") and self.model:
            if "color" not in self.model.data:
                self.model.set_color("color", self.line_color)
            if "bordercolor" not in self.model.data:
                self.model.set_color("bordercolor", self.head_color)



    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ vector đường mảnh và đầu nhọn tam giác 360 độ từ p_from đến p_to."""
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        p1 = self.p_from
        p2 = self.p_to

        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        length = math.hypot(dx, dy)
        if length < 1.0:
            length = 1.0

        # Vector chỉ phương đơn vị
        mx = dx / length
        my = dy / length

        # Vector pháp tuyến vuông góc
        nx = -my
        ny = mx

        head_len = min(length * 0.4, self.head_size)
        head_w = head_len * 0.45

        # Điểm cổ nối mũi tên tam giác
        neck_x = p2.x() - mx * head_len
        neck_y = p2.y() - my * head_len

        # 1. Thân đường thẳng vector
        painter.setPen(QPen(self.line_color, self.line_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(p1, QPointF(neck_x, neck_y))

        # 2. Đầu mũi nhọn tam giác bám sát phương vector 360 độ
        head_poly = QPolygonF([
            p2,  # Đỉnh nhọn
            QPointF(neck_x + nx * head_w, neck_y + ny * head_w),
            QPointF(neck_x - nx * head_w, neck_y - ny * head_w),
        ])
        painter.setBrush(QBrush(self.head_color))
        painter.setPen(QPen(self.head_color, 1.0))
        painter.drawPolygon(head_poly)

        painter.restore()
