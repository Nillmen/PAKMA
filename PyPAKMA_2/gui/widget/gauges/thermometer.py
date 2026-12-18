"""
Ánh xạ từ ThermometerWidget.java.
Nhiệt kế thủy ngân hiển thị cột chất lỏng và bầu nhiệt độ.
"""
import math
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont
)

from util.scale_ticks import nice_step
from gui.widget.gauges.abstract_gauge import AbstractGaugeWidget
from gui.widget.resize_handle import FOUR_CORNER_HANDLES
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_THERM,
    THERM_DEFAULT_WIDTH, THERM_DEFAULT_HEIGHT, THERM_DEFAULT_VALUE,
    THERM_DEFAULT_MIN, THERM_DEFAULT_MAX, THERM_DEFAULT_UNIT,
    THERM_COLOR_BG, THERM_COLOR_BORDER, THERM_COLOR_TUBE,
    THERM_COLOR_TUBE_BORDER, THERM_COLOR_MERCURY, THERM_COLOR_BULB_BORDER,
    THERM_COLOR_TICK, THERM_COLOR_TICK_TEXT, THERM_COLOR_HEADER,
    THERM_TUBE_WIDTH, THERM_BULB_RADIUS, THERM_NUM_TICKS,
    THERM_FONT_FAMILY, THERM_FONT_SIZE_TICK, THERM_FONT_SIZE_HEADER,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES,
    ATTR_MIN, ATTR_MAX, ATTR_VALUE, ATTR_TICKSTEP, ATTR_TICKRATIO,
)
from util.dash_utils import parse_dash_pattern
from util.math_util import format_axis_label
from util.shape_style import border_width
from util.text_scale import scaled_font_size, fit_font_size


