"""
Ánh xạ từ CoordinateWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hệ trục tọa độ Descartes Oxy khoa học (Coordinate Axes) với dải đo, vạch chia và nhãn số.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY,
    GAUGE_PREFIX_COORD, COORD_DEFAULT_WIDTH, COORD_DEFAULT_HEIGHT,
    COORD_COLOR_AXIS, COORD_COLOR_BG, COORD_COLOR_BORDER,
    TEXT_COLOR_TEXT,
    ATTR_XRANGE, ATTR_YRANGE, ATTR_XDIRECTION, ATTR_YDIRECTION
)


class CoordinateWidget(Widget):
    """
    Hệ trục tọa độ Descartes Oxy trên Canvas (Ánh xạ từ CoordinateWidget.java / coordinate.gif).
    DesignTool (JPAKMA CoordinateWidget.java line 24): chi hien khi soan thao,
    tu dong AN khi bam Play.
    """
    PREFIX = GAUGE_PREFIX_COORD
    IS_DESIGN_TOOL = True

    def __init__(self, name: str = f"{GAUGE_PREFIX_COORD}1", parent=None,
                 width: float = COORD_DEFAULT_WIDTH, height: float = COORD_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

        # Thiết lập dải tọa độ mặc định trong WidgetModel
        if not self.model.contains(ATTR_XRANGE):
            self.model.put(ATTR_XRANGE, 25.0)
            self.model.put(ATTR_YRANGE, 25.0)
            self.model.put(ATTR_XDIRECTION, 1)  # 1: Hướng sang phải (Right)
            self.model.put(ATTR_YDIRECTION, 0)  # 0: Hướng lên trên (Up)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ khung viền tọa độ (Nền trong suốt chuẩn Java CoordinateWidget.java)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(Qt.GlobalColor.black, 1.0))
        painter.drawRect(r)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        # Tâm tọa độ O(0,0) tại trung tâm của khung
        cx = r.x() + r.width() / 2.0
        cy = r.y() + r.height() / 2.0
        pad = 8.0

        axis_col = self.color if self.color else QColor(COORD_COLOR_AXIS)
        painter.setPen(QPen(axis_col, 1.8))

        # 2. Trục hoành Ox (Ngang)
        painter.drawLine(QPointF(r.left() + pad, cy), QPointF(r.right() - pad, cy))
        # Mũi tên đầu trục Ox (bên phải)
        arrow_x = QPolygonF([
            QPointF(r.right() - pad, cy),
            QPointF(r.right() - pad - 6.0, cy - 3.5),
            QPointF(r.right() - pad - 6.0, cy + 3.5)
        ])
        painter.setBrush(QBrush(axis_col))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(arrow_x)

        # 3. Trục tung Oy (Dọc)
        painter.setPen(QPen(axis_col, 1.8))
        painter.drawLine(QPointF(cx, r.bottom() - pad), QPointF(cx, r.top() + pad))
        # Mũi tên đầu trục Oy (trên đỉnh)
        arrow_y = QPolygonF([
            QPointF(cx, r.top() + pad),
            QPointF(cx - 3.5, r.top() + pad + 6.0),
            QPointF(cx + 3.5, r.top() + pad + 6.0)
        ])
        painter.setBrush(QBrush(axis_col))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(arrow_y)

        # 4. Các vạch chia và nhãn số
        painter.setPen(QPen(axis_col, 1.2))
        dash = 3.5
        # Vạch trên Ox
        x_min_pos = r.left() + pad + 15.0
        x_max_pos = r.right() - pad - 15.0
        painter.drawLine(QPointF(x_min_pos, cy - dash), QPointF(x_min_pos, cy + dash))
        painter.drawLine(QPointF(x_max_pos, cy - dash), QPointF(x_max_pos, cy + dash))

        # Vạch trên Oy
        y_min_pos = r.bottom() - pad - 15.0
        y_max_pos = r.top() + pad + 15.0
        painter.drawLine(QPointF(cx - dash, y_min_pos), QPointF(cx + dash, y_min_pos))
        painter.drawLine(QPointF(cx - dash, y_max_pos), QPointF(cx + dash, y_max_pos))

        # 5. Nhãn số dải đo (Chữ màu đen như Java)
        font = QFont(SHAPE_FONT_FAMILY, 7)
        painter.setFont(font)
        painter.setPen(QPen(Qt.GlobalColor.black))

        x_range = float(self.model.get(ATTR_XRANGE, 25.0))
        y_range = float(self.model.get(ATTR_YRANGE, 25.0))

        # Nhãn Ox
        painter.drawText(QRectF(x_max_pos - 15, cy + 4, 30, 10), Qt.AlignmentFlag.AlignCenter, f"{x_range:.1f}")
        painter.drawText(QRectF(x_min_pos - 15, cy + 4, 30, 10), Qt.AlignmentFlag.AlignCenter, f"{-x_range:.1f}")

        # Nhãn Oy
        painter.drawText(QRectF(cx + 4, y_max_pos - 5, 30, 10), Qt.AlignmentFlag.AlignLeft, f"{y_range:.1f}")
        painter.drawText(QRectF(cx + 4, y_min_pos - 5, 30, 10), Qt.AlignmentFlag.AlignLeft, f"{-y_range:.1f}")

        # Tên trục "x", "y"
        painter.setFont(QFont(SHAPE_FONT_FAMILY, 8, QFont.Weight.Bold))
        painter.setPen(QPen(Qt.GlobalColor.black))
        painter.drawText(QRectF(r.right() - pad - 12, cy - 14, 12, 12), Qt.AlignmentFlag.AlignCenter, "x")
        painter.drawText(QRectF(cx + 5, r.top() + pad, 12, 12), Qt.AlignmentFlag.AlignCenter, "y")

        painter.restore()

    def to_screen(self, px: float, py: float = None) -> tuple[float, float]:
        """
        Chuyển đổi tọa độ vật lý (px, py) sang tọa độ màn hình Canvas (Ánh xạ CoordinateTransform.java).
        Hỗ trợ cả to_screen(px, py) và to_screen(QPointF).
        """
        from PyQt6.QtCore import QPointF
        if isinstance(px, QPointF):
            py = px.y()
            px = px.x()
        elif py is None:
            py = 0.0

        r = self.rect()
        xrange = float(self.model.get(ATTR_XRANGE, 25.0))
        yrange = float(self.model.get(ATTR_YRANGE, 25.0))
        xdirection = int(self.model.get(ATTR_XDIRECTION, 1))
        ydirection = int(self.model.get(ATTR_YDIRECTION, 0))

        if xdirection == 0:  # VALUE_XDIRECTION_LEFT
            xrange = -xrange
        if ydirection == 0:  # VALUE_YDIRECTION_UP
            yrange = -yrange

        # Dash margins theo chuẩn JPAKMA: DASH_X_MARGIN = 23, DASH_Y_MARGIN = 23
        xscreen = max(1.0, r.width() / 2.0 - 23.0)
        yscreen = max(1.0, r.height() / 2.0 - 23.0)

        # Trong PyPAKMA, Widget được định vị với tâm tại self.pos() (rect: [-w/2, -h/2, w, h])
        center_x = self.x()
        center_y = self.y()

        sx = center_x + (px * xscreen / xrange) if xrange != 0 else center_x
        sy = center_y + (py * yscreen / yrange) if yrange != 0 else center_y
        return sx, sy

    def delta_to_screen(self, dx: float, dy: float) -> tuple[float, float]:
        """Chuyển đổi độ dài kích thước (dx, dy) sang độ dài màn hình (deltaTransformToScreen)."""
        r = self.rect()
        xrange = abs(float(self.model.get(ATTR_XRANGE, 25.0)))
        yrange = abs(float(self.model.get(ATTR_YRANGE, 25.0)))
        xscreen = max(1.0, r.width() / 2.0 - 23.0)
        yscreen = max(1.0, r.height() / 2.0 - 23.0)
        sdx = abs(float(dx) * xscreen / xrange) if xrange != 0 else abs(float(dx))
        sdy = abs(float(dy) * yscreen / yrange) if yrange != 0 else abs(float(dy))
        return sdx, sdy

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho CoordinateWidget (Axes, Farb).
        Khop JPAKMA: CoordinateWidget extends Widget truc tiep => chi co Farb + CoordinateWidgetSheet."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_widget_sheet import CoordinateWidgetSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(FarbSheet(pd))
        # JPAKMA CoordinateWidget.java: addSheet(new CoordinateWidgetSheet(pd, LT("Axes")), FRONT)
        pd.add_sheet(CoordinateWidgetSheet(pd), PropertyDialog.FRONT)
        return pd
