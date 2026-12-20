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
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN, POINT_MARKER_MARGIN,
    COLOR_TRI_VERTEX_FILL, COLOR_TRI_VERTEX_BORDER,
    COLOR_TRI_VERTEX_HOVER_BORDER, COLOR_TRI_VERTEX_HOVER_FILL,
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

        self.setBrush(QBrush(QColor(COLOR_TRI_VERTEX_FILL)))
        self.setPen(QPen(QColor(COLOR_TRI_VERTEX_BORDER), 1.5))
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
        self.setPen(QPen(QColor(COLOR_TRI_VERTEX_HOVER_BORDER), 2.0))
        self.setBrush(QBrush(QColor(COLOR_TRI_VERTEX_HOVER_FILL)))
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._is_hovered = False
        self.setPen(QPen(QColor(COLOR_TRI_VERTEX_BORDER), 1.5))
        self.setBrush(QBrush(QColor(COLOR_TRI_VERTEX_FILL)))
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.widget._begin_vertex_drag()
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


class TriangleGeometry:
    """Adapter P1/P2/P3 cho tam giác (3 đỉnh). kind = "tri3".

    Gắn với widget để quy đổi đúng hệ (pos + xoay): đọc bằng
    ``get_anchor_scene_pos(p0/p1/p2)``, ghi bằng ``mapFromScene`` + tái tính
    khung (``_sync_bounds_to_points``). Nhờ vậy P1/P2/P3 là toạ độ SCENE (nhất
    quán rect/oval/circle) và đúng cả khi tam giác bị xoay.
    """

    kind = "tri3"
    point_count = 3
    _ANCHORS = ("p0", "p1", "p2")
    _IDX = {"P1": 0, "P2": 1, "P3": 2}

    def __init__(self, widget):
        self.widget = widget

    def read_point(self, model, point):
        idx = self._IDX.get((point or "P1").strip().upper())
        if idx is None:
            return None
        p = self.widget.get_anchor_scene_pos(self._ANCHORS[idx])
        if p is None:
            return None
        return float(p.x()), float(p.y())

    def apply(self, model, points):
        if len(points) < 3:
            return
        locals_ = [self.widget.mapFromScene(QPointF(points[i][0], points[i][1]))
                   for i in range(3)]
        self.widget._has_custom_points = True
        self.widget._points = locals_
        self.widget._sync_bounds_to_points()


