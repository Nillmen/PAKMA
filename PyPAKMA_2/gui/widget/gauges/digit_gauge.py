"""
Ánh xạ từ DigitGaugeWidget.java và Digit.java.
Đồng hồ đo hiển thị điện tử LED / 7-Segment sắc nét tuyệt đối bằng phông chữ đơn cách Consolas.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont
)

from gui.widget.gauges.abstract_gauge import AbstractGaugeWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_DIGITAL,
    DIGIT_DEFAULT_WIDTH, DIGIT_DEFAULT_HEIGHT, DIGIT_DEFAULT_VALUE,
    DIGIT_DEFAULT_UNIT, DIGIT_COLOR_BG, DIGIT_COLOR_BORDER,
    DIGIT_COLOR_SCREEN, DIGIT_COLOR_TEXT, DIGIT_FONT_FAMILY, DIGIT_FONT_SIZE,
    DIGIT_COLOR_INNER_BORDER, DIGIT_COLOR_LABEL,
    DIGIT_FONT_FAMILY_LABEL, DIGIT_FONT_SIZE_LABEL,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES,
    ATTR_VALUE, ATTR_DOTPOS, ATTR_DIGIT,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width
from util.text_scale import scaled_font_size


class DigitGaugeWidget(AbstractGaugeWidget):
    """
    Đồng hồ đo hiển thị điện tử LED / 7-Segment (Ánh xạ từ DigitGaugeWidget.java).
    Sử dụng viền hiển thị bóng bẩy và phông chữ đơn cách Consolas rõ nét tuyệt đối.
    """
    PREFIX = GAUGE_PREFIX_DIGITAL

    def __init__(self, name: str = f"{GAUGE_PREFIX_DIGITAL}1", parent=None,
                 width: float = DIGIT_DEFAULT_WIDTH, height: float = DIGIT_DEFAULT_HEIGHT):
        init_unit = self.model.get_string("unit", "") if hasattr(self, "model") and self.model else ""
        super().__init__(
            name=name, parent=parent, width=width, height=height,
            min_val=-999999.0, max_val=999999.0,
            default_val=DIGIT_DEFAULT_VALUE, unit=init_unit
        )
        self.fill_color = QColor(DIGIT_COLOR_BG)
        self.border_color = QColor(DIGIT_COLOR_BORDER)
        self.border_width = 1.5

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)
            if ATTR_VALUE not in self.model.data:
                self.model.put(ATTR_VALUE, DIGIT_DEFAULT_VALUE)
            if ATTR_DOTPOS not in self.model.data:
                self.model.put(ATTR_DOTPOS, 3)
            if ATTR_DIGIT not in self.model.data:
                self.model.put(ATTR_DIGIT, 5)

        self._init_handles()

    def update_from_model(self):
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            self.unit = self.model.get_string("unit", "")
        self.update()

    def create_property_dialog(self, parent=None):
        if not hasattr(self, "model") or not self.model:
            return None
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.digit_gauge_dialog_sheet import DigitGaugeDialogSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(DigitGaugeDialogSheet(pd))
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()

        # 1. Khung bezel (áp dụng màu nền / viền / nét đứt từ tab Display nếu có)
        bg_col = QColor(DIGIT_COLOR_BG)
        b_col = QColor(DIGIT_COLOR_BORDER)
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
        painter.setPen(QPen(QColor(DIGIT_COLOR_INNER_BORDER), 1.0))
        painter.drawRoundedRect(inner_rect, 4.0, 4.0)

        # 4. Nhãn mô tả và đơn vị ở hàng trên (chỉ hiển thị nếu có cấu hình 'text' trong model)
        text = self.model.get("text", "")
        if text or self.unit:
            painter.setFont(QFont(DIGIT_FONT_FAMILY_LABEL, scaled_font_size(DIGIT_FONT_SIZE_LABEL, r.height(), DIGIT_DEFAULT_HEIGHT), QFont.Weight.Bold))
            painter.setPen(QPen(QColor(DIGIT_COLOR_LABEL)))
            lh = painter.fontMetrics().height()
            if text:
                painter.drawText(QRectF(inner_rect.left() + 6, inner_rect.top() + 2, inner_rect.width() - 50, lh),
                                 Qt.AlignmentFlag.AlignLeft, str(text))
            if self.unit:
                painter.drawText(QRectF(inner_rect.right() - 40, inner_rect.top() + 2, 36, lh),
                                 Qt.AlignmentFlag.AlignRight, self.unit)

        # 5. Giá trị số hiển thị LED phát quang màu lục sáng
        painter.setFont(QFont(DIGIT_FONT_FAMILY, scaled_font_size(DIGIT_FONT_SIZE, r.height(), DIGIT_DEFAULT_HEIGHT), QFont.Weight.Bold))
        painter.setPen(QPen(QColor(DIGIT_COLOR_TEXT)))
        dotpos = int(self.model.get("dotpos", 3)) if hasattr(self, "model") and self.model else 3
        digits = int(self.model.get("digits", 5)) if hasattr(self, "model") and self.model else 5
        post_dec = max(0, digits - dotpos)
        val_str = f"{self.value:.{post_dec}f}"
        val_rect = QRectF(inner_rect.left(), inner_rect.top() + 12, inner_rect.width() - 8, inner_rect.height() - 14)
        painter.drawText(val_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, val_str)

        painter.restore()
