"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  fneuelemente.pas: bdreieck -> mdreieckclick
  pakconst.pas    : zDreieck (id 17) -> TDreieck-Komponente
Tam giác cân (đỉnh trên giữa, cạnh đáy nằm ngang) tô màu + viền, co giãn 8 chiều
và xoay 360 độ.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_TRIANGLE, TRIANGLE_DEFAULT_WIDTH, TRIANGLE_DEFAULT_HEIGHT,
    TRIANGLE_COLOR_FILL, TRIANGLE_COLOR_BORDER, TRIANGLE_BORDER_WIDTH,
    ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES, ATTR_COLOR, ATTR_CLASS,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width, is_filled


class TriangleWidget(Widget):
    """
    Tam giác cân (Ánh xạ TDreieck của PAKMA Delphi: zDreieck).

    Đỉnh trên nằm giữa cạnh trên của khung, hai đỉnh đáy trùng góc dưới trái /
    dưới phải - nhờ vậy kéo 8 hộp co giãn là thay đổi được cả chiều cao lẫn
    độ rộng đáy như mong đợi.
    """
    PREFIX = SHAPE_PREFIX_TRIANGLE
    supports_fill = True

    def __init__(self, name: str = f"{SHAPE_PREFIX_TRIANGLE}1", parent=None,
                 width: float = TRIANGLE_DEFAULT_WIDTH, height: float = TRIANGLE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = False

        self.fill_color = QColor(TRIANGLE_COLOR_FILL)
        self.border_color = QColor(TRIANGLE_COLOR_BORDER)
        self.border_width = TRIANGLE_BORDER_WIDTH

        # Seed giá trị mặc định CHỈ cho widget mới (file .pap đã có thì giữ nguyên).
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            self.model.set_color(ATTR_COLOR, self.fill_color)
            self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            self.model.put(ATTR_BORDER, self.border_width)

        self._init_handles()

    # ------------------------------------------------------------------
    # Hình học
    # ------------------------------------------------------------------
    def polygon(self) -> QPolygonF:
        """Tam giác cân vừa khít self.rect()."""
        r = self.rect()
        return QPolygonF([
            QPointF(r.center().x(), r.top()),
            QPointF(r.right(), r.bottom()),
            QPointF(r.left(), r.bottom()),
        ])

    def boundingRect(self) -> QRectF:
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def shape(self):
        from PyQt6.QtGui import QPainterPath
        path = QPainterPath()
        path.addPolygon(self.polygon())
        path.closeSubpath()
        return path

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        poly = self.polygon()
        fill_col = self.color if self.color else self.fill_color
        b_col = self.border_color
        b_w = TRIANGLE_BORDER_WIDTH
        filled = True
        dash_pattern = []
        if hasattr(self, "model") and self.model:
            b_w = border_width(self.model, TRIANGLE_BORDER_WIDTH)
            filled = is_filled(self.model)
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = bc
            fc = get_color(self.model, ATTR_COLOR, None)
            if fc:
                fill_col = fc
            dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
            if dashes_str:
                dash_pattern = parse_dash_pattern(dashes_str)

        painter.setBrush(QBrush(fill_col) if filled else Qt.BrushStyle.NoBrush)
        if b_w > 0:
            pen = QPen(b_col, b_w, Qt.PenStyle.SolidLine,
                       Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(poly)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawPolygon(poly)

        painter.restore()

    # ------------------------------------------------------------------
    # Thuộc tính
    # ------------------------------------------------------------------
    def create_property_dialog(self, parent=None):
        """Ort + Winkel + Farb + Coordinate system (giống RectWidget nhưng không
        có tab Image vì tam giác không nhúng ảnh)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        return pd
