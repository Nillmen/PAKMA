"""
Ánh xạ từ RectWidget.java, OvalWidget.java, SpringWidget.java, ArrowWidget.java.
Định nghĩa các đối tượng hình khối và hoạt họa trên Tab Animation.
Hỗ trợ đầy đủ 8 điểm neo co giãn kích thước (Resize Handles), tự vẽ mượt mà chống giật lag.
Toàn bộ thông số kích thước, màu sắc được quy tụ 100% tại util/constants.py.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QPainterPath, QPolygonF
)

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_RECT, SHAPE_PREFIX_OVAL, SHAPE_PREFIX_SPRING, SHAPE_PREFIX_ARROW,
    RECT_DEFAULT_WIDTH, RECT_DEFAULT_HEIGHT, RECT_COLOR_FILL, RECT_COLOR_BORDER,
    RECT_BORDER_WIDTH, RECT_CORNER_RADIUS,
    OVAL_DEFAULT_WIDTH, OVAL_DEFAULT_HEIGHT, OVAL_COLOR_FILL, OVAL_COLOR_BORDER,
    OVAL_BORDER_WIDTH,
    SPRING_DEFAULT_WIDTH, SPRING_DEFAULT_HEIGHT, SPRING_COLOR, SPRING_WIDTH,
    SPRING_DEFAULT_COILS, SPRING_LEAD_OFFSET,
    ARROW_DEFAULT_WIDTH, ARROW_DEFAULT_HEIGHT, ARROW_SHAPE_COLOR_FILL,
    ARROW_SHAPE_COLOR_BORDER, ARROW_SHAPE_BORDER_WIDTH, ARROW_HEAD_MAX_LEN
)


class RectWidget(Widget):
    """
    Khối hình chữ nhật đồ họa tùy biến màu sắc và co giãn (Ánh xạ từ RectWidget.java).
    """
    PREFIX = SHAPE_PREFIX_RECT

    def __init__(self, name: str = f"{SHAPE_PREFIX_RECT}1", parent=None,
                 width: float = RECT_DEFAULT_WIDTH, height: float = RECT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        # Thuộc tính thẩm mỹ từ constants
        self.fill_color = QColor(RECT_COLOR_FILL)
        self.border_color = QColor(RECT_COLOR_BORDER)
        self.border_width = RECT_BORDER_WIDTH
        self.corner_radius = RECT_CORNER_RADIUS

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ thân hình chữ nhật bo góc nhẹ
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRoundedRect(r, self.corner_radius, self.corner_radius)

        # 2. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), self.corner_radius, self.corner_radius)

        # 3. Vẽ nhãn tên ở tâm
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QPen(self.border_color))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()


class OvalWidget(Widget):
    """
    Khối hình bầu dục / quả cầu tròn đồ họa (Ánh xạ từ OvalWidget.java).
    """
    PREFIX = SHAPE_PREFIX_OVAL

    def __init__(self, name: str = f"{SHAPE_PREFIX_OVAL}1", parent=None,
                 width: float = OVAL_DEFAULT_WIDTH, height: float = OVAL_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        # Thuộc tính thẩm mỹ từ constants
        self.fill_color = QColor(OVAL_COLOR_FILL)
        self.border_color = QColor(OVAL_COLOR_BORDER)
        self.border_width = OVAL_BORDER_WIDTH

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ hình Elip
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawEllipse(r)

        # 2. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawEllipse(r.adjusted(1, 1, -1, -1))

        # 3. Vẽ nhãn tên ở tâm
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QPen(self.border_color))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()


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
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.setPen(QPen(self.spring_color))
        label_rect = QRectF(r.left(), r.top() - 14, r.width(), 14)
        painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()


class ArrowWidget(Widget):
    """
    Mũi tên vector chỉ hướng và độ lớn (Ánh xạ từ ArrowWidget.java).
    """
    PREFIX = SHAPE_PREFIX_ARROW

    def __init__(self, name: str = f"{SHAPE_PREFIX_ARROW}1", parent=None,
                 width: float = ARROW_DEFAULT_WIDTH, height: float = ARROW_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.fill_color = QColor(ARROW_SHAPE_COLOR_FILL)
        self.border_color = QColor(ARROW_SHAPE_COLOR_BORDER)
        self.border_width = ARROW_SHAPE_BORDER_WIDTH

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

        # 2. Tính toán tọa độ thân và mũi tên
        cy = r.center().y()
        stem_h2 = (r.height() * 0.36) / 2.0
        head_len = min(r.width() * 0.35, ARROW_HEAD_MAX_LEN)
        head_h2 = (r.height() * 0.85) / 2.0
        neck_x = r.right() - head_len

        poly = QPolygonF([
            QPointF(r.left(), cy - stem_h2),
            QPointF(neck_x, cy - stem_h2),
            QPointF(neck_x, cy - head_h2),
            QPointF(r.right(), cy),
            QPointF(neck_x, cy + head_h2),
            QPointF(neck_x, cy + stem_h2),
            QPointF(r.left(), cy + stem_h2),
        ])

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width,
                            Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPolygon(poly)

        # 3. Nhãn tên nằm bên trong thân mũi tên
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.setPen(QPen(Qt.GlobalColor.white))
        text_w = max(10.0, neck_x - r.left())
        text_rect = QRectF(r.left(), cy - stem_h2, text_w, stem_h2 * 2)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()
