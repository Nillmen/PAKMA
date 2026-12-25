"""
Ánh xạ từ GraphWidget.java, GraphCurve.java & GraphScale.java trong de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.
Đồ thị 2D thời gian thực hiển thị dữ liệu mô phỏng vật lý và tín hiệu từ cảm biến phần cứng (graph.gif).
Hỗ trợ đa thang đo (Multi-Scale), đa đường cong (Multi-Curve), lưới tọa độ thích ứng và gán biến thời gian thực.
"""
import math
from typing import Optional, List, Dict, Any, Tuple
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QFontMetrics, QPainterPath, QPolygonF, QPixmap

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from gui.widget.graphwidget.graph_scale import GraphScale
from gui.widget.graphwidget.graph_curve import GraphCurve
from util.coord_convention import CoordFrame, format_coordsys_label
from util.dash_utils import parse_dash_pattern
from util.scale_ticks import tick_values
from util.shape_style import border_width
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL, RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN,
    GRAPH_PREFIX, GRAPH_DEFAULT_WIDTH, GRAPH_DEFAULT_HEIGHT,
    GRAPH_COLOR_BG, GRAPH_COLOR_BORDER, GRAPH_COLOR_GRID, GRAPH_COLOR_AXIS,
    GRAPH_COLOR_TEXT, GRAPH_COLOR_CURVE_DEFAULT,
    POS_X_AXIS_TOP, POS_X_AXIS_BOTTOM, POS_X_AXIS_ORIGIN,
    POS_Y_AXIS_LEFT, POS_Y_AXIS_RIGHT, POS_Y_AXIS_ORIGIN,
    SCHRIFT_X_TOP, SCHRIFT_Y_RIGHT,
    ATTR_NUM_SCALES, ATTR_NUM_CURVES, ATTR_SCALE_PREFIX, ATTR_CURVE_PREFIX,
    ATTR_BORDER_COLOR, ATTR_DASHES,
    DOT_SHAPE_CIRCLE, DOT_SHAPE_SQUARE, DOT_SHAPE_CROSS, DOT_SHAPE_PLUS, DOT_SHAPE_STAR
)


