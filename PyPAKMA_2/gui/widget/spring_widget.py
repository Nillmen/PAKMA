"""
Ánh xạ từ SpringWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Lò xo dao động đàn hồi harmonic với các vòng xoắn chuẩn vật lý.
Kế thừa ArrowWidget và dùng ArrowWidgetModifier: kéo điểm ngọn để vừa xoay 360 độ vừa co giãn độ dài lò xo.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPainterPath

from gui.widget.arrow_widget import ArrowWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_SPRING, SPRING_DEFAULT_WIDTH, SPRING_DEFAULT_HEIGHT,
    SPRING_COLOR, SPRING_WIDTH, SPRING_DEFAULT_COILS, SPRING_LEAD_OFFSET,
    ATTR_COLOR, ATTR_BORDER, ATTR_CLASS, ATTR_SEGMENTS, ATTR_BREADTH, ATTR_DASHES
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class SpringWidget(ArrowWidget):
    """
    Lò xo dao động đàn hồi harmonic với các vòng xoắn chuẩn vật lý (Ánh xạ từ SpringWidget.java).
    Kế thừa ArrowWidget và hỗ trợ xoay tự do 360 độ và co giãn qua 2 điểm mút.
    """
    PREFIX = SHAPE_PREFIX_SPRING

    def __init__(self, name: str = f"{SHAPE_PREFIX_SPRING}1", parent=None,
                 width: float = SPRING_DEFAULT_WIDTH, height: float = SPRING_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)

        self.spring_color = QColor(SPRING_COLOR)
        self.spring_width = SPRING_WIDTH
        self.num_coils = SPRING_DEFAULT_COILS
        self.lead_offset = SPRING_LEAD_OFFSET
        self.breadth = max(24.0, height)

        self.fill_color = QColor(self.spring_color)
        self.border_color = QColor(self.spring_color)
        self.border_width = self.spring_width

        if hasattr(self, "model") and self.model:
            if ATTR_SEGMENTS not in self.model.data:
                self.model.put(ATTR_SEGMENTS, self.num_coils)
            if ATTR_CLASS not in self.model.data:
                if ATTR_COLOR not in self.model.data:
                    self.model.set_color(ATTR_COLOR, self.spring_color)
                if ATTR_BORDER not in self.model.data:
                    self.model.put(ATTR_BORDER, self.spring_width)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ đường zigzag / harmonic của lò xo 360 độ từ p_from đến p_to."""
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        p1 = self.p_from
        p2 = self.p_to

        from gui.util.bitmap_mask import resolve_active_mask, paint_segment_mask
        from util.constants import MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)

        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            dx = p2.x() - p1.x()
            dy = p2.y() - p1.y()
            length = math.hypot(dx, dy)
            if length < 1.0:
                length = 1.0

            # Vector chỉ phương đơn vị và vector pháp tuyến
            mx = dx / length
            my = dy / length
            nx = -my
            ny = mx

            lead = min(self.lead_offset, length * 0.15)
            amp = self.breadth / 2.0  # Biên độ dao động nửa bề rộng

            path = QPainterPath()
            path.moveTo(p1)

            # Đoạn chì đầu mút gốc
            lead_start = QPointF(p1.x() + mx * lead, p1.y() + my * lead)
            path.lineTo(lead_start)

            # Phần thân cuộn lò xo (zigzag harmonic)
            span = length - 2.0 * lead
            if span > 10.0 and self.num_coils > 0:
                step = span / (4.0 * self.num_coils)
                for i in range(self.num_coils):
                    # Đỉnh sóng dương
                    d1 = (4 * i + 1) * step
                    p_peak1 = QPointF(lead_start.x() + mx * d1 + nx * amp, lead_start.y() + my * d1 + ny * amp)
                    path.lineTo(p_peak1)

                    # Đỉnh sóng âm
                    d2 = (4 * i + 3) * step
                    p_peak2 = QPointF(lead_start.x() + mx * d2 - nx * amp, lead_start.y() + my * d2 - ny * amp)
                    path.lineTo(p_peak2)

                lead_end = QPointF(p2.x() - mx * lead, p2.y() - my * lead)
                path.lineTo(lead_end)

            # Đoạn chì đầu mút ngọn
            path.lineTo(p2)

            # Vẽ đường lò xo nét đậm (ưu tiên màu động _anim_color, hỗ trợ nét đứt ATTR_DASHES)
            pen_width = border_width(self.model, self.spring_width) or self.spring_width
            anim = getattr(self, "_anim_color", None)
            col = anim if (isinstance(anim, QColor) and anim.isValid()) else self.spring_color
            pen = QPen(col, pen_width, Qt.PenStyle.SolidLine,
                       Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            if hasattr(self, "model") and self.model:
                dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
                if dashes_str:
                    dash_pattern = parse_dash_pattern(dashes_str)
                    if dash_pattern:
                        pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(path)

        if mask_pm is not None:
            paint_segment_mask(painter, self, mask_pm, mask_spec, p1, p2,
                               default_thickness=max(16.0, self.breadth))

        painter.restore()
        self._draw_p1p2_markers(painter)

    def update_from_model(self):
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            seg = self.model.get_int(ATTR_SEGMENTS, -1)
            if seg > 0:
                self.num_coils = seg
            b = self.model.get_double(ATTR_BREADTH, -1.0)
            if b > 0:
                self.breadth = b
            c = get_color(self.model, "color", None)
            if c:
                self.spring_color = c
                self.fill_color = QColor(c)
                self.border_color = QColor(c)
            self.update()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho SpringWidget (Spring, Geometry, Display, Coordinate system)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.spring_sheet import SpringSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        self._add_point_binding_sheets(pd)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # P1/P2 lo 2 điểm; bỏ Endpunkt/Fusspunkt để tránh trùng.
        pd.add_sheet(SpringSheet(pd), PropertyDialog.FRONT)
        return pd
