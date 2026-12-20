import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF

from gui.widget.arrow_widget import ArrowWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_BAR, BAR_DEFAULT_WIDTH, BAR_DEFAULT_HEIGHT,
    BAR_COLOR_FILL, BAR_COLOR_BORDER, BAR_BORDER_WIDTH,
    ATTR_BREADTH, ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES, POINT_MARKER_MARGIN
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class BarWidget(ArrowWidget):
    """
    Thanh chắn / Thước đo chữ nhật (Ánh xạ 1:1 từ BarWidget.java).
    Kế thừa ArrowWidget, có 2 điểm mút (from, to) và độ dày breadth.
    """
    PREFIX = SHAPE_PREFIX_BAR

    def __init__(self, name: str = f"{SHAPE_PREFIX_BAR}1", parent=None,
                 width: float = BAR_DEFAULT_WIDTH, height: float = BAR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.fill_color = QColor(BAR_COLOR_FILL)
        self.border_color = QColor(BAR_COLOR_BORDER)
        self.border_width = BAR_BORDER_WIDTH
        self.breadth = max(20.0, height)

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
                self.model.set_color("bordercolor", self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)

    def create_property_dialog(self, parent=None):
        """Bar ve hinh chu nhat thuan (khong dau mui ten) -> khong dung nguyên
        dialog cua Arrow: truyen term='Bar' de ArrowSheet doi ngu 'Arrow'->'Bar'
        va an combo 'Head Style' (vo nghia voi bar)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.simple_arrow_sheet import ArrowSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        self._add_point_binding_sheets(pd)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # P1/P2 lo 2 điểm; bỏ Endpunkt/Fusspunkt để tránh trùng.
        pd.add_sheet(ArrowSheet(pd, term="Bar"), PropertyDialog.FRONT)
        return pd


    def boundingRect(self) -> QRectF:
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()):
            p1 = QPointF(0.0, 0.0)
        if math.isnan(p2.x()) or math.isnan(p2.y()):
            p2 = p1
        b_w = (border_width(self.model, BAR_BORDER_WIDTH)
               if (hasattr(self, "model") and self.model) else BAR_BORDER_WIDTH)
        from gui.util.bitmap_mask import mask_segment_margin
        default_thick = getattr(self, "breadth", 20.0) or 20.0
        half_b = max(
            default_thick / 2.0 + b_w + 4.0,
            POINT_MARKER_MARGIN,
            mask_segment_margin(self, default_thick),
        )
        min_x = min(p1.x(), p2.x()) - half_b
        min_y = min(p1.y(), p2.y()) - half_b
        max_x = max(p1.x(), p2.x()) + half_b
        max_y = max(p1.y(), p2.y()) + half_b
        return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y()):
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        length = math.hypot(dx, dy)
        if length < 1e-4:
            length = 1e-4

        mx = dx / length
        my = dy / length
        half_b = (getattr(self, "breadth", 20.0) or 20.0) / 2.0
        nx = my * half_b
        ny = -mx * half_b

        poly = QPolygonF([
            QPointF(p1.x() + nx, p1.y() + ny),
            QPointF(p2.x() + nx, p2.y() + ny),
            QPointF(p2.x() - nx, p2.y() - ny),
            QPointF(p1.x() - nx, p1.y() - ny),
        ])

        from gui.util.bitmap_mask import resolve_active_mask, paint_segment_mask
        from util.constants import MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)

        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            col = self.color if self.color else self.fill_color
            painter.setBrush(QBrush(col))

            # Vien: doc tu model (tab Display) giong Rect/Oval — thieu key 'border'
            # thi giu do day mac dinh BAR_BORDER_WIDTH nhu ban cu.
            b_col = self.border_color
            b_w = BAR_BORDER_WIDTH
            dash_pattern = []
            if hasattr(self, "model") and self.model:
                b_w = border_width(self.model, BAR_BORDER_WIDTH)
                bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                      or get_color(self.model, "bordercolor", None))
                if bc:
                    b_col = bc
                dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
                if dashes_str:
                    dash_pattern = parse_dash_pattern(dashes_str)

            if b_w > 0:
                pen = QPen(b_col, b_w)
                if dash_pattern:
                    pen.setDashPattern(dash_pattern)
                painter.setPen(pen)
            else:
                painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(poly)

        if mask_pm is not None:
            paint_segment_mask(painter, self, mask_pm, mask_spec, p1, p2,
                               default_thickness=max(16.0, getattr(self, "breadth", 20.0) or 20.0))

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawPolygon(poly)

        painter.restore()
        self._draw_p1p2_markers(painter)
