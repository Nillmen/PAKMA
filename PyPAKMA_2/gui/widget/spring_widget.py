"""
Ánh xạ từ SpringWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Lò xo dao động đàn hồi harmonic với các vòng xoắn chuẩn vật lý.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPainterPath

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_SPRING, SPRING_DEFAULT_WIDTH, SPRING_DEFAULT_HEIGHT,
    SPRING_COLOR, SPRING_WIDTH, SPRING_DEFAULT_COILS, SPRING_LEAD_OFFSET
)


class SpringWidget(Widget):
    """
    Lò xo dao động đàn hồi harmonic với các vòng xoắn chuẩn vật lý (Ánh xạ từ SpringWidget.java).
    """
    PREFIX = SHAPE_PREFIX_SPRING

    def __init__(self, name: str = f"{SHAPE_PREFIX_SPRING}1", parent=None,
                 width: float = SPRING_DEFAULT_WIDTH, height: float = SPRING_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.spring_color = QColor(SPRING_COLOR)
        self.spring_width = SPRING_WIDTH
        self.num_coils = SPRING_DEFAULT_COILS
        self.lead_offset = SPRING_LEAD_OFFSET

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
            painter.drawRoundedRect(r, 4, 4)

        # 2. Tạo đường dẫn vector lò xo hình sin/zigzag (Chuẩn công thức từ SpringWidget.java)
        span = (r.right() - self.lead_offset) - (r.left() + self.lead_offset)
        cy = r.center().y()
        amp = max(4.0, (r.height() - 10.0) / 2.0)

        path = QPainterPath()
        x0 = r.left()
        path.moveTo(x0, cy)
        path.lineTo(x0 + self.lead_offset, cy)

        if span > 10.0 and self.num_coils > 0:
            step = span / (4.0 * self.num_coils)
            curr_x = x0 + self.lead_offset
            for _ in range(self.num_coils):
                # Đỉnh sóng trên
                path.lineTo(curr_x + step, cy - amp)
                # Đáy sóng dưới
                path.lineTo(curr_x + 3 * step, cy + amp)
                curr_x += 4 * step
            path.lineTo(r.right() - self.lead_offset, cy)

        path.lineTo(r.right(), cy)

        # 3. Vẽ đường lò xo nét đậm
        pen = QPen(self.spring_color, self.spring_width, Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

        # 4. Vẽ nhãn tên phía trên lò xo
        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, QFont.Weight.Bold))
        painter.setPen(QPen(self.spring_color))
        label_rect = QRectF(r.left(), r.top() - 14, r.width(), 14)
        painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()
