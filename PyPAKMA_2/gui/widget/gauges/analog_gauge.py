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
from gui.widget.resize_handle import FOUR_CORNER_HANDLES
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
from util.text_scale import scaled_font_size, fit_font_size
from util.math_util import format_axis_label
from util.scale_ticks import nice_step


class AnalogGaugeWidget(AbstractGaugeWidget):
    """
    Đồng hồ đo kim tương tự (Ánh xạ từ AnalogGaugeWidget.java).
    Hiển thị mặt đồng hồ tròn với vạch chia độ chính/phụ, kim quay và núm xoay tâm.
    """
    PREFIX = GAUGE_PREFIX_ANALOG
    resize_handle_positions = FOUR_CORNER_HANDLES
    min_resize_width = 76.0
    min_resize_height = 58.0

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

        # 3. Tính toán hình học Skala (cung TRÒN đều R = min(...), không méo elip,
        # căn cân đối theo khung thực tế và chỉ chừa băng đáy khi có nhãn 'text').
        pad_x = max(5.0, min(14.0, r.width() * 0.06))
        pad_top = max(5.0, min(14.0, r.height() * 0.07))
        pad_bottom = max(4.0, min(12.0, r.height() * 0.06))

        text = str(self.model.get("text", "") or "") if hasattr(self, "model") and self.model else ""
        caption_h = 0.0
        caption_font = None
        if text:
            max_cap_h = max(10.0, r.height() * 0.16)
            base_cap_fs = scaled_font_size(ANALOG_FONT_SIZE_LABEL, min(r.width(), r.height()), ANALOG_DEFAULT_HEIGHT)
            cap_fs = fit_font_size(
                ANALOG_FONT_FAMILY, text,
                max(20.0, r.width() - 2.0 * pad_x), max_cap_h,
                base_cap_fs, weight=QFont.Weight.Bold, min_size=5,
            )
            caption_font = QFont(ANALOG_FONT_FAMILY, cap_fs, QFont.Weight.Bold)
            painter.setFont(caption_font)
            caption_h = painter.fontMetrics().height() + 2.0

        span_deg = ANALOG_SPAN_ANGLE
        half_span_rad = math.radians(span_deg / 2.0)
        cos_edge = max(0.25, math.sin(half_span_rad))  # span 120° -> ±60° từ đỉnh -> 0.866
        avail_w = max(24.0, r.width() - 2.0 * pad_x)
        avail_h = max(24.0, r.height() - pad_top - pad_bottom - caption_h)

        # Tổng chiều cao cụm mặt đồng hồ ≈ R + pivot_r (với pivot_r ≈ 0.07 * R).
        rad_from_w = avail_w / (2.0 * cos_edge)
        rad_from_h = avail_h / 1.075
        radius = max(14.0, min(rad_from_w, rad_from_h))
        pivot_r = max(2.5, min(10.0, radius * 0.068))
        dial_h = radius + pivot_r

        cx = r.center().x()
        cy = r.top() + pad_top + (avail_h - dial_h) / 2.0 + radius

        # Vẽ cung nền mảnh nối các vạch chia để mặt đồng hồ gọn, rõ tỉ lệ
        scale_k = max(0.6, min(2.8, radius / 62.0))
        arc_rect = QRectF(cx - radius, cy - radius, 2.0 * radius, 2.0 * radius)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(ANALOG_COLOR_BORDER), max(0.9, 1.1 * scale_k)))
        start_end = ANALOG_START_ANGLE - span_deg
        painter.drawArc(arc_rect, int(round(start_end * 16)), int(round(span_deg * 16)))

        # Vạch chia độ cung tròn từ ANALOG_START_ANGLE (150°)
        val_range = max(0.001, self.max_val - self.min_val)
        tick_sp = self.tick_spacing if self.tick_spacing > 0 else nice_step(val_range / 10.0)
        if tick_sp > val_range * (1.0 + 1e-9):
            # Bước vạch cũ lớn hơn toàn bộ dải min..max (vd đổi 0..100 -> -1..1 mà giữ tickstep=10)
            tick_sp = nice_step(val_range / 10.0)
        num_steps = max(1, int(round(val_range / tick_sp)))
        tick_stride = max(1, num_steps // 120) if num_steps > 120 else 1
        step_deg = span_deg / float(num_steps)
        major_every = max(1, int(self.major_ticks))

        tick_fs = scaled_font_size(ANALOG_FONT_SIZE_TICK, radius, 62.0, min_size=5, max_factor=3.5)
        painter.setFont(QFont(ANALOG_FONT_FAMILY, tick_fs, QFont.Weight.Normal))
        fm = painter.fontMetrics()
        lh = fm.height()

        # Tự giãn nhãn vạch chính nếu khoảng cung giữa hai nhãn quá chật
        sample_lbl = max(
            format_axis_label(self.min_val, tick_sp * major_every),
            format_axis_label(self.max_val, tick_sp * major_every),
            key=len,
        )
        min_arc_gap = fm.horizontalAdvance(sample_lbl) + 6.0
        label_r = radius * 0.71
        step_arc = label_r * math.radians(step_deg)
        k_max = max(1, (num_steps + major_every - 1) // major_every)
        major_arc = step_arc * major_every
        if major_arc <= 0.0:
            label_stride = major_every * k_max
        else:
            k_gap = max(1, math.ceil(min_arc_gap / major_arc))
            label_stride = major_every * min(k_gap, k_max)
            if label_stride < num_steps and (step_arc * label_stride) < min_arc_gap:
                label_stride += major_every

        tick_indices = list(range(0, num_steps + 1, tick_stride))
        if tick_indices[-1] != num_steps:
            tick_indices.append(num_steps)
        last_labeled_idx = -10**9

        for tick_idx in tick_indices:
            is_endpoint = (tick_idx == num_steps)
            cur_deg = ANALOG_START_ANGLE - tick_idx * step_deg
            rad = math.radians(cur_deg)
            cos_a = math.cos(rad)
            sin_a = math.sin(rad)

            p_out = QPointF(cx + cos_a * radius, cy - sin_a * radius)
            is_major = (tick_idx % major_every == 0) or is_endpoint
            factor = 0.85 if is_major else 0.925
            p_in = QPointF(cx + cos_a * (radius * factor), cy - sin_a * (radius * factor))

            pen_w = max(0.7, (1.4 if is_major else 0.85) * scale_k)
            painter.setPen(QPen(QColor(ANALOG_COLOR_TICK_MAJOR if is_major else ANALOG_COLOR_TICK_MINOR), pen_w))
            painter.drawLine(p_in, p_out)

            draw_lbl = is_major and (tick_idx % label_stride == 0)
            if not draw_lbl and is_endpoint and (step_arc * (tick_idx - last_labeled_idx)) >= min_arc_gap:
                draw_lbl = True
            if draw_lbl:
                last_labeled_idx = tick_idx
                tick_val = self.max_val if is_endpoint else (self.min_val + tick_idx * tick_sp)
                val_str = format_axis_label(tick_val, tick_sp * label_stride)
                tc_x = cx + cos_a * label_r
                tc_y = cy - sin_a * label_r
                lw = fm.horizontalAdvance(val_str) + 4.0
                painter.setPen(QPen(QColor(ANALOG_COLOR_TEXT), 1.0))
                painter.drawText(QRectF(tc_x - lw / 2.0, tc_y - lh / 2.0, lw, lh),
                                 Qt.AlignmentFlag.AlignCenter, val_str)

        # 4. Vẽ kim chỉ thị (Pointer)
        clamped_val = max(self.min_val, min(self.max_val, self.value))
        ratio = (clamped_val - self.min_val) / val_range
        needle_deg = ANALOG_START_ANGLE - ratio * span_deg
        n_rad = math.radians(needle_deg)
        nx = cx + math.cos(n_rad) * (radius * 0.88)
        ny = cy - math.sin(n_rad) * (radius * 0.88)

        needle_pen = QPen(QColor(ANALOG_COLOR_NEEDLE), max(1.2, 1.8 * scale_k),
                          Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(needle_pen)
        painter.drawLine(QPointF(cx, cy), QPointF(nx, ny))

        # Núm xoay tâm đồng hồ tỉ lệ theo bán kính
        painter.setBrush(QBrush(QColor(ANALOG_COLOR_PIVOT)))
        painter.setPen(QPen(QColor(ANALOG_COLOR_LABEL), max(0.8, 0.9 * scale_k)))
        painter.drawEllipse(QPointF(cx, cy), pivot_r, pivot_r)

        # 5. Nhãn mô tả (chỉ hiển thị nếu người dùng cấu hình 'text' trong model)
        if text and caption_font is not None:
            painter.setFont(caption_font)
            painter.setPen(QPen(QColor(ANALOG_COLOR_LABEL)))
            cap_lh = painter.fontMetrics().height()
            painter.drawText(
                QRectF(r.left() + pad_x, r.bottom() - pad_bottom - cap_lh, avail_w, cap_lh),
                Qt.AlignmentFlag.AlignCenter, text,
            )

        painter.restore()