class ThermometerWidget(AbstractGaugeWidget):
    """
    Nhiệt kế thủy ngân hiển thị cột chất lỏng và bầu nhiệt (Ánh xạ từ ThermometerWidget.java).
    """
    PREFIX = GAUGE_PREFIX_THERM
    resize_handle_positions = FOUR_CORNER_HANDLES
    min_resize_width = 48.0
    min_resize_height = 80.0

    def __init__(self, name: str = f"{GAUGE_PREFIX_THERM}1", parent=None,
                 width: float = THERM_DEFAULT_WIDTH, height: float = THERM_DEFAULT_HEIGHT):
        super().__init__(
            name=name, parent=parent, width=width, height=height,
            min_val=THERM_DEFAULT_MIN, max_val=THERM_DEFAULT_MAX,
            default_val=THERM_DEFAULT_VALUE, unit=THERM_DEFAULT_UNIT
        )
        # Bau tron + ong -> keo goc phai gi ti le (khong bi méo bau/bong ong).
        self.keep_aspect_ratio = True
        self.tick_spacing = (THERM_DEFAULT_MAX - THERM_DEFAULT_MIN) / float(THERM_NUM_TICKS)
        self.major_ticks = 1
        self.fill_color = QColor(THERM_COLOR_BG)
        self.border_color = QColor(THERM_COLOR_BORDER)
        self.border_width = 1.2

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)
            if ATTR_MIN not in self.model.data:
                self.model.put(ATTR_MIN, THERM_DEFAULT_MIN)
            if ATTR_MAX not in self.model.data:
                self.model.put(ATTR_MAX, THERM_DEFAULT_MAX)
            if ATTR_VALUE not in self.model.data:
                self.model.put(ATTR_VALUE, THERM_DEFAULT_VALUE)
            if ATTR_TICKSTEP not in self.model.data:
                self.model.put(ATTR_TICKSTEP, self.tick_spacing)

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

        # 1. Thân bảng nền (áp dụng màu nền / viền / nét đứt từ tab Display nếu có)
        bg_col = QColor(THERM_COLOR_BG)
        b_col = QColor(THERM_COLOR_BORDER)
        b_w = 1.2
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
            b_w = border_width(self.model, 1.2)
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
        painter.drawRoundedRect(r, 6.0, 6.0)

        # 2. Khung viền đứt đoạn khi chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 6.0, 6.0)

        # 3. Tính toán hình học tỉ lệ theo khung thực tế & căn giữa cụm ống + vạch + số
        pad_x = max(3.0, min(12.0, r.width() * 0.08))
        pad_y = max(3.0, min(12.0, r.height() * 0.04))

        val_range = max(0.001, self.max_val - self.min_val)
        default_step = val_range / float(THERM_NUM_TICKS)
        raw_step = None
        major_every = 1
        if hasattr(self, "model") and self.model:
            raw_step = self.model.get(ATTR_TICKSTEP, self.model.get("tickSpacing", None))
            raw_ratio = self.model.get(ATTR_TICKRATIO, self.model.get("majorTicks", None))
            if raw_ratio is not None:
                try:
                    major_every = max(1, int(float(raw_ratio)))
                except (TypeError, ValueError):
                    major_every = 1
        try:
            tick_step = float(raw_step) if raw_step is not None else default_step
        except (TypeError, ValueError):
            tick_step = default_step
        if tick_step <= 0 or tick_step > val_range * (1.0 + 1e-9):
            tick_step = nice_step(val_range / 10.0)

        num_ticks = max(1, int(round(val_range / tick_step)))
        tick_stride = max(1, num_ticks // 120) if num_ticks > 120 else 1

        # Tiêu đề (chỉ dành khoảng trống phía trên khi có 'text')
        text = str(self.model.get("text", "") or "") if hasattr(self, "model") and self.model else ""
        hdr_h = 0.0
        hdr_font = None
        if text:
            max_hdr_h = max(10.0, r.height() * 0.12)
            base_hdr_fs = scaled_font_size(
                THERM_FONT_SIZE_HEADER,
                min(r.height(), r.width() * (THERM_DEFAULT_HEIGHT / THERM_DEFAULT_WIDTH)),
                THERM_DEFAULT_HEIGHT,
                min_size=5,
            )
            hdr_fs = fit_font_size(
                THERM_FONT_FAMILY, text,
                max(16.0, r.width() - 2.0 * pad_x), max_hdr_h,
                base_hdr_fs, weight=QFont.Weight.Bold, min_size=5,
            )
            hdr_font = QFont(THERM_FONT_FAMILY, hdr_fs, QFont.Weight.Bold)
            painter.setFont(hdr_font)
            hdr_h = painter.fontMetrics().height() + max(2.0, pad_y * 0.6)

        scale_k = min(r.width() / THERM_DEFAULT_WIDTH, r.height() / THERM_DEFAULT_HEIGHT)
        bulb_radius = max(4.5, min(r.width() * 0.17, r.height() * 0.085, THERM_BULB_RADIUS * max(0.7, scale_k * 1.15)))
        tube_w = max(3.5, bulb_radius * (THERM_TUBE_WIDTH / THERM_BULB_RADIUS))
        tick_gap = max(2.0, bulb_radius * 0.35)
        tick_major_len = max(4.0, bulb_radius * 0.65)
        tick_minor_len = tick_major_len * 0.58
        lbl_gap = max(2.0, bulb_radius * 0.25)

        sample_lbl = max(
            format_axis_label(self.min_val, tick_step * major_every),
            format_axis_label(self.max_val, tick_step * major_every),
            key=len,
        )
        avail_lbl_w = max(
            14.0,
            r.width() - 2.0 * pad_x - bulb_radius - tube_w / 2.0 - tick_gap - tick_major_len - lbl_gap,
        )
        base_tick_fs = scaled_font_size(
            THERM_FONT_SIZE_TICK,
            min(r.height(), r.width() * (THERM_DEFAULT_HEIGHT / THERM_DEFAULT_WIDTH)),
            THERM_DEFAULT_HEIGHT,
            min_size=5,
        )
        tick_fs = fit_font_size(
            THERM_FONT_FAMILY, sample_lbl, avail_lbl_w, max(10.0, r.height() * 0.14),
            base_tick_fs, weight=QFont.Weight.Normal, min_size=5,
        )
        tick_font = QFont(THERM_FONT_FAMILY, tick_fs, QFont.Weight.Normal)
        painter.setFont(tick_font)
        fm = painter.fontMetrics()
        lh = fm.height()

        tube_top = r.top() + pad_y + (hdr_h if text else lh * 0.45)
        bulb_y = r.bottom() - pad_y - bulb_radius
        if bulb_y - tube_top < 8.0:
            tube_top = max(r.top() + 2.0, bulb_y - 8.0)
        tube_h = max(8.0, bulb_y - tube_top)

        # Căn giữa ngang toàn bộ cụm (bầu + vạch + nhãn số rộng nhất) trong khung r
        widest_lbl = max(
            fm.horizontalAdvance(format_axis_label(self.min_val, tick_step * major_every)),
            fm.horizontalAdvance(format_axis_label(self.max_val, tick_step * major_every)),
        ) + 2.0
        right_extent = max(bulb_radius, tube_w / 2.0 + tick_gap + tick_major_len + lbl_gap + min(widest_lbl, avail_lbl_w))
        group_w = bulb_radius + right_extent
        cx = r.left() + max(pad_x, (r.width() - group_w) / 2.0) + bulb_radius
        pen_scale = max(0.75, min(2.4, scale_k))

        # Ống thủy tinh nền xám nhạt
        tube_rect = QRectF(cx - tube_w / 2.0, tube_top, tube_w, tube_h)
        painter.setBrush(QBrush(QColor(THERM_COLOR_TUBE)))
        painter.setPen(QPen(QColor(THERM_COLOR_TUBE_BORDER), pen_scale))
        painter.drawRoundedRect(tube_rect, tube_w / 2.0, tube_w / 2.0)

        # Tính chiều cao cột thủy ngân theo giá trị
        clamped_val = max(self.min_val, min(self.max_val, self.value))
        ratio = (clamped_val - self.min_val) / val_range
        column_h = tube_h * ratio
        column_top = bulb_y - column_h

        # Cột thủy ngân đỏ
        if column_h > 0:
            merc_rect = QRectF(cx - tube_w / 2.0, column_top, tube_w, column_h)
            painter.setBrush(QBrush(QColor(THERM_COLOR_MERCURY)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(merc_rect, tube_w / 2.0, tube_w / 2.0)

        # Bầu thủy ngân tròn phía dưới
        painter.setBrush(QBrush(QColor(THERM_COLOR_MERCURY)))
        painter.setPen(QPen(QColor(THERM_COLOR_BULB_BORDER), pen_scale))
        painter.drawEllipse(QPointF(cx, bulb_y), bulb_radius, bulb_radius)

        # 4. Vẽ các vạch chia độ và số đo bên phải cột (áp dụng tickstep / tickratio)
        scale_x = cx + tube_w / 2.0 + tick_gap
        painter.setFont(tick_font)
        k_max = max(1, (num_ticks + major_every - 1) // major_every)
        min_lbl_h = lh + 2.0
        major_h_gap = (tube_h * major_every) / float(max(1, num_ticks))
        if major_h_gap <= 0.0:
            label_stride = major_every * k_max
        else:
            k_gap = max(1, math.ceil(min_lbl_h / major_h_gap))
            label_stride = major_every * min(k_gap, k_max)
            if label_stride < num_ticks and (tube_h / max(1.0, num_ticks / float(label_stride))) < min_lbl_h:
                label_stride += major_every

        tick_indices = list(range(0, num_ticks + 1, tick_stride))
        if tick_indices[-1] != num_ticks:
            tick_indices.append(num_ticks)
        last_labeled_idx = -10**9

        for i in tick_indices:
            is_endpoint = (i == num_ticks)
            t_ratio = 1.0 if is_endpoint else min(1.0, (i * tick_step) / val_range)
            ty = bulb_y - tube_h * t_ratio
            tick_val = self.max_val if is_endpoint else (self.min_val + i * tick_step)
            is_major = (i % major_every == 0) or is_endpoint

            t_len = tick_major_len if is_major else tick_minor_len
            painter.setPen(QPen(QColor(THERM_COLOR_TICK), (1.2 if is_major else 0.8) * pen_scale))
            painter.drawLine(QPointF(scale_x, ty), QPointF(scale_x + t_len, ty))

            draw_lbl = (i % label_stride == 0) or (
                is_endpoint and (tube_h * (i - last_labeled_idx) / float(max(1, num_ticks))) >= min_lbl_h
            )
            if draw_lbl:
                last_labeled_idx = i
                painter.setPen(QPen(QColor(THERM_COLOR_TICK_TEXT)))
                val_txt = format_axis_label(tick_val, tick_step * label_stride)
                painter.drawText(
                    QRectF(scale_x + tick_major_len + lbl_gap, ty - lh / 2.0, fm.horizontalAdvance(val_txt) + 4.0, lh),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, val_txt,
                )

        # 5. Tiêu đề mô tả (chỉ hiển thị nếu người dùng cấu hình 'text' trong model)
        if text and hdr_font is not None:
            painter.setFont(hdr_font)
            painter.setPen(QPen(QColor(THERM_COLOR_HEADER)))
            h_lh = painter.fontMetrics().height()
            painter.drawText(
                QRectF(r.left() + pad_x, r.top() + pad_y, max(8.0, r.width() - 2.0 * pad_x), h_lh),
                Qt.AlignmentFlag.AlignCenter, text,
            )

        painter.restore()
