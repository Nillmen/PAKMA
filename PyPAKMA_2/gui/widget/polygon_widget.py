"""
Ánh xạ từ PolygonWidget.java & TransformWidgetBase.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Đa giác tự do (Polygon) cấu thành từ N đỉnh điểm (p00, p01, p02...) trên Canvas hoạt ảnh.

Bản 0.7.16 bổ sung hành vi "Sửa đường viền" của JPAKMA: kéo riêng từng đỉnh,
bấm vào cạnh để chèn đỉnh, và đổi số đỉnh mà không phá hình (chỉ chia cạnh dài
nhất khi tăng, chỉ bỏ đỉnh thẳng hàng khi giảm).
"""
import math
from typing import List, Optional, Tuple

from PyQt6.QtWidgets import (
    QGraphicsItem, QStyleOptionGraphicsItem, QWidget, QInputDialog, QMessageBox,
)
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QPolygonF,
    QPainterPath, QPainterPathStroker,
)

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util import polygon_geometry as pg
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL, COLOR_HANDLE_BORDER, HANDLE_BORDER_WIDTH,
    SHAPE_MIN_WIDTH, SHAPE_MIN_HEIGHT,
    SHAPE_PREFIX_POLYGON, POLYGON_DEFAULT_WIDTH, POLYGON_DEFAULT_HEIGHT,
    POLYGON_COLOR_FILL, POLYGON_COLOR_BORDER, POLYGON_BORDER_WIDTH,
    POLYGON_MIN_POINTS, POLYGON_MAX_POINTS,
    POLYGON_VERTEX_HANDLE_SIZE, POLYGON_VERTEX_HIT_RADIUS,
    POLYGON_EDGE_HIT_DIST, POLYGON_COLLINEAR_TOL, POLYGON_VERTEX_HOT_COLOR,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS,
    ATTR_POINTS_COUNT, ATTR_IS_CLOSED, POS_SOURCE_POINTS, POS_SOURCE_LOCATION,
    ATTR_POLY_FORMULA_MODE, POLY_FORMULA_SHAPE, POLY_FORMULA_VERTICES,
    MENU_EDIT_PATH, MENU_POLYGON_POINTS,
)
from util.i18n import tr
from util.shape_style import border_width, is_filled


def poly_index_of(point) -> Optional[int]:
    """'P3' -> 2 (chỉ số 0-based). None nếu không hợp lệ."""
    s = (point or "").strip().upper()
    if len(s) >= 2 and s[0] == "P" and s[1:].isdigit():
        return int(s[1:]) - 1
    return None


def poly_anchor_index(anchor) -> Optional[int]:
    """'p3' / 'p3x' / 'p3y' / 'P3' -> 2 (chỉ số 0-based 1-based vertex token)."""
    s = (anchor or "").strip().lower()
    if not s or not s.startswith("p"):
        return None
    body = s[1:]
    if body.endswith(("x", "y")) and len(body) >= 2:
        body = body[:-1]
    if body.isdigit():
        idx = int(body) - 1
        return idx if idx >= 0 else None
    return None


class PolyGeometry:
    """Adapter P1..PN cho Polygon (N đỉnh ĐỘNG). kind = "poly".

    Đỉnh lưu ở toạ độ CỤC BỘ (p00..) và có xoay; adapter gắn widget để quy đổi
    scene <-> local (mapToScene/mapFromScene) và tái tính khung.
    """

    kind = "poly"

    def __init__(self, widget):
        self.widget = widget

    def read_point(self, model, point):
        idx = poly_index_of(point)
        if idx is None:
            return None
        pts = self.widget._raw_points()
        if idx >= len(pts):
            return None
        p = self.widget.mapToScene(pts[idx])
        return float(p.x()), float(p.y())

    def apply(self, model, points):
        locals_ = [self.widget.mapFromScene(QPointF(p[0], p[1])) for p in points]
        self.widget._write_points(locals_)
        self.widget._sync_bounds_to_points()


