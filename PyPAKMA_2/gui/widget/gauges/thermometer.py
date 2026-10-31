"""
Ánh xạ từ ThermometerWidget.java.
Nhiệt kế thủy ngân hiển thị cột chất lỏng và bầu nhiệt độ.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont
)

from gui.widget.gauges.abstract_gauge import AbstractGaugeWidget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_THERM,
    THERM_DEFAULT_WIDTH, THERM_DEFAULT_HEIGHT, THERM_DEFAULT_VALUE,
    THERM_DEFAULT_MIN, THERM_DEFAULT_MAX, THERM_DEFAULT_UNIT,
    THERM_COLOR_BG, THERM_COLOR_BORDER, THERM_COLOR_TUBE,
    THERM_COLOR_TUBE_BORDER, THERM_COLOR_MERCURY, THERM_COLOR_BULB_BORDER,
    THERM_COLOR_TICK, THERM_COLOR_TICK_TEXT, THERM_COLOR_HEADER,
    THERM_TUBE_WIDTH, THERM_BULB_RADIUS, THERM_NUM_TICKS,
    THERM_FONT_FAMILY, THERM_FONT_SIZE_TICK, THERM_FONT_SIZE_HEADER
)
from util.text_scale import scaled_font_size


class ThermometerWidget(AbstractGaugeWidget):
    """
    Nhiệt kế thủy ngân hiển thị cột chất lỏng và bầu nhiệt (Ánh xạ từ ThermometerWidget.java).
    """
    PREFIX = GAUGE_PREFIX_THERM

    def __init__(self, name: str = f"{GAUGE_PREFIX_THERM}1", parent=None,
                 width: float = THERM_DEFAULT_WIDTH, height: float = THERM_DEFAULT_HEIGHT):
        super().__init__(
            name=name, parent=parent, width=width, height=height,
            min_val=THERM_DEFAULT_MIN, max_val=THERM_DEFAULT_MAX,
            default_val=THERM_DEFAULT_VALUE, unit=THERM_DEFAULT_UNIT
        )
        # Bau tron + ong -> keo goc phai gi ti le (khong bi méo bau/bong ong).
        self.keep_aspect_ratio = True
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
        painter.setPen(QPen(QColor(THERM_COLOR_TUBE_BORDER), 1.0))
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
        tick_fs = scaled_font_size(THERM_FONT_SIZE_TICK, r.height(), THERM_DEFAULT_HEIGHT)
        painter.setFont(QFont(THERM_FONT_FAMILY, tick_fs, QFont.Weight.Normal))

        for i in range(num_ticks + 1):
            t_ratio = i / float(num_ticks)
            ty = bulb_y - (bulb_y - tube_top) * t_ratio
            tick_val = self.min_val + t_ratio * val_range

            # Vạch chia
            painter.setPen(QPen(QColor(THERM_COLOR_TICK), 1.0))
            painter.drawLine(QPointF(scale_x, ty), QPointF(scale_x + 5.0, ty))

            # Số giá trị
            painter.setPen(QPen(QColor(THERM_COLOR_TICK_TEXT)))
            val_txt = f"{int(tick_val)}"
            fm = painter.fontMetrics()
            lh = fm.height()
            painter.drawText(QRectF(scale_x + 6.0, ty - lh / 2, fm.horizontalAdvance(val_txt) + 4, lh),
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, val_txt)

        # 5. Tiêu đề mô tả (chỉ hiển thị nếu người dùng cấu hình 'text' trong model, không hiển thị tên biến nội bộ)
        text = self.model.get("text", "")
        if text:
            painter.setFont(QFont(THERM_FONT_FAMILY, scaled_font_size(THERM_FONT_SIZE_HEADER, r.height(), THERM_DEFAULT_HEIGHT), QFont.Weight.Bold))
            painter.setPen(QPen(QColor(THERM_COLOR_HEADER)))
            # Chiều cao = đúng dòng chữ đo được (không dùng 12 cố định) -> phóng to không cắt chữ.
            lh = painter.fontMetrics().height()
            painter.drawText(QRectF(r.left(), r.top() + 2.0, r.width(), lh),
                             Qt.AlignmentFlag.AlignCenter, str(text))

        painter.restore()
