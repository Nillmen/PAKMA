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
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, SHAPE_FONT_SIZE_TITLE,
    SHAPE_PREFIX_RECT, SHAPE_PREFIX_OVAL, SHAPE_PREFIX_SPRING, SHAPE_PREFIX_ARROW,
    SHAPE_PREFIX_VECTOR, SHAPE_PREFIX_BAR, SHAPE_PREFIX_TEXT,
    INPUT_PREFIX_BUTTON, INPUT_PREFIX_SCROLLBAR,
    RECT_DEFAULT_WIDTH, RECT_DEFAULT_HEIGHT, RECT_COLOR_FILL, RECT_COLOR_BORDER,
    RECT_BORDER_WIDTH, RECT_CORNER_RADIUS,
    OVAL_DEFAULT_WIDTH, OVAL_DEFAULT_HEIGHT, OVAL_COLOR_FILL, OVAL_COLOR_BORDER,
    OVAL_BORDER_WIDTH,
    SPRING_DEFAULT_WIDTH, SPRING_DEFAULT_HEIGHT, SPRING_COLOR, SPRING_WIDTH,
    SPRING_DEFAULT_COILS, SPRING_LEAD_OFFSET,
    ARROW_DEFAULT_WIDTH, ARROW_DEFAULT_HEIGHT, ARROW_SHAPE_COLOR_FILL,
    ARROW_SHAPE_COLOR_BORDER, ARROW_SHAPE_BORDER_WIDTH, ARROW_HEAD_MAX_LEN,
    VECTOR_DEFAULT_WIDTH, VECTOR_DEFAULT_HEIGHT, VECTOR_COLOR_LINE,
    VECTOR_COLOR_HEAD, VECTOR_LINE_WIDTH, VECTOR_HEAD_SIZE,
    BAR_DEFAULT_WIDTH, BAR_DEFAULT_HEIGHT, BAR_COLOR_FILL,
    BAR_COLOR_BORDER, BAR_BORDER_WIDTH,
    TEXT_DEFAULT_WIDTH, TEXT_DEFAULT_HEIGHT, TEXT_COLOR_BG,
    TEXT_COLOR_BORDER, TEXT_COLOR_TEXT, TEXT_DEFAULT_CONTENT,
    BUTTON_DEFAULT_WIDTH, BUTTON_DEFAULT_HEIGHT, BUTTON_COLOR_BG,
    BUTTON_COLOR_BORDER, BUTTON_COLOR_TEXT,
    SCROLLBAR_DEFAULT_WIDTH, SCROLLBAR_DEFAULT_HEIGHT,
    SCROLLBAR_COLOR_TRACK, SCROLLBAR_COLOR_THUMB, SCROLLBAR_COLOR_BORDER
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
        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Bold))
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
        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, QFont.Weight.Bold))
        painter.setPen(QPen(self.spring_color))
        label_rect = QRectF(r.left(), r.top() - 14, r.width(), 14)
        painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()


class ArrowWidget(Widget):
    """
    Mũi tên khối bản to (Ánh xạ từ ArrowWidget.java / fatarrow.gif).
    Thân dày hình đa giác khối và đầu mũi tên lớn.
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
        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, QFont.Weight.Bold))
        painter.setPen(QPen(Qt.GlobalColor.white))
        text_w = max(10.0, neck_x - r.left())
        text_rect = QRectF(r.left(), cy - stem_h2, text_w, stem_h2 * 2)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()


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


class BarWidget(Widget):
    """
    Thanh chắn / Thước đo chữ nhật (Ánh xạ từ BarWidget.java / bar.gif).
    """
    PREFIX = SHAPE_PREFIX_BAR

    def __init__(self, name: str = f"{SHAPE_PREFIX_BAR}1", parent=None,
                 width: float = BAR_DEFAULT_WIDTH, height: float = BAR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.fill_color = QColor(BAR_COLOR_FILL)
        self.border_color = QColor(BAR_COLOR_BORDER)
        self.border_width = BAR_BORDER_WIDTH

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, QFont.Weight.Bold))
        painter.setPen(QPen(self.border_color))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()


class TextWidget(Widget):
    """
    Hộp văn bản / Ghi chú trên Canvas (Ánh xạ từ TextWidget.java & TextAreaWidget.java / text.gif).
    """
    PREFIX = SHAPE_PREFIX_TEXT

    def __init__(self, name: str = f"{SHAPE_PREFIX_TEXT}1", parent=None,
                 width: float = TEXT_DEFAULT_WIDTH, height: float = TEXT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.content = TEXT_DEFAULT_CONTENT
        self.text_color = QColor(TEXT_COLOR_TEXT)

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r, 4.0, 4.0)
        else:
            painter.setPen(QPen(QColor(TEXT_COLOR_BORDER), 1.0, Qt.PenStyle.DotLine))
            painter.setBrush(QBrush(QColor(TEXT_COLOR_BG)))
            painter.drawRoundedRect(r, 4.0, 4.0)

        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Normal))
        painter.setPen(QPen(self.text_color))
        display_text = f"{self.name}: {self.content}"
        painter.drawText(r.adjusted(6, 2, -6, -2), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, display_text)

        painter.restore()


class ButtonWidget(Widget):
    """
    Nút bấm tương tác trên Canvas (Ánh xạ từ ButtonWidget.java / button.gif).
    """
    PREFIX = INPUT_PREFIX_BUTTON

    def __init__(self, name: str = f"{INPUT_PREFIX_BUTTON}1", parent=None,
                 width: float = BUTTON_DEFAULT_WIDTH, height: float = BUTTON_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        painter.setBrush(QBrush(QColor(BUTTON_COLOR_BG)))
        painter.setPen(QPen(QColor(BUTTON_COLOR_BORDER), 1.5))
        painter.drawRoundedRect(r, 5.0, 5.0)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 5.0, 5.0)

        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(BUTTON_COLOR_TEXT)))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()


class ScrollbarWidget(Widget):
    """
    Thanh trượt điều khiển số liệu trên Canvas (Ánh xạ từ ScrollbarWidget.java / scrollbar.gif).
    """
    PREFIX = INPUT_PREFIX_SCROLLBAR

    def __init__(self, name: str = f"{INPUT_PREFIX_SCROLLBAR}1", parent=None,
                 width: float = SCROLLBAR_DEFAULT_WIDTH, height: float = SCROLLBAR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # Rãnh trượt (Track)
        painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_TRACK)))
        painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 1.2))
        painter.drawRoundedRect(r, 4.0, 4.0)

        # Con trượt (Thumb) ở giữa
        thumb_w = min(40.0, r.width() * 0.3)
        thumb_rect = QRectF(r.center().x() - thumb_w / 2, r.top() + 2, thumb_w, r.height() - 4)
        painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_THUMB)))
        painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 1.0))
        painter.drawRoundedRect(thumb_rect, 3.0, 3.0)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 4.0, 4.0)

        painter.setFont(QFont(SHAPE_FONT_FAMILY, 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(thumb_rect, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()
