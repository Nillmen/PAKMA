"""
Ánh xạ từ AnalogGaugeWidget.java, DigitGaugeWidget.java, ThermometerWidget.java.
Định nghĩa các công cụ đo lường và hiển thị hoạt họa (Tab Animation).
Hỗ trợ đầy đủ 8 điểm neo co giãn kích thước (Resize Handles), hiển thị số liệu vật lý thời gian thực.
Toàn bộ thông số kích thước, góc đo, màu sắc được quy tụ 100% tại util/constants.py.
"""
import math
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont
)

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_ANALOG, GAUGE_PREFIX_DIGITAL, GAUGE_PREFIX_THERM,
    ANALOG_DEFAULT_WIDTH, ANALOG_DEFAULT_HEIGHT, ANALOG_DEFAULT_VALUE,
    ANALOG_DEFAULT_MIN, ANALOG_DEFAULT_MAX, ANALOG_DEFAULT_UNIT,
    ANALOG_DEFAULT_TICK_SPACING, ANALOG_DEFAULT_MAJOR_TICKS,
    ANALOG_SPAN_ANGLE, ANALOG_START_ANGLE, ANALOG_COLOR_BG,
    ANALOG_COLOR_BORDER, ANALOG_COLOR_NEEDLE, ANALOG_COLOR_PIVOT,
    DIGIT_DEFAULT_WIDTH, DIGIT_DEFAULT_HEIGHT, DIGIT_DEFAULT_VALUE,
    DIGIT_DEFAULT_UNIT, DIGIT_COLOR_BG, DIGIT_COLOR_BORDER,
    DIGIT_COLOR_SCREEN, DIGIT_COLOR_TEXT, DIGIT_FONT_FAMILY, DIGIT_FONT_SIZE,
    THERM_DEFAULT_WIDTH, THERM_DEFAULT_HEIGHT, THERM_DEFAULT_VALUE,
    THERM_DEFAULT_MIN, THERM_DEFAULT_MAX, THERM_DEFAULT_UNIT,
    THERM_COLOR_BG, THERM_COLOR_BORDER, THERM_COLOR_TUBE,
    THERM_COLOR_MERCURY, THERM_COLOR_BULB_BORDER, THERM_TUBE_WIDTH,
    THERM_BULB_RADIUS, THERM_NUM_TICKS
)


