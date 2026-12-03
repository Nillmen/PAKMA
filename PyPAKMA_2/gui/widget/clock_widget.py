"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  fneuelemente.pas: buhr -> muhrclick
  pakconst.pas    : zUhr (id 8) -> TUhr-Komponente
Đồng hồ kim hiển thị thời gian thực (giờ : phút : giây), mặt chia 12 vạch số.

Đối tượng có dạng TRÒN nên bật keep_aspect_ratio: kéo GÓC chỉ phóng to / thu
nhỏ đồng thời cả hai chiều, không cho kéo giãn thành elip méo mặt chia độ.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QMenu, QGraphicsItem
from PyQt6.QtCore import Qt, QPointF, QRectF, QTimer, QTime
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from gui.widget.resize_handle import FOUR_CORNER_HANDLES
from gui.util.color_codec import get_color
from util.i18n import tr
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_CLOCK, CLOCK_DEFAULT_WIDTH, CLOCK_DEFAULT_HEIGHT,
    CLOCK_COLOR_FACE, CLOCK_COLOR_BORDER, CLOCK_COLOR_TICK,
    CLOCK_COLOR_HOUR, CLOCK_COLOR_MINUTE, CLOCK_COLOR_SECOND,
    CLOCK_BORDER_WIDTH, CLOCK_TICK_COUNT, CLOCK_FONT_SIZE,
    SHAPE_FONT_FAMILY,
    ATTR_SHOW_SECONDS, ATTR_CLOCK_HOUR, ATTR_CLOCK_MINUTE,
    ATTR_CLOCK_FULL_CIRCLE, CLOCK_FULL_CIRCLE, ATTR_TERM_VALUE,
    ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_COLOR, ATTR_CLASS, ATTR_DASHES,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN, POINT_MARKER_MARGIN,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class ClockWidget(Widget):
    """
    Đồng hồ kim thời gian thực (Ánh xạ TUhr của PAKMA Delphi: zUhr).

    Thuộc tính model:
      color / bordercolor : màu mặt / màu viền (dùng chung FarbSheet)
      showseconds         : 1 = có kim giây (mặc định), 0 = ẩn
      hour / minute       : giờ / phút CHỈ ĐỊNH (bỏ trống -> lấy giờ hệ thống)
      valueterm           : biến điều khiển kim (PAKMA "Linked to"); có biến thì
                            kim quay theo giá trị thay vì theo giờ
      fullcircle          : giá trị ứng với MỘT vòng kim (mặc định 60)
    """
    PREFIX = SHAPE_PREFIX_CLOCK
    # Mặt đồng hồ là hình tròn -> luôn khoá tỉ lệ khi kéo góc.
    keep_aspect_ratio = True
    # Kéo 4 góc (thay vì 8 điểm) để giữ thẩm mỹ và tỉ lệ đồng hồ tròn
    resize_handle_positions = FOUR_CORNER_HANDLES
    # P1/P2 (adapter bbox): 2 góc hộp bao — như rect/oval.
    supports_point_binding = True

    def __init__(self, name: str = f"{SHAPE_PREFIX_CLOCK}1", parent=None,
                 width: float = CLOCK_DEFAULT_WIDTH, height: float = CLOCK_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = False
        self.supports_shear = False

        self.fill_color = QColor(CLOCK_COLOR_FACE)
        self.border_color = QColor(CLOCK_COLOR_BORDER)
        self.border_width = CLOCK_BORDER_WIDTH
        self.show_seconds: bool = True
        self._fixed_hour: Optional[int] = None
        self._fixed_minute: Optional[int] = None
        # 0.7.19: che do kim quay theo bien (PAKMA 2002: tsUhr "Linked to").
        self.full_circle: float = CLOCK_FULL_CIRCLE
        self._var_value: Optional[float] = None

        # Cho phép test thay nguồn thời gian bằng lambda trả về QTime.
        self.now_provider = QTime.currentTime

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            self.model.set_color(ATTR_COLOR, self.fill_color)
            self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            self.model.put(ATTR_BORDER, self.border_width)
            self.model.put(ATTR_SHOW_SECONDS, 1)

        self._load_from_model()
        self._init_handles()

        # Cập nhật mỗi giây: kim giây chạy, kim phút / giờ tự nhích.
        self._timer = QTimer()
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)
        self._timer.start()

    # ------------------------------------------------------------------
    # Model
    # ------------------------------------------------------------------
    def _load_from_model(self):
        if not (hasattr(self, "model") and self.model):
            return
        self.show_seconds = bool(self.model.get_int(ATTR_SHOW_SECONDS, 1))
        h = self.model.get(ATTR_CLOCK_HOUR, None)
        m = self.model.get(ATTR_CLOCK_MINUTE, None)
        self._fixed_hour = int(float(h)) % 24 if h not in (None, "") else None
        self._fixed_minute = int(float(m)) % 60 if m not in (None, "") else None
        self.full_circle = float(self.model.get_double(ATTR_CLOCK_FULL_CIRCLE,
                                                      CLOCK_FULL_CIRCLE))
        if self.full_circle <= 0:
            self.full_circle = CLOCK_FULL_CIRCLE
        # Bo "Linked to" -> kim tro ve che do thoi gian.
        if not self.model.get_string(ATTR_TERM_VALUE, ""):
            self._var_value = None
        fc = get_color(self.model, ATTR_COLOR, None)
        if fc:
            self.fill_color = QColor(fc)
        bc = get_color(self.model, ATTR_BORDER_COLOR, None)
        if bc:
            self.border_color = QColor(bc)

    def update_from_model(self):
        super().update_from_model()
        self._load_from_model()
        self.update()

    # ------------------------------------------------------------------
    # Thời gian
    # ------------------------------------------------------------------
    def current_time(self) -> QTime:
        """Giờ hiển thị: ưu tiên hour/minute chỉ định trong model, nếu không lấy
        thời gian hệ thống qua now_provider."""
        t = self.now_provider()
        h = self._fixed_hour if self._fixed_hour is not None else t.hour()
        m = self._fixed_minute if self._fixed_minute is not None else t.minute()
        s = 0 if self._fixed_minute is not None and self._fixed_hour is not None else t.second()
        return QTime(int(h) % 24, int(m) % 60, int(s) % 60)

    def set_show_seconds(self, show: bool):
        self.show_seconds = bool(show)
        if hasattr(self, "model") and self.model:
            self.model.put(ATTR_SHOW_SECONDS, 1 if self.show_seconds else 0)
        self.update()

    def set_value(self, val: float):
        """Giá trị của biến gắn ở "Linked to" -> kim quay tương ứng.

        Widget.evaluate() gọi hàm này mỗi bước mô phỏng khi model có
        `valueterm` (cùng cơ chế với các đồng hồ đo). Không ghi lại `value`
        vào model: đây chỉ là giá trị tạm của bước chạy, không phải thuộc
        tính cần lưu.
        """
        try:
            self._var_value = float(val)
        except (TypeError, ValueError):
            return
        self.update()

    def _on_tick(self):
        """Cập nhật mỗi giây; tự dừng khi widget đã bị gỡ khỏi scene."""
        try:
            if self.scene() is None:
                self._timer.stop()
                return
        except RuntimeError:
            # Widget C++ đã bị huỷ (đóng project / thoát app) -> ngắt timer.
            self._timer.stop()
            return
        self.update()

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSceneChange and value is None:
            if getattr(self, "_timer", None) is not None:
                self._timer.stop()
        return super().itemChange(change, value)

    # ------------------------------------------------------------------
    # Hình học
    # ------------------------------------------------------------------
    def boundingRect(self) -> QRectF:
        margin = max(RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0, POINT_MARKER_MARGIN)
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def shape(self):
        from PyQt6.QtGui import QPainterPath
        path = QPainterPath()
        r = self.rect()
        radius = min(r.width(), r.height()) / 2.0
        if radius <= 0:
            radius = 1.0
        path.addEllipse(r.center(), radius, radius)
        return path

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    @staticmethod
    def _hand_end(center: QPointF, angle_deg: float, length: float) -> QPointF:
        """Điểm cuối kim: 0 độ = 12 giờ (hướng lên), chiều kim đồng hồ."""
        rad = math.radians(angle_deg - 90.0)
        return QPointF(center.x() + length * math.cos(rad),
                       center.y() + length * math.sin(rad))

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        center = r.center()
        radius = max(4.0, min(r.width(), r.height()) / 2.0 - CLOCK_BORDER_WIDTH - 1.0)

        # 1. Mặt đồng hồ (áp dụng độ dày viền và kiểu nét từ tab Display)
        face_col = self.color if self.color else self.fill_color
        painter.setBrush(QBrush(face_col))
        b_w = border_width(self.model, CLOCK_BORDER_WIDTH) if (hasattr(self, "model") and self.model) else CLOCK_BORDER_WIDTH
        if b_w > 0:
            rim_pen = QPen(self.border_color, b_w)
            if hasattr(self, "model") and self.model:
                ds = self.model.get_string(ATTR_DASHES, "") or ""
                if ds:
                    dp = parse_dash_pattern(ds)
                    if dp:
                        rim_pen.setDashPattern(dp)
            painter.setPen(rim_pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, radius, radius)

        # 2. 12 vạch chia + chữ số
        tick_col = QColor(CLOCK_COLOR_TICK)
        tick_len = max(3.0, radius * 0.10)
        painter.setPen(QPen(tick_col, max(1.0, radius * 0.022)))
        for i in range(CLOCK_TICK_COUNT):
            angle = i * (360.0 / CLOCK_TICK_COUNT)
            p_outer = self._hand_end(center, angle, radius - 2.0)
            p_inner = self._hand_end(center, angle, radius - 2.0 - tick_len)
            painter.drawLine(p_outer, p_inner)

        font = QFont(SHAPE_FONT_FAMILY)
        font.setBold(True)
        font.setPointSize(max(CLOCK_FONT_SIZE, int(radius * 0.13)))
        painter.setFont(font)
        painter.setPen(QPen(QColor(CLOCK_COLOR_HOUR)))
        num_r = radius * 0.76
        for i in range(1, CLOCK_TICK_COUNT + 1):
            angle = i * (360.0 / CLOCK_TICK_COUNT)
            p = self._hand_end(center, angle, num_r)
            box = QRectF(p.x() - radius * 0.16, p.y() - radius * 0.16,
                         radius * 0.32, radius * 0.32)
            painter.drawText(box, Qt.AlignmentFlag.AlignCenter, str(i))

        # 3. Kim giờ / phút / giây
        if self._var_value is not None:
            # Kim điều khiển bằng biến: 1 vòng = full_circle (PAKMA tsUhr).
            frac = (float(self._var_value) / self.full_circle) % 1.0
            val_angle = frac * 360.0
            painter.setPen(QPen(QColor(CLOCK_COLOR_MINUTE), max(2.0, radius * 0.05),
                                Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(center, self._hand_end(center, val_angle, radius * 0.78))
        else:
            t = self.current_time()
            hour_angle = (t.hour() % 12) * 30.0 + t.minute() * 0.5
            minute_angle = t.minute() * 6.0
            second_angle = t.second() * 6.0

            painter.setPen(QPen(QColor(CLOCK_COLOR_HOUR), max(2.0, radius * 0.065),
                                Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(center, self._hand_end(center, hour_angle, radius * 0.50))

            painter.setPen(QPen(QColor(CLOCK_COLOR_MINUTE), max(1.5, radius * 0.042),
                                Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(center, self._hand_end(center, minute_angle, radius * 0.72))

            if self.show_seconds:
                painter.setPen(QPen(QColor(CLOCK_COLOR_SECOND), max(1.0, radius * 0.018),
                                    Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                painter.drawLine(center, self._hand_end(center, second_angle, radius * 0.78))

        # 4. Trục kim
        painter.setBrush(QBrush(QColor(CLOCK_COLOR_HOUR)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, max(2.0, radius * 0.045), max(2.0, radius * 0.045))

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(r.adjusted(1, 1, -1, -1))
            # Marker P1/P2 tại 2 góc chéo hộp bao (như Rect/Oval).
            painter.setPen(QPen(self.point_marker_color(), 1.0))
            mfont = painter.font()
            mfont.setPointSize(8)
            mfont.setBold(True)
            painter.setFont(mfont)
            painter.drawText(r.topLeft() + QPointF(3.0, -3.0), "P1")
            painter.drawText(r.bottomRight() + QPointF(3.0, 11.0), "P2")

        painter.restore()

    # ------------------------------------------------------------------
    # Menu / Thuộc tính
    # ------------------------------------------------------------------
    def get_context_menu(self) -> QMenu:
        menu = super().get_context_menu()
        if self._is_design_mode_active():
            act = menu.addAction(tr("menu.show_seconds", "Show second hand"))
            act.setCheckable(True)
            act.setChecked(self.show_seconds)
            act.toggled.connect(self.set_show_seconds)
        return menu

    def create_property_dialog(self, parent=None):
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.clock_sheet import ClockSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # 0.7.19: tab rieng "Clock" (PAKMA 2002: tsUhr) - Linked to / Full circle /
        # kim giây / giờ cố định.
        pd.add_sheet(ClockSheet(pd), PropertyDialog.FRONT)
        return pd
