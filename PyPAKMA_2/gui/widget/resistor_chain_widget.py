"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  fneuelemente.pas: brechteckkette -> mrechteckketteclick
  pakconst.pas    : zWiderstandskette (id 4) -> TResistorChain (Rechteckkette)
Dãy N ô vuông mắc nối tiếp giữa 2 điểm mút - dùng vẽ điện trở / dây dẫn có
nhiều phần tử trong mạch điện (giống ký hiệu "khung điện trở" của PAKMA gốc).
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF

from gui.widget.arrow_widget import ArrowWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_RESISTOR_CHAIN, RESISTOR_CHAIN_DEFAULT_WIDTH, RESISTOR_CHAIN_DEFAULT_HEIGHT,
    RESISTOR_CHAIN_COUNT, RESISTOR_CHAIN_COLOR_FILL, RESISTOR_CHAIN_COLOR_BORDER,
    RESISTOR_CHAIN_BORDER_WIDTH, RESISTOR_CHAIN_BREADTH,
    RESISTOR_CHAIN_MIN_COUNT, RESISTOR_CHAIN_MAX_COUNT,
    ATTR_BREADTH, ATTR_COUNT, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_COLOR, ATTR_DASHES,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class ResistorChainWidget(ArrowWidget):
    """
    Dãy ô vuông mắc nối tiếp (Ánh xạ TResistorChain của PAKMA Delphi).

    Số ô lấy từ ATTR_COUNT, chiều cao ô từ ATTR_BREADTH, màu / viền / nét đứt
    dùng chung tab FarbSheet như RectWidget.
    """
    PREFIX = SHAPE_PREFIX_RESISTOR_CHAIN

    def __init__(self, name: str = f"{SHAPE_PREFIX_RESISTOR_CHAIN}1", parent=None,
                 width: float = RESISTOR_CHAIN_DEFAULT_WIDTH,
                 height: float = RESISTOR_CHAIN_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.fill_color = QColor(RESISTOR_CHAIN_COLOR_FILL)
        self.border_color = QColor(RESISTOR_CHAIN_COLOR_BORDER)
        self.border_width = RESISTOR_CHAIN_BORDER_WIDTH
        self.breadth = RESISTOR_CHAIN_BREADTH

        if hasattr(self, "model") and self.model:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)
            if ATTR_COUNT not in self.model.data:
                self.model.put(ATTR_COUNT, RESISTOR_CHAIN_COUNT)
            if ATTR_BREADTH not in self.model.data:
                self.model.put(ATTR_BREADTH, self.breadth)

    # ------------------------------------------------------------------
    # Thuộc tính hiển thị
    # ------------------------------------------------------------------
    def segment_count(self) -> int:
        if hasattr(self, "model") and self.model:
            c = self.model.get_int(ATTR_COUNT, RESISTOR_CHAIN_COUNT)
        else:
            c = RESISTOR_CHAIN_COUNT
        return max(RESISTOR_CHAIN_MIN_COUNT, min(RESISTOR_CHAIN_MAX_COUNT, int(c)))

    def chain_breadth(self) -> float:
        if hasattr(self, "model") and self.model:
            return max(6.0, self.model.get_double(ATTR_BREADTH, RESISTOR_CHAIN_BREADTH))
        return RESISTOR_CHAIN_BREADTH

    def _chain_colors(self):
        fill_col = self.color if self.color else self.fill_color
        b_col = self.border_color
        if hasattr(self, "model") and self.model:
            fc = get_color(self.model, ATTR_COLOR, None)
            if fc:
                fill_col = fc
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = bc
        return fill_col, b_col

    def _chain_pen(self) -> QPen:
        b_w = RESISTOR_CHAIN_BORDER_WIDTH
        dash_pattern = []
        if hasattr(self, "model") and self.model:
            b_w = border_width(self.model, RESISTOR_CHAIN_BORDER_WIDTH)
            dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
            if dashes_str:
                dash_pattern = parse_dash_pattern(dashes_str)
        _, b_col = self._chain_colors()
        pen = QPen(b_col, max(0.4, b_w), Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.MiterJoin)
        if dash_pattern:
            pen.setDashPattern(dash_pattern)
        return pen

    # ------------------------------------------------------------------
    # Hình học
    # ------------------------------------------------------------------
    def _boxes(self):
        """Danh sách hình bình hành (4 điểm) của từng ô, tính theo p_from -> p_to."""
        p1, p2 = self.p_from, self.p_to
        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        length = math.hypot(dx, dy)
        if length < 1e-4:
            return [], p1, p2

        ux, uy = dx / length, dy / length
        half_b = self.chain_breadth() / 2.0
        nx, ny = -uy * half_b, ux * half_b

        n = self.segment_count()
        # 2 đầu chừa một đoạn dây dẫn ngắn nối vào ô đầu / ô cuối.
        lead = min(length * 0.12, self.chain_breadth() * 0.9)
        usable = max(1.0, length - 2.0 * lead)
        gap = min(usable / (n * 4.0), self.chain_breadth() * 0.5)
        box_len = max(1.0, (usable - gap * (n - 1)) / n)

        boxes = []
        cursor = lead
        for _ in range(n):
            a = p1 + QPointF(ux * cursor, uy * cursor)
            b = p1 + QPointF(ux * (cursor + box_len), uy * (cursor + box_len))
            boxes.append(QPolygonF([
                a + QPointF(nx, ny),
                b + QPointF(nx, ny),
                b - QPointF(nx, ny),
                a - QPointF(nx, ny),
            ]))
            cursor += box_len + gap
        return boxes, p1, p2

    def boundingRect(self) -> QRectF:
        p1, p2 = self.p_from, self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()):
            p1 = QPointF(0.0, 0.0)
        if math.isnan(p2.x()) or math.isnan(p2.y()):
            p2 = p1
        margin = self.chain_breadth() / 2.0 + 8.0
        min_x = min(p1.x(), p2.x()) - margin
        min_y = min(p1.y(), p2.y()) - margin
        max_x = max(p1.x(), p2.x()) + margin
        max_y = max(p1.y(), p2.y()) + margin
        return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        p1, p2 = self.p_from, self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y()):
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        boxes, start, end = self._boxes()
        _, b_col = self._chain_colors()
        pen = self._chain_pen()
        fill_col, _ = self._chain_colors()

        # Dây dẫn 2 đầu
        painter.setPen(pen)
        if boxes:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            first_pts = boxes[0]
            last_pts = boxes[-1]
            painter.drawLine(start, QPointF((first_pts[0].x() + first_pts[3].x()) / 2.0,
                                            (first_pts[0].y() + first_pts[3].y()) / 2.0))
            painter.drawLine(QPointF((last_pts[1].x() + last_pts[2].x()) / 2.0,
                                     (last_pts[1].y() + last_pts[2].y()) / 2.0), end)

        # Các ô
        painter.setBrush(QBrush(fill_col))
        painter.setPen(pen)
        for box in boxes:
            painter.drawPolygon(box)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            for box in boxes:
                painter.drawPolygon(box)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawLine(start, end)

        painter.restore()

    # ------------------------------------------------------------------
    # Thuộc tính
    # ------------------------------------------------------------------
    def create_property_dialog(self, parent=None):
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.resistor_chain_sheet import ResistorChainSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(ResistorChainSheet(pd), PropertyDialog.FRONT)
        return pd