class GraphWidget(Widget):
    """
    Widget đồ thị 2D thời gian thực trên Canvas (Ánh xạ từ GraphWidget.java / graph.gif).
    Quản lý danh sách các Thang đo (GraphScale) và Đường cong (GraphCurve),
    hỗ trợ tuần tự hóa 100% thuộc tính XML chuẩn của JPAKMA.
    """
    PREFIX = GRAPH_PREFIX

    def __init__(self, name: str = f"{GRAPH_PREFIX}1", parent=None,
                 width: float = GRAPH_DEFAULT_WIDTH, height: float = GRAPH_DEFAULT_HEIGHT):
        self.scales: List[GraphScale] = []
        self.curves: List[GraphCurve] = []
        self._plot_layout_cache_key = None
        self._plot_layout_cache = None
        self._cached_coord_frames: Tuple[CoordFrame, ...] = ()
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.supports_shear = True
        self.fill_color = QColor(GRAPH_COLOR_BG)
        self.border_color = QColor(GRAPH_COLOR_BORDER)
        self._init_handles()
        self.color = get_color(self.model, "color", QColor(GRAPH_COLOR_BG))

        # Đồng bộ từ model nếu có sẵn thuộc tính
        self.sync_from_model()

        # Nếu chưa có thang đo hoặc đường cong nào, tạo mặc định
        if not self.scales:
            self.scales.append(GraphScale("scale1"))
            self.model.put(ATTR_NUM_SCALES, 1)
            self.scales[0].save_to_model(self.model, f"{ATTR_SCALE_PREFIX}0")

        if not self.curves:
            self.curves.append(GraphCurve("curve1", attached_scale=0))
            self.model.put(ATTR_NUM_CURVES, 1)
            self.curves[0].save_to_model(self.model, f"{ATTR_CURVE_PREFIX}0")
        self._refresh_coord_frames()

    def sync_from_model(
        self,
        preserve_runtime_data: bool = False,
        preserve_auto_bounds: bool = True,
    ):
        """Nạp danh sách scales và curves từ WidgetModel.

        Don thoi ap opacity tu ATTR_ALPHA de do thi hien dung do mo ngay khi
        constructor chay (nap .pap) - khong can phai mo PropertyDialog + OK.

        preserve_runtime_data=True: giu lai DU LIEU DIEM da ve (runtime) va bien
        tu dong cua thang do (neu preserve_auto_bounds=True). Dung khi dong bo
        lai CAU HINH tu model (sau PropertyDialog OK, hoac khi engine phuc hoi
        trang thai thiet ke luc STOP/chay xong) - neu xoa points thi ket qua
        cuoi cung cua do thi bien mat, trai voi thong le PAKMA "giu ket qua sau
        khi chay".
        """
        saved_points = [list(c.points) for c in self.curves] if preserve_runtime_data else []
        saved_auto_bounds = []
        if preserve_runtime_data and preserve_auto_bounds:
            for s in self.scales:
                saved_auto_bounds.append((
                    bool(getattr(s, "_auto_bounds_initialized", False)),
                    s.x_min, s.x_max, s.y_min, s.y_max,
                    getattr(s, "_data_xmin", None),
                    getattr(s, "_data_xmax", None),
                    getattr(s, "_data_ymin", None),
                    getattr(s, "_data_ymax", None),
                ))
        self.scales.clear()
        self.curves.clear()

        # Ap opacity cua toan bo widget theo model.alpha (JPAKMA luu 0..255).
        from util.constants import ATTR_ALPHA
        a = self.model.get(ATTR_ALPHA, None)
        if a is not None:
            try:
                self.setOpacity(max(0.0, min(1.0, float(a) / 255.0)))
            except (ValueError, TypeError):
                pass

        # 1. Nạp Scales
        num_scales = int(self.model.get(ATTR_NUM_SCALES, 0))
        if num_scales == 0:
            # Kiểm tra xem có scale0_* không
            if self.model.contains(f"{ATTR_SCALE_PREFIX}0_aname") or self.model.contains(f"{ATTR_SCALE_PREFIX}0_xmin"):
                num_scales = 1
                while self.model.contains(f"{ATTR_SCALE_PREFIX}{num_scales}_aname"):
                    num_scales += 1

        for i in range(num_scales):
            prefix = f"{ATTR_SCALE_PREFIX}{i}"
            scale = GraphScale(f"scale{i+1}")
            scale.load_from_model(self.model, prefix)
            self.scales.append(scale)

        # 2. Nạp Curves
        num_curves = int(self.model.get(ATTR_NUM_CURVES, 0))
        if num_curves == 0:
            # Kiểm tra xem có curve0_* không
            if self.model.contains(f"{ATTR_CURVE_PREFIX}0_aname") or self.model.contains(f"{ATTR_CURVE_PREFIX}0_termxfunc"):
                num_curves = 1
                while self.model.contains(f"{ATTR_CURVE_PREFIX}{num_curves}_aname"):
                    num_curves += 1

        for j in range(num_curves):
            prefix = f"{ATTR_CURVE_PREFIX}{j}"
            curve = GraphCurve(f"curve{j+1}", attached_scale=0)
            curve.load_from_model(self.model, prefix)
            self.curves.append(curve)

        if not self.scales:
            self.scales.append(GraphScale("scale1"))
        if not self.curves:
            self.curves.append(GraphCurve("curve1", attached_scale=0))

        # Khoi phuc du lieu runtime da ve truoc do (theo chi muc duong cong).
        if preserve_runtime_data:
            for j, curve in enumerate(self.curves):
                if j < len(saved_points):
                    curve.set_data(saved_points[j])
            if preserve_auto_bounds:
                for i, scale in enumerate(self.scales):
                    if i >= len(saved_auto_bounds) or not scale.auto_scale:
                        continue
                    init, x0, x1, y0, y1, dx0, dx1, dy0, dy1 = saved_auto_bounds[i]
                    if not init:
                        continue
                    scale._auto_bounds_initialized = True
                    scale.x_min, scale.x_max = x0, x1
                    scale.y_min, scale.y_max = y0, y1
                    scale._data_xmin, scale._data_xmax = dx0, dx1
                    scale._data_ymin, scale._data_ymax = dy0, dy1
        self._plot_layout_cache_key = None
        self._refresh_coord_frames()

    def sync_to_model(self):
        """Lưu toàn bộ scales và curves vào WidgetModel."""
        self.model.put(ATTR_NUM_SCALES, len(self.scales))
        for i, scale in enumerate(self.scales):
            scale.save_to_model(self.model, f"{ATTR_SCALE_PREFIX}{i}")

        self.model.put(ATTR_NUM_CURVES, len(self.curves))
        for j, curve in enumerate(self.curves):
            curve.save_to_model(self.model, f"{ATTR_CURVE_PREFIX}{j}")

    def add_scale(self, name: Optional[str] = None) -> GraphScale:
        """Thêm một thang đo mới."""
        idx = len(self.scales)
        scale_name = name if name else f"scale{idx+1}"
        scale = GraphScale(scale_name)
        self.scales.append(scale)
        self.sync_to_model()
        self._plot_layout_cache_key = None
        self._refresh_coord_frames()
        self.update()
        return scale

    def add_curve(self, name: Optional[str] = None, attached_scale: int = 0) -> GraphCurve:
        """Bổ sung một đường cong đồ thị mới."""
        idx = len(self.curves)
        curve_name = name if name else f"curve{idx+1}"
        curve = GraphCurve(curve_name, attached_scale=attached_scale)
        self.curves.append(curve)
        self.sync_to_model()
        self.update()
        return curve

    def get_scale(self, scale_id: int) -> Optional[GraphScale]:
        """Lấy thang đo theo chỉ mục."""
        if 0 <= scale_id < len(self.scales):
            return self.scales[scale_id]
        return None

    def get_curve(self, curve_id: int) -> Optional[GraphCurve]:
        """Lấy đường cong theo chỉ mục."""
        if 0 <= curve_id < len(self.curves):
            return self.curves[curve_id]
        return None

    def add_point(self, curve_idx: int, x: float, y: float, *, defer_update: bool = False):
        """Thêm điểm dữ liệu vào đường cong chỉ định.

        `defer_update=True` dùng khi nạp nhiều điểm liên tiếp trong cùng một lô GUI:
        tạm hoãn `_refresh_coord_frames()` và `update()` tới khi kết thúc lô qua
        `finish_batch_points()`.
        """
        if 0 <= curve_idx < len(self.curves):
            curve = self.curves[curve_idx]
            curve.add_point(x, y)
            scale = self.get_scale(curve.attached_scale)
            bounds_changed = False
            if scale and getattr(scale, "auto_scale", False):
                before = (scale.x_min, scale.x_max, scale.y_min, scale.y_max)
                scale.update_auto_bounds(x, y)
                bounds_changed = (scale.x_min, scale.x_max, scale.y_min, scale.y_max) != before
            if defer_update:
                if bounds_changed:
                    self._deferred_bounds_dirty = True
                return
            if bounds_changed:
                self._refresh_coord_frames()
            self.update()

    def finish_batch_points(self):
        """Hoàn tất một lô `add_point(..., defer_update=True)` chỉ với 1 lần refresh & update."""
        if getattr(self, "_deferred_bounds_dirty", False):
            self._deferred_bounds_dirty = False
            self._refresh_coord_frames()
        self.update()

    def clear_curve(self, curve_idx: int = -1):
        """Xóa dữ liệu các điểm trên đường cong."""
        if curve_idx == -1:
            for c in self.curves:
                c.clear()
        elif 0 <= curve_idx < len(self.curves):
            self.curves[curve_idx].clear()
        self.update()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại cấu hình thuộc tính cho GraphWidget (Graph, Geometry, Display, Coordinate system)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.graphen_plotter_sheet import GraphenPlotterSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # The "Graph" la thuoc tinh CHINH cua do thi -> FRONT de len dau.
        pd.add_sheet(GraphenPlotterSheet(pd), PropertyDialog.FRONT)
        return pd

    def update_from_model(self):
        """Được gọi sau khi đóng PropertyDialog với OK (hoặc khi phục hồi trạng
        thái thiết kế lúc STOP/chạy xong). Giữ NGUYÊN các điểm đã vẽ để đồ thị
        không bị xoá trắng khi engine phục hồi model -> "giữ kết quả cuối cùng"
        sau khi chạy xong (chỉ reset_graph()/Clear mới thực sự xoá dữ liệu)."""
        super().update_from_model()
        from util.constants import ATTR_BORDER_COLOR
        from util.shape_style import border_width
        c = get_color(self.model, "color", None)
        if c:
            self.color = c
        bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
              or get_color(self.model, "bordercolor", None))
        if bc:
            self.border_color = bc
        self.border_width = border_width(self.model, 0.0)
        self.sync_from_model(preserve_runtime_data=True)
        self.update()

    def boundingRect(self) -> QRectF:
        """Khung bao quanh bao gồm cả lề cho 8 điểm neo co giãn."""
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def _scale_cache_sig(self, s: GraphScale):
        return (
            s.x_min, s.x_max, s.x_step, s.y_min, s.y_max, s.y_step,
            s.pos_x_axis, s.pos_y_axis, s.label_x, s.label_y,
            s.schrift_x, s.schrift_y, s.grid_x, s.grid_y,
            s.show_grid, s.gentle_grid, s.show_margins, s.sci_not,
            str(s.axes_color), str(s.grid_color), str(s.text_color),
        )

    def _paint_curves_layer(self, painter: QPainter, plot_rect: QRectF, primary_scale: GraphScale) -> None:
        painter.save()
        painter.setClipRect(plot_rect)
        for curve in self.curves:
            scale = self.get_scale(curve.attached_scale)
            if not scale:
                scale = primary_scale

            pts = curve.points
            if not pts:
                continue

            c_color = QColor(curve.line_color)
            n_pts = len(pts)

            if curve.lines_on and n_pts >= 2:
                geom_key = (
                    scale.x_min, scale.x_max, scale.y_min, scale.y_max,
                    plot_rect.left(), plot_rect.top(), plot_rect.width(), plot_rect.height(),
                    id(pts),
                )
                cached_path = getattr(curve, "_cached_path", None)
                cached_len = getattr(curve, "_cached_path_len", 0)
                if (cached_path is not None
                        and getattr(curve, "_cached_path_key", None) == geom_key
                        and 2 <= cached_len <= n_pts
                        and pts[0] == getattr(curve, "_cached_path_first", None)
                        and pts[cached_len - 1] == getattr(curve, "_cached_path_last", None)):
                    if n_pts > cached_len:
                        for i in range(cached_len, n_pts):
                            px, py = pts[i]
                            cached_path.lineTo(scale.to_screen(px, py, plot_rect))
                        curve._cached_path_len = n_pts
                        curve._cached_path_last = pts[-1]
                    curve_path = cached_path
                else:
                    curve_path = QPainterPath()
                    it = iter(pts)
                    p0 = next(it)
                    curve_path.moveTo(scale.to_screen(p0[0], p0[1], plot_rect))
                    for px, py in it:
                        curve_path.lineTo(scale.to_screen(px, py, plot_rect))
                    curve._cached_path = curve_path
                    curve._cached_path_key = geom_key
                    curve._cached_path_len = n_pts
                    curve._cached_path_first = p0
                    curve._cached_path_last = pts[-1]
                painter.setBrush(Qt.BrushStyle.NoBrush)
                c_pen = QPen(c_color, curve.line_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
                c_dash = parse_dash_pattern(getattr(curve, "dashes", "") or "")
                if c_dash:
                    c_pen.setDashPattern(c_dash)
                painter.setPen(c_pen)
                painter.drawPath(curve_path)

            dot_shape = curve.dot_shape
            if dot_shape != 11:  # SHAPE_NO_DOT ("No dot") -> bỏ qua hoàn toàn vòng lặp điểm
                d_color = QColor(curve.dot_color)
                sz = curve.dot_size
                self._prepare_marker_style(painter, dot_shape, d_color)
                for px, py in pts:
                    s_pt = scale.to_screen(px, py, plot_rect)
                    if plot_rect.contains(s_pt):
                        self._draw_marker_geom(painter, dot_shape, s_pt, sz)
        painter.restore()

    def _paint_static_layers(self, bg_painter: QPainter, fg_painter: QPainter,
                             r: QRectF, bw: float, bc: QColor, dash_pattern,
                             plot_rect: QRectF, legend_h: float, legend_items,
                             primary_scale: GraphScale,
                             font_axis, font_bold, fm_axis, fm_bold, glh,
                             between_callback=None) -> List[QRectF]:
        """Vẽ toàn bộ lớp tĩnh: bg_painter (nền/lưới/trục dưới curve) & fg_painter (legend/vạch/nhãn trên curve)."""
        # 1. Khung nền và viền đồ thị
        if self.color:
            bg_painter.setBrush(QBrush(self.color))
            bg_painter.setPen(Qt.PenStyle.NoPen)
            bg_painter.drawRect(r)
        if bw > 0:
            border_pen = QPen(bc, bw)
            if dash_pattern:
                border_pen.setDashPattern(dash_pattern)
            bg_painter.setBrush(Qt.BrushStyle.NoBrush)
            bg_painter.setPen(border_pen)
            bg_painter.drawRect(r)
        elif not self.color and self.is_design_mode and not self.isSelected():
            bg_painter.setBrush(Qt.BrushStyle.NoBrush)
            bg_painter.setPen(QPen(QColor(GRAPH_COLOR_BORDER), 1.0, Qt.PenStyle.DotLine))
            bg_painter.drawRect(r)

        # 2. Khung viền chọn khi đối tượng được chọn
        if self.isSelected():
            bg_painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            bg_painter.setBrush(QBrush(sel_fill))
            bg_painter.drawRect(r.adjusted(1, 1, -1, -1))

        # 3. Nền trắng của vùng đồ thị
        bg_painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
        bg_painter.setPen(QPen(QColor(GRAPH_COLOR_BORDER), 1.0))
        bg_painter.drawRect(plot_rect)

        _fm = fm_axis
        x_axis_y = primary_scale.x_axis_screen_y(plot_rect)
        y_axis_x = primary_scale.y_axis_screen_x(plot_rect)
        labels_top = primary_scale.schrift_x == SCHRIFT_X_TOP
        labels_right = primary_scale.schrift_y == SCHRIFT_Y_RIGHT
        has_sec_scale = len(self.scales) > 1

        origin_at_zero = (
            primary_scale.pos_x_axis == POS_X_AXIS_ORIGIN
            and primary_scale.pos_y_axis == POS_Y_AXIS_ORIGIN
            and primary_scale.x_min <= 0.0 <= primary_scale.x_max
            and primary_scale.y_min <= 0.0 <= primary_scale.y_max
        )

        text_pen = QPen(QColor(primary_scale.text_color))
        tick_pen = QPen(QColor(primary_scale.axes_color), 1.0)

        grid_col = QColor(primary_scale.grid_color)
        if primary_scale.gentle_grid:
            grid_col.setAlpha(80)
            grid_pen = QPen(grid_col, 0.8, Qt.PenStyle.DotLine)
        else:
            grid_pen = QPen(grid_col, 1.0, Qt.PenStyle.DotLine)

        dx_span = primary_scale.x_max - primary_scale.x_min
        dy_span = primary_scale.y_max - primary_scale.y_min
        base_step_x = primary_scale.label_step_x()
        base_step_y = primary_scale.label_step_y()
        step_x = self._effective_axis_step(primary_scale, True, plot_rect.width(), _fm)
        step_y = self._effective_axis_step(primary_scale, False, plot_rect.height(), _fm)

        grid_step_x = primary_scale.grid_step_x() or step_x
        grid_step_y = primary_scale.grid_step_y() or step_y
        if primary_scale.gentle_grid:
            grid_step_x /= 10.0
            grid_step_y /= 10.0

        # 5a. Lưới tọa độ (chỉ vẽ khi 2 đường lưới cách nhau tối thiểu 4 px)
        px_step_x = abs(grid_step_x) * plot_rect.width() / dx_span if dx_span else 0.0
        px_step_y = abs(grid_step_y) * plot_rect.height() / dy_span if dy_span else 0.0
        if primary_scale.show_grid:
            bg_painter.setPen(grid_pen)
            if px_step_x >= 4.0:
                for vx in tick_values(primary_scale.x_min, primary_scale.x_max, grid_step_x):
                    sx = primary_scale.to_screen(vx, 0.0, plot_rect).x()
                    bg_painter.drawLine(QPointF(sx, plot_rect.top()), QPointF(sx, plot_rect.bottom()))
            if px_step_y >= 4.0:
                for vy in tick_values(primary_scale.y_min, primary_scale.y_max, grid_step_y):
                    sy = primary_scale.to_screen(0.0, vy, plot_rect).y()
                    bg_painter.drawLine(QPointF(plot_rect.left(), sy), QPointF(plot_rect.right(), sy))

        # 5b. Vẽ trục tọa độ chính & trục Y phụ (vẽ trước curves & nhãn)
        axis_pen = QPen(QColor(primary_scale.axes_color), 1.2)
        bg_painter.setPen(axis_pen)
        bg_painter.drawLine(QPointF(plot_rect.left(), x_axis_y), QPointF(plot_rect.right(), x_axis_y))
        bg_painter.drawLine(QPointF(y_axis_x, plot_rect.top()), QPointF(y_axis_x, plot_rect.bottom()))

        sec_scale = None
        if has_sec_scale:
            cand_sec = self.scales[1]
            if abs(cand_sec.y_max - cand_sec.y_min) > 1e-12:
                sec_scale = cand_sec
                bg_painter.setPen(QPen(QColor(sec_scale.axes_color), 1.2))
                bg_painter.drawLine(QPointF(plot_rect.right(), plot_rect.top()),
                                    QPointF(plot_rect.right(), plot_rect.bottom()))

        if between_callback is not None:
            between_callback()

        # 6. Dải Legend riêng ở mép trên (ngoài plot_rect)
        placed_rects: List[QRectF] = []
        clip_bounds = r.adjusted(1.5, 1.5, -1.5, -1.5)
        if legend_items:
            fg_painter.setFont(font_bold)
            for disp_title, col, pos, item_rect in legend_items:
                mid_y = pos.y() + fm_bold.height() / 2.0
                fg_painter.setPen(QPen(col, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                fg_painter.drawLine(QPointF(pos.x(), mid_y), QPointF(pos.x() + 8.0, mid_y))
                fg_painter.setPen(QPen(col))
                fg_painter.drawText(
                    QRectF(pos.x() + 11.0, pos.y(), max(1.0, item_rect.width() - 11.0), fm_bold.height()),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                    disp_title,
                )
                placed_rects.append(item_rect)

        top_safe_y = r.top() + legend_h + 1.0
        x_tick_dir = -5.0 if labels_top else 5.0
        x_label_y = (x_axis_y - 4.0 - glh) if labels_top else (x_axis_y + 4.0)
        x_label_y = max(top_safe_y, min(x_label_y, r.bottom() - glh - 1.5))

        y_tick_dir = 5.0 if labels_right else -5.0
        y_align = (
            (Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            if labels_right
            else (Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        )

        # 7. Vẽ toàn bộ vạch chia (tick marks) trên trục X, trục Y và trục Y phụ
        x_vals = list(primary_scale._label_values(primary_scale.x_min, primary_scale.x_max, step_x))
        x_coords = [
            plot_rect.left() + ((vx - primary_scale.x_min) / (dx_span or 1.0) * plot_rect.width())
            for vx in x_vals
        ]
        x_texts = [primary_scale.format_value(vx, step_x) for vx in x_vals]

        fg_painter.setPen(tick_pen)
        if dx_span > 0.0 and 0.0 < base_step_x < step_x * 0.99:
            px_base_x = base_step_x * plot_rect.width() / dx_span
            if px_base_x >= 6.0:
                minor_x_dir = x_tick_dir * 0.55
                for vx in tick_values(primary_scale.x_min, primary_scale.x_max, base_step_x):
                    sx = plot_rect.left() + ((vx - primary_scale.x_min) / dx_span * plot_rect.width())
                    fg_painter.drawLine(QPointF(sx, x_axis_y), QPointF(sx, x_axis_y + minor_x_dir))
        for sx in x_coords:
            fg_painter.drawLine(QPointF(sx, x_axis_y), QPointF(sx, x_axis_y + x_tick_dir))
        for sx in (plot_rect.left(), plot_rect.right()):
            fg_painter.drawLine(QPointF(sx, x_axis_y), QPointF(sx, x_axis_y + x_tick_dir))

        y_vals = list(primary_scale._label_values(primary_scale.y_min, primary_scale.y_max, step_y))
        y_coords = [
            plot_rect.bottom() - ((vy - primary_scale.y_min) / (dy_span or 1.0) * plot_rect.height())
            for vy in y_vals
        ]
        y_texts = [primary_scale.format_value(vy, step_y) for vy in y_vals]

        if dy_span > 0.0 and 0.0 < base_step_y < step_y * 0.99:
            px_base_y = base_step_y * plot_rect.height() / dy_span
            if px_base_y >= 6.0:
                minor_y_dir = y_tick_dir * 0.55
                for vy in tick_values(primary_scale.y_min, primary_scale.y_max, base_step_y):
                    sy = plot_rect.bottom() - ((vy - primary_scale.y_min) / dy_span * plot_rect.height())
                    fg_painter.drawLine(QPointF(y_axis_x, sy), QPointF(y_axis_x + minor_y_dir, sy))
        for sy in y_coords:
            fg_painter.drawLine(QPointF(y_axis_x, sy), QPointF(y_axis_x + y_tick_dir, sy))
        for sy in (plot_rect.bottom(), plot_rect.top()):
            fg_painter.drawLine(QPointF(y_axis_x, sy), QPointF(y_axis_x + y_tick_dir, sy))

        sec_vals: List[float] = []
        sec_coords: List[float] = []
        sec_texts: List[str] = []
        if sec_scale is not None:
            sec_dy = sec_scale.y_max - sec_scale.y_min
            sec_step_y = self._effective_axis_step(sec_scale, False, plot_rect.height(), _fm)
            sec_vals = list(sec_scale._label_values(sec_scale.y_min, sec_scale.y_max, sec_step_y))
            sec_coords = [
                plot_rect.bottom() - ((vy - sec_scale.y_min) / sec_dy * plot_rect.height())
                for vy in sec_vals
            ]
            sec_texts = [sec_scale.format_value(vy, sec_step_y) for vy in sec_vals]
            fg_painter.setPen(QPen(QColor(sec_scale.axes_color), 1.0))
            for sy in sec_coords:
                fg_painter.drawLine(QPointF(plot_rect.right(), sy), QPointF(plot_rect.right() + 4.0, sy))

        # 8. Số "0" duy nhất tại góc gốc
        fg_painter.setFont(font_axis)
        if origin_at_zero:
            z_w = _fm.horizontalAdvance("0") + 2.0
            z_x = (y_axis_x + 4.0) if labels_right else (y_axis_x - z_w - 3.0)
            z_y = (x_axis_y - glh - 2.0) if labels_top else (x_axis_y + 3.0)
            z_x = max(clip_bounds.left(), min(z_x, clip_bounds.right() - z_w))
            z_y = max(top_safe_y, min(z_y, clip_bounds.bottom() - glh))
            z_rect = QRectF(z_x, z_y, z_w, glh)
            self._draw_label_no_overlap(
                fg_painter, "0", z_rect, Qt.AlignmentFlag.AlignCenter,
                text_pen, plot_rect, placed_rects, clip_bounds,
            )

        # 9. Số trục X
        x_zero_idx = next((i for i, v in enumerate(x_vals) if abs(v) < 1e-9), -1)
        x_keep = self._select_tick_indices(x_coords, x_texts, _fm, horizontal=True, anchor_idx=x_zero_idx)
        x_right_limit = (plot_rect.right() - 2.0) if (sec_scale is not None and abs(x_axis_y - plot_rect.bottom()) > glh) else clip_bounds.right()

        for i, (val_x, sx, txt) in enumerate(zip(x_vals, x_coords, x_texts)):
            if i not in x_keep:
                continue
            if origin_at_zero and abs(val_x) < 1e-9:
                continue
            tw = _fm.horizontalAdvance(txt) + 2.0
            lx = max(clip_bounds.left(), min(sx - tw / 2.0, x_right_limit - tw))
            rect = QRectF(lx, x_label_y, tw, glh)
            self._draw_label_no_overlap(
                fg_painter, txt, rect, Qt.AlignmentFlag.AlignCenter,
                text_pen, plot_rect, placed_rects, clip_bounds,
            )

        if primary_scale.show_margins:
            for sx, val_x in ((plot_rect.left(), primary_scale.x_min),
                              (plot_rect.right(), primary_scale.x_max)):
                if any(abs(sx - t) < 8.0 for t in x_coords):
                    continue
                txt = primary_scale.format_value(val_x, step_x)
                tw = _fm.horizontalAdvance(txt) + 2.0
                lx = max(clip_bounds.left(), min(sx - tw / 2.0, x_right_limit - tw))
                rect = QRectF(lx, x_label_y, tw, glh)
                self._draw_label_no_overlap(
                    fg_painter, txt, rect, Qt.AlignmentFlag.AlignCenter,
                    text_pen, plot_rect, placed_rects, clip_bounds,
                )

        # 10. Số trục Y
        y_zero_idx = next((i for i, v in enumerate(y_vals) if abs(v) < 1e-9), -1)
        y_keep = self._select_tick_indices(y_coords, y_texts, _fm, horizontal=False, anchor_idx=y_zero_idx)
        for i, (val_y, sy, txt) in enumerate(zip(y_vals, y_coords, y_texts)):
            if i not in y_keep:
                continue
            if origin_at_zero and abs(val_y) < 1e-9:
                continue
            tw = _fm.horizontalAdvance(txt) + 2.0
            ly = max(top_safe_y, min(sy - glh / 2.0, clip_bounds.bottom() - glh))
            lx = (y_axis_x + 6.0) if labels_right else (y_axis_x - 6.0 - tw)
            lx = max(clip_bounds.left(), min(lx, clip_bounds.right() - tw))
            rect = QRectF(lx, ly, tw, glh)
            self._draw_label_no_overlap(
                fg_painter, txt, rect, y_align,
                text_pen, plot_rect, placed_rects, clip_bounds,
            )

        if primary_scale.show_margins:
            for sy, val_y in ((plot_rect.bottom(), primary_scale.y_min),
                              (plot_rect.top(), primary_scale.y_max)):
                if any(abs(sy - t) < 8.0 for t in y_coords):
                    continue
                txt = primary_scale.format_value(val_y, step_y)
                tw = _fm.horizontalAdvance(txt) + 2.0
                ly = max(top_safe_y, min(sy - glh / 2.0, clip_bounds.bottom() - glh))
                lx = (y_axis_x + 6.0) if labels_right else (y_axis_x - 6.0 - tw)
                lx = max(clip_bounds.left(), min(lx, clip_bounds.right() - tw))
                rect = QRectF(lx, ly, tw, glh)
                self._draw_label_no_overlap(
                    fg_painter, txt, rect, y_align,
                    text_pen, plot_rect, placed_rects, clip_bounds,
                )

        # 11. Số trục Y phụ bên phải
        if sec_scale is not None:
            sec_text_pen = QPen(QColor(sec_scale.text_color))
            sec_zero_idx = next((i for i, v in enumerate(sec_vals) if abs(v) < 1e-9), -1)
            sec_keep = self._select_tick_indices(sec_coords, sec_texts, _fm, horizontal=False, anchor_idx=sec_zero_idx)
            for i, (sy, txt) in enumerate(zip(sec_coords, sec_texts)):
                if i not in sec_keep:
                    continue
                tw = _fm.horizontalAdvance(txt) + 2.0
                ly = max(top_safe_y, min(sy - glh / 2.0, clip_bounds.bottom() - glh))
                lx = max(plot_rect.right() + 5.0, min(plot_rect.right() + 6.0, clip_bounds.right() - tw))
                if lx + tw > clip_bounds.right():
                    lx = max(clip_bounds.left(), clip_bounds.right() - tw)
                rect = QRectF(lx, ly, tw, glh)
                self._draw_label_no_overlap(
                    fg_painter, txt, rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                    sec_text_pen, plot_rect, placed_rects, clip_bounds,
                )

        # 12. Nhãn tên trục (label_y, sec_scale.label_y, label_x)
        fg_painter.setFont(font_bold)
        lh = fm_bold.height()

        if primary_scale.label_y:
            lw_y = fm_bold.horizontalAdvance(primary_scale.label_y) + 2.0
            y_cands: List[QRectF] = []
            top_lane_y = plot_rect.top() - lh - 2.0
            if top_lane_y >= top_safe_y - 0.5:
                cx = max(clip_bounds.left(), min(y_axis_x - lw_y / 2.0, clip_bounds.right() - lw_y))
                y_cands.append(QRectF(cx, top_lane_y, lw_y, lh))
                side_cx = (y_axis_x - lw_y - 4.0) if labels_right else (y_axis_x + 4.0)
                side_cx = max(clip_bounds.left(), min(side_cx, clip_bounds.right() - lw_y))
                y_cands.append(QRectF(side_cx, top_lane_y, lw_y, lh))
            in_x = (y_axis_x - lw_y - 6.0) if labels_right else (y_axis_x + 6.0)
            in_x = max(plot_rect.left() + 3.0, min(in_x, plot_rect.right() - lw_y - 3.0))
            y_cands.append(QRectF(in_x, plot_rect.top() + 3.0, lw_y, lh))
            y_cands.append(QRectF(in_x, plot_rect.top() + glh + 6.0, lw_y, lh))
            y_cands.append(QRectF(in_x, plot_rect.bottom() - lh - 3.0, lw_y, lh))
            self._draw_first_free_label(
                fg_painter, primary_scale.label_y, y_cands, Qt.AlignmentFlag.AlignCenter,
                text_pen, plot_rect, placed_rects, clip_bounds,
            )

        if sec_scale is not None and sec_scale.label_y:
            sec_text_pen = QPen(QColor(sec_scale.text_color))
            lw_sy = fm_bold.horizontalAdvance(sec_scale.label_y) + 2.0
            sec_cands: List[QRectF] = []
            top_lane_y = plot_rect.top() - lh - 2.0
            if top_lane_y >= top_safe_y - 0.5:
                cx = max(clip_bounds.left(), min(plot_rect.right() - lw_sy / 2.0, clip_bounds.right() - lw_sy - 1.0))
                sec_cands.append(QRectF(cx, top_lane_y, lw_sy, lh))
            sec_cands.append(QRectF(max(plot_rect.left() + 3.0, plot_rect.right() - lw_sy - 5.0),
                                    plot_rect.top() + 3.0, lw_sy, lh))
            self._draw_first_free_label(
                fg_painter, sec_scale.label_y, sec_cands, Qt.AlignmentFlag.AlignCenter,
                sec_text_pen, plot_rect, placed_rects, clip_bounds,
            )

        if primary_scale.label_x:
            lw_x = fm_bold.horizontalAdvance(primary_scale.label_x) + 2.0
            x_cands: List[QRectF] = []
            if sec_scale is None and not labels_right and (plot_rect.right() + 5.0 + lw_x <= clip_bounds.right() + 0.5):
                tip_x = plot_rect.right() + 5.0
                tip_y = (x_axis_y + 2.0) if labels_top else (x_axis_y - lh + 2.0)
                tip_y = max(top_safe_y, min(tip_y, clip_bounds.bottom() - lh))
                x_cands.append(QRectF(tip_x, tip_y, lw_x, lh))
                mid_y = max(top_safe_y, min(x_axis_y - lh / 2.0, clip_bounds.bottom() - lh))
                x_cands.append(QRectF(tip_x, mid_y, lw_x, lh))

            y_blocks_right = abs(y_axis_x - plot_rect.right()) <= 8.0
            pref_in_x = (plot_rect.left() + 4.0) if y_blocks_right else (plot_rect.right() - lw_x - 4.0)
            alt_in_x = (plot_rect.right() - lw_x - 4.0) if y_blocks_right else (plot_rect.left() + 4.0)
            pref_in_x = max(plot_rect.left() + 3.0, min(pref_in_x, plot_rect.right() - lw_x - 3.0))
            alt_in_x = max(plot_rect.left() + 3.0, min(alt_in_x, plot_rect.right() - lw_x - 3.0))

            pref_y = (x_axis_y + 4.0) if labels_top else (x_axis_y - lh - 3.0)
            alt_y = (x_axis_y - lh - 3.0) if labels_top else (x_axis_y + 4.0)
            pref_y = max(plot_rect.top() + 3.0, min(pref_y, plot_rect.bottom() - lh - 3.0))
            alt_y = max(plot_rect.top() + 3.0, min(alt_y, plot_rect.bottom() - lh - 3.0))

            x_cands.append(QRectF(pref_in_x, pref_y, lw_x, lh))
            x_cands.append(QRectF(pref_in_x, alt_y, lw_x, lh))
            x_cands.append(QRectF(alt_in_x, pref_y, lw_x, lh))
            if plot_rect.bottom() + 3.0 + lh <= clip_bounds.bottom() + 0.5:
                rx = max(clip_bounds.left(), min(plot_rect.right() - lw_x, clip_bounds.right() - lw_x))
                x_cands.append(QRectF(rx, plot_rect.bottom() + 3.0, lw_x, lh))

            self._draw_first_free_label(
                fg_painter, primary_scale.label_x, x_cands, Qt.AlignmentFlag.AlignCenter,
                text_pen, plot_rect, placed_rects, clip_bounds,
            )

        return placed_rects

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ đồ thị khoa học 2D sắc nét, có cache QPixmap cho lớp lưới/trục/nhãn tĩnh."""
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        bw = border_width(self.model, 0.0) if (hasattr(self, "model") and self.model) else 0.0
        bc = None
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
        if bc is None:
            bc = getattr(self, "border_color", None) or QColor(GRAPH_COLOR_BORDER)
        dashes_str = self.model.get_string(ATTR_DASHES, "") if (hasattr(self, "model") and self.model) else ""
        dash_pattern = parse_dash_pattern(dashes_str) if dashes_str else []

        font_axis, font_bold, fm_axis, fm_bold, _base_num_w, glh = self._cached_fonts()
        plot_rect, legend_h, legend_items = self._get_plot_layout(r)
        primary_scale = self.scales[0] if self.scales else GraphScale()

        dev = painter.device()
        dev_name = type(dev).__name__ if dev is not None else ""
        can_cache = (
            not self.isSelected()
            and 16.0 <= r.width() <= 2400.0
            and 16.0 <= r.height() <= 2400.0
            and dev is not None
            and dev_name not in ("QSvgGenerator", "QPrinter")
        )

        if can_cache:
            try:
                dpr = max(1.0, min(2.0, float(dev.devicePixelRatioF())))
            except Exception:
                dpr = 1.0
            # Tính cả độ phóng đại view (m11) khi zoom nhẹ để chữ vẫn sắc nét
            tf = painter.transform()
            zoom_s = max(1.0, min(2.0, math.hypot(tf.m11(), tf.m21())))
            eff_dpr = min(2.0, max(dpr, zoom_s))
            pad = max(2.0, bw + 1.0)
            cache_r = r.adjusted(-pad, -pad, pad, pad)
            pw = max(1, int(math.ceil(cache_r.width() * eff_dpr)))
            ph = max(1, int(math.ceil(cache_r.height() * eff_dpr)))

            cache_key = (
                round(r.left(), 2), round(r.top(), 2), round(r.width(), 2), round(r.height(), 2),
                pw, ph, round(eff_dpr, 2),
                bool(self.is_design_mode),
                self.color.rgba() if self.color else None,
                round(bw, 2), bc.rgba(), dashes_str,
                tuple(self._scale_cache_sig(s) for s in self.scales[:2]),
                tuple((t, c.rgba(), round(pos.x(), 1), round(pos.y(), 1)) for t, c, pos, _ in legend_items),
            )
            cached = getattr(self, "_static_layer_cache", None)
            if cached is not None and cached[0] == cache_key:
                bg_pm, fg_pm, placed_rects = cached[1]
            else:
                # Tái sử dụng cặp QPixmap cùng kích thước thay vì cấp phát mới mỗi khi auto_scale đổi biên.
                prev_bg = cached[1][0] if cached is not None else None
                prev_fg = cached[1][1] if cached is not None else None
                if (prev_bg is not None and prev_fg is not None
                        and prev_bg.width() == pw and prev_bg.height() == ph
                        and abs(prev_bg.devicePixelRatio() - eff_dpr) < 1e-4):
                    bg_pm, fg_pm = prev_bg, prev_fg
                else:
                    bg_pm = QPixmap(pw, ph)
                    bg_pm.setDevicePixelRatio(eff_dpr)
                    fg_pm = QPixmap(pw, ph)
                    fg_pm.setDevicePixelRatio(eff_dpr)
                bg_pm.fill(Qt.GlobalColor.transparent)
                fg_pm.fill(Qt.GlobalColor.transparent)
                p_bg = QPainter(bg_pm)
                p_fg = QPainter(fg_pm)
                try:
                    p_bg.setRenderHint(QPainter.RenderHint.Antialiasing)
                    p_fg.setRenderHint(QPainter.RenderHint.Antialiasing)
                    p_fg.setRenderHint(QPainter.RenderHint.TextAntialiasing)
                    p_bg.translate(-cache_r.left(), -cache_r.top())
                    p_fg.translate(-cache_r.left(), -cache_r.top())
                    placed_rects = self._paint_static_layers(
                        p_bg, p_fg, r, bw, bc, dash_pattern,
                        plot_rect, legend_h, legend_items, primary_scale,
                        font_axis, font_bold, fm_axis, fm_bold, glh,
                    )
                finally:
                    p_bg.end()
                    p_fg.end()
                self._static_layer_cache = (cache_key, (bg_pm, fg_pm, placed_rects))

            painter.drawPixmap(cache_r.topLeft(), bg_pm)
            self._paint_curves_layer(painter, plot_rect, primary_scale)
            painter.drawPixmap(cache_r.topLeft(), fg_pm)
            self._last_label_rects = placed_rects
            painter.restore()
            return

        # Đường vẽ vector trực tiếp (cho SVG/Print/Selected): vẽ curves đúng giữa nền và nhãn
        placed_rects = self._paint_static_layers(
            painter, painter, r, bw, bc, dash_pattern,
            plot_rect, legend_h, legend_items, primary_scale,
            font_axis, font_bold, fm_axis, fm_bold, glh,
            between_callback=lambda: self._paint_curves_layer(painter, plot_rect, primary_scale),
        )
        self._last_label_rects = placed_rects
        painter.restore()

    @staticmethod
    def _prepare_marker_style(painter: QPainter, shape: int, color: QColor):
        """Thiết lập QBrush/QPen một lần cho toàn bộ marker của một curve."""
        c = color if isinstance(color, QColor) else QColor(color)
        if shape in (0, 2, 4, 8):
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c.darker(120), 1.0))
        elif shape in (1, 3, 5, 9):
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(c, 1.5))
        elif shape in (6, 7, 12):
            painter.setPen(QPen(c, 1.5))
        elif shape == 10:
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c, 1.0))
        elif shape != 11:
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c.darker(120), 1.0))

    @staticmethod
    def _draw_marker_geom(painter: QPainter, shape: int, pt: QPointF, sz: float):
        """Vẽ hình học marker (giả định _prepare_marker_style đã được gọi trước vòng lặp)."""
        px, py = pt.x(), pt.y()
        if shape in (0, 1):
            painter.drawEllipse(pt, sz, sz)
        elif shape in (2, 3):
            painter.drawRect(QRectF(px - sz, py - sz, sz * 2, sz * 2))
        elif shape in (4, 5):
            painter.drawPolygon(QPolygonF([QPointF(px, py - sz), QPointF(px - sz, py + sz), QPointF(px + sz, py + sz)]))
        elif shape == 6:
            painter.drawLine(QPointF(px - sz, py - sz), QPointF(px + sz, py + sz))
            painter.drawLine(QPointF(px - sz, py + sz), QPointF(px + sz, py - sz))
        elif shape == 7:
            painter.drawLine(QPointF(px - sz, py), QPointF(px + sz, py))
            painter.drawLine(QPointF(px, py - sz), QPointF(px, py + sz))
        elif shape in (8, 9):
            painter.drawPolygon(QPolygonF([QPointF(px, py - sz), QPointF(px + sz, py), QPointF(px, py + sz), QPointF(px - sz, py)]))
        elif shape == 10:
            painter.drawEllipse(pt, 1.5, 1.5)
        elif shape == 11:
            pass
        elif shape == 12:
            painter.drawLine(QPointF(px - sz, py), QPointF(px + sz, py))
            painter.drawLine(QPointF(px, py - sz), QPointF(px, py + sz))
            d = sz * 0.7071
            painter.drawLine(QPointF(px - d, py - d), QPointF(px + d, py + d))
            painter.drawLine(QPointF(px - d, py + d), QPointF(px + d, py - d))
        else:
            painter.drawEllipse(pt, sz, sz)

    def _draw_marker(self, painter: QPainter, shape: int, pt: QPointF, sz: float, color: QColor):
        """Vẽ điểm dữ liệu chuẩn 1:1 theo CurvePainter.java của JPAKMA."""
        if shape == 11:
            return
        self._prepare_marker_style(painter, shape, color)
        self._draw_marker_geom(painter, shape, pt, sz)

    def reset_graph(self):
        """Xóa sạch điểm dữ liệu các đường cong và khôi phục biên thang đo thiết kế (ClearGraphWidgetAction)."""
        for curve in self.curves:
            curve.clear()
        for i, scale in enumerate(self.scales):
            scale.reset_auto_bounds(self.model, f"{ATTR_SCALE_PREFIX}{i}")
        self._plot_layout_cache_key = None
        self._refresh_coord_frames()
        self.update()

    def clear_graph(self):
        """Bí danh cho reset_graph (tương thích PASCL script clearGraph)."""
        self.reset_graph()

    def _cached_fonts(self):
        """Khởi tạo và dùng lại QFont/QFontMetrics 8pt (tránh tạo mới 4 lần mỗi frame)."""
        cached = getattr(self, "_font_cache", None)
        if cached is None:
            font_axis = QFont("Segoe UI", 8)
            font_bold = QFont("Segoe UI", 8, QFont.Weight.Bold)
            fm_axis = QFontMetrics(font_axis)
            fm_bold = QFontMetrics(font_bold)
            cached = (font_axis, font_bold, fm_axis, fm_bold,
                      fm_axis.horizontalAdvance("-100.0") + 6, fm_axis.height())
            self._font_cache = cached
        return cached

    def _axis_text_metrics(self):
        """Cỡ chữ và kích thước một nhãn số trục theo chuẩn JPAKMA (cố định 8pt).

        Dùng chung cho paint và get_plot_rect để lề vùng vẽ luôn khớp đúng cỡ chữ.
        """
        _, _, _, _, num_w, num_h = self._cached_fonts()
        return 8, num_w, num_h

    def _legend_layout(
        self,
        r: QRectF,
        fm_bold: QFontMetrics,
    ) -> Tuple[float, List[Tuple[str, QColor, QPointF, QRectF]]]:
        """Tính bố cục dải Legend ở mép trên ngoài plot_rect (tự xuống dòng/elide, không tràn khung)."""
        if not self.curves or r.height() < 75.0 or r.width() < 60.0:
            return 0.0, []
        pad_x = 6.0
        left_x = r.left() + pad_x
        right_x = r.right() - pad_x
        row_h = float(fm_bold.height())
        row_gap = 2.0
        item_gap = 10.0
        swatch_w = 11.0
        max_rows = 2 if r.height() >= 165.0 else 1

        placed: List[Tuple[str, QColor, QPointF, QRectF]] = []
        row_idx = 0
        cur_x = left_x
        for c in self.curves:
            title = f"{c.name}: {c.term_y_func}" if c.term_y_func else c.name
            tw = float(fm_bold.horizontalAdvance(title))
            need_w = swatch_w + tw
            if cur_x > left_x and cur_x + need_w > right_x:
                if row_idx + 1 < max_rows:
                    row_idx += 1
                    cur_x = left_x
            rem_text_w = right_x - cur_x - swatch_w
            if rem_text_w < 14.0:
                break
            disp = (
                fm_bold.elidedText(title, Qt.TextElideMode.ElideRight, int(rem_text_w))
                if tw > rem_text_w
                else title
            )
            actual_w = swatch_w + float(fm_bold.horizontalAdvance(disp))
            y = r.top() + 3.0 + row_idx * (row_h + row_gap)
            rect = QRectF(cur_x, y, actual_w, row_h)
            placed.append((disp, QColor(c.line_color), QPointF(cur_x, y), rect))
            cur_x += actual_w + item_gap

        if not placed:
            return 0.0, []
        num_rows = row_idx + 1
        legend_h = 3.0 + num_rows * row_h + (num_rows - 1) * row_gap + 2.0
        return legend_h, placed

    @staticmethod
    def _effective_axis_step(
        scale: GraphScale,
        is_x: bool,
        span_px: float,
        fm: QFontMetrics,
    ) -> float:
        """Bước chia hiển thị thực tế (vạch chính + lưới mặc định + nhãn số).

        Tôn trọng đúng `x_step`/`y_step` đã cấu hình khi đủ chỗ hiển thị; nếu
        bước quá dày so với bề rộng đồ thị (vd nhập nhầm 0.01 trên trục 0..10)
        thì nâng lên bội số tròn nhỏ nhất của chính bước đó ({1, 2, 5} x 10^k)
        thay vì nhảy cóc lẻ (1.7, 3.4...) hoặc làm mất lưới tọa độ.
        """
        vmin, vmax = (scale.x_min, scale.x_max) if is_x else (scale.y_min, scale.y_max)
        span = vmax - vmin
        base_step = scale.label_step_x() if is_x else scale.label_step_y()
        if span <= 0.0 or span_px <= 1.0 or base_step <= 0.0:
            return base_step

        if is_x:
            samples = (vmin, vmax, (vmin + vmax) * 0.5, vmin + base_step)
            sample_w = max(fm.horizontalAdvance(scale.format_value(v, base_step)) for v in samples)
            min_px = max(24.0, float(sample_w) + 8.0)
        else:
            min_px = max(14.0, float(fm.height()) + 4.0)

        raw_px = base_step * span_px / span
        if raw_px >= min_px and (span / base_step) <= 200.0:
            return base_step

        need_mult = max(min_px / max(raw_px, 1e-18), (span / base_step) / 200.0)
        if not math.isfinite(need_mult) or need_mult <= 1.0:
            return base_step
        exp = math.floor(math.log10(need_mult))
        base10 = 10.0 ** exp
        mant = need_mult / base10
        for m in (1.0, 2.0, 5.0, 10.0):
            if m >= mant - 1e-12:
                return base_step * (m * base10)
        return base_step * (10.0 * base10)

    @staticmethod
    def _select_tick_indices(
        coords: List[float],
        texts: List[str],
        fm: QFontMetrics,
        horizontal: bool,
        anchor_idx: int = -1,
    ) -> set[int]:
        """Chọn tập chỉ mục vạch chia có bước nhảy đều sao cho các số không đè nhau."""
        n = len(coords)
        if n <= 1:
            return set(range(n))
        diffs = [abs(coords[i + 1] - coords[i]) for i in range(n - 1) if abs(coords[i + 1] - coords[i]) > 1e-6]
        if not diffs:
            return {0}
        min_gap = min(diffs)
        req = (max(fm.horizontalAdvance(t) for t in texts) + 6.0) if horizontal else (fm.height() + 2.0)
        if min_gap >= req:
            return set(range(n))

        min_stride = max(2, int(-(-req // min_gap)))
        stride = min_stride
        # Ưu tiên bước chia là ước của (n-1) nếu chỉ nhỉnh tối đa +1 bước (tránh thưa quá mức)
        span_steps = n - 1
        for s in (min_stride, min_stride + 1):
            if s > 0 and span_steps % s == 0:
                stride = s
                break

        anchor = anchor_idx if 0 <= anchor_idx < n else 0
        return {i for i in range(n) if (i - anchor) % stride == 0}

    @staticmethod
    def _rect_collides(rect: QRectF, placed: List[QRectF]) -> bool:
        probe = rect.adjusted(-2.0, -1.0, 2.0, 1.0)
        for existing in placed:
            if probe.intersects(existing):
                return True
        return False

    @classmethod
    def _draw_label_no_overlap(
        cls,
        painter: QPainter,
        text: str,
        rect: QRectF,
        align: Qt.AlignmentFlag,
        text_pen: QPen,
        plot_rect: QRectF,
        placed: List[QRectF],
        clip_bounds: QRectF,
    ) -> bool:
        """Vẽ 1 nhãn chỉ khi nằm gọn trong khung và không đè lên nhãn đã vẽ."""
        if not text:
            return False
        clamped = QRectF(
            max(clip_bounds.left(), min(rect.left(), clip_bounds.right() - rect.width())),
            max(clip_bounds.top(), min(rect.top(), clip_bounds.bottom() - rect.height())),
            min(rect.width(), clip_bounds.width()),
            min(rect.height(), clip_bounds.height()),
        )
        if cls._rect_collides(clamped, placed):
            return False
        if clamped.intersects(plot_rect):
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(255, 255, 255, 205)))
            painter.drawRoundedRect(clamped.adjusted(-1.5, 0.0, 1.5, 0.0), 2.0, 2.0)
            painter.restore()
        painter.setPen(text_pen)
        painter.drawText(clamped, align, text)
        placed.append(clamped)
        return True

    @classmethod
    def _draw_first_free_label(
        cls,
        painter: QPainter,
        text: str,
        candidates: List[QRectF],
        align: Qt.AlignmentFlag,
        text_pen: QPen,
        plot_rect: QRectF,
        placed: List[QRectF],
        clip_bounds: QRectF,
    ) -> bool:
        """Thử lần lượt các vị trí ứng viên cho tên trục; vẽ ở vị trí đầu tiên không đè chữ."""
        for cand in candidates:
            if cls._draw_label_no_overlap(
                painter, text, cand, align, text_pen, plot_rect, placed, clip_bounds
            ):
                return True
        return False

    def _get_plot_layout(self, r: QRectF):
        """Tính (có cache) bộ ba ``(plot_rect, legend_h, legend_items)`` cho khung ``r``."""
        scales_key = (
            len(self.scales),
            tuple(
                (
                    s.x_min, s.x_max, s.y_min, s.y_max,
                    s.label_step_x(), s.label_step_y(),
                    s.show_margins, s.pos_x_axis, s.pos_y_axis,
                    s.schrift_x, s.schrift_y, s.label_x, s.label_y,
                    getattr(s, "number_format", None),
                )
                for s in self.scales[:2]
            ),
        )
        curves_key = tuple((c.name, c.term_y_func, c.line_color) for c in self.curves)
        key = (r.left(), r.top(), r.width(), r.height(), scales_key, curves_key)
        if getattr(self, "_plot_layout_cache_key", None) == key and getattr(self, "_plot_layout_cache", None) is not None:
            return self._plot_layout_cache

        _, _, fm, fm_bold, num_w, num_h = self._cached_fonts()
        legend_h, legend_items = self._legend_layout(r, fm_bold)

        pad_l, pad_t, pad_r, pad_b = 36.0, 16.0, 16.0, 26.0
        if self.scales:
            primary = self.scales[0]
            y_step = primary.label_step_y()
            y_vals = list(primary.label_values_y())
            if primary.show_margins:
                y_vals.extend([primary.y_min, primary.y_max])
            actual_y_w = max([fm.horizontalAdvance(primary.format_value(v, y_step)) for v in y_vals] + [0]) + 10.0
            eff_y_w = max(num_w, float(actual_y_w))
            pad_l, pad_t, pad_r, pad_b = primary.axis_padding(eff_y_w, num_h)

            # Chừa thêm nửa bề rộng số đầu/cuối trục X để không bị cắt mép trái/phải
            x_step = primary.label_step_x()
            x_vals = list(primary.label_values_x())
            if primary.show_margins:
                x_vals.extend([primary.x_min, primary.x_max])
            if x_vals:
                first_x_w = fm.horizontalAdvance(primary.format_value(min(x_vals), x_step))
                last_x_w = fm.horizontalAdvance(primary.format_value(max(x_vals), x_step))
                pad_l = max(pad_l, first_x_w / 2.0 + 4.0)
                pad_r = max(pad_r, last_x_w / 2.0 + 4.0)

            # Thang đo phụ trên cạnh phải
            if len(self.scales) > 1:
                sec = self.scales[1]
                sec_step = sec.label_step_y()
                sec_vals = list(sec.label_values_y())
                sec_w = max([fm.horizontalAdvance(sec.format_value(v, sec_step)) for v in sec_vals] + [0]) + 10.0
                if sec.label_y:
                    sec_w = max(sec_w, fm_bold.horizontalAdvance(sec.label_y) + 8.0)
                pad_r = max(pad_r, max(num_w, float(sec_w)))

            # Lề phải cho đầu mút label_x khi đặt ngoài plot_rect (nhãn ngắn/vừa như 'x', 't (s)')
            if primary.label_x and len(self.scales) <= 1 and primary.schrift_y != SCHRIFT_Y_RIGHT:
                lw_x = fm_bold.horizontalAdvance(primary.label_x) + 2.0
                if lw_x <= 48.0:
                    pad_r = max(pad_r, lw_x + 10.0)

            # Lề trên: nhường chỗ cho dải Legend + tên trục Y (hoặc hàng số trục X ở trên)
            x_at_top = (
                primary.pos_x_axis == POS_X_AXIS_TOP
                or (primary.pos_x_axis == POS_X_AXIS_ORIGIN and primary.y_max <= 0.0)
            )
            has_top_y_title = bool(primary.label_y) or (len(self.scales) > 1 and bool(self.scales[1].label_y))
            if primary.schrift_x == SCHRIFT_X_TOP and x_at_top:
                pad_t = max(pad_t, legend_h + num_h + 8.0)
            elif has_top_y_title:
                pad_t = max(pad_t, legend_h + fm_bold.height() + 5.0)
            else:
                pad_t = max(pad_t, legend_h + num_h / 2.0 + 4.0)
        else:
            pad_t = max(pad_t, legend_h + 6.0)

        # Kẹp tổng lề an toàn khi widget bị thu nhỏ quá mức (vẫn giữ vùng plot >= 40%)
        min_plot_w = min(44.0, r.width() * 0.45)
        if pad_l + pad_r > r.width() - min_plot_w and (pad_l + pad_r) > 0:
            scale_x = max(0.0, (r.width() - min_plot_w) / (pad_l + pad_r))
            pad_l *= scale_x
            pad_r *= scale_x
        min_plot_h = min(44.0, r.height() * 0.45)
        if pad_t + pad_b > r.height() - min_plot_h and (pad_t + pad_b) > 0:
            scale_y = max(0.0, (r.height() - min_plot_h) / (pad_t + pad_b))
            pad_t *= scale_y
            pad_b *= scale_y

        plot_rect = QRectF(
            r.left() + pad_l,
            r.top() + pad_t,
            max(20.0, r.width() - pad_l - pad_r),
            max(20.0, r.height() - pad_t - pad_b),
        )
        result = (plot_rect, legend_h, legend_items)
        self._plot_layout_cache_key = key
        self._plot_layout_cache = result
        self._refresh_coord_frames(plot_rect)
        return result

    def get_plot_rect(self) -> QRectF:
        """Vùng vẽ đồ thị bên trong (Plot Viewport trừ đi dải Legend, tên trục và số trục).

        Lề tự đo theo bề rộng thực tế của nhãn số, dải Legend ở trên, tên trục X/Y
        và thang phụ bên phải -> không cắt chữ, không đè nhau khi đổi kích thước/thang đo.
        """
        return QRectF(self._get_plot_layout(self.rect())[0])

    def _refresh_coord_frames(self, plot_rect: Optional[QRectF] = None) -> Tuple[CoordFrame, ...]:
        """Cập nhật tuple CoordFrame bất biến cho mọi thang đo (an toàn khi đọc từ ScriptThread)."""
        if not hasattr(self, "scales"):
            return ()
        if plot_rect is None:
            r = self.rect()
            if r.width() <= 0 or r.height() <= 0:
                return getattr(self, "_cached_coord_frames", ())
            plot_rect = self._get_plot_layout(r)[0]
        tl = self.mapToScene(plot_rect.topLeft())
        tr_pt = self.mapToScene(plot_rect.topRight())
        bl = self.mapToScene(plot_rect.bottomLeft())
        pw = tr_pt.x() - tl.x()
        ph = bl.y() - tl.y()
        if abs(pw) <= 1e-12:
            pw = plot_rect.width()
        if abs(ph) <= 1e-12:
            ph = plot_rect.height()
        p_left = tl.x()
        p_bottom = bl.y()
        w_name = str(getattr(self, "name", "") or "")
        frames = []
        for idx, s in enumerate(self.scales):
            dx = s.x_max - s.x_min
            dy = s.y_max - s.y_min
            if abs(dx) <= 1e-12:
                dx = 1.0
            if abs(dy) <= 1e-12:
                dy = 1.0
            sx = pw / dx
            sy = -ph / dy
            ox = p_left - s.x_min * sx
            oy = p_bottom - s.y_min * sy
            frames.append(CoordFrame(
                ox=ox, oy=oy, sx=sx, sy=sy,
                label=format_coordsys_label(w_name, idx, is_graph=True),
                is_screen=False,
            ))
        result = tuple(frames)
        self._cached_coord_frames = result
        return result

    def setRect(self, r: QRectF, update_pivot: bool = False):
        super().setRect(r, update_pivot=update_pivot)
        if getattr(self, "scales", None) is not None and hasattr(self, "_plot_layout_cache_key"):
            self._plot_layout_cache_key = None
            if self.scales:
                self._refresh_coord_frames()

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        res = super().itemChange(change, value)
        if change in (
            QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged,
            QGraphicsItem.GraphicsItemChange.ItemTransformHasChanged,
            QGraphicsItem.GraphicsItemChange.ItemSceneHasChanged,
        ):
            cached_layout = getattr(self, "_plot_layout_cache", None)
            if cached_layout is not None:
                self._refresh_coord_frames(cached_layout[0])
            elif getattr(self, "scales", None):
                self._refresh_coord_frames()
        return res

    def coord_frame(self, scale_idx: int = 0) -> CoordFrame:
        """Trả về CoordFrame của thang đo `scale_idx` (mặc định 0 nếu không hợp lệ)."""
        frames = self._refresh_coord_frames()
        if not frames:
            origin = self.mapToScene(QPointF(0.0, 0.0))
            return CoordFrame(ox=origin.x(), oy=origin.y(), sx=1.0, sy=1.0)
        idx = int(scale_idx) if scale_idx is not None else 0
        if 0 <= idx < len(frames):
            return frames[idx]
        return frames[0]

    def to_screen(self, px: float, py: float = None, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi tọa độ toán học (px, py) trên đồ thị sang tọa độ Canvas (hỗ trợ QPointF)."""
        if isinstance(px, QPointF):
            py = px.y()
            px = px.x()
        elif py is None:
            py = 0.0
        return self.coord_frame(scale_idx).to_scene(px, py)

    def to_world(self, sx: float, sy: float = None, scale_idx: int = 0) -> tuple[float, float]:
        """Ngược của `to_screen`: tọa độ Canvas -> tọa độ toán học trên thang đo `scale_idx`."""
        if isinstance(sx, QPointF):
            sy = sx.y()
            sx = sx.x()
        elif sy is None:
            sy = 0.0
        return self.coord_frame(scale_idx).from_scene(sx, sy)

    def from_screen(self, sx: float, sy: float = None, scale_idx: int = 0) -> tuple[float, float]:
        """Bí danh của `to_world`."""
        return self.to_world(sx, sy, scale_idx)

    def delta_to_screen(self, dx: float, dy: float, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi vector độ dời có dấu (dx, dy) sang Scene."""
        return self.coord_frame(scale_idx).delta_to_scene(dx, dy)

    def delta_from_screen(self, dsx: float, dsy: float, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi vector độ dời có dấu (dsx, dsy) từ Scene sang thang đo."""
        return self.coord_frame(scale_idx).delta_from_scene(dsx, dsy)

    def size_to_screen(self, w: float, h: float, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi kích thước (luôn không âm) sang Scene."""
        return self.coord_frame(scale_idx).size_to_scene(w, h)

    def size_from_screen(self, sw: float, sh: float, scale_idx: int = 0) -> tuple[float, float]:
        """Chuyển đổi kích thước (luôn không âm) từ Scene sang thang đo."""
        return self.coord_frame(scale_idx).size_from_scene(sw, sh)

    def create_scale(self):
        """Them thang do moi cho do thi nay (guong GraphCreateScaleAction.java)."""
        return self.add_scale()

    def create_curve_interactive(self):
        """Hoi so thang do roi them duong cong (guong GraphCreateCurveAction.java)."""
        from PyQt6.QtWidgets import QInputDialog
        from util.constants import ACTION_GRAPH_CREATE_CURVE
        from util.i18n import tr
        parent = None
        scene = self.scene()
        if scene and scene.views():
            parent = scene.views()[0]
        number, ok = QInputDialog.getInt(
            parent, tr("action.graph_create_curve", ACTION_GRAPH_CREATE_CURVE),
            tr("action.graph_curve_scale_prompt", "Scale number the curve shall belong to:"),
            1, 1, 999, 1)
        if not ok:
            return None
        scale_index = max(0, min(number - 1, max(0, len(self.scales) - 1)))
        return self.add_curve(attached_scale=scale_index)

    def get_context_menu(self):
        """Menu chuột phải GraphWidget: Reset + Create curve... + Create scale."""
        from util.constants import (
            MENU_RESET_GRAPH, MENU_CREATE_CURVE, MENU_CREATE_SCALE)
        from util.i18n import tr
        menu = super().get_context_menu()
        menu.addSeparator()
        act_reset = menu.addAction(tr("menu.reset", MENU_RESET_GRAPH))
        act_reset.triggered.connect(self.reset_graph)
        act_curve = menu.addAction(tr("menu.create_curve", MENU_CREATE_CURVE))
        act_curve.triggered.connect(self.create_curve_interactive)
        act_scale = menu.addAction(tr("menu.create_scale", MENU_CREATE_SCALE))
        act_scale.triggered.connect(self.create_scale)
        return menu
