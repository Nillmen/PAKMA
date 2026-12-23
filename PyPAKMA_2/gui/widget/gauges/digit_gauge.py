"""
Ánh xạ từ DigitGaugeWidget.java và Digit.java.
Đồng hồ đo hiển thị điện tử LED / 7-Segment sắc nét tuyệt đối bằng phông chữ đơn cách Consolas.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QFontMetricsF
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
    ATTR_DIGIT_SHOW_PREFIX, ATTR_DIGIT_PREFIX,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width
from util.text_scale import scaled_font_size, fit_font_size

# Chuẩn hoá chữ số 1..9 -> 0 để cache fit_font_size cho phông đơn cách Consolas đạt ~100% hit.
_DIGIT_WIDTH_MASK = str.maketrans("123456789", "000000000")


class DigitGaugeWidget(AbstractGaugeWidget):
    """
    Đồng hồ đo hiển thị điện tử LED / 7-Segment (Ánh xạ từ DigitGaugeWidget.java).
    Sử dụng viền hiển thị bóng bẩy và phông chữ đơn cách Consolas rõ nét tuyệt đối.
    """
    PREFIX = GAUGE_PREFIX_DIGITAL
    min_resize_width = 72.0
    min_resize_height = 28.0
    min_aspect_ratio = 1.4
    max_aspect_ratio = 9.0

    def __init__(self, name: str = f"{GAUGE_PREFIX_DIGITAL}1", parent=None,
                 width: float = DIGIT_DEFAULT_WIDTH, height: float = DIGIT_DEFAULT_HEIGHT):
        super().__init__(
            name=name, parent=parent, width=width, height=height,
            min_val=-999999.0, max_val=999999.0,
            default_val=DIGIT_DEFAULT_VALUE, unit=""
        )
        if hasattr(self, "model") and self.model:
            self.unit = self.model.get_string("unit", "")
        self.show_prefix = False
        self.prefix = ""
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
            self.show_prefix = bool(self.model.get_bool(ATTR_DIGIT_SHOW_PREFIX, False))
            self.prefix = self.model.get_string(ATTR_DIGIT_PREFIX, "")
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

        # 3. Mặt kính đen lùi vào bên trong theo tỉ lệ khung
        bezel = max(2.0, min(6.0, min(r.width(), r.height()) * 0.08))
        inner_rect = r.adjusted(bezel, bezel, -bezel, -bezel)
        painter.setBrush(QBrush(QColor(DIGIT_COLOR_SCREEN)))
        painter.setPen(QPen(QColor(DIGIT_COLOR_INNER_BORDER), 1.0))
        painter.drawRoundedRect(inner_rect, 4.0, 4.0)

        pad_x = max(4.0, min(10.0, inner_rect.width() * 0.06))
        pad_y = max(2.0, min(6.0, inner_rect.height() * 0.06))

        # 4. Nhãn mô tả và đơn vị ở hàng trên (chỉ dành khoảng trống khi có text hoặc unit)
        text = str(self.model.get("text", "") or "") if hasattr(self, "model") and self.model else ""
        unit_str = str(self.unit or "")
        header_h = 0.0
        if text or unit_str:
            max_hdr_h = max(9.0, inner_rect.height() * 0.32)
            base_hdr_fs = scaled_font_size(
                DIGIT_FONT_SIZE_LABEL, inner_rect.height(), DIGIT_DEFAULT_HEIGHT - 8.0, min_size=5
            )
            sample_hdr = f"{text} {unit_str}".strip()
            hdr_fs = fit_font_size(
                DIGIT_FONT_FAMILY_LABEL, sample_hdr,
                max(20.0, inner_rect.width() - 2.0 * pad_x), max_hdr_h,
                base_hdr_fs, weight=QFont.Weight.Bold, min_size=5
            )
            hdr_font = QFont(DIGIT_FONT_FAMILY_LABEL, hdr_fs, QFont.Weight.Bold)
            painter.setFont(hdr_font)
            painter.setPen(QPen(QColor(DIGIT_COLOR_LABEL)))
            fm_hdr = QFontMetricsF(hdr_font)
            lh = fm_hdr.height()
            header_h = lh + pad_y * 0.5
            unit_w = (fm_hdr.horizontalAdvance(unit_str) + 4.0) if unit_str else 0.0
            gap = 4.0 if (text and unit_str) else 0.0
            avail_text_w = max(0.0, inner_rect.width() - 2.0 * pad_x - unit_w - gap)
            if text and avail_text_w > 4.0:
                elided = fm_hdr.elidedText(text, Qt.TextElideMode.ElideRight, avail_text_w)
                painter.drawText(
                    QRectF(inner_rect.left() + pad_x, inner_rect.top() + pad_y, avail_text_w, lh),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                    elided,
                )
            if unit_str:
                draw_uw = min(unit_w, max(0.0, inner_rect.width() - 2.0 * pad_x))
                painter.drawText(
                    QRectF(inner_rect.right() - pad_x - draw_uw, inner_rect.top() + pad_y, draw_uw, lh),
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                    unit_str,
                )

        # 5. Giá trị số hiển thị LED phát quang (kèm tiền tố tuỳ chọn vd "x = ...")
        dotpos = int(self.model.get(ATTR_DOTPOS, 3)) if hasattr(self, "model") and self.model else 3
        digits = int(self.model.get(ATTR_DIGIT, 5)) if hasattr(self, "model") and self.model else 5
        post_dec = max(0, digits - dotpos)
        val_str = f"{self.value:.{post_dec}f}"

        show_prefix = (
            bool(self.model.get_bool(ATTR_DIGIT_SHOW_PREFIX, self.show_prefix))
            if hasattr(self, "model") and self.model
            else bool(self.show_prefix)
        )
        prefix_str = (
            self.model.get_string(ATTR_DIGIT_PREFIX, self.prefix)
            if hasattr(self, "model") and self.model
            else self.prefix
        )
        display_str = f"{prefix_str}{val_str}" if (show_prefix and prefix_str) else val_str

        val_top = inner_rect.top() + pad_y + header_h
        val_rect = QRectF(
            inner_rect.left() + pad_x,
            val_top,
            max(8.0, inner_rect.width() - 2.0 * pad_x),
            max(8.0, inner_rect.bottom() - pad_y - val_top),
        )
        max_fs = max(6, int(round(val_rect.height() * 0.80)))
        led_fs = fit_font_size(
            DIGIT_FONT_FAMILY, display_str.translate(_DIGIT_WIDTH_MASK),
            val_rect.width(), val_rect.height(),
            max_fs, weight=QFont.Weight.Bold, min_size=5,
        )
        painter.setFont(QFont(DIGIT_FONT_FAMILY, led_fs, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(DIGIT_COLOR_TEXT)))
        align_h = Qt.AlignmentFlag.AlignHCenter if (show_prefix and prefix_str) else Qt.AlignmentFlag.AlignRight
        painter.drawText(val_rect, align_h | Qt.AlignmentFlag.AlignVCenter, display_str)

        painter.restore()