class TriangleWidget(Widget):
    """
    Tam giác đồ họa 3 đỉnh tự do (Ánh xạ TDreieck của PAKMA Delphi: zDreieck).

    Có 3 điểm neo tròn tại đúng 3 đỉnh P0, P1, P2.
    Kéo đỉnh nào thì đỉnh đó dời đi tương ứng, cho phép tạo tam giác vuông,
    tam giác nhọn, tù, mặt phẳng nghiêng tùy ý.
    """
    PREFIX = SHAPE_PREFIX_TRIANGLE
    supports_fill = True
    # Ràng buộc P1/P2/P3: 3 đỉnh của tam giác (adapter tri3, gắn widget).
    supports_point_binding = True
    point_geometry_kind = "tri3"
    point_names = ("P1", "P2", "P3")
    supports_image_mask = True
    mask_kind = "shape"
    mask_supports_clip = True

    def point_adapter(self):
        return TriangleGeometry(self)

    def relative_ref_points(self) -> list:
        """Tam giác: 3 đỉnh thực P1/P2/P3 + Center (không trùng mập mờ với Top/Left/Right)."""
        return [
            ("P1", "P1"),
            ("P2", "P2"),
            ("P3", "P3"),
            ("Center", "Center"),
        ]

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
        margin = max(RESIZE_HANDLE_SIZE + 10.0, POINT_MARKER_MARGIN + 8.0)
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
        self._sync_point_markers()

    def _update_handles_visibility(self):
        show = self.isSelected()
        for h in getattr(self, "handles", []):
            h.setVisible(show)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            for h in getattr(self, "handles", []):
                h.setVisible(bool(value))
        return super().itemChange(change, value)

    def _command_processor(self):
        """Lấy CommandProcessor từ Scene/View để đẩy lệnh Undo/Redo khi kéo đỉnh."""
        sc = self.scene()
        if sc is None:
            return None
        if hasattr(sc, "command_processor"):
            return sc.command_processor
        if hasattr(sc, "views") and sc.views():
            view = sc.views()[0]
            if hasattr(view, "command_processor"):
                return view.command_processor
        return None

    def capture_edit_state(self) -> dict:
        """Chụp ảnh trạng thái hình học tam giác phục vụ Undo/Redo."""
        pts = list(self._points) if getattr(self, "_has_custom_points", False) and len(getattr(self, "_points", [])) == 3 else list(self.polygon())
        return {
            "points": [(float(p.x()), float(p.y())) for p in pts],
            "has_custom_points": bool(getattr(self, "_has_custom_points", False)),
            "rect": QRectF(self._rect),
            "pos": QPointF(self.pos()),
        }

    def restore_edit_state(self, state: dict):
        """Khôi phục đầy đủ đỉnh, khung bao, tâm pos và đồng bộ model."""
        pts = [QPointF(float(x), float(y)) for x, y in state.get("points", [])]
        rect = QRectF(state["rect"])
        pos = QPointF(state["pos"])
        has_custom = bool(state.get("has_custom_points", False))

        self._scaling_points = True
        self._ignore_position_change = True
        try:
            self._has_custom_points = has_custom
            if len(pts) == 3:
                self._points = pts
            self.setRect(rect, update_pivot=True)
            self._width = rect.width()
            self._height = rect.height()
            self.setPos(pos)
        finally:
            self._ignore_position_change = False
            self._scaling_points = False

        if hasattr(self, "model") and self.model:
            if has_custom and len(self._points) == 3:
                self.model.put("p00", (self._points[0].x(), self._points[0].y()))
                self.model.put("p01", (self._points[1].x(), self._points[1].y()))
                self.model.put("p02", (self._points[2].x(), self._points[2].y()))
                self.model.put("is_custom_triangle", True)
            else:
                self.model.put("is_custom_triangle", False)
            w, h = rect.width(), rect.height()
            self.model.put("width", int(w) if float(w).is_integer() else w)
            self.model.put("height", int(h) if float(h).is_integer() else h)
            top_left = self.pos() + self._rect.topLeft()
            self.model.put("x", int(top_left.x()) if float(top_left.x()).is_integer() else top_left.x())
            self.model.put("y", int(top_left.y()) if float(top_left.y()).is_integer() else top_left.y())

        self._layout_handles()
        self.prepareGeometryChange()
        self.update()
        Widget.cascade_formula_updates(self)

    @staticmethod
    def _edit_states_equal(a: dict, b: dict) -> bool:
        if bool(a.get("has_custom_points")) != bool(b.get("has_custom_points")):
            return False
        pa, pb = a.get("points", []), b.get("points", [])
        if len(pa) != len(pb):
            return False
        if any(abs(x1 - x2) > 1e-6 or abs(y1 - y2) > 1e-6 for (x1, y1), (x2, y2) in zip(pa, pb)):
            return False
        pos_a, pos_b = a["pos"], b["pos"]
        rect_a, rect_b = a["rect"], b["rect"]
        return (
            abs(pos_a.x() - pos_b.x()) <= 1e-6
            and abs(pos_a.y() - pos_b.y()) <= 1e-6
            and abs(rect_a.width() - rect_b.width()) <= 1e-6
            and abs(rect_a.height() - rect_b.height()) <= 1e-6
        )

    def _begin_vertex_drag(self):
        self._vertex_drag_old_state = self.capture_edit_state()

    def vertex_handle_moved(self, index: int, new_local_pos: QPointF):
        if getattr(self, "_vertex_drag_old_state", None) is None:
            self._vertex_drag_old_state = self.capture_edit_state()
        self._has_custom_points = True
        if not hasattr(self, "_points") or len(self._points) != 3:
            self._points = self._calc_orientation_points()
        self._points[index] = new_local_pos
        if index < len(self._vertex_handles):
            self._vertex_handles[index].setPos(new_local_pos)

        self.prepareGeometryChange()
        self.update()

    def _sync_bounds_to_points(self):
        """Đặt lại khung = bao ngoài 3 đỉnh, giữ nguyên vị trí nhìn thấy của tam giác trên Canvas.

        Tương tự PolygonWidget: PyPAKMA lưu đỉnh quanh tâm khung (0, 0) để bất biến
        pos() = tâm hình học và model.x/y = pos + _rect.topLeft luôn đúng.
        Do đó khi kéo 3 đỉnh, ta dời các đỉnh về quanh (0, 0) và dời pos() bù lại.
        """
        if not hasattr(self, "_points") or len(self._points) != 3:
            return
        poly = QPolygonF(self._points)
        br = poly.boundingRect()
        min_x = br.left()
        max_x = br.right()
        min_y = br.top()
        max_y = br.bottom()

        w = max(br.width(), 10.0)
        h = max(br.height(), 10.0)
        cx = (min_x + max_x) / 2.0
        cy = (min_y + max_y) / 2.0

        # Tọa độ Scene của tâm bao ngoài mới trước khi dời điểm/khung
        target = self.mapToScene(QPointF(cx, cy))
        shifted = [QPointF(p.x() - cx, p.y() - cy) for p in self._points]

        self._scaling_points = True
        try:
            self._points = shifted
            self.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=True)
            self._width = w
            self._height = h
        finally:
            self._scaling_points = False

        delta = target - self.mapToScene(QPointF(0.0, 0.0))
        if abs(delta.x()) > 1e-9 or abs(delta.y()) > 1e-9:
            self._ignore_position_change = True
            try:
                self.setPos(self.pos() + delta)
            finally:
                self._ignore_position_change = False

        # Đồng bộ model
        if hasattr(self, "model") and self.model:
            self.model.put("p00", (shifted[0].x(), shifted[0].y()))
            self.model.put("p01", (shifted[1].x(), shifted[1].y()))
            self.model.put("p02", (shifted[2].x(), shifted[2].y()))
            self.model.put("is_custom_triangle", True)
            self.model.put("width", int(w) if float(w).is_integer() else w)
            self.model.put("height", int(h) if float(h).is_integer() else h)
            # Cập nhật x, y = góc trên-trái = pos + _rect.topLeft
            top_left = self.pos() + self._rect.topLeft()
            self.model.put("x", int(top_left.x()) if float(top_left.x()).is_integer() else top_left.x())
            self.model.put("y", int(top_left.y()) if float(top_left.y()).is_integer() else top_left.y())

        self._layout_handles()
        self.prepareGeometryChange()
        self.update()

    def vertex_handle_released(self, index: int):
        old_state = getattr(self, "_vertex_drag_old_state", None)
        self._vertex_drag_old_state = None
        self._sync_bounds_to_points()
        Widget.cascade_formula_updates(self)
        if old_state is not None:
            new_state = self.capture_edit_state()
            if not self._edit_states_equal(old_state, new_state):
                from gui.command.triangle_edit_cmd import TriangleEditCommand
                processor = self._command_processor()
                if processor is not None and hasattr(processor, "push"):
                    processor.push(TriangleEditCommand(self, old_state, new_state))

    def setRect(self, r: QRectF, update_pivot: bool = False):
        """Co giãn khung tam giác: 3 đỉnh co giãn theo tỉ lệ nếu là custom points."""
        old_r = QRectF(self._rect)
        if (not getattr(self, "_scaling_points", False)
                and getattr(self, "_has_custom_points", False) and getattr(self, "_points", None)
                and len(self._points) == 3
                and old_r.width() > 0 and old_r.height() > 0
                and r.width() > 0 and r.height() > 0 and r != old_r):
            sx = r.width() / old_r.width()
            sy = r.height() / old_r.height()
            self._points = [QPointF(p.x() * sx, p.y() * sy) for p in self._points]
            if hasattr(self, "model") and self.model:
                self.model.put("p00", (self._points[0].x(), self._points[0].y()))
                self.model.put("p01", (self._points[1].x(), self._points[1].y()))
                self.model.put("p02", (self._points[2].x(), self._points[2].y()))
        super().setRect(r, update_pivot=update_pivot)
        self._layout_handles()

    def anchor_names(self) -> tuple:
        """Bộ tên neo hợp lệ cho tam giác: 10 neo trực nhật + 3 đỉnh p0, p1, p2 + apex."""
        return (
            "center", "centerx", "centery", "x", "y",
            "left", "leftx", "lefty",
            "right", "rightx", "righty",
            "top", "topx", "topy",
            "bottom", "bottomx", "bottomy",
            "p0", "p0x", "p0y",
            "p1", "p1x", "p1y",
            "p2", "p2x", "p2y",
            "apex", "apexx", "apexy",
        )

    def valid_self_anchors(self) -> tuple:
        """Hỗ trợ 9 điểm lưới SELF_ANCHOR_GRID cộng thêm 3 đỉnh p0/p1/p2 và đỉnh nhọn apex."""
        return super().valid_self_anchors() + ("p0", "p1", "p2", "p00", "p01", "p02", "apex")

    def anchor_picker_layout(self) -> tuple:
        """Tam giac chi co nghia voi 4 diem: 3 dinh + tam (khong dung luoi box 3x3)."""
        return (
            ("apex", 0, 1),
            ("center", 1, 1),
            ("p2", 2, 0),
            ("p1", 2, 2),
        )

    def self_anchor_local_point(self, name: Optional[str] = None) -> QPointF:
        """Tọa độ local của điểm neo của chính tam giác."""
        anch = (name or self.self_anchor_name()).strip().lower()
        poly = self.polygon()
        if len(poly) >= 3:
            if anch in ("p0", "p00"):
                return poly[0]
            if anch in ("p1", "p01"):
                return poly[1]
            if anch in ("p2", "p02"):
                return poly[2]
            if anch in ("apex", "apexx", "apexy"):
                if getattr(self, "_has_custom_points", False):
                    return poly[0]
                return poly[2] if self.orientation() == TRIANGLE_ORIENTATION_DOWN else poly[0]
            if not getattr(self, "_has_custom_points", False):
                o = self.orientation()
                if anch == "top" and o == TRIANGLE_ORIENTATION_UP:
                    return poly[0]
                if anch == "bottom" and o == TRIANGLE_ORIENTATION_DOWN:
                    return poly[2]
                if anch == "left" and o == TRIANGLE_ORIENTATION_LEFT:
                    return poly[0]
                if anch == "right" and o == TRIANGLE_ORIENTATION_RIGHT:
                    return poly[0]
        return super().self_anchor_local_point(name)

    def get_anchor_scene_pos(self, anchor: str) -> Optional[QPointF]:
        """Tọa độ Scene của điểm neo tam giác (rotation-safe qua mapToScene)."""
        prop = (anchor or "center").strip().lower()
        poly = self.polygon()
        if len(poly) < 3:
            return super().get_anchor_scene_pos(anchor)

        # 3 đỉnh P0, P1, P2
        if prop in ("p0", "p0x", "p0y"):
            return self.mapToScene(poly[0])
        if prop in ("p1", "p1x", "p1y"):
            return self.mapToScene(poly[1])
        if prop in ("p2", "p2x", "p2y"):
            return self.mapToScene(poly[2])

        # Đỉnh nhọn (Apex)
        if prop in ("apex", "apexx", "apexy"):
            o = self.orientation()
            if getattr(self, "_has_custom_points", False):
                apex_pt = poly[0]
            elif o == TRIANGLE_ORIENTATION_DOWN:
                apex_pt = poly[2]
            else:
                apex_pt = poly[0]
            return self.mapToScene(apex_pt)

        # Các điểm neo trực nhật bám vào đỉnh và đáy thực của tam giác
        o = self.orientation()
        if not getattr(self, "_has_custom_points", False):
            if o == TRIANGLE_ORIENTATION_UP:
                if prop in ("top", "topx", "topy"):
                    return self.mapToScene(poly[0])
                if prop in ("bottom", "bottomx", "bottomy"):
                    return self.mapToScene(QPointF((poly[1].x() + poly[2].x()) / 2.0, poly[1].y()))
                if prop in ("left", "leftx", "lefty"):
                    return self.mapToScene(poly[2])
                if prop in ("right", "rightx", "righty"):
                    return self.mapToScene(poly[1])
            elif o == TRIANGLE_ORIENTATION_DOWN:
                if prop in ("top", "topx", "topy"):
                    return self.mapToScene(QPointF((poly[0].x() + poly[1].x()) / 2.0, poly[0].y()))
                if prop in ("bottom", "bottomx", "bottomy"):
                    return self.mapToScene(poly[2])
                if prop in ("left", "leftx", "lefty"):
                    return self.mapToScene(poly[2])
                if prop in ("right", "rightx", "righty"):
                    return self.mapToScene(poly[1])
            elif o == TRIANGLE_ORIENTATION_LEFT:
                if prop in ("left", "leftx", "lefty"):
                    return self.mapToScene(poly[0])
                if prop in ("right", "rightx", "righty"):
                    return self.mapToScene(QPointF(poly[1].x(), (poly[1].y() + poly[2].y()) / 2.0))
                if prop in ("top", "topx", "topy"):
                    return self.mapToScene(poly[1])
                if prop in ("bottom", "bottomx", "bottomy"):
                    return self.mapToScene(poly[2])
            elif o == TRIANGLE_ORIENTATION_RIGHT:
                if prop in ("right", "rightx", "righty"):
                    return self.mapToScene(poly[0])
                if prop in ("left", "leftx", "lefty"):
                    return self.mapToScene(QPointF(poly[1].x(), (poly[1].y() + poly[2].y()) / 2.0))
                if prop in ("top", "topx", "topy"):
                    return self.mapToScene(poly[1])
                if prop in ("bottom", "bottomx", "bottomy"):
                    return self.mapToScene(poly[2])

        return super().get_anchor_scene_pos(anchor)

    def update_from_model(self):
        super().update_from_model()
        self._mask_embed_cache = None
        self._mask_prepared_cache = None
        if hasattr(self, "model") and self.model:
            if not self.model.get_bool("is_custom_triangle", False):
                self._has_custom_points = False
                self._points = self._calc_orientation_points()
            else:
                self._init_triangle_points()
            if self.model.contains("angle") and hasattr(self, "set_angle_rad"):
                self.set_angle_rad(float(self.model.get_double("angle", 0.0)))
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
            anim = getattr(self, "_anim_color", None)
            if isinstance(anim, QColor) and anim.isValid():
                fill_col = anim
            else:
                fc = get_color(self.model, ATTR_COLOR, None)
                if fc:
                    fill_col = fc
            dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
            if dashes_str:
                dash_pattern = parse_dash_pattern(dashes_str)

        from gui.util.bitmap_mask import resolve_active_mask, paint_shape_mask
        from util.constants import MASK_MODE_CLIP, MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)

        def _make_tri_pen():
            if b_w <= 0:
                return QPen(Qt.PenStyle.NoPen)
            p = QPen(b_col, b_w, Qt.PenStyle.SolidLine,
                     Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            if dash_pattern:
                p.setDashPattern(dash_pattern)
            return p

        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            painter.setBrush(QBrush(fill_col) if filled else Qt.BrushStyle.NoBrush)
            painter.setPen(_make_tri_pen())
            painter.drawPolygon(poly)

        if mask_pm is not None:
            target_r = poly.boundingRect() if not poly.isEmpty() else self.rect()
            clip_p = None
            if mask_spec.mode == MASK_MODE_CLIP and not poly.isEmpty():
                clip_p = QPainterPath()
                clip_p.addPolygon(poly)
                clip_p.closeSubpath()
            paint_shape_mask(painter, self, mask_pm, mask_spec, target_r, clip_path=clip_p)
            if mask_spec.mode == MASK_MODE_CLIP and b_w > 0:
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(_make_tri_pen())
                painter.drawPolygon(poly)

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawPolygon(poly)

        # Marker P1/P2/P3 đẩy ra ngoài 3 đỉnh khi được chọn.
        if self.isSelected():
            self.paint_polygon_point_markers(
                painter,
                [poly[i] for i in range(min(3, len(poly)))],
                closed=True,
                draw_dots=False,
            )

        painter.restore()

    # ------------------------------------------------------------------
    # Thuộc tính
    # ------------------------------------------------------------------
    def collect_point_marker_specs(self) -> list:
        from gui.widget.point_marker_overlay import polygon_marker_specs
        poly = self.polygon()
        return polygon_marker_specs(
            self,
            [poly[i] for i in range(min(3, len(poly)))],
            closed=True,
            draw_dots=True,
        )

    def create_property_dialog(self, parent=None):
        """Ort + Farb + Coordinate system + tab Triangle (hướng đỉnh) - không
        có tab Image vì tam giác không nhúng ảnh."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.triangle_sheet import TriangleSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        # Tab Geometry thống nhất: P1/P2/P3 (mặc định) và 1 điểm & Kích thước (Công thức).
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # TriangleSheet (orientation) đặt CUỐI để lưu SAU P1/P2/P3: khi người
        # dùng đổi hướng đỉnh, nó reset đỉnh tự do (thắng P); còn nếu không đổi
        # orientation thì nó không đụng (đỉnh P vẫn thắng).
        pd.add_sheet(TriangleSheet(pd))
        return pd