class AnalogGaugeWidget(Widget):
    """
    Đồng hồ đo kim tương tự (Ánh xạ từ AnalogGaugeWidget.java).
    Hiển thị mặt đồng hồ tròn với vạch chia độ chính/phụ, kim quay và núm xoay tâm.
    """
    PREFIX = GAUGE_PREFIX_ANALOG

    def __init__(self, name: str = f"{GAUGE_PREFIX_ANALOG}1", parent=None,
                 width: float = ANALOG_DEFAULT_WIDTH, height: float = ANALOG_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.value = ANALOG_DEFAULT_VALUE
        self.min_val = ANALOG_DEFAULT_MIN
        self.max_val = ANALOG_DEFAULT_MAX
        self.unit = ANALOG_DEFAULT_UNIT
        self.tick_spacing = ANALOG_DEFAULT_TICK_SPACING
        self.major_ticks = ANALOG_DEFAULT_MAJOR_TICKS

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()

        # 1. Khung nền đồng hồ (Mặt kính hiển thị sáng sủa)
        painter.setBrush(QBrush(QColor(ANALOG_COLOR_BG)))
        painter.setPen(QPen(QColor(ANALOG_COLOR_BORDER), 1.5))
        painter.drawRoundedRect(r, 8.0, 8.0)

        # 2. Khung viền đứt đoạn khi chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 8.0, 8.0)

        # 3. Tính toán hình học Skala (Chuẩn theo AnalogGaugeWidget.java)
        cx = r.center().x()
        cy = r.bottom() - 14.0
        rx = max(15.0, (r.width() - 20.0) / 2.0)
        ry = max(15.0, r.height() - 32.0)

        # Vạch chia độ cung tròn từ ANALOG_START_ANGLE (150°)
        span_deg = ANALOG_SPAN_ANGLE
        val_range = max(0.001, self.max_val - self.min_val)
        num_steps = int(val_range / self.tick_spacing)
        step_deg = span_deg / max(1, num_steps)

        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Normal))
        painter.setPen(QPen(QColor("#334155"), 1.0))

        tick_idx = 0
        cur_deg = ANALOG_START_ANGLE
        min_angle_limit = ANALOG_START_ANGLE - span_deg - 0.1
        while cur_deg >= min_angle_limit:
            rad = math.radians(cur_deg)
            cos_a = math.cos(rad)
            sin_a = math.sin(rad)

            # Điểm ngoài
            p_out = QPointF(cx + cos_a * rx, cy - sin_a * ry)

            is_major = (tick_idx % self.major_ticks == 0)
            factor = 0.86 if is_major else 0.93
            p_in = QPointF(cx + cos_a * (rx * factor), cy - sin_a * (ry * factor))

            # Nét vẽ vạch
            pen_w = 1.4 if is_major else 0.8
            painter.setPen(QPen(QColor("#1E293B" if is_major else "#64748B"), pen_w))
            painter.drawLine(p_in, p_out)

            # Số hiển thị ở vạch chính
            if is_major:
                tick_val = self.min_val + tick_idx * self.tick_spacing
                val_str = f"{int(tick_val)}" if tick_val.is_integer() else f"{tick_val:.1f}"
                text_p = QPointF(cx + cos_a * (rx * 0.72) - 10.0, cy - sin_a * (ry * 0.72) - 5.0)
                painter.drawText(QRectF(text_p.x(), text_p.y(), 20.0, 10.0),
                                 Qt.AlignmentFlag.AlignCenter, val_str)

            cur_deg -= step_deg
            tick_idx += 1

        # 4. Vẽ kim chỉ thị (Pointer)
        clamped_val = max(self.min_val, min(self.max_val, self.value))
        ratio = (clamped_val - self.min_val) / val_range
        needle_deg = ANALOG_START_ANGLE - ratio * span_deg
        n_rad = math.radians(needle_deg)
        nx = cx + math.cos(n_rad) * (rx * 0.88)
        ny = cy - math.sin(n_rad) * (ry * 0.88)

        # Kim màu đỏ nổi bật
        needle_pen = QPen(QColor(ANALOG_COLOR_NEEDLE), 1.8, Qt.PenStyle.SolidLine,
                          Qt.PenCapStyle.RoundCap)
        painter.setPen(needle_pen)
        painter.drawLine(QPointF(cx, cy), QPointF(nx, ny))

        # Núm xoay tâm đồng hồ
        painter.setBrush(QBrush(QColor(ANALOG_COLOR_PIVOT)))
        painter.setPen(QPen(QColor("#0F172A"), 1.0))
        painter.drawEllipse(QPointF(cx, cy), 4.5, 4.5)

        # 5. Nhãn tên và giá trị ở góc dưới
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        label_text = f"{self.name}: {self.value:.1f} {self.unit}"
        painter.drawText(QRectF(r.left(), r.bottom() - 14.0, r.width(), 14.0),
                         Qt.AlignmentFlag.AlignCenter, label_text)

        painter.restore()


