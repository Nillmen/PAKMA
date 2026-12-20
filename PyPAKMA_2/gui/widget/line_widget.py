"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  fneuelemente.pas: blinie -> mlinieclick
  pakconst.pas    : zLinie (id 0) -> TLinie-Komponente
Đường thẳng nối 2 điểm mút (from / to) với độ dày và kiểu nét (liền / đứt / chấm)
tùy biến - dùng vẽ trục, cạnh hình, đường phụ, tia sáng.
Kế thừa ArrowWidget để dùng lại ArrowWidgetModifier (kéo 2 đầu) nhưng KHÔNG vẽ
đầu / đuôi mũi tên.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

from gui.widget.arrow_widget import ArrowWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_LINE, LINE_DEFAULT_WIDTH, LINE_DEFAULT_HEIGHT,
    LINE_COLOR, LINE_WIDTH, LINE_BREADTH,
    ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES, ATTR_COLOR, POINT_MARKER_MARGIN,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class LineWidget(ArrowWidget):
    """
    Đường thẳng 2 điểm mút (Ánh xạ TLinie của PAKMA Delphi: zLinie).
    Không có đầu / đuôi mũi tên; độ dày lấy từ tab Màu (ATTR_BORDER),
    kiểu nét lấy từ ATTR_DASHES như BarWidget / RectWidget.
    """
    PREFIX = SHAPE_PREFIX_LINE

    def __init__(self, name: str = f"{SHAPE_PREFIX_LINE}1", parent=None,
                 width: float = LINE_DEFAULT_WIDTH, height: float = LINE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.fill_color = QColor(LINE_COLOR)
        self.border_color = QColor(LINE_COLOR)
        self.border_width = LINE_WIDTH
        # Breadth chỉ dùng để tính boundingRect / vùng bắt chuột (không tô dải).
        self.breadth = max(8.0, min(float(height), 16.0))

        # Seed màu / độ dày CHO WIDGET MỚI (file .pap đã có key thì giữ nguyên).
        if hasattr(self, "model") and self.model:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)

    # ------------------------------------------------------------------
    # Hình học
    # ------------------------------------------------------------------
    def boundingRect(self) -> QRectF:
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()):
            p1 = QPointF(0.0, 0.0)
        if math.isnan(p2.x()) or math.isnan(p2.y()):
            p2 = p1
        from gui.util.bitmap_mask import mask_segment_margin
        default_thick = max(self._line_thickness(), getattr(self, "breadth", LINE_BREADTH))
        half_b = max(
            default_thick / 2.0 + 6.0,
            POINT_MARKER_MARGIN,
            mask_segment_margin(self, max(16.0, default_thick)),
        )
        min_x = min(p1.x(), p2.x()) - half_b
        min_y = min(p1.y(), p2.y()) - half_b
        max_x = max(p1.x(), p2.x()) + half_b
        max_y = max(p1.y(), p2.y()) + half_b
        return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)

    def _line_thickness(self) -> float:
        """Độ dày nét vẽ hiện tại (model là source of truth, thiếu key -> LINE_WIDTH)."""
        if hasattr(self, "model") and self.model:
            return max(0.5, border_width(self.model, LINE_WIDTH))
        return LINE_WIDTH

    def _line_color(self) -> QColor:
        anim = getattr(self, "_anim_color", None)
        if isinstance(anim, QColor) and anim.isValid():
            return QColor(anim)
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                return QColor(c)
        return self.color if self.color else self.fill_color

    def _dash_pattern(self):
        if hasattr(self, "model") and self.model:
            dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
            if dashes_str:
                return parse_dash_pattern(dashes_str)
        return []

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y()):
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        from gui.util.bitmap_mask import resolve_active_mask, paint_segment_mask
        from util.constants import MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)

        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            pen = QPen(self._line_color(), self._line_thickness(),
                       Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            dash_pattern = self._dash_pattern()
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawLine(p1, p2)

        if mask_pm is not None:
            paint_segment_mask(painter, self, mask_pm, mask_spec, p1, p2,
                               default_thickness=max(16.0, self._line_thickness() * 4.0))

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawLine(p1, p2)
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.0))
            painter.drawEllipse(p1, 3.0, 3.0)
            painter.drawEllipse(p2, 3.0, 3.0)

        painter.restore()
        self._draw_p1p2_markers(painter)

    # ------------------------------------------------------------------
    # Thuộc tính
    # ------------------------------------------------------------------
    def create_property_dialog(self, parent=None):
        """Endpunkt (2 đầu) + Farb (màu / nét) + Coordinate system.

        Không dùng ArrowSheet vì đường thẳng không có 'Head Style' / 'Breadth'.
        """
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        self._add_point_binding_sheets(pd)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # P1/P2 lo 2 điểm; bỏ Endpunkt để tránh trùng.
        return pd
