"""
Ánh xạ từ AnalogGaugeWidget.java.
Đồng hồ đo kim tương tự với mặt đồng hồ tròn, vạch chia độ chính/phụ, kim quay và núm xoay tâm.
"""
import math
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont
)

from gui.widget.gauges.abstract_gauge import AbstractGaugeWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_ANALOG,
    ANALOG_DEFAULT_WIDTH, ANALOG_DEFAULT_HEIGHT, ANALOG_DEFAULT_VALUE,
    ANALOG_DEFAULT_MIN, ANALOG_DEFAULT_MAX, ANALOG_DEFAULT_UNIT,
    ANALOG_DEFAULT_TICK_SPACING, ANALOG_DEFAULT_MAJOR_TICKS,
    ANALOG_SPAN_ANGLE, ANALOG_START_ANGLE, ANALOG_COLOR_BG,
    ANALOG_COLOR_BORDER, ANALOG_COLOR_NEEDLE, ANALOG_COLOR_PIVOT,
    ANALOG_COLOR_TICK_MAJOR, ANALOG_COLOR_TICK_MINOR,
    ANALOG_COLOR_TEXT, ANALOG_COLOR_LABEL,
    ANALOG_FONT_FAMILY, ANALOG_FONT_SIZE_TICK, ANALOG_FONT_SIZE_LABEL,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES,
    ATTR_MIN, ATTR_MAX, ATTR_VALUE, ATTR_TICKSTEP,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width
from util.text_scale import scaled_font_size
from util.math_util import format_axis_label


class AnalogGaugeWidget(AbstractGaugeWidget):
    """
    Đồng hồ đo kim tương tự (Ánh xạ từ AnalogGaugeWidget.java).
    Hiển thị mặt đồng hồ tròn với vạch chia độ chính/phụ, kim quay và núm xoay tâm.
    """
    PREFIX = GAUGE_PREFIX_ANALOG

    def __init__(self, name: str = f"{GAUGE_PREFIX_ANALOG}1", parent=None,
                 width: float = ANALOG_DEFAULT_WIDTH, height: float = ANALOG_DEFAULT_HEIGHT):
        super().__init__(
            name=name, parent=parent, width=width, height=height,
            min_val=ANALOG_DEFAULT_MIN, max_val=ANALOG_DEFAULT_MAX,
            default_val=ANALOG_DEFAULT_VALUE, unit=ANALOG_DEFAULT_UNIT
        )
        self.tick_spacing = ANALOG_DEFAULT_TICK_SPACING
        self.major_ticks = ANALOG_DEFAULT_MAJOR_TICKS
        # Mat dong ho TRON -> keo goc phai gi ti le (khong bi elip).
        self.keep_aspect_ratio = True
        self.fill_color = QColor(ANALOG_COLOR_BG)
        self.border_color = QColor(ANALOG_COLOR_BORDER)
        self.border_width = 1.5

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)
            if ATTR_MIN not in self.model.data:
                self.model.put(ATTR_MIN, ANALOG_DEFAULT_MIN)
            if ATTR_MAX not in self.model.data:
                self.model.put(ATTR_MAX, ANALOG_DEFAULT_MAX)
            if ATTR_VALUE not in self.model.data:
                self.model.put(ATTR_VALUE, ANALOG_DEFAULT_VALUE)
            if ATTR_TICKSTEP not in self.model.data:
                self.model.put(ATTR_TICKSTEP, ANALOG_DEFAULT_TICK_SPACING)

        self._init_handles()

    def create_property_dialog(self, parent=None):
        if not hasattr(self, "model") or not self.model:
            return None
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.scaled_gauge_dialog_sheet import ScaledGaugeDialogSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(ScaledGaugeDialogSheet(pd))
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()

        # 1. Khung nền đồng hồ (áp dụng màu nền / viền / nét đứt từ tab Display nếu có)
        bg_col = QColor(ANALOG_COLOR_BG)
        b_col = QColor(ANALOG_COLOR_BORDER)
        b_w = 1.5
        dash_pattern = []
        anim = getattr(self, "_anim_color", None)
        if isinstance(anim, QColor) and anim.isValid():
            bg_col = QColor(anim)
        elif hasattr(self, "model") and self.model:
            mc = get_color(self.model, ATTR_COLOR, None)
            if mc:
                bg_col = QColor(mc)
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = QColor(bc)
            b_w = border_width(self.model, 1.5)
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dash_pattern = parse_dash_pattern(ds)
        painter.setBrush(QBrush(bg_col))
        if b_w > 0:
            frame_pen = QPen(b_col, b_w)
            if dash_pattern:
                frame_pen.setDashPattern(dash_pattern)
            painter.setPen(frame_pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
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

        tick_fs = scaled_font_size(ANALOG_FONT_SIZE_TICK, r.height(), ANALOG_DEFAULT_HEIGHT)
        painter.setFont(QFont(ANALOG_FONT_FAMILY, tick_fs, QFont.Weight.Normal))
        painter.setPen(QPen(QColor(ANALOG_COLOR_TEXT), 1.0))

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
            painter.setPen(QPen(QColor(ANALOG_COLOR_TICK_MAJOR if is_major else ANALOG_COLOR_TICK_MINOR), pen_w))
            painter.drawLine(p_in, p_out)

            # Số hiển thị ở vạch chính
            if is_major:
                tick_val = self.min_val + tick_idx * self.tick_spacing
                # Nhãn vạch chính: bước giữa hai nhãn = tick_spacing * major_ticks,
                # đủ chữ số thập phân để nhãn không trùng nhau ở thang nhỏ.
                val_str = format_axis_label(
                    tick_val, self.tick_spacing * max(1, self.major_ticks))
                tc_x = cx + cos_a * (rx * 0.72)
                tc_y = cy - sin_a * (ry * 0.72)
                fm = painter.fontMetrics()
                lw = fm.horizontalAdvance(val_str) + 4
                lh = fm.height()
                painter.drawText(QRectF(tc_x - lw / 2, tc_y - lh / 2, lw, lh),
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
        painter.setPen(QPen(QColor(ANALOG_COLOR_LABEL), 1.0))
        painter.drawEllipse(QPointF(cx, cy), 4.5, 4.5)

        # 5. Nhãn mô tả (chỉ hiển thị nếu người dùng cấu hình 'text' trong model, không hiển thị tên biến nội bộ)
        text = self.model.get("text", "")
        if text:
            painter.setFont(QFont(ANALOG_FONT_FAMILY, scaled_font_size(ANALOG_FONT_SIZE_LABEL, r.height(), ANALOG_DEFAULT_HEIGHT), QFont.Weight.Bold))
            painter.setPen(QPen(QColor(ANALOG_COLOR_LABEL)))
            # Chiều cao = đúng dòng chữ đo được (không dùng 14 cố định) -> phóng to không cắt chữ.
            lh = painter.fontMetrics().height()
            painter.drawText(QRectF(r.left(), r.bottom() - lh - 2.0, r.width(), lh),
                             Qt.AlignmentFlag.AlignCenter, str(text))

        painter.restore()
