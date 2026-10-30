"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  fneuelemente.pas: bskala -> mskalaclick
  pakconst.pas    : zSkala (id 18) -> TSkala-Komponente
Thang chia độ (ruler) có vạch chia + số đọc, tuỳ chọn hiển thị KIM CHỈ vị trí
theo giá trị 'value' trong model (dùng ghép với đồng hồ kim / dụng cụ đo).
Kéo cạnh để thay đổi độ dài thang; xoay 360 độ để dựng thang đứng.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QFont

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_SCALE, SCALE_DEFAULT_WIDTH, SCALE_DEFAULT_HEIGHT,
    SCALE_MIN, SCALE_MAX, SCALE_TICKS,
    SCALE_COLOR_LINE, SCALE_COLOR_TICK, SCALE_COLOR_TEXT,
    SCALE_LINE_WIDTH, SCALE_FONT_SIZE, SHAPE_FONT_FAMILY,
    ATTR_SCALE_MIN, ATTR_SCALE_MAX, ATTR_SCALE_TICKS, ATTR_SCALE_VERTICAL,
    ATTR_SCALE_VALUE, ATTR_BORDER_COLOR, ATTR_COLOR, ATTR_CLASS,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN,
)
from util.math_util import format_number


class ScaleWidget(Widget):
    """
    Thang chia độ (Ánh xạ TSkala của PAKMA Delphi: zSkala).

    Thuộc tính model:
      color / bordercolor : màu đường thang / màu vạch chia
      scalemin / scalemax : giá trị 2 đầu thang (mặc định 0 .. 10)
      scaleticks          : số khoảng chia (mặc định 10)
      scalevertical       : 1 = thang đứng, 0/thiếu = thang ngang
      value               : nếu có, vẽ kim chỉ tại vị trí tương ứng
    """
    PREFIX = SHAPE_PREFIX_SCALE

    def __init__(self, name: str = f"{SHAPE_PREFIX_SCALE}1", parent=None,
                 width: float = SCALE_DEFAULT_WIDTH, height: float = SCALE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = False
        self.line_color = QColor(SCALE_COLOR_LINE)
        self.tick_color = QColor(SCALE_COLOR_TICK)

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            self.model.set_color(ATTR_COLOR, self.line_color)
            self.model.put(ATTR_SCALE_MIN, SCALE_MIN)
            self.model.put(ATTR_SCALE_MAX, SCALE_MAX)
            self.model.put(ATTR_SCALE_TICKS, SCALE_TICKS)

        self._init_handles()

    # ------------------------------------------------------------------
    # Tham số thang
    # ------------------------------------------------------------------
    def scale_params(self):
        """(min, max, ticks, vertical, value|None)."""
        vmin, vmax, ticks, vertical, value = SCALE_MIN, SCALE_MAX, SCALE_TICKS, False, None
        if hasattr(self, "model") and self.model:
            vmin = self.model.get_double(ATTR_SCALE_MIN, SCALE_MIN)
            vmax = self.model.get_double(ATTR_SCALE_MAX, SCALE_MAX)
            ticks = max(1, self.model.get_int(ATTR_SCALE_TICKS, SCALE_TICKS))
            vertical = bool(self.model.get_int(ATTR_SCALE_VERTICAL, 0))
            raw = self.model.get(ATTR_SCALE_VALUE, None)
            if raw not in (None, ""):
                try:
                    value = float(raw)
                except (TypeError, ValueError):
                    value = None
        if vmax <= vmin:
            vmax = vmin + 1.0
        return vmin, vmax, ticks, vertical, value

    def scale_color(self) -> QColor:
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                return QColor(c)
        return self.color if self.color else self.line_color

    def tick_color_value(self) -> QColor:
        if hasattr(self, "model") and self.model:
            c = (get_color(self.model, ATTR_BORDER_COLOR, None)
                 or get_color(self.model, "bordercolor", None))
            if c:
                return QColor(c)
        return self.tick_color

    # ------------------------------------------------------------------
    # Hình học
    # ------------------------------------------------------------------
    def boundingRect(self) -> QRectF:
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def _geometry(self):
        """Trả về (điểm đầu, điểm cuối, pháp tuyến đơn vị, chiều dài) của đường thang."""
        r = self.rect()
        _, _, _, vertical, _ = self.scale_params()
        if vertical:
            p0 = QPointF(r.center().x(), r.bottom())
            p1 = QPointF(r.center().x(), r.top())
        else:
            p0 = QPointF(r.left(), r.center().y())
            p1 = QPointF(r.right(), r.center().y())
        return p0, p1

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        vmin, vmax, ticks, vertical, value = self.scale_params()
        line_col = self.scale_color()
        tick_col = self.tick_color_value()

        p0, p1 = self._geometry()
        painter.setPen(QPen(line_col, SCALE_LINE_WIDTH))
        painter.drawLine(p0, p1)

        font = QFont(SHAPE_FONT_FAMILY)
        font.setPointSize(SCALE_FONT_SIZE)
        painter.setFont(font)

        span = (p1.y() - p0.y()) if vertical else (p1.x() - p0.x())
        # Bề dày thực của thang chi phối chiều dài vạch chia.
        depth = r.width() if vertical else r.height()
        major_len = max(6.0, min(abs(span) * 0.30, depth * 0.45))
        minor_len = major_len * 0.5

        # 5 khoảng nhỏ giữa 2 vạch chính để thang đọc mượt như thước thật.
        sub_div = 5
        total_sub = ticks * sub_div
        label_box = 16.0
        for i in range(total_sub + 1):
            frac = i / float(total_sub)
            is_major = (i % sub_div == 0)
            length = major_len if is_major else minor_len
            painter.setPen(QPen(tick_col, 1.0 if is_major else 0.8))
            if vertical:
                pos = QPointF(p0.x(), p0.y() + (p1.y() - p0.y()) * frac)
                painter.drawLine(pos, QPointF(pos.x() + length, pos.y()))
                if is_major:
                    val = vmin + (vmax - vmin) * frac
                    painter.setPen(QPen(QColor(SCALE_COLOR_TEXT)))
                    painter.drawText(
                        QRectF(pos.x() + length + 3.0, pos.y() - label_box / 2.0,
                               max(24.0, r.width() - length - 6.0), label_box),
                        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                        format_number(val))
            else:
                pos = QPointF(p0.x() + (p1.x() - p0.x()) * frac, p0.y())
                painter.drawLine(pos, QPointF(pos.x(), pos.y() - length))
                if is_major:
                    val = vmin + (vmax - vmin) * frac
                    painter.setPen(QPen(QColor(SCALE_COLOR_TEXT)))
                    painter.drawText(
                        QRectF(pos.x() - 26.0, pos.y() - length - label_box - 2.0, 52.0, label_box),
                        Qt.AlignmentFlag.AlignCenter, format_number(val))

        # Kim chỉ giá trị (tuỳ chọn)
        if value is not None:
            frac = (value - vmin) / (vmax - vmin)
            frac = max(0.0, min(1.0, frac))
            painter.setPen(QPen(QColor("#DC2626"), 2.0, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap))
            if vertical:
                y = p0.y() + (p1.y() - p0.y()) * frac
                painter.drawLine(QPointF(r.left() + 2.0, y), QPointF(r.right() - 2.0, y))
            else:
                x = p0.x() + (p1.x() - p0.x()) * frac
                painter.drawLine(QPointF(x, r.top() + 2.0), QPointF(x, r.bottom() - 2.0))

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(sel_fill)
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        painter.restore()

    # ------------------------------------------------------------------
    # Thuộc tính
    # ------------------------------------------------------------------
    def create_property_dialog(self, parent=None):
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.scale_sheet import ScaleSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(ScaleSheet(pd))
        return pd
