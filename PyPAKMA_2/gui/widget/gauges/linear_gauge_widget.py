"""
Ánh xạ từ LinearGaugeWidget.java & ScaledGaugeWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.gauges.
Thước đo mức thẳng (Linear Gauge) có vạch chia độ chính/phụ, nhãn số và kim chỉ mức.
"""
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
from util.text_scale import scaled_font_size
from util.math_util import format_axis_label


class LinearGaugeWidget(AbstractGaugeWidget):
    """
    Thước đo mức thẳng (Ánh xạ từ LinearGaugeWidget.java / lingauge.gif).
    """
    PREFIX = GAUGE_PREFIX_LINEAR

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

        # 2. Vạch chia độ và thanh đo ngang
        margin_x = 22.0
        scale_left = r.left() + margin_x
        scale_right = r.right() - margin_x
        scale_width = scale_right - scale_left
        scale_y = r.bottom() - 18.0

        if scale_width > 20.0:
            # Đường ray chia độ
            painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_BORDER), 1.2))
            painter.drawLine(QPointF(scale_left, scale_y), QPointF(scale_right, scale_y))

            min_v = float(self.model.get("min", self.min_val))
            max_v = float(self.model.get("max", self.max_val))
            has_val = any(k.lower() == "value" for k in getattr(self.model, "data", ()))
            curr_v = float(self.model.get("value", self.value)) if has_val else float(self.value)
            # JPAKMA (ScaledGaugeWidget.update): key chuan la "tickstep";
            # con doc "tickSpacing" de tuong thich file .pap cu.
            tick_spacing = float(self.model.get("tickstep", self.model.get("tickSpacing", (max_v - min_v) / 10.0)))
            if tick_spacing <= 0:
                tick_spacing = (max_v - min_v) / 10.0

            tick_fs = scaled_font_size(7, r.height(), LINEAR_GAUGE_DEFAULT_HEIGHT)
            painter.setFont(QFont(SHAPE_FONT_FAMILY, tick_fs))

            # Số vạch nhỏ giữa hai vạch có số: "tickratio" là tên của JPAKMA
            # (ô Spacing), "majorTicks" là tên PyPAKMA ghi ở dưới.
            major_every = int(self.model.get("tickratio",
                                            self.model.get("majorTicks", 2)))
            if major_every < 1:
                major_every = 1

            # Vẽ các vạch chia độ (Ticks) — không còn cắt trắng khi num_steps > 20;
            # tự giãn bước nhãn nếu mật độ dày để tránh chồng chữ.
            span_val = max_v - min_v
            num_steps = int(round(span_val / tick_spacing)) if span_val > 0 else 0
            if num_steps > 0:
                step_px = scale_width / float(num_steps)
                tick_stride = max(1, num_steps // 120) if num_steps > 120 else 1
                label_stride = major_every
                while label_stride < num_steps and (step_px * label_stride) < 26.0:
                    label_stride += major_every
                for i in range(0, num_steps + 1, tick_stride):
                    tx = scale_left + i * step_px
                    val = min_v + i * tick_spacing

                    if i % major_every == 0:
                        # Vạch chính (Major tick)
                        painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_TICK_MAJOR), 1.4))
                        painter.drawLine(QPointF(tx, scale_y - 8.0), QPointF(tx, scale_y))
                        if i % label_stride == 0:
                            # Nhãn số (chỉ ở vạch chính đủ khoảng cách)
                            lbl_str = format_axis_label(val, tick_spacing * label_stride)
                            fm = painter.fontMetrics()
                            lw = fm.horizontalAdvance(lbl_str) + 4
                            lh = fm.height()
                            lbl_r = QRectF(tx - lw / 2, scale_y - 9.0 - lh, lw, lh)
                            painter.drawText(lbl_r, Qt.AlignmentFlag.AlignCenter, lbl_str)
                    else:
                        # Vạch phụ (Minor tick)
                        painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_TICK_MINOR), 1.0))
                        painter.drawLine(QPointF(tx, scale_y - 5.0), QPointF(tx, scale_y))

            # 3. Vẽ kim chỉ mức (Needle Indicator)
            norm_val = (curr_v - min_v) / (max_v - min_v) if max_v != min_v else 0.5
            norm_val = max(0.0, min(1.0, norm_val))
            needle_x = scale_left + norm_val * scale_width

            # Kim tam giác chỉ ngược lên hoặc xuống
            needle_head = QPolygonF([
                QPointF(needle_x, scale_y + 1.0),
                QPointF(needle_x - 5.0, scale_y + 10.0),
                QPointF(needle_x + 5.0, scale_y + 10.0)
            ])
            painter.setBrush(QBrush(QColor(LINEAR_GAUGE_COLOR_NEEDLE)))
            painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_VALUE_BAR), 1.0))
            painter.drawPolygon(needle_head)

        # 4. Tiêu đề mô tả & đơn vị (hiển thị nếu người dùng cấu hình trong model)
        text = str(self.model.get("text", "") or "")
        if "unit" in self.model.data:
            unit_str = str(self.model.get("unit", "") or "").strip()
        else:
            unit_str = str(self.unit or "").strip()
        if text or unit_str:
            painter.setFont(QFont(SHAPE_FONT_FAMILY, scaled_font_size(SHAPE_FONT_SIZE_BOLD, r.height(), LINEAR_GAUGE_DEFAULT_HEIGHT)))
            painter.setPen(QPen(QColor(LINEAR_GAUGE_COLOR_TEXT)))
            if text:
                painter.drawText(r.adjusted(8, 4, -8, 0), Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft, text)
            if unit_str and unit_str != text:
                painter.drawText(r.adjusted(8, 4, -8, 0), Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight, unit_str)

        painter.restore()