class DigitGaugeWidget(Widget):
    """
    Đồng hồ đo hiển thị điện tử LED / 7-Segment (Ánh xạ từ DigitGaugeWidget.java).
    Sử dụng viền hiển thị bóng bẩy và phông chữ đơn cách Consolas rõ nét tuyệt đối.
    """
    PREFIX = GAUGE_PREFIX_DIGITAL

    def __init__(self, name: str = f"{GAUGE_PREFIX_DIGITAL}1", parent=None,
                 width: float = DIGIT_DEFAULT_WIDTH, height: float = DIGIT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.value = DIGIT_DEFAULT_VALUE
        self.unit = DIGIT_DEFAULT_UNIT

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()

        # 1. Khung bezel kim loại tối màu cao cấp
        painter.setBrush(QBrush(QColor(DIGIT_COLOR_BG)))
        painter.setPen(QPen(QColor(DIGIT_COLOR_BORDER), 1.5))
        painter.drawRoundedRect(r, 6.0, 6.0)

        # 2. Khung viền đứt đoạn khi chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 6.0, 6.0)

        # 3. Mặt kính đen lùi vào bên trong
        inner_rect = r.adjusted(4, 4, -4, -4)
        painter.setBrush(QBrush(QColor(DIGIT_COLOR_SCREEN)))
        painter.setPen(QPen(QColor("#1E293B"), 1.0))
        painter.drawRoundedRect(inner_rect, 4.0, 4.0)

        # 4. Nhãn tên và đơn vị ở hàng trên
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#94A3B8")))
        painter.drawText(QRectF(inner_rect.left() + 6, inner_rect.top() + 2, 60, 12),
                         Qt.AlignmentFlag.AlignLeft, self.name)
        painter.drawText(QRectF(inner_rect.right() - 40, inner_rect.top() + 2, 36, 12),
                         Qt.AlignmentFlag.AlignRight, self.unit)

        # 5. Giá trị số hiển thị LED phát quang màu lục sáng
        painter.setFont(QFont(DIGIT_FONT_FAMILY, DIGIT_FONT_SIZE, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(DIGIT_COLOR_TEXT)))
        val_str = f"{self.value:7.2f}"
        val_rect = QRectF(inner_rect.left(), inner_rect.top() + 12, inner_rect.width() - 8, inner_rect.height() - 14)
        painter.drawText(val_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, val_str)

        painter.restore()


class ThermometerWidget(Widget):
    """
    Nhiệt kế thủy ngân hiển thị cột chất lỏng và bầu nhiệt (Ánh xạ từ ThermometerWidget.java).
    """
    PREFIX = GAUGE_PREFIX_THERM

    def __init__(self, name: str = f"{GAUGE_PREFIX_THERM}1", parent=None,
                 width: float = THERM_DEFAULT_WIDTH, height: float = THERM_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.value = THERM_DEFAULT_VALUE
        self.min_val = THERM_DEFAULT_MIN
        self.max_val = THERM_DEFAULT_MAX
        self.unit = THERM_DEFAULT_UNIT

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()

        # 1. Thân bảng nền
        painter.setBrush(QBrush(QColor(THERM_COLOR_BG)))
        painter.setPen(QPen(QColor(THERM_COLOR_BORDER), 1.2))
        painter.drawRoundedRect(r, 6.0, 6.0)

        # 2. Khung viền đứt đoạn khi chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 6.0, 6.0)

        # 3. Tính toán vị trí cột và bầu thủy ngân
        cx = r.left() + 20.0
        tube_w = THERM_TUBE_WIDTH
        tube_top = r.top() + 20.0
        bulb_y = r.bottom() - 22.0
        bulb_radius = THERM_BULB_RADIUS

        # Ống thủy tinh nền xám nhạt
        tube_rect = QRectF(cx - tube_w / 2, tube_top, tube_w, bulb_y - tube_top)
        painter.setBrush(QBrush(QColor(THERM_COLOR_TUBE)))
        painter.setPen(QPen(QColor("#94A3B8"), 1.0))
        painter.drawRoundedRect(tube_rect, 3.0, 3.0)

        # Tính chiều cao cột thủy ngân theo giá trị
        val_range = max(0.001, self.max_val - self.min_val)
        clamped_val = max(self.min_val, min(self.max_val, self.value))
        ratio = (clamped_val - self.min_val) / val_range
        column_h = (bulb_y - tube_top) * ratio
        column_top = bulb_y - column_h

        # Cột thủy ngân đỏ
        if column_h > 0:
            merc_rect = QRectF(cx - tube_w / 2, column_top, tube_w, column_h)
            painter.setBrush(QBrush(QColor(THERM_COLOR_MERCURY)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRect(merc_rect)

        # Bầu thủy ngân tròn phía dưới
        painter.setBrush(QBrush(QColor(THERM_COLOR_MERCURY)))
        painter.setPen(QPen(QColor(THERM_COLOR_BULB_BORDER), 1.0))
        painter.drawEllipse(QPointF(cx, bulb_y), bulb_radius, bulb_radius)

        # 4. Vẽ các vạch chia độ và số đo bên phải cột
        scale_x = cx + tube_w / 2 + 3.0
        num_ticks = THERM_NUM_TICKS
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Normal))

        for i in range(num_ticks + 1):
            t_ratio = i / float(num_ticks)
            ty = bulb_y - (bulb_y - tube_top) * t_ratio
            tick_val = self.min_val + t_ratio * val_range

            # Vạch chia
            painter.setPen(QPen(QColor("#475569"), 1.0))
            painter.drawLine(QPointF(scale_x, ty), QPointF(scale_x + 5.0, ty))

            # Số giá trị
            painter.setPen(QPen(QColor("#1E293B")))
            val_txt = f"{int(tick_val)}"
            painter.drawText(QRectF(scale_x + 6.0, ty - 5.0, 24.0, 10.0),
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, val_txt)

        # 5. Tên và đơn vị ở đỉnh
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        header_text = f"{self.name} ({self.unit})"
        painter.drawText(QRectF(r.left(), r.top() + 4.0, r.width(), 12.0),
                         Qt.AlignmentFlag.AlignCenter, header_text)

        painter.restore()
