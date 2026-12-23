"""
Ánh xạ từ LinearGaugeWidget.java & ScaledGaugeWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.gauges.
Thước đo mức thẳng (Linear Gauge) có vạch chia độ chính/phụ, nhãn số và kim chỉ mức.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF

from gui.widget.gauges.abstract_gauge import AbstractGaugeWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    GAUGE_PREFIX_LINEAR, LINEAR_GAUGE_DEFAULT_WIDTH, LINEAR_GAUGE_DEFAULT_HEIGHT,
    LINEAR_GAUGE_MIN, LINEAR_GAUGE_MAX,
    LINEAR_GAUGE_COLOR_BG, LINEAR_GAUGE_COLOR_BORDER, LINEAR_GAUGE_COLOR_NEEDLE,
    LINEAR_GAUGE_COLOR_TICK_MAJOR, LINEAR_GAUGE_COLOR_TICK_MINOR,
    LINEAR_GAUGE_COLOR_VALUE_BAR, LINEAR_GAUGE_COLOR_TEXT,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width
from util.text_scale import scaled_font_size, fit_font_size
from util.math_util import format_axis_label
from util.scale_ticks import nice_step


class LinearGaugeWidget(AbstractGaugeWidget):
    """
    Thước đo mức thẳng (Ánh xạ từ LinearGaugeWidget.java / lingauge.gif).
    """
    PREFIX = GAUGE_PREFIX_LINEAR
    min_resize_width = 84.0
    min_resize_height = 36.0
    min_aspect_ratio = 1.8
    max_aspect_ratio = 10.0

    def __init__(self, name: str = f"{GAUGE_PREFIX_LINEAR}1", parent: QWidget = None,
                 width: float = LINEAR_GAUGE_DEFAULT_WIDTH, height: float = LINEAR_GAUGE_DEFAULT_HEIGHT,
                 min_val: float = LINEAR_GAUGE_MIN, max_val: float = LINEAR_GAUGE_MAX,
                 default_val: float = 35.0, unit: str = "V"):
        super().__init__(name=name, parent=parent, width=width, height=height,
                         min_val=min_val, max_val=max_val, default_val=default_val, unit=unit)
        self.is_resizable = True
        self.tick_spacing = 10.0
        self.major_ticks = 2
        self.fill_color = QColor(LINEAR_GAUGE_COLOR_BG)
        self.border_color = QColor(LINEAR_GAUGE_COLOR_BORDER)
        self.border_width = 1.5

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)

        self._init_handles()

        # Cấu hình thang đo trong WidgetModel (chỉ seed khi chưa có khoá min)
        if ATTR_CLASS not in self.model.data and not self.model.contains("min"):
            self.model.put("min", min_val)
            self.model.put("max", max_val)
            self.model.put("value", default_val)
            self.model.put("unit", unit)
            self.model.put("tickstep", self.tick_spacing)
            self.model.put("majorTicks", self.major_ticks)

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

        r = self.rect()

        # 1. Vẽ khung nền đồng hồ (áp dụng màu nền / viền / nét đứt từ tab Display)
        fill_col = self.color if self.color else QColor(LINEAR_GAUGE_COLOR_BG)
        b_col = QColor(LINEAR_GAUGE_COLOR_BORDER)
        b_w = 1.5
        dash_pattern = []
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = QColor(bc)
            b_w = border_width(self.model, 1.5)
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dash_pattern = parse_dash_pattern(ds)
        painter.setBrush(QBrush(fill_col))
        if b_w > 0:
            frame_pen = QPen(b_col, b_w)
            if dash_pattern:
                frame_pen.setDashPattern(dash_pattern)
            painter.setPen(frame_pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(r, 6.0, 6.0)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 6.0, 6.0)

        # 2. Tiêu đề mô tả & đơn vị (chỉ chừa băng trên khi có text/unit)
        pad_top = max(3.0, min(10.0, r.height() * 0.06))
        pad_bottom = max(3.0, min(10.0, r.height() * 0.06))
        text = str(self.model.get("text", "") or "") if hasattr(self, "model") and self.model else ""
        if hasattr(self, "model") and self.model and "unit" in self.model.data:
            unit_str = str(self.model.get("unit", "") or "").strip()
        else:
            unit_str = str(self.unit or "").strip()
        show_unit = bool(unit_str and unit_str != text)
        header_h = 0.0
        if text or show_unit:
            max_hdr_h = max(9.0, r.height() * 0.28)
            base_hdr_fs = scaled_font_size(SHAPE_FONT_SIZE_BOLD, r.height(), LINEAR_GAUGE_DEFAULT_HEIGHT, min_size=5)
            hdr_sample = f"{text} {unit_str}".strip()
            hdr_fs = fit_font_size(
                SHAPE_FONT_FAMILY, hdr_sample,
                max(24.0, r.width() - 16.0), max_hdr_h,
                base_hdr_fs, min_size=5,
            )
            hdr_font = QFont(SHAPE_FONT_FAMILY, hdr_fs)
            painter.setFont(hdr_font)
            painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_TEXT)))
            hdr_lh = painter.fontMetrics().height()
            hdr_rect = QRectF(r.left() + 8.0, r.top() + pad_top, max(8.0, r.width() - 16.0), hdr_lh)
            if text:
                painter.drawText(hdr_rect, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft, text)
            if show_unit:
                painter.drawText(hdr_rect, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight, unit_str)
            header_h = hdr_lh + max(2.0, pad_top * 0.5)

        # 3. Vạch chia độ và thanh đo ngang co giãn tỉ lệ theo vùng thân còn lại
        min_v = float(self.model.get("min", self.min_val)) if hasattr(self, "model") and self.model else self.min_val
        max_v = float(self.model.get("max", self.max_val)) if hasattr(self, "model") and self.model else self.max_val
        mdl_data = getattr(self.model, "data", None) if (hasattr(self, "model") and self.model) else None
        has_val = bool(mdl_data) and ("value" in mdl_data or "Value" in mdl_data or "VALUE" in mdl_data)
        curr_v = float(self.model.get("value", self.value)) if has_val else float(self.value)
        tick_spacing = (
            float(self.model.get("tickstep", self.model.get("tickSpacing", (max_v - min_v) / 10.0)))
            if hasattr(self, "model") and self.model
            else (max_v - min_v) / 10.0
        )
        span_init = max_v - min_v
        if tick_spacing <= 0 or (span_init > 0 and tick_spacing > span_init * (1.0 + 1e-9)):
            tick_spacing = nice_step(span_init / 10.0) if span_init > 0 else 1.0
        major_every = (
            int(self.model.get("tickratio", self.model.get("majorTicks", 2)))
            if hasattr(self, "model") and self.model
            else 2
        )
        if major_every < 1:
            major_every = 1

        body_top = r.top() + pad_top + header_h
        body_h = max(16.0, r.bottom() - pad_bottom - body_top)
        pen_scale = max(0.75, min(2.4, body_h / 38.0))

        sample_lbl = max(
            format_axis_label(min_v, tick_spacing * major_every),
            format_axis_label(max_v, tick_spacing * major_every),
            key=len,
        )
        max_lbl_h = max(8.0, body_h * 0.36)
        base_tick_fs = scaled_font_size(7, body_h, 38.0, min_size=5)
        tick_fs = fit_font_size(
            SHAPE_FONT_FAMILY, sample_lbl,
            max(18.0, r.width() * 0.35), max_lbl_h,
            base_tick_fs, min_size=5,
        )
        painter.setFont(QFont(SHAPE_FONT_FAMILY, tick_fs))
        fm = painter.fontMetrics()
        lh = fm.height()
        max_end_w = max(
            fm.horizontalAdvance(format_axis_label(min_v, tick_spacing * major_every)),
            fm.horizontalAdvance(format_axis_label(max_v, tick_spacing * major_every)),
        )

        needle_h = max(6.0, body_h * 0.27)
        needle_half = max(3.0, needle_h * 0.55)
        margin_x = max(needle_half + 4.0, min(r.width() * 0.20, max_end_w * 0.55 + 6.0))
        scale_left = r.left() + margin_x
        scale_right = r.right() - margin_x
        scale_width = scale_right - scale_left

        major_h = max(4.0, body_h * 0.23)
        minor_h = major_h * 0.58
        lbl_gap = max(1.5, body_h * 0.04)
        total_stack = lh + lbl_gap + major_h + 1.0 + needle_h
        scale_y = body_top + (body_h - total_stack) / 2.0 + lh + lbl_gap + major_h

        if scale_width > 16.0:
            painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_BORDER), 1.2 * pen_scale))
            painter.drawLine(QPointF(scale_left, scale_y), QPointF(scale_right, scale_y))

            span_val = max_v - min_v
            num_steps = max(1, int(round(span_val / tick_spacing))) if span_val > 0 else 0
            if num_steps > 0:
                step_px = scale_width / float(num_steps)
                tick_stride = max(1, num_steps // 120) if num_steps > 120 else 1
                min_lbl_gap = max(20.0, max_end_w + 8.0)
                k_max = max(1, (num_steps + major_every - 1) // major_every)
                major_px = step_px * major_every
                if major_px <= 0.0:
                    label_stride = major_every * k_max
                else:
                    k_gap = max(1, math.ceil(min_lbl_gap / major_px))
                    label_stride = major_every * min(k_gap, k_max)
                    if label_stride < num_steps and (step_px * label_stride) < min_lbl_gap:
                        label_stride += major_every
                tick_indices = list(range(0, num_steps + 1, tick_stride))
                if tick_indices[-1] != num_steps:
                    tick_indices.append(num_steps)
                last_labeled_idx = -10**9
                for i in tick_indices:
                    is_endpoint = (i == num_steps)
                    tx = scale_left + i * step_px
                    val = max_v if is_endpoint else (min_v + i * tick_spacing)

                    if i % major_every == 0 or is_endpoint:
                        painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_TICK_MAJOR), 1.35 * pen_scale))
                        painter.drawLine(QPointF(tx, scale_y - major_h), QPointF(tx, scale_y))
                        draw_lbl = (i % label_stride == 0) or (
                            is_endpoint and (step_px * (i - last_labeled_idx)) >= min_lbl_gap
                        )
                        if draw_lbl:
                            last_labeled_idx = i
                            lbl_str = format_axis_label(val, tick_spacing * label_stride)
                            lw = fm.horizontalAdvance(lbl_str) + 4.0
                            lbl_r = QRectF(tx - lw / 2.0, scale_y - major_h - lbl_gap - lh, lw, lh)
                            painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_TEXT)))
                            painter.drawText(lbl_r, Qt.AlignmentFlag.AlignCenter, lbl_str)
                    else:
                        painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_TICK_MINOR), 0.9 * pen_scale))
                        painter.drawLine(QPointF(tx, scale_y - minor_h), QPointF(tx, scale_y))

            # 4. Vẽ kim chỉ mức (Needle Indicator) tỉ lệ theo thân thước
            norm_val = (curr_v - min_v) / (max_v - min_v) if max_v != min_v else 0.5
            norm_val = max(0.0, min(1.0, norm_val))
            needle_x = scale_left + norm_val * scale_width

            needle_head = QPolygonF([
                QPointF(needle_x, scale_y + 1.0),
                QPointF(needle_x - needle_half, scale_y + 1.0 + needle_h),
                QPointF(needle_x + needle_half, scale_y + 1.0 + needle_h),
            ])
            painter.setBrush(QBrush(QColor(LINEAR_GAUGE_COLOR_NEEDLE)))
            painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_VALUE_BAR), max(0.8, pen_scale)))
            painter.drawPolygon(needle_head)

        painter.restore()
