"""
Ánh xạ từ VectorWidget.java / SimpleArrowWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (simplearrow.gif).
Mũi tên vector toán học / vật lý (v, F, a) với thân mảnh thanh lịch và đầu mũi nhọn tam giác.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_VECTOR, VECTOR_DEFAULT_WIDTH, VECTOR_DEFAULT_HEIGHT,
    VECTOR_COLOR_LINE, VECTOR_COLOR_HEAD, VECTOR_LINE_WIDTH, VECTOR_HEAD_SIZE
)


class VectorWidget(Widget):
    """
    Mũi tên vector toán học / vật lý (v, F, a) (Ánh xạ từ VectorWidget.java / simplearrow.gif).
    Thân mảnh thanh lịch với mũi nhọn tam giác gọn gàng bám sát hướng vector, tiền tố v1, v2...
    """
    PREFIX = SHAPE_PREFIX_VECTOR

    def __init__(self, name: str = f"{SHAPE_PREFIX_VECTOR}1", parent=None,
                 width: float = VECTOR_DEFAULT_WIDTH, height: float = VECTOR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.line_color = QColor(VECTOR_COLOR_LINE)
        self.head_color = QColor(VECTOR_COLOR_HEAD)
        self.line_width = VECTOR_LINE_WIDTH
        self.head_size = VECTOR_HEAD_SIZE

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(-1, -1, 1, 1), 3, 3)

        cy = r.center().y()
        start_x = r.left() + 4.0
        end_x = r.right() - 2.0
        head_len = min((end_x - start_x) * 0.35, self.head_size)
        neck_x = end_x - head_len

        # 2. Thân đường thẳng vector
        painter.setPen(QPen(self.line_color, self.line_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(start_x, cy), QPointF(neck_x, cy))

        # 3. Đầu mũi nhọn tam giác
        head_h = min(r.height() * 0.45, self.head_size * 0.7)
        head_poly = QPolygonF([
            QPointF(end_x, cy),
            QPointF(neck_x, cy - head_h),
            QPointF(neck_x, cy + head_h)
        ])
        painter.setBrush(QBrush(self.head_color))
        painter.setPen(QPen(self.head_color, 1.0))
        painter.drawPolygon(head_poly)

        # 4. Nhãn tên hiển thị phía trên thân vector
        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, QFont.Weight.Bold))
        painter.setPen(QPen(self.head_color))
        painter.drawText(QRectF(start_x, r.top(), max(10.0, neck_x - start_x), max(10.0, cy - r.top())),
                         Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()
