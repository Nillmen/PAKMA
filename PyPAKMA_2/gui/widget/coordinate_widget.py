"""
Ánh xạ từ CoordinateWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hệ trục tọa độ Descartes Oxy khoa học (Coordinate Axes) với dải đo, vạch chia và nhãn số.
"""
from typing import Optional
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.coord_convention import CoordFrame
from util.math_util import format_number
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY,
    GAUGE_PREFIX_COORD, COORD_DEFAULT_WIDTH, COORD_DEFAULT_HEIGHT,
    COORD_COLOR_AXIS, COORD_COLOR_BG, COORD_COLOR_BORDER,
    TEXT_COLOR_TEXT,
    ATTR_XRANGE, ATTR_YRANGE, ATTR_XDIRECTION, ATTR_YDIRECTION,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class CoordinateWidget(Widget):
    """
    Hệ trục tọa độ Descartes Oxy trên Canvas (Ánh xạ từ CoordinateWidget.java / coordinate.gif).
    DesignTool (JPAKMA CoordinateWidget.java line 24): chi hien khi soan thao,
    tu dong AN khi bam Play.
    """
    PREFIX = GAUGE_PREFIX_COORD
    IS_DESIGN_TOOL = True
    DASH_MARGIN = 23.0  # Chuẩn JPAKMA CoordinateWidget: DASH_X_MARGIN = DASH_Y_MARGIN = 23 px
    min_resize_width = 56.0
    min_resize_height = 56.0

    def __init__(self, name: str = f"{GAUGE_PREFIX_COORD}1", parent=None,
                 width: float = COORD_DEFAULT_WIDTH, height: float = COORD_DEFAULT_HEIGHT):
        self._cached_coord_frame: Optional[CoordFrame] = None
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.fill_color = QColor(COORD_COLOR_AXIS)
        self.border_color = QColor(Qt.GlobalColor.black)
        self.border_width = 1.0
        self._init_handles()

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, 1)

        # Thiết lập đầy đủ từng khóa dải tọa độ còn thiếu trong WidgetModel
        if not self.model.contains(ATTR_XRANGE):
            self.model.put(ATTR_XRANGE, 25.0)
        if not self.model.contains(ATTR_YRANGE):
            self.model.put(ATTR_YRANGE, 25.0)
        if not self.model.contains(ATTR_XDIRECTION):
            self.model.put(ATTR_XDIRECTION, 1)  # 1: Hướng sang phải (Right)
        if not self.model.contains(ATTR_YDIRECTION):
            self.model.put(ATTR_YDIRECTION, 0)  # 0: Hướng lên trên (Up)
        self._refresh_coord_frame()

    def _refresh_coord_frame(self) -> CoordFrame:
        """Tính lại và lưu cache CoordFrame bất biến (dùng mapToScene(rect().center()))."""
        r = self.rect()
        model = getattr(self, "model", None)
        try:
            xrange = float(model.get(ATTR_XRANGE, 25.0)) if model is not None else 25.0
        except (TypeError, ValueError):
            xrange = 25.0
        try:
            yrange = float(model.get(ATTR_YRANGE, 25.0)) if model is not None else 25.0
        except (TypeError, ValueError):
            yrange = 25.0
        try:
            xdir = int(model.get(ATTR_XDIRECTION, 1)) if model is not None else 1
        except (TypeError, ValueError):
            xdir = 1
        try:
            ydir = int(model.get(ATTR_YDIRECTION, 0)) if model is not None else 0
        except (TypeError, ValueError):
            ydir = 0
        half_w = max(1.0, r.width() / 2.0 - self.DASH_MARGIN)
        half_h = max(1.0, r.height() / 2.0 - self.DASH_MARGIN)
        center = self.mapToScene(r.center())
        frame = CoordFrame.from_axes(
            center.x(), center.y(), half_w, half_h,
            xrange, yrange, xdir, ydir,
            label=str(getattr(self, "name", "") or ""),
        )
        self._cached_coord_frame = frame
        return frame

    def setRect(self, r: QRectF, update_pivot: bool = False):
        super().setRect(r, update_pivot=update_pivot)
        if hasattr(self, "model"):
            self._refresh_coord_frame()

    def update_from_model(self):
        super().update_from_model()
        self._refresh_coord_frame()

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        res = super().itemChange(change, value)
        if change in (
            QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged,
            QGraphicsItem.GraphicsItemChange.ItemTransformHasChanged,
            QGraphicsItem.GraphicsItemChange.ItemSceneHasChanged,
        ):
            if hasattr(self, "model"):
                self._refresh_coord_frame()
        return res

    def coord_frame(self, scale_idx: int = 0) -> CoordFrame:
        """Trả về CoordFrame hiện hành của hệ trục (cập nhật cache ngay trên GUI thread)."""
        return self._refresh_coord_frame()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ khung viền tọa độ (nền trong suốt chuẩn Java, tôn trọng viền/nét đứt từ Display)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        b_col = QColor(Qt.GlobalColor.black)
        b_w = 1.0
        dash_pattern = []
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = QColor(bc)
            b_w = border_width(self.model, 1.0)
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dash_pattern = parse_dash_pattern(ds)
        if b_w > 0:
            frame_pen = QPen(b_col, b_w)
            if dash_pattern:
                frame_pen.setDashPattern(dash_pattern)
            painter.setPen(frame_pen)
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

        # Huong truc theo quy uoc JPAKMA CoordinateWidget.java:
        # xdirection: 1=RIGHT (duong sang phai), 0=LEFT; ydirection: 0=UP, 1=DOWN.
        # Mui ten + nhan ± phai doi cho (getLeftArrow/getRightArrow,
        # getInvertXPos/getInvertYPos) de khop chieu am->duong that cua to_screen().
        xdirection = int(self.model.get(ATTR_XDIRECTION, 1))
        ydirection = int(self.model.get(ATTR_YDIRECTION, 0))

        # 2. Truc hoành Ox (Ngang)
        painter.drawLine(QPointF(r.left() + pad, cy), QPointF(r.right() - pad, cy))
        # Mũi tên đầu trục Ox hướng về phía dương (LEFT: đầu trái; RIGHT: đầu phải)
        if xdirection == 0:  # VALUE_XDIRECTION_LEFT
            arrow_x = QPolygonF([
                QPointF(r.left() + pad, cy),
                QPointF(r.left() + pad + 6.0, cy - 3.5),
                QPointF(r.left() + pad + 6.0, cy + 3.5)
            ])
        else:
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
        # Mũi tên đầu trục Oy hướng về phía dương (UP: đỉnh; DOWN: đáy)
        if ydirection == 1:  # VALUE_YDIRECTION_DOWN
            arrow_y = QPolygonF([
                QPointF(cx, r.bottom() - pad),
                QPointF(cx - 3.5, r.bottom() - pad - 6.0),
                QPointF(cx + 3.5, r.bottom() - pad - 6.0)
            ])
        else:
            arrow_y = QPolygonF([
                QPointF(cx, r.top() + pad),
                QPointF(cx - 3.5, r.top() + pad + 6.0),
                QPointF(cx + 3.5, r.top() + pad + 6.0)
            ])
        painter.setBrush(QBrush(axis_col))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(arrow_y)

        # 4. Các vạch chia và nhãn số (bảo vệ không đảo vạch khi khung < 2 * DASH_MARGIN = 46 px)
        painter.setPen(QPen(axis_col, 1.2))
        dash = 3.5
        dash_x = min(self.DASH_MARGIN, max(2.0, r.width() / 2.0 - 2.0))
        dash_y = min(self.DASH_MARGIN, max(2.0, r.height() / 2.0 - 2.0))
        # Vạch trên Ox
        x_min_pos = r.left() + dash_x
        x_max_pos = r.right() - dash_x
        if x_max_pos > x_min_pos:
            painter.drawLine(QPointF(x_min_pos, cy - dash), QPointF(x_min_pos, cy + dash))
            painter.drawLine(QPointF(x_max_pos, cy - dash), QPointF(x_max_pos, cy + dash))

        # Vạch trên Oy
        y_min_pos = r.bottom() - dash_y
        y_max_pos = r.top() + dash_y
        if y_min_pos > y_max_pos:
            painter.drawLine(QPointF(cx - dash, y_min_pos), QPointF(cx + dash, y_min_pos))
            painter.drawLine(QPointF(cx - dash, y_max_pos), QPointF(cx + dash, y_max_pos))

        # 5. Nhãn số dải đo (Chữ màu đen, kích thước chuẩn JPAKMA không phóng to theo khung)
        coord_fs = 8
        painter.setFont(QFont(SHAPE_FONT_FAMILY, coord_fs))
        painter.setPen(QPen(Qt.GlobalColor.black))

        x_range = float(self.model.get(ATTR_XRANGE, 25.0))
        y_range = float(self.model.get(ATTR_YRANGE, 25.0))
        lbl_px = format_number(x_range, 4)
        lbl_mx = format_number(-x_range, 4)
        lbl_py = format_number(y_range, 4)
        lbl_my = format_number(-y_range, 4)

        # Nhan Ox: +x_range dat o PHIA DUONG cua truc x (parity paintXAxisLabel.java:
        # xdir==LEFT thi hoan doi vi tri min/max). Tinh clw bao gom ca dau '-'.
        fm = painter.fontMetrics()
        clw = max(
            fm.horizontalAdvance(lbl_px),
            fm.horizontalAdvance(lbl_mx),
            fm.horizontalAdvance(lbl_py),
            fm.horizontalAdvance(lbl_my),
        ) + 10
        clh = fm.height()
        rect_plus_x = QRectF(x_max_pos - clw / 2, cy + 4, clw, clh)
        rect_minus_x = QRectF(x_min_pos - clw / 2, cy + 4, clw, clh)
        if xdirection == 0:  # LEFT: duong o ben trai
            rect_plus_x, rect_minus_x = rect_minus_x, rect_plus_x
        painter.drawText(rect_plus_x, Qt.AlignmentFlag.AlignCenter, lbl_px)
        painter.drawText(rect_minus_x, Qt.AlignmentFlag.AlignCenter, lbl_mx)

        # Nhan Oy: +y_range dat o PHIA DUONG cua truc y (parity paintYAxisLabel.java:
        # ydir==DOWN thi hoan doi vi tri min/max).
        rect_plus_y = QRectF(cx + 4, y_max_pos - clh / 2, clw, clh)
        rect_minus_y = QRectF(cx + 4, y_min_pos - clh / 2, clw, clh)
        if ydirection == 1:  # DOWN: duong o phia duoi
            rect_plus_y, rect_minus_y = rect_minus_y, rect_plus_y
        painter.drawText(rect_plus_y, Qt.AlignmentFlag.AlignLeft, lbl_py)
        painter.drawText(rect_minus_y, Qt.AlignmentFlag.AlignLeft, lbl_my)

        # Tên trục "x", "y" ở đầu dương (cùng phía mũi tên), cố định 9pt bold chuẩn JPAKMA
        axis_fs = 9
        painter.setFont(QFont(SHAPE_FONT_FAMILY, axis_fs, QFont.Weight.Bold))
        fm_axis = painter.fontMetrics()
        w_x = fm_axis.horizontalAdvance("x")
        w_y = fm_axis.horizontalAdvance("y")
        painter.setPen(QPen(Qt.GlobalColor.black))
        if xdirection == 0:
            painter.drawText(QPointF(r.left() + pad - 2, cy - 5), "x")
        else:
            painter.drawText(QPointF(r.right() - pad - w_x + 2, cy - 5), "x")
        if ydirection == 1:
            y_base = min(r.bottom() - pad + 2.0, r.bottom() - fm_axis.descent() - 1.0)
            painter.drawText(QPointF(cx - w_y - 5, y_base), "y")
        else:
            painter.drawText(QPointF(cx - w_y - 5, r.top() + pad + fm_axis.ascent() - 2), "y")

        painter.restore()

    def to_screen(self, px: float, py: float = None, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi tọa độ vật lý (px, py) sang tọa độ màn hình Canvas (hỗ trợ QPointF)."""
        if isinstance(px, QPointF):
            py = px.y()
            px = px.x()
        elif py is None:
            py = 0.0
        return self.coord_frame(scale_idx).to_scene(px, py)

    def to_world(self, sx: float, sy: float = None, scale_idx: int = 0) -> tuple[float, float]:
        """Ngược của `to_screen`: tọa độ Canvas -> tọa độ vật lý (hỗ trợ QPointF)."""
        if isinstance(sx, QPointF):
            sy = sx.y()
            sx = sx.x()
        elif sy is None:
            sy = 0.0
        return self.coord_frame(scale_idx).from_scene(sx, sy)

    def from_screen(self, sx: float, sy: float = None, scale_idx: int = 0) -> tuple[float, float]:
        """Bí danh của `to_world`: tọa độ Canvas -> tọa độ vật lý."""
        return self.to_world(sx, sy, scale_idx)

    def delta_to_screen(self, dx: float, dy: float, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi vector độ dời có dấu (dx, dy) sang Scene (khớp JPAKMA deltaTransformToScreen)."""
        return self.coord_frame(scale_idx).delta_to_scene(dx, dy)

    def delta_from_screen(self, dsx: float, dsy: float, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi vector độ dời có dấu (dsx, dsy) từ Scene sang hệ trục."""
        return self.coord_frame(scale_idx).delta_from_scene(dsx, dsy)

    def size_to_screen(self, w: float, h: float, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi kích thước (luôn không âm) sang Scene."""
        return self.coord_frame(scale_idx).size_to_scene(w, h)

    def size_from_screen(self, sw: float, sh: float, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi kích thước (luôn không âm) từ Scene sang hệ trục."""
        return self.coord_frame(scale_idx).size_from_scene(sw, sh)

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