class PolygonWidget(Widget):
    """
    Đa giác đồ họa tự do N đỉnh trên Canvas (Ánh xạ từ PolygonWidget.java / poly.gif).
    """
    PREFIX = SHAPE_PREFIX_POLYGON
    # Tab Display hien checkbox 'To nen' cho widget nay (xem farb_sheet.py).
    supports_fill = True
    # Ràng buộc P1..PN: N đỉnh động; điểm sửa ở MỘT tab "Points" dạng bảng.
    supports_point_binding = True
    point_geometry_kind = "poly"
    # Đa giác hỗ trợ chọn điểm neo riêng gồm Center và từng đỉnh P1..PN.
    uses_self_anchor = True
    supports_image_mask = True
    mask_kind = "shape"
    mask_supports_clip = True

    def __init__(self, name: str = f"{SHAPE_PREFIX_POLYGON}1", parent=None,
                 width: float = POLYGON_DEFAULT_WIDTH, height: float = POLYGON_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self._init_handles()

        # Trạng thái "Sửa đường viền" (chỉ sống trong phiên GUI, không lưu model).
        self._vertex_edit_mode = False
        self._drag_index = -1
        self._hover_index = -1
        self._hover_edge = -1
        self._drag_state: Optional[dict] = None
        self._drag_start_scene_pt: Optional[QPointF] = None
        self._drag_model_snapshot: Optional[dict] = None

        # Cờ nội bộ: chặn setRect() tự co giãn đỉnh khi đang nạp file / đồng bộ
        # bao ngoài, tránh tích luỹ sai số và làm méo hình.
        self._scaling_points = False

        # Widget mới tạo đã có hình học chuẩn; widget nạp từ file cần lần
        # update_from_model() đầu tiên để đặt khung đúng kích thước đã lưu.
        loaded_points = bool(getattr(self, "model", None)) and self.model.contains(ATTR_POINTS_COUNT)
        self._geometry_ready = not loaded_points

        self.fill_color = QColor(POLYGON_COLOR_FILL)
        self.border_color = QColor(POLYGON_COLOR_BORDER)
        self.border_width = POLYGON_BORDER_WIDTH

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
                self.model.set_color("bordercolor", self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)

        # Khởi tạo mặc định đa giác 3 đỉnh (tam giác cân) vừa khít self.rect().
        if not self.model.contains(ATTR_POINTS_COUNT):
            self.model.put(ATTR_POINTS_COUNT, 3)
            self.model.put(ATTR_IS_CLOSED, True)
            r = self.rect()
            # 3 đỉnh: đỉnh trên giữa, đáy phải, đáy trái khớp chuẩn với khung r
            self.model.put("p00", (0.0, r.top()))
            self.model.put("p01", (r.right(), r.bottom()))
            self.model.put("p02", (r.left(), r.bottom()))

        # Tên điểm động P1..PN (dùng cho tab Points + engine + lookup).
        self.point_names = tuple(f"P{i + 1}" for i in range(self._point_count()))

    def point_adapter(self):
        return PolyGeometry(self)

    def valid_self_anchors(self) -> tuple:
        """Hỗ trợ 9 neo hộp bao + các đỉnh 1-based p1..pN của chính đa giác."""
        n = max(len(self._raw_points()), self._point_count())
        return super().valid_self_anchors() + tuple(f"p{i + 1}" for i in range(n))

    def anchor_names(self) -> tuple:
        """Token tham chiếu hợp lệ qua @o: neo hộp bao + p1..pN, p1x/p1y..pNx/pNy."""
        n = max(len(self._raw_points()), self._point_count())
        verts = tuple(
            tok for i in range(1, n + 1) for tok in (f"p{i}", f"p{i}x", f"p{i}y")
        )
        return super().anchor_names() + verts

    def self_anchor_local_point(self, name: Optional[str] = None) -> QPointF:
        """Tọa độ local của điểm neo (Center hộp bao hoặc đỉnh P1..PN)."""
        anch = (name or self.self_anchor_name()).strip().lower()
        idx = poly_anchor_index(anch)
        if idx is not None:
            pts = self._raw_points()
            if 0 <= idx < len(pts):
                return pts[idx]
        return super().self_anchor_local_point(name)

    def get_anchor_scene_pos(self, anchor: str) -> Optional[QPointF]:
        """Tọa độ Scene của điểm neo hoặc đỉnh P1..PN (rotation-safe)."""
        prop = (anchor or "center").strip().lower()
        idx = poly_anchor_index(prop)
        if idx is not None:
            pts = self._raw_points()
            if 0 <= idx < len(pts):
                return self.mapToScene(pts[idx])
        return super().get_anchor_scene_pos(anchor)

    def relative_ref_points(self) -> list:
        """Đa giác: đủ các đỉnh P1..PN cộng 9 điểm hộp bao chuẩn."""
        verts = [(p, p) for p in (getattr(self, "point_names", ()) or ())]
        box = [
            ("Center", "Center"),
            ("TopLeft", "TopLeft"),
            ("Top", "Top"),
            ("TopRight", "TopRight"),
            ("Left", "Left"),
            ("Right", "Right"),
            ("BottomLeft", "BottomLeft"),
            ("Bottom", "Bottom"),
            ("BottomRight", "BottomRight"),
        ]
        return verts + box

    def uses_vertex_formulas(self) -> bool:
        """True nếu đa giác đang cấu hình công thức riêng theo từng đỉnh (Vertices)."""
        mdl = getattr(self, "model", None)
        if mdl is None:
            return False
        mode = (mdl.get_string(ATTR_POLY_FORMULA_MODE, "") or "").strip().lower()
        if mode == POLY_FORMULA_VERTICES:
            return True
        if mode == POLY_FORMULA_SHAPE:
            return False
        n = max(len(self._raw_points()), self._point_count())
        for i in range(1, n + 1):
            if ((mdl.get_string(f"p{i}_term_x", "") or "").strip()
                    or (mdl.get_string(f"p{i}_term_y", "") or "").strip()):
                return True
        return False

    def evaluate_vertex_formula_points(self, ctx: Optional[dict] = None) -> Tuple[Optional[List[Tuple[float, float]]], bool]:
        """Tính tọa độ Scene mới của P1..PN từ `p{i}_term_x`/`p{i}_term_y`."""
        mdl = getattr(self, "model", None)
        if mdl is None:
            return None, False
        raw = self._raw_points()
        if not raw:
            return None, False
        coord_w = self._resolve_coord_widget() if hasattr(self, "_resolve_coord_widget") else None
        cur_scene = [self.mapToScene(p) for p in raw]
        new_pts: List[Tuple[float, float]] = []
        any_resolved = False
        any_moved = False
        sim_ctx = ctx if isinstance(ctx, dict) else {}
        for i, sp in enumerate(cur_scene):
            tx = mdl.get_string(f"p{i + 1}_term_x", "") or ""
            ty = mdl.get_string(f"p{i + 1}_term_y", "") or ""
            nx = self._finite_term_value(tx, sim_ctx, True) if tx.strip() else None
            ny = self._finite_term_value(ty, sim_ctx, False) if ty.strip() else None
            if nx is None and ny is None:
                new_pts.append((float(sp.x()), float(sp.y())))
                continue
            any_resolved = True
            cur_ux, cur_uy = self._scene_to_user_pt(coord_w, float(sp.x()), float(sp.y()))
            ux = float(nx) if nx is not None else cur_ux
            uy = float(ny) if ny is not None else cur_uy
            sx, sy = self._user_to_scene_pt(coord_w, ux, uy)
            if abs(float(sx) - float(sp.x())) > 1e-6 or abs(float(sy) - float(sp.y())) > 1e-6:
                any_moved = True
            new_pts.append((float(sx), float(sy)))
        return (new_pts if any_resolved else None), any_moved

    def apply_design_vertex_formulas(self) -> bool:
        """Áp tọa độ công thức từng đỉnh lúc thiết kế / cascade."""
        if not getattr(self, "model", None):
            return False
        pts, _moved = self.evaluate_vertex_formula_points(ctx={})
        if not pts:
            return False
        self.point_adapter().apply(self.model, pts)
        self.update_from_model()
        return True

    def _apply_vertex_formulas_runtime(self, ctx: Optional[dict] = None) -> bool:
        """Cập nhật đỉnh đa giác theo công thức ở mỗi khung hình Play (không ghi model)."""
        if not getattr(self, "model", None):
            return False
        if self.effective_pos_source() != POS_SOURCE_LOCATION or not self.uses_vertex_formulas():
            return False
        pts, moved = self.evaluate_vertex_formula_points(ctx=ctx)
        if not pts:
            return False
        if moved:
            self.preview_polygon_scene_points(pts)
        self._has_runtime_geometry = True
        return moved

    # ------------------------------------------------------------------
    # Đọc / ghi đỉnh
    # ------------------------------------------------------------------
    def _point_count(self) -> int:
        """Số đỉnh hiện có trong model (0 nếu chưa có)."""
        try:
            return max(0, int(self.model.get(ATTR_POINTS_COUNT, 0) or 0))
        except (TypeError, ValueError):
            return 0

    def _is_closed(self) -> bool:
        """Đa giác kín (vẽ thêm cạnh nối đỉnh cuối về đỉnh đầu) hay đường hở."""
        preview_closed = getattr(self, "_preview_is_closed", None)
        if preview_closed is not None:
            return bool(preview_closed)
        try:
            return bool(self.model.get_int(ATTR_IS_CLOSED, 1))
        except Exception:
            return True

    def _raw_points(self) -> List[QPointF]:
        """Toạ độ cục bộ của các đỉnh, đọc thẳng từ model (ưu tiên _preview_points nếu đang live preview)."""
        preview_pts = getattr(self, "_preview_points", None)
        if preview_pts is not None:
            return [QPointF(p) for p in preview_pts]
        pts: List[QPointF] = []
        for i in range(self._point_count()):
            data = self.model.get(f"p{i:02d}")
            if data is None:
                continue
            try:
                if isinstance(data, (tuple, list)) and len(data) >= 2:
                    pts.append(QPointF(float(data[0]), float(data[1])))
                elif hasattr(data, "x") and hasattr(data, "y"):
                    pts.append(QPointF(float(data.x()), float(data.y())))
                elif isinstance(data, str) and "," in data:
                    sx, sy = data.split(",")[:2]
                    pts.append(QPointF(float(sx), float(sy)))
            except (TypeError, ValueError):
                continue
        return pts

    def _write_points(self, points: List[QPointF]):
        """Ghi toàn bộ đỉnh vào model và dọn các khóa pNN còn thừa."""
        self._preview_points = None
        old_count = self._point_count()
        for i, p in enumerate(points):
            self.model.put(f"p{i:02d}", (float(p.x()), float(p.y())))
        for i in range(len(points), old_count):
            self.model.remove(f"p{i:02d}")
        self.model.put(ATTR_POINTS_COUNT, len(points))
        self.point_names = tuple(f"P{i + 1}" for i in range(len(points)))

    def _point_tuples(self, points: Optional[List[QPointF]] = None) -> List[pg.Point]:
        """Chuyển danh sách QPointF sang tuple thuần cho util/polygon_geometry."""
        src = self._raw_points() if points is None else points
        return [(p.x(), p.y()) for p in src]

    def get_points(self) -> QPolygonF:
        """Đa giác hiển thị; KHÔNG sửa model (trước đây hàm này tự ghi lại toạ độ)."""
        pts = self._raw_points()
        if len(pts) < 2:
            r = self.rect()
            pts = [
                QPointF(0.0, r.top()),
                QPointF(r.right(), r.bottom()),
                QPointF(r.left(), r.bottom()),
            ]
        return QPolygonF(pts)

    def _normalize_legacy_points(self):
        """Đưa đỉnh tuyệt đối của file JPAKMA cũ về hệ toạ độ cục bộ của khung.

        JPAKMA lưu p00.. theo toạ độ tuyệt đối của panel, còn PyPAKMA lưu theo
        khung cục bộ quanh tâm. Chỉ chạy khi nạp model, không chạy khi vẽ.
        """
        pts = self._raw_points()
        bounds = pg.points_bounds(self._point_tuples(pts))
        if bounds is None:
            return
        min_x, min_y, max_x, max_y = bounds
        r = self.rect()
        inside = (min_x >= r.left() - 2.0 and max_x <= r.right() + 2.0
                  and min_y >= r.top() - 2.0 and max_y <= r.bottom() + 2.0)
        if inside:
            return

        span_x = max(1.0, max_x - min_x)
        span_y = max(1.0, max_y - min_y)
        mapped = [
            QPointF(r.left() + (p.x() - min_x) / span_x * r.width(),
                    r.top() + (p.y() - min_y) / span_y * r.height())
            for p in pts
        ]
        self._write_points(mapped)

    # ------------------------------------------------------------------
    # Hình học / hiển thị
    # ------------------------------------------------------------------
    def boundingRect(self) -> QRectF:
        """Bao trọn cả khung chọn, toàn bộ các đỉnh đa giác và pill nhãn P1..PN để không bị khuất/xén hình."""
        from util.constants import POINT_MARKER_MARGIN, RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN
        margin = max(RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 6.0, POINT_MARKER_MARGIN + 8.0)
        poly_r = self.get_points().boundingRect()
        return self._rect.united(poly_r).adjusted(-margin, -margin, margin, margin)

    def shape(self) -> QPainterPath:
        """Vùng bấm chọn theo đa giác (không phải hình chữ nhật bao như trước).

        Khớp JPAKMA TransformWidgetBase.contains(): bấm trong hình hoặc sát
        đường viền. Khi đang sửa đường viền, mỗi đỉnh được cộng thêm ô vuông
        bấm trúng để kéo được cả đỉnh nằm ngoài đường.
        """
        poly = self.get_points()
        path = QPainterPath()
        if poly.count() >= 2:
            path.addPolygon(poly)
            if self._is_closed():
                path.closeSubpath()

        stroker = QPainterPathStroker()
        stroker.setWidth(POLYGON_VERTEX_HIT_RADIUS)
        outline = stroker.createStroke(path) if not path.isEmpty() else QPainterPath()
        result = path.united(outline) if self._is_closed() else outline

        if self._vertex_edit_mode:
            half = POLYGON_VERTEX_HIT_RADIUS
            for p in poly:
                v_path = QPainterPath()
                v_path.addRect(QRectF(p.x() - half, p.y() - half, 2 * half, 2 * half))
                result = result.united(v_path)
            result.setFillRule(Qt.FillRule.WindingFill)
        return result

    def setRect(self, r: QRectF, update_pivot: bool = False):
        """Co giãn khung: đỉnh co giãn theo tỉ lệ (trừ khi đang nạp / đồng bộ)."""
        old_r = QRectF(self._rect)
        if (self._geometry_ready and not self._scaling_points
                and old_r.width() > 0 and old_r.height() > 0
                and r.width() > 0 and r.height() > 0 and r != old_r):
            pts = self._raw_points()
            if pts:
                scaled = [
                    QPointF(r.left() + (p.x() - old_r.left()) / old_r.width() * r.width(),
                            r.top() + (p.y() - old_r.top()) / old_r.height() * r.height())
                    for p in pts
                ]
                if getattr(self, "_preview_no_model_write", False):
                    self._preview_points = scaled
                else:
                    self._write_points(scaled)
        super().setRect(r, update_pivot=update_pivot)

    def update_from_model(self):
        """Nạp hình học từ model; luôn giữ nguyên đỉnh đã lưu (không tự co giãn kép theo khung tạm)."""
        self._preview_points = None
        self._preview_is_closed = None
        self._mask_embed_cache = None
        self._mask_prepared_cache = None
        if hasattr(self, "model") and self.model:
            self._scaling_points = True
            try:
                super().update_from_model()
            finally:
                self._scaling_points = False
            if not self._geometry_ready:
                self._geometry_ready = True
                self._normalize_legacy_points()
            self.point_names = tuple(f"P{i + 1}" for i in range(self._point_count()))
        else:
            super().update_from_model()
        self._layout_handles()
        self.prepareGeometryChange()
        self.update()

    def _sync_bounds_to_points(self):
        """Đặt lại khung = bao ngoài các đỉnh, giữ nguyên vị trí nhìn thấy.

        Ánh xạ ReplaceVertexCommand/AddVertexCommand.java (x/y/width/height luôn
        được tính lại từ các đỉnh). Vì PyPAKMA lưu đỉnh quanh tâm khung nên
        điểm được dời về quanh (0, 0) và item được dời bù để hình không nhảy.
        """
        pts = self._raw_points()
        bounds = pg.points_bounds(self._point_tuples(pts))
        if bounds is None:
            return
        min_x, min_y, max_x, max_y = bounds
        w = max(max_x - min_x, SHAPE_MIN_WIDTH)
        h = max(max_y - min_y, SHAPE_MIN_HEIGHT)
        cx = (min_x + max_x) / 2.0
        cy = (min_y + max_y) / 2.0

        # Toạ độ Scene của tâm bao ngoài CŨ, trước khi dời điểm/khung.
        target = self.mapToScene(QPointF(cx, cy))
        shifted = [QPointF(p.x() - cx, p.y() - cy) for p in pts]

        self._scaling_points = True
        try:
            self._write_points(shifted)
            self.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=True)
        finally:
            self._scaling_points = False

        delta = target - self.mapToScene(QPointF(0.0, 0.0))
        if abs(delta.x()) > 1e-9 or abs(delta.y()) > 1e-9:
            self.setPos(self.pos() + delta)
        if not getattr(self, "_preview_no_model_write", False):
            self.sync_model_position_from_geometry()
            if not getattr(self, "_in_simulation_step", False):
                self.sync_point_binding_cache_from_geometry()
        self._layout_handles()
        self.prepareGeometryChange()
        self.update()

    def preview_polygon_scene_points(self, scene_points, closed: Optional[bool] = None):
        """Xem trước SỐNG danh sách đỉnh (toạ độ Scene) kèm khung bao & 8 tay nắm mà KHÔNG ghi model."""
        if not scene_points:
            return
        local_pts = [self.mapFromScene(QPointF(float(p[0]), float(p[1]))) for p in scene_points]
        bounds = pg.points_bounds([(p.x(), p.y()) for p in local_pts])
        if bounds is None:
            return
        min_x, min_y, max_x, max_y = bounds
        w = max(max_x - min_x, SHAPE_MIN_WIDTH)
        h = max(max_y - min_y, SHAPE_MIN_HEIGHT)
        cx = (min_x + max_x) / 2.0
        cy = (min_y + max_y) / 2.0

        target = self.mapToScene(QPointF(cx, cy))
        shifted = [QPointF(p.x() - cx, p.y() - cy) for p in local_pts]

        prev_no_write = getattr(self, "_preview_no_model_write", False)
        prev_ign = getattr(self, "_ignore_position_change", False)
        prev_scale = getattr(self, "_scaling_points", False)
        self._preview_no_model_write = True
        self._ignore_position_change = True
        self._scaling_points = True
        try:
            self._preview_points = shifted
            if closed is not None:
                self._preview_is_closed = bool(closed)
            self.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=False)
            delta = target - self.mapToScene(QPointF(0.0, 0.0))
            if abs(delta.x()) > 1e-9 or abs(delta.y()) > 1e-9:
                self.setPos(self.pos() + delta)
        finally:
            self._scaling_points = prev_scale
            self._ignore_position_change = prev_ign
            self._preview_no_model_write = prev_no_write
        self._layout_handles()
        self.prepareGeometryChange()
        self.update()

    # ------------------------------------------------------------------
    # Sửa đường viền: bấm trúng đỉnh / cạnh
    # ------------------------------------------------------------------
    def is_vertex_editing(self) -> bool:
        return self._vertex_edit_mode

    def _vertex_at(self, local: QPointF) -> int:
        """Chỉ số đỉnh nằm trong bán kính bấm, -1 nếu không có."""
        best = -1
        best_dist = POLYGON_VERTEX_HIT_RADIUS
        for i, p in enumerate(self._raw_points()):
            d = math.hypot(p.x() - local.x(), p.y() - local.y())
            if d <= best_dist:
                best = i
                best_dist = d
        return best

    def _edge_at(self, local: QPointF) -> Optional[Tuple[int, pg.Point, float]]:
        """Cạnh gần con trỏ trong phạm vi cho phép (dùng để chèn đỉnh)."""
        return pg.find_closest_edge(self._point_tuples(), local.x(), local.y(),
                                    self._is_closed(), POLYGON_EDGE_HIT_DIST)

    def begin_vertex_edit(self):
        """Bật chế độ kéo đỉnh (ẩn 8 điểm neo co giãn như EditPathModifier.java)."""
        if self._vertex_edit_mode:
            return
        if self._rotate_modifier is not None:
            self.exit_rotate_mode()
        self.prepareGeometryChange()
        self._vertex_edit_mode = True
        self._hover_index = -1
        self._hover_edge = -1
        for h in self.handles:
            h.setVisible(False)
        self._sync_point_markers()
        self.update()

    def end_vertex_edit(self):
        """Thoát chế độ kéo đỉnh, trả lại điểm neo co giãn nếu còn được chọn."""
        if not self._vertex_edit_mode:
            return
        self.prepareGeometryChange()
        self._vertex_edit_mode = False
        self._drag_index = -1
        self._hover_index = -1
        self._hover_edge = -1
        self.setCursor(Qt.CursorShape.ArrowCursor)
        self._update_handles_visibility()
        self._sync_point_markers()
        self.update()

    def _update_hover(self, local: QPointF):
        """Cập nhật đỉnh/cạnh đang trỏ tới + con trỏ chuột (phản hồi như JPAKMA)."""
        idx = self._vertex_at(local)
        edge = -1
        if idx < 0:
            hit = self._edge_at(local)
            if hit is not None:
                edge = hit[0]
        if idx == self._hover_index and edge == self._hover_edge:
            return
        self._hover_index = idx
        self._hover_edge = edge
        if idx >= 0:
            self.setCursor(Qt.CursorShape.SizeAllCursor)
        elif edge >= 0:
            self.setCursor(Qt.CursorShape.CrossCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)
        self._sync_point_markers()
        self.update()

    def _insert_vertex_at_edge(self, edge_index: int, point: pg.Point) -> int:
        """Chèn đỉnh mới trên cạnh; trả về chỉ số đỉnh mới (-1 nếu quá giới hạn)."""
        pts = self._raw_points()
        if len(pts) >= POLYGON_MAX_POINTS:
            return -1
        new_pts = pg.insert_vertex(self._point_tuples(pts), edge_index, point)
        self._write_points([QPointF(x, y) for x, y in new_pts])
        self._sync_bounds_to_points()
        return edge_index + 1

    def set_vertex_count(self, count: int) -> bool:
        """Đổi số đỉnh mà KHÔNG phá hình.

        Tăng: chèn đỉnh tại trung điểm các cạnh dài nhất (đường viền giữ nguyên).
        Giảm: chỉ bỏ các đỉnh nằm thẳng hàng trên cạnh; nếu không đủ thì giữ
        nguyên và trả False để nơi gọi báo người dùng dùng "Sửa đường viền".
        """
        pts = self._raw_points()
        current = len(pts)
        target = max(POLYGON_MIN_POINTS, min(POLYGON_MAX_POINTS, int(count)))
        if target == current:
            return True

        closed = self._is_closed()
        if target > current:
            new_pts = pg.add_vertices_to_count(self._point_tuples(pts), target, closed)
            ok = len(new_pts) == target
        else:
            new_pts, ok = pg.reduce_to_count(self._point_tuples(pts), target, closed,
                                             POLYGON_COLLINEAR_TOL)
        if not ok:
            return False

        self._write_points([QPointF(x, y) for x, y in new_pts])
        self._sync_bounds_to_points()
        return True

    # ------------------------------------------------------------------
    # Undo cho thao tác đỉnh
    # ------------------------------------------------------------------
    def get_edit_state(self) -> dict:
        """Ảnh chụp hình học (đỉnh + khung + tâm) phục vụ Undo/Redo."""
        return {
            "points": self._point_tuples(),
            "rect": QRectF(self._rect),
            "pos": QPointF(self.pos()),
        }

    def restore_edit_state(self, state: dict):
        """Khôi phục ảnh chụp hình học (không ghi model ngoài đỉnh/khung/tâm)."""
        rect = state["rect"]
        self._scaling_points = True
        try:
            self._write_points([QPointF(x, y) for x, y in state["points"]])
            self.setRect(QRectF(-rect.width() / 2.0, -rect.height() / 2.0,
                                rect.width(), rect.height()), update_pivot=False)
        finally:
            self._scaling_points = False
        pos = state["pos"]
        self.setPos(pos.x(), pos.y())
        self.sync_model_position_from_geometry()
        self._layout_handles()
        self.prepareGeometryChange()
        self.update()

    @staticmethod
    def _states_equal(a: dict, b: dict) -> bool:
        if len(a["points"]) != len(b["points"]):
            return False
        for (ax, ay), (bx, by) in zip(a["points"], b["points"]):
            if abs(ax - bx) > 1e-6 or abs(ay - by) > 1e-6:
                return False
        ra, rb = a["rect"], b["rect"]
        pa, pb = a["pos"], b["pos"]
        return (abs(ra.width() - rb.width()) <= 1e-6
                and abs(ra.height() - rb.height()) <= 1e-6
                and abs(pa.x() - pb.x()) <= 1e-6
                and abs(pa.y() - pb.y()) <= 1e-6)

    def _command_processor(self):
        """Lấy CommandProcessor từ Scene/View giống ResizeWidgetCommand đang dùng."""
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

    def _start_vertex_drag(self, index: int, state: Optional[dict] = None):
        """Bắt đầu kéo đỉnh; state cho phép gộp cả lần chèn đỉnh vào một lệnh Undo."""
        self._drag_index = index
        self._drag_state = state or self.get_edit_state()
        self._drag_model_snapshot = (
            dict(self.model.data) if getattr(self, "model", None) is not None else None
        )
        self._drag_start_scene_pt = None
        if state is None:
            pts = self._raw_points()
            if 0 <= index < len(pts):
                self._drag_start_scene_pt = self.mapToScene(pts[index])
        self.setCursor(Qt.CursorShape.SizeAllCursor)

    def _move_vertex_to(self, index: int, local: QPointF):
        pts = self._raw_points()
        if not (0 <= index < len(pts)):
            return
        pts[index] = QPointF(local)
        self._write_points(pts)
        self._sync_bounds_to_points()
        self._sync_point_markers()

    def _finish_vertex_drag(self):
        old = self._drag_state
        drag_idx = self._drag_index
        drag_start = self._drag_start_scene_pt
        model_snap = self._drag_model_snapshot
        self._drag_state = None
        self._drag_index = -1
        self._drag_start_scene_pt = None
        self._drag_model_snapshot = None
        self.setCursor(Qt.CursorShape.ArrowCursor)
        if old is None:
            return
        new = self.get_edit_state()
        if self._states_equal(old, new):
            return

        mdl = getattr(self, "model", None)
        if (drag_start is not None and mdl is not None and drag_idx >= 0
                and self.effective_pos_source() == POS_SOURCE_POINTS):
            try:
                from util.point_binding import (
                    detach_point_bindings_for_targets,
                    detach_point_bindings_to_fixed,
                    find_broken_point_links,
                    find_dangling_point_targets,
                    update_point_binding_offsets,
                )
                geom = self.point_adapter()
                pts_all = getattr(self, "point_names", ("P1", "P2"))
                alive_names = Widget.scene_widget_names(self.scene())
                dangling = (
                    find_dangling_point_targets(mdl, pts_all, alive_names)
                    if alive_names is not None else set()
                )
                if dangling:
                    detach_point_bindings_for_targets(mdl, pts_all, dangling, geometry=geom)
                pt_u = f"P{drag_idx + 1}"
                cur_xy = geom.read_point(mdl, pt_u)
                if cur_xy is not None:
                    dpt = (cur_xy[0] - drag_start.x(), cur_xy[1] - drag_start.y())
                    if abs(dpt[0]) >= 0.5 or abs(dpt[1]) >= 0.5:
                        broken = find_broken_point_links(
                            mdl,
                            points=[pt_u],
                            moved_points=[pt_u],
                            deltas={},
                            self_name=getattr(self, "name", ""),
                            own_delta=dpt,
                            geometry=geom,
                            existing_targets=alive_names,
                        )
                        if broken:
                            action = self._ask_point_link_change_for_self(broken)
                            if action == "cancel":
                                self.restore_edit_state(old)
                                if model_snap is not None:
                                    mdl.data.clear()
                                    mdl.data.update(model_snap)
                                Widget.cascade_formula_updates(self)
                                return
                            if action == "update_offset":
                                update_point_binding_offsets(mdl, broken, geometry=geom)
                            elif action == "detach":
                                detach_point_bindings_to_fixed(mdl, broken, geometry=geom)
            except Exception:
                pass

        self.sync_point_binding_cache_from_geometry()
        Widget.cascade_formula_updates(self)
        from gui.command.polygon_edit_cmd import PolygonEditCommand
        cmd = PolygonEditCommand(self, old, new)
        processor = self._command_processor()
        if processor is not None and hasattr(processor, "push"):
            processor.push(cmd)

    # ------------------------------------------------------------------
    # Chuột / bàn phím
    # ------------------------------------------------------------------
    def mousePressEvent(self, event):
        if self._vertex_edit_mode and event.button() == Qt.MouseButton.LeftButton:
            local = event.pos()
            index = self._vertex_at(local)
            pre_state = None
            if index < 0:
                hit = self._edge_at(local)
                if hit is not None:
                    # Ảnh chụp TRƯỚC khi chèn để Ctrl+Z hoàn tác cả đỉnh mới.
                    pre_state = self.get_edit_state()
                    index = self._insert_vertex_at_edge(hit[0], hit[1])
            if index >= 0:
                self._start_vertex_drag(index, pre_state)
            else:
                # Bấm ra chỗ trống: thoát sửa đường viền (như JPAKMA).
                self.end_vertex_edit()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._vertex_edit_mode:
            if self._drag_index >= 0:
                self._move_vertex_to(self._drag_index, event.pos())
            else:
                self._update_hover(event.pos())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._vertex_edit_mode and event.button() == Qt.MouseButton.LeftButton \
                and self._drag_index >= 0:
            self._finish_vertex_drag()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def hoverMoveEvent(self, event):
        if self._vertex_edit_mode:
            self._update_hover(event.pos())
            event.accept()
            return
        super().hoverMoveEvent(event)

    def hoverLeaveEvent(self, event):
        if self._vertex_edit_mode:
            self._hover_index = -1
            self._hover_edge = -1
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.update()
            event.accept()
            return
        super().hoverLeaveEvent(event)

    def mouseDoubleClickEvent(self, event):
        # Đang sửa đường viền thì không mở Properties (tránh mở nhầm khi kéo nhanh).
        if self._vertex_edit_mode:
            event.accept()
            return
        # Nhấp đúp chuột vào polygon để kích hoạt ngay chế độ sửa đỉnh (Edit Path)
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            self.begin_vertex_edit()
            return
        super().mouseDoubleClickEvent(event)

    def itemChange(self, change, value):
        # Bỏ chọn -> thoát chế độ sửa đường viền, tránh trạng thái treo.
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange and not bool(value):
            self.end_vertex_edit()
        return super().itemChange(change, value)

    # ------------------------------------------------------------------
    # Menu ngữ cảnh
    # ------------------------------------------------------------------
    def get_context_menu(self):
        """Menu chuột phải: Sửa đường viền (kéo đỉnh) + Số đỉnh (an toàn hình)."""
        menu = super().get_context_menu()
        menu.addSeparator()

        act_edit_path = menu.addAction(tr("menu.edit_path", MENU_EDIT_PATH))
        act_edit_path.setCheckable(True)
        act_edit_path.setChecked(self._vertex_edit_mode)
        act_edit_path.triggered.connect(self._on_edit_path_triggered)

        act_points = menu.addAction(tr("menu.polygon_points", MENU_POLYGON_POINTS))
        act_points.triggered.connect(self._edit_path_dialog)
        return menu

    def _on_edit_path_triggered(self, checked: bool = False):
        if checked:
            self.begin_vertex_edit()
        else:
            self.end_vertex_edit()

    def _edit_path_dialog(self):
        """Đổi số đỉnh; từ chối nếu phải phá hình mới đạt được số đó."""
        cur_count = len(self._raw_points())
        parent_view = self.scene().views()[0] if (self.scene() and self.scene().views()) else None
        title = tr("dialog.polygon_points_title", "Vertex count")
        num, ok = QInputDialog.getInt(
            parent_view, title,
            tr("dialog.polygon_points_label", "Number of vertices (3-30):"),
            cur_count, POLYGON_MIN_POINTS, POLYGON_MAX_POINTS, 1,
        )
        if not ok or num == cur_count:
            return
        if self.set_vertex_count(num):
            return
        QMessageBox.information(
            parent_view, title,
            tr("dialog.polygon_points_keep_shape",
               "Cannot reduce the number of vertices without changing the shape: "
               "only vertices lying on a straight edge can be removed. Use "
               "\"Edit path\" to drag or insert vertices."),
        )

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        poly = self.get_points()

        # 1. Vẽ thân đa giác / Bitmap Mask
        from gui.util.bitmap_mask import resolve_active_mask, paint_shape_mask
        from util.constants import MASK_MODE_CLIP, MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)

        fill_col = self.color if self.color else QColor(POLYGON_COLOR_FILL)
        border_col = (
            get_color(self.model, ATTR_BORDER_COLOR, None)
            or get_color(self.model, "bordercolor", None)
            or QColor(POLYGON_COLOR_BORDER)
        )
        pen_w = border_width(self.model, POLYGON_BORDER_WIDTH)

        def _make_poly_pen():
            if pen_w <= 0:
                return QPen(Qt.PenStyle.NoPen)
            from util.dash_utils import parse_dash_pattern
            from util.constants import ATTR_DASHES
            p = QPen(border_col, pen_w)
            dashes_str = self.model.get_string(ATTR_DASHES, "") if hasattr(self, "model") and self.model else ""
            if dashes_str:
                dp = parse_dash_pattern(dashes_str)
                if dp:
                    p.setDashPattern(dp)
            return p

        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            painter.setBrush(QBrush(fill_col) if is_filled(self.model) else Qt.BrushStyle.NoBrush)
            painter.setPen(_make_poly_pen())
            if self._is_closed():
                painter.drawPolygon(poly)
            else:
                painter.drawPolyline(poly)

        if mask_pm is not None:
            target_r = poly.boundingRect() if not poly.isEmpty() else self.rect()
            clip_p = None
            if mask_spec.mode == MASK_MODE_CLIP and not poly.isEmpty():
                clip_p = QPainterPath()
                clip_p.addPolygon(poly)
                clip_p.closeSubpath()
            paint_shape_mask(painter, self, mask_pm, mask_spec, target_r, clip_path=clip_p)
            if mask_spec.mode == MASK_MODE_CLIP and pen_w > 0:
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(_make_poly_pen())
                if self._is_closed():
                    painter.drawPolygon(poly)
                else:
                    painter.drawPolyline(poly)

        # 2. Khi được chọn
        if self.isSelected():
            r = self.rect()
            hot_index = -1
            if self._vertex_edit_mode:
                self._paint_vertex_edit(painter, poly)
                hot_index = self._drag_index if self._drag_index >= 0 else self._hover_index
            else:
                painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
                sel_fill = QColor(COLOR_SELECTION_FILL)
                sel_fill.setAlpha(SELECTION_FILL_ALPHA)
                painter.setBrush(QBrush(sel_fill))
                painter.drawRect(r.adjusted(1, 1, -1, -1))

            # Vẽ nhãn điểm P1..PN đẩy ra ngoài từng đỉnh (tránh lẫn vào hình, đồng nhất các đối tượng khác)
            pts_list = [poly.at(i) for i in range(poly.count())]
            self.paint_polygon_point_markers(
                painter,
                pts_list,
                closed=self._is_closed(),
                highlight_index=hot_index,
                draw_dots=not self._vertex_edit_mode,
            )

        painter.restore()

    def _paint_vertex_edit(self, painter: QPainter, poly: QPolygonF):
        """Vẽ núm vuông từng đỉnh + cạnh đang trỏ tới (ánh xạ EditPathModifier)."""
        count = poly.count()
        hot_edge = self._hover_edge
        if hot_edge >= 0 and count >= 2:
            a = poly.at(hot_edge)
            b = poly.at((hot_edge + 1) % count)
            painter.setPen(QPen(QColor(POLYGON_VERTEX_HOT_COLOR), 1.6))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawLine(a, b)

        half = POLYGON_VERTEX_HANDLE_SIZE / 2.0
        hot_index = self._drag_index if self._drag_index >= 0 else self._hover_index
        for i in range(count):
            p = poly.at(i)
            if i == hot_index:
                painter.setBrush(QBrush(QColor(POLYGON_VERTEX_HOT_COLOR)))
                painter.setPen(QPen(QColor(POLYGON_VERTEX_HOT_COLOR), HANDLE_BORDER_WIDTH))
            else:
                painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
                painter.setPen(QPen(QColor(COLOR_HANDLE_BORDER), HANDLE_BORDER_WIDTH))
            painter.drawRect(QRectF(p.x() - half, p.y() - half,
                                    POLYGON_VERTEX_HANDLE_SIZE, POLYGON_VERTEX_HANDLE_SIZE))

    def collect_point_marker_specs(self) -> list:
        from gui.widget.point_marker_overlay import polygon_marker_specs
        poly = self.get_points()
        hot_index = (
            (self._drag_index if self._drag_index >= 0 else self._hover_index)
            if self._vertex_edit_mode else -1
        )
        pts_list = [poly.at(i) for i in range(poly.count())]
        return polygon_marker_specs(
            self,
            pts_list,
            closed=self._is_closed(),
            highlight_index=hot_index,
            draw_dots=not self._vertex_edit_mode,
        )

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho PolygonWidget (Ort, Winkel, Farb,
        Coordinate system).
        Khop JPAKMA: PolygonWidget extends TransformWidgetBase -> AnimWidgetBase
        => khong co Image nhung CO Coordinate system."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        # Tab Geometry thống nhất: bảng Points (P1..PN) mặc định + 1 điểm & Kích thước.
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        return pd
