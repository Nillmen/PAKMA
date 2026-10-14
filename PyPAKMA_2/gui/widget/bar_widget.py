import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF

from gui.widget.arrow_widget import ArrowWidget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_BAR, BAR_DEFAULT_WIDTH, BAR_DEFAULT_HEIGHT,
    BAR_COLOR_FILL, BAR_COLOR_BORDER, BAR_BORDER_WIDTH,
    ATTR_BREADTH
)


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

        if hasattr(self, "model") and self.model:
            if "color" not in self.model.data:
                self.model.set_color("color", self.fill_color)
            if "bordercolor" not in self.model.data:
                self.model.set_color("bordercolor", self.border_color)

    def create_property_dialog(self, parent=None):
        """Bar ve hinh chu nhat thuan (khong dau mui ten) -> khong dung nguyên
        dialog cua Arrow: truyen term='Bar' de ArrowSheet doi ngu 'Arrow'->'Bar'
        va an combo 'Head Style' (vo nghia voi bar)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.simple_arrow_sheet import ArrowSheet
        from gui.dlg.endpunkt_sheet import EndpunktSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # Thu tu nguoc de ArrowSheet(Bar) nam dau tien (FRONT chen vao vi tri 0).
        pd.add_sheet(EndpunktSheet(pd), PropertyDialog.FRONT)
        pd.add_sheet(ArrowSheet(pd, term="Bar"), PropertyDialog.FRONT)
        return pd


    def boundingRect(self) -> QRectF:
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()):
            p1 = QPointF(0.0, 0.0)
        if math.isnan(p2.x()) or math.isnan(p2.y()):
            p2 = p1
        half_b = (getattr(self, "breadth", 20.0) or 20.0) / 2.0 + 4.0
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

        col = self.color if self.color else self.fill_color
        painter.setBrush(QBrush(col))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawPolygon(poly)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawPolygon(poly)

        painter.restore()
        # Tether line render o scene-level (WidgetPanel.drawForeground)
