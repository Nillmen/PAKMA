"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  fneuelemente.pas: bdreieck -> mdreieckclick
  pakconst.pas    : zDreieck (id 17) -> TDreieck-Komponente
Tam giác đồ họa 3 đỉnh tự do (P0, P1, P2) cho phép kéo 3 đỉnh độc lập để tạo mọi
loại tam giác (vuông, nhọn, tù, mặt phẳng nghiêng), tô màu + viền, xoay 360 độ.
"""
from typing import Optional, List
from PyQt6.QtWidgets import (
    QGraphicsItem, QGraphicsEllipseItem, QStyleOptionGraphicsItem, QWidget
)
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QPolygonF, QPainterPath, QCursor
)

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_TRIANGLE, TRIANGLE_DEFAULT_WIDTH, TRIANGLE_DEFAULT_HEIGHT,
    TRIANGLE_COLOR_FILL, TRIANGLE_COLOR_BORDER, TRIANGLE_BORDER_WIDTH,
    ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES, ATTR_COLOR, ATTR_CLASS,
    ATTR_TRIANGLE_ORIENTATION, TRIANGLE_ORIENTATION_UP,
    TRIANGLE_ORIENTATION_DOWN, TRIANGLE_ORIENTATION_LEFT,
    TRIANGLE_ORIENTATION_RIGHT,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width, is_filled


class TriangleVertexHandle(QGraphicsEllipseItem):
    """Điểm neo hình tròn tại mỗi đỉnh trong số 3 đỉnh của tam giác."""

    def __init__(self, index: int, parent_widget: "TriangleWidget"):
        size = 8.0
        super().__init__(-size / 2.0, -size / 2.0, size, size, parent_widget)
        self.index = index
        self.position = index
        self.widget = parent_widget

        self.setBrush(QBrush(QColor("#FFFFFF")))
        self.setPen(QPen(QColor("#0066CC"), 1.5))
        self.setZValue(50)
        self.setCursor(QCursor(Qt.CursorShape.CrossCursor))
        self.setAcceptHoverEvents(True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        self.setVisible(False)
        self._is_hovered = False

    def update_position(self, rect=None):
        if hasattr(self.widget, "polygon"):
            pts = self.widget.polygon()
            if self.index < len(pts):
                self.setPos(pts[self.index])

    def hoverEnterEvent(self, event):
        self._is_hovered = True
        self.setPen(QPen(QColor("#2563EB"), 2.0))
        self.setBrush(QBrush(QColor("#60A5FA")))
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._is_hovered = False
        self.setPen(QPen(QColor("#0066CC"), 1.5))
        self.setBrush(QBrush(QColor("#FFFFFF")))
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            event.accept()
            new_local_pos = self.widget.mapFromScene(event.scenePos())
            self.widget.vertex_handle_moved(self.index, new_local_pos)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            self.widget.vertex_handle_released(self.index)


class TriangleWidget(Widget):
    """
    Tam giác đồ họa 3 đỉnh tự do (Ánh xạ TDreieck của PAKMA Delphi: zDreieck).

    Có 3 điểm neo tròn tại đúng 3 đỉnh P0, P1, P2.
    Kéo đỉnh nào thì đỉnh đó dời đi tương ứng, cho phép tạo tam giác vuông,
    tam giác nhọn, tù, mặt phẳng nghiêng tùy ý.
    """
    PREFIX = SHAPE_PREFIX_TRIANGLE
    supports_fill = True

    def __init__(self, name: str = f"{SHAPE_PREFIX_TRIANGLE}1", parent=None,
                 width: float = TRIANGLE_DEFAULT_WIDTH, height: float = TRIANGLE_DEFAULT_HEIGHT):
        self._points: List[QPointF] = []
        self._has_custom_points = False
        self._vertex_handles: List[TriangleVertexHandle] = []

        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # Dùng 3 điểm neo đỉnh thay vì 8 điểm neo bounding box
        self.is_rotatable = True
        self.supports_shear = False

        self.fill_color = QColor(TRIANGLE_COLOR_FILL)
        self.border_color = QColor(TRIANGLE_COLOR_BORDER)
        self.border_width = TRIANGLE_BORDER_WIDTH

        # Seed giá trị mặc định CHỈ cho widget mới
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            self.model.set_color(ATTR_COLOR, self.fill_color)
            self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            self.model.put(ATTR_BORDER, self.border_width)

        self._init_triangle_points()
        self._init_vertex_handles()

    # ------------------------------------------------------------------
    # Điểm & Hình học
    # ------------------------------------------------------------------
    def _calc_orientation_points(self) -> List[QPointF]:
        r = self.rect()
        c = r.center()
        o = self.orientation()
        if o == TRIANGLE_ORIENTATION_DOWN:
            return [QPointF(r.left(), r.top()), QPointF(r.right(), r.top()),
                    QPointF(c.x(), r.bottom())]
        elif o == TRIANGLE_ORIENTATION_LEFT:
            return [QPointF(r.left(), c.y()), QPointF(r.right(), r.top()),
                    QPointF(r.right(), r.bottom())]
        elif o == TRIANGLE_ORIENTATION_RIGHT:
            return [QPointF(r.right(), c.y()), QPointF(r.left(), r.top()),
                    QPointF(r.left(), r.bottom())]
        else:
            return [QPointF(c.x(), r.top()), QPointF(r.right(), r.bottom()),
                    QPointF(r.left(), r.bottom())]

    def _init_triangle_points(self):
        if hasattr(self, "model") and self.model:
            if self.model.get_bool("is_custom_triangle", False) and self.model.contains("p00"):
                p0 = self.model.get_point("p00", None)
                p1 = self.model.get_point("p01", None)
                p2 = self.model.get_point("p02", None)
                if p0 and p1 and p2:
                    self._points = [QPointF(float(p0[0]), float(p0[1])),
                                    QPointF(float(p1[0]), float(p1[1])),
                                    QPointF(float(p2[0]), float(p2[1]))]
                    self._has_custom_points = True
                    return

        self._points = self._calc_orientation_points()
        self._has_custom_points = False

    def polygon(self) -> QPolygonF:
        """Tam giác 3 đỉnh: nếu có custom points thì trả về _points, ngược lại tính theo orientation."""
        if getattr(self, "_has_custom_points", False) and getattr(self, "_points", None) and len(self._points) == 3:
            return QPolygonF(self._points)
        pts = self._calc_orientation_points()
        self._points = pts
        return QPolygonF(pts)

    def orientation(self) -> str:
        """Hướng đỉnh đang dùng (mặc định "up")."""
        if hasattr(self, "model") and self.model:
            value = str(self.model.get_string(
                ATTR_TRIANGLE_ORIENTATION, TRIANGLE_ORIENTATION_UP) or "").strip().lower()
            if value in (TRIANGLE_ORIENTATION_DOWN, TRIANGLE_ORIENTATION_LEFT,
                         TRIANGLE_ORIENTATION_RIGHT):
                return value
        return TRIANGLE_ORIENTATION_UP

    def boundingRect(self) -> QRectF:
        poly = self.polygon()
        r = poly.boundingRect()
        margin = RESIZE_HANDLE_SIZE + 10.0
        return r.adjusted(-margin, -margin, margin, margin)

    def shape(self):
        path = QPainterPath()
        path.addPolygon(self.polygon())
        path.closeSubpath()
        return path

    # ------------------------------------------------------------------
    # Điểm neo đỉnh (Vertex Handles)
    # ------------------------------------------------------------------
    def _init_vertex_handles(self):
        self._vertex_handles = [
            TriangleVertexHandle(0, self),
            TriangleVertexHandle(1, self),
            TriangleVertexHandle(2, self),
        ]
        self.handles = self._vertex_handles
        self._layout_handles()
        self._update_handles_visibility()

    def _layout_handles(self):
        if not hasattr(self, "_vertex_handles") or not self._vertex_handles:
            return
        poly = self.polygon()
        for i, h in enumerate(self._vertex_handles):
            if i < len(poly):
                h.setPos(poly[i])

    def _update_handles_visibility(self):
        show = self.isSelected()
        for h in getattr(self, "handles", []):
            h.setVisible(show)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            for h in getattr(self, "handles", []):
                h.setVisible(bool(value))
        return super().itemChange(change, value)

    def vertex_handle_moved(self, index: int, new_local_pos: QPointF):
        self._has_custom_points = True
        if not hasattr(self, "_points") or len(self._points) != 3:
            self._points = self._calc_orientation_points()
        self._points[index] = new_local_pos
        if index < len(self._vertex_handles):
            self._vertex_handles[index].setPos(new_local_pos)

        self.prepareGeometryChange()
        br = QPolygonF(self._points).boundingRect()
        self._rect = br
        self._width = max(10.0, br.width())
        self._height = max(10.0, br.height())
        self.update()

    def vertex_handle_released(self, index: int):
        if hasattr(self, "model") and self.model and len(self._points) == 3:
            self.model.put("p00", (self._points[0].x(), self._points[0].y()))
            self.model.put("p01", (self._points[1].x(), self._points[1].y()))
            self.model.put("p02", (self._points[2].x(), self._points[2].y()))
            self.model.put("is_custom_triangle", True)
            self.model.put("width", self._width)
            self.model.put("height", self._height)
            if hasattr(self, "save_to_model"):
                self.save_to_model()

    def update_from_model(self):
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            if not self.model.get_bool("is_custom_triangle", False):
                self._has_custom_points = False
                self._points = self._calc_orientation_points()
            else:
                self._init_triangle_points()
            self._layout_handles()
            self.update()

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
        """Ort + Farb + Coordinate system + tab Triangle (hướng đỉnh) - không
        có tab Image vì tam giác không nhúng ảnh."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.triangle_sheet import TriangleSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(TriangleSheet(pd), PropertyDialog.FRONT)
        return pd
