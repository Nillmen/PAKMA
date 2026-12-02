"""
Ánh xạ từ GraphWidget.java, GraphCurve.java & GraphScale.java trong de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.
Đồ thị 2D thời gian thực hiển thị dữ liệu mô phỏng vật lý và tín hiệu từ cảm biến phần cứng (graph.gif).
Hỗ trợ đa thang đo (Multi-Scale), đa đường cong (Multi-Curve), lưới tọa độ thích ứng và gán biến thời gian thực.
"""
from typing import Optional, List, Dict, Any, Tuple
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QFontMetrics, QPainterPath, QPolygonF

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from gui.widget.graphwidget.graph_scale import GraphScale
from gui.widget.graphwidget.graph_curve import GraphCurve
from util.scale_ticks import tick_values
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL,
    GRAPH_PREFIX, GRAPH_DEFAULT_WIDTH, GRAPH_DEFAULT_HEIGHT,
    GRAPH_COLOR_BG, GRAPH_COLOR_BORDER, GRAPH_COLOR_GRID, GRAPH_COLOR_AXIS,
    GRAPH_COLOR_TEXT, GRAPH_COLOR_CURVE_DEFAULT,
    SCHRIFT_X_TOP, SCHRIFT_Y_RIGHT,
    POS_X_AXIS_ORIGIN, POS_Y_AXIS_ORIGIN,
    ATTR_NUM_SCALES, ATTR_NUM_CURVES, ATTR_SCALE_PREFIX, ATTR_CURVE_PREFIX,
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
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.supports_shear = True
        self.fill_color = QColor(GRAPH_COLOR_BG)
        self.border_color = QColor(GRAPH_COLOR_BORDER)
        self._init_handles()
        self.color = get_color(self.model, "color", QColor(GRAPH_COLOR_BG))

        self.scales: List[GraphScale] = []
        self.curves: List[GraphCurve] = []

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

    def sync_from_model(self, preserve_runtime_data: bool = False):
        """Nạp danh sách scales và curves từ WidgetModel.

        Don thoi ap opacity tu ATTR_ALPHA de do thi hien dung do mo ngay khi
        constructor chay (nap .pap) - khong can phai mo PropertyDialog + OK.

        preserve_runtime_data=True: giu lai DU LIEU DIEM da ve (runtime) va bien
        tu dong cua thang do. Dung khi dong bo lai CAU HINH tu model (sau
        PropertyDialog OK, hoac khi engine phuc hoi trang thai thiet ke luc
        STOP/chay xong) - neu xoa points thi ket qua cuoi cung cua do thi bien
        mat, trai voi thong le PAKMA "giu ket qua sau khi chay".
        """
        saved_points = [list(c.points) for c in self.curves] if preserve_runtime_data else []
        saved_auto_bounds = []
        if preserve_runtime_data:
            for s in self.scales:
                saved_auto_bounds.append((
                    bool(getattr(s, "_auto_bounds_initialized", False)),
                    s.x_min, s.x_max, s.y_min, s.y_max,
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
            for i, scale in enumerate(self.scales):
                if i >= len(saved_auto_bounds) or not scale.auto_scale:
                    continue
                init, x0, x1, y0, y1 = saved_auto_bounds[i]
                if not init:
                    continue
                scale._auto_bounds_initialized = True
                scale.x_min, scale.x_max = x0, x1
                scale.y_min, scale.y_max = y0, y1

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

    def add_point(self, curve_idx: int, x: float, y: float):
        """Thêm điểm dữ liệu vào đường cong chỉ định."""
        if 0 <= curve_idx < len(self.curves):
            curve = self.curves[curve_idx]
            curve.add_point(x, y)
            scale = self.get_scale(curve.attached_scale)
            if scale and getattr(scale, "auto_scale", False):
                scale.update_auto_bounds(x, y)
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
        from util.constants import RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ đồ thị khoa học 2D sắc nét, tự động thích ứng với kích thước thay đổi."""
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Khung nền và viền đồ thị (tôn trọng màu, độ dày viền và nét đứt từ tab Display)
        from util.constants import ATTR_BORDER_COLOR, ATTR_DASHES
        from util.dash_utils import parse_dash_pattern
        from util.shape_style import border_width
        bw = border_width(self.model, 0.0) if (hasattr(self, "model") and self.model) else 0.0
        bc = None
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
        if bc is None:
            bc = getattr(self, "border_color", None) or QColor(GRAPH_COLOR_BORDER)
        dashes_str = self.model.get_string(ATTR_DASHES, "") if (hasattr(self, "model") and self.model) else ""
        dash_pattern = parse_dash_pattern(dashes_str) if dashes_str else []

        if self.color:
            painter.setBrush(QBrush(self.color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRect(r)
        if bw > 0:
            border_pen = QPen(bc, bw)
            if dash_pattern:
                border_pen.setDashPattern(dash_pattern)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(border_pen)
            painter.drawRect(r)
        elif not self.color and self.is_design_mode and not self.isSelected():
            # Trong chế độ thiết kế: vẽ viền mờ 1px xám để người dùng thấy biên widget (JPAKMA line 482)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(GRAPH_COLOR_BORDER), 1.0, Qt.PenStyle.DotLine))
            painter.drawRect(r)

        # 2. Khung viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        # 3. Vùng vẽ đồ thị bên trong (Plot Viewport)
        plot_rect = self.get_plot_rect()

        # Nền trắng của vùng đồ thị
        painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
        painter.setPen(QPen(QColor(GRAPH_COLOR_BORDER), 1.0))
        painter.drawRect(plot_rect)

        # 4. Lấy thang đo chính (Primary Scale)
        primary_scale = self.scales[0] if self.scales else GraphScale()

        # 5. Vạch chia, lưới tọa độ và nhãn số (theo GraphScale.java: cỡ chữ cố định 8pt chuẩn JPAKMA)
        axis_fs = 8
        font_axis = QFont("Segoe UI", axis_fs)
        font_bold = QFont("Segoe UI", axis_fs, QFont.Weight.Bold)
        painter.setFont(font_axis)
        _fm = painter.fontMetrics()
        glw = _fm.horizontalAdvance("-100.0") + 6
        glh = _fm.height()

        # Trục X/Y có thể nằm trên/dưới/trái/phải hoặc tại gốc toạ độ;
        # số của trục có thể ở trên/dưới (X) và trái/phải (Y).
        x_axis_y = primary_scale.x_axis_screen_y(plot_rect)
        y_axis_x = primary_scale.y_axis_screen_x(plot_rect)
        labels_top = primary_scale.schrift_x == SCHRIFT_X_TOP
        labels_right = primary_scale.schrift_y == SCHRIFT_Y_RIGHT

        # Khi hai trục đều cắt tại gốc và 0 nằm trong dải, chỉ ghi "0" MỘT lần
        # ở góc gốc (tránh số 0 của trục X và trục Y đè nhau gần điểm origin).
        origin_at_zero = (
            primary_scale.pos_x_axis == POS_X_AXIS_ORIGIN
            and primary_scale.pos_y_axis == POS_Y_AXIS_ORIGIN
            and primary_scale.x_min <= 0.0 <= primary_scale.x_max
            and primary_scale.y_min <= 0.0 <= primary_scale.y_max
        )

        text_pen = QPen(QColor(primary_scale.text_color))
        tick_pen = QPen(QColor(primary_scale.axes_color), 1.0)

        # Kiểm tra gentle_grid (lưới mờ thanh mảnh)
        grid_col = QColor(primary_scale.grid_color)
        if primary_scale.gentle_grid:
            grid_col.setAlpha(80)
            grid_pen = QPen(grid_col, 0.8, Qt.PenStyle.DotLine)
        else:
            grid_pen = QPen(grid_col, 1.0, Qt.PenStyle.DotLine)

        # Bước ghi số theo JPAKMA (zeichneEinteilung): vạch đặt tại BỘI SỐ của
        # bước đếm từ 0, không chia đều theo hai đầu trục -> nhãn tròn số và
        # tuỳ chọn "Show marginal values" mới có tác dụng.
        dx_span = primary_scale.x_max - primary_scale.x_min
        dy_span = primary_scale.y_max - primary_scale.y_min
        step_x = primary_scale.label_step_x()
        step_y = primary_scale.label_step_y()

        # Bề rộng/bề cao một ô lưới (Grid width/height theo đơn vị giá trị);
        # để 0 thì chia đều theo bước số. Gentle grid chia mịn thêm 10 lần.
        grid_step_x = primary_scale.grid_step_x() or step_x
        grid_step_y = primary_scale.grid_step_y() or step_y
        if primary_scale.gentle_grid:
            grid_step_x /= 10.0
            grid_step_y /= 10.0

        # 5a. Lưới tọa độ (GraphScale.zeichneGitter: chỉ vẽ khi hai đường
        # lưới cách nhau tối thiểu 4 px, kể cả lưới mịn 'gentle')
        px_step_x = abs(grid_step_x) * plot_rect.width() / dx_span if dx_span else 0.0
        px_step_y = abs(grid_step_y) * plot_rect.height() / dy_span if dy_span else 0.0
        if primary_scale.show_grid:
            painter.setPen(grid_pen)
            if px_step_x >= 4.0:
                for vx in tick_values(primary_scale.x_min, primary_scale.x_max, grid_step_x):
                    sx = primary_scale.to_screen(vx, 0.0, plot_rect).x()
                    painter.drawLine(QPointF(sx, plot_rect.top()), QPointF(sx, plot_rect.bottom()))
            if px_step_y >= 4.0:
                for vy in tick_values(primary_scale.y_min, primary_scale.y_max, grid_step_y):
                    sy = primary_scale.to_screen(0.0, vy, plot_rect).y()
                    painter.drawLine(QPointF(plot_rect.left(), sy), QPointF(plot_rect.right(), sy))

        # 5b. Vạch chia và số trục X (trên hoặc dưới trục)
        x_label_y = (x_axis_y - 4 - glh) if labels_top else (x_axis_y + 4)
        x_tick_dir = -5.0 if labels_top else 5.0
        x_tick_sx = []
        for val_x in primary_scale.label_values_x():
            sx = plot_rect.left() + ((val_x - primary_scale.x_min) /
                                     (dx_span or 1.0) * plot_rect.width())
            x_tick_sx.append(sx)

            painter.setPen(tick_pen)
            painter.drawLine(QPointF(sx, x_axis_y), QPointF(sx, x_axis_y + x_tick_dir))

            if origin_at_zero and abs(val_x) < 1e-9:
                continue
            painter.setPen(text_pen)
            painter.drawText(QRectF(sx - glw / 2, x_label_y, glw, glh),
                             Qt.AlignmentFlag.AlignCenter,
                             primary_scale.format_value(val_x, step_x))

        # 5c. Vạch chia và số trục Y (trái hoặc phải trục)
        y_tick_dir = 5.0 if labels_right else -5.0
        y_label_x = (y_axis_x + 4) if labels_right else (y_axis_x - 4 - glw)
        y_tick_sy = []
        for val_y in primary_scale.label_values_y():
            sy = plot_rect.bottom() - ((val_y - primary_scale.y_min) /
                                       (dy_span or 1.0) * plot_rect.height())
            y_tick_sy.append(sy)

            painter.setPen(tick_pen)
            painter.drawLine(QPointF(y_axis_x, sy), QPointF(y_axis_x + y_tick_dir, sy))

            if origin_at_zero and abs(val_y) < 1e-9:
                continue
            painter.setPen(text_pen)
            painter.drawText(QRectF(y_label_x, sy - glh / 2, glw, glh),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                             primary_scale.format_value(val_y, step_y))

        # 5c2. Số "0" duy nhất tại góc gốc (hai trục cắt nhau trong dải giá trị).
        if origin_at_zero:
            painter.setPen(text_pen)
            z_w = _fm.horizontalAdvance("0")
            painter.drawText(QPointF(y_axis_x - z_w - 3, x_axis_y + glh - _fm.descent() - 1),
                             "0")

        # 5d. Vạch ở hai đầu mút trục: luôn có gạch, chỉ ghi số khi bật
        # "Show marginal values" và đầu mút chưa trùng một vạch chia (zeichneX/
        # YTeilstrich của GraphScale.java truyền cờ showMarginalValues).
        for sx, val_x in ((plot_rect.left(), primary_scale.x_min),
                          (plot_rect.right(), primary_scale.x_max)):
            painter.setPen(tick_pen)
            painter.drawLine(QPointF(sx, x_axis_y), QPointF(sx, x_axis_y + x_tick_dir))
            if primary_scale.show_margins and not any(abs(sx - t) < 8.0 for t in x_tick_sx):
                painter.setPen(text_pen)
                painter.drawText(QRectF(sx - glw / 2, x_label_y, glw, glh),
                                 Qt.AlignmentFlag.AlignCenter,
                                 primary_scale.format_value(val_x, step_x))
        for sy, val_y in ((plot_rect.bottom(), primary_scale.y_min),
                          (plot_rect.top(), primary_scale.y_max)):
            painter.setPen(tick_pen)
            painter.drawLine(QPointF(y_axis_x, sy), QPointF(y_axis_x + y_tick_dir, sy))
            if primary_scale.show_margins and not any(abs(sy - t) < 8.0 for t in y_tick_sy):
                painter.setPen(text_pen)
                painter.drawText(QRectF(y_label_x, sy - glh / 2, glw, glh),
                                 Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                                 primary_scale.format_value(val_y, step_y))

        # 6. Nhãn tên trục (label_x, label_y) đặt ở đầu mút ngoài của mỗi trục,
        #    lệch về phía KHÔNG có hàng số vạch chia và vẽ theo baseline (không
        #    khung chặn) nên không bị cắt khi phóng to, không đè lên số 0.
        painter.setFont(font_bold)
        fm_bold = painter.fontMetrics()
        painter.setPen(text_pen)

        if primary_scale.label_y:
            lw_y = fm_bold.horizontalAdvance(primary_scale.label_y)
            y_name_x = (y_axis_x - lw_y - 5) if labels_right else (y_axis_x + 5)
            y_name_y = plot_rect.top() + fm_bold.ascent() - 2
            painter.drawText(QPointF(y_name_x, y_name_y), primary_scale.label_y)

        if primary_scale.label_x:
            lw_x = fm_bold.horizontalAdvance(primary_scale.label_x)
            x_name_x = plot_rect.right() - lw_x - 2
            x_name_y = (x_axis_y + fm_bold.ascent() + 3) if labels_top else (x_axis_y - 6)
            painter.drawText(QPointF(x_name_x, x_name_y), primary_scale.label_x)

        # 7. Vẽ trục tọa độ chính (Axes) tại vị trí đã chọn
        axis_pen = QPen(QColor(primary_scale.axes_color), 1.2)
        painter.setPen(axis_pen)
        painter.drawLine(QPointF(plot_rect.left(), x_axis_y), QPointF(plot_rect.right(), x_axis_y))
        painter.drawLine(QPointF(y_axis_x, plot_rect.top()), QPointF(y_axis_x, plot_rect.bottom()))

        # 7a. Vẽ trục Y phụ (và trục X phụ nếu khác dải) cho các thang đo phụ scales[1:]
        if len(self.scales) > 1:
            painter.setFont(font_axis)
            for s_idx, sec_scale in enumerate(self.scales[1:], start=1):
                sec_dy = sec_scale.y_max - sec_scale.y_min
                if abs(sec_dy) <= 1e-12:
                    continue
                sec_step_y = sec_scale.label_step_y()
                sec_axis_x = plot_rect.right()
                sec_tick_pen = QPen(QColor(sec_scale.axes_color), 1.0)
                sec_text_pen = QPen(QColor(sec_scale.text_color))
                painter.setPen(QPen(QColor(sec_scale.axes_color), 1.2))
                painter.drawLine(QPointF(sec_axis_x, plot_rect.top()), QPointF(sec_axis_x, plot_rect.bottom()))
                for val_y in sec_scale.label_values_y():
                    sy = plot_rect.bottom() - ((val_y - sec_scale.y_min) / sec_dy * plot_rect.height())
                    painter.setPen(sec_tick_pen)
                    painter.drawLine(QPointF(sec_axis_x, sy), QPointF(sec_axis_x + 4.0, sy))
                    painter.setPen(sec_text_pen)
                    painter.drawText(
                        QRectF(sec_axis_x + 5.0, sy - glh / 2.0, glw, glh),
                        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                        sec_scale.format_value(val_y, sec_step_y),
                    )
                if sec_scale.label_y:
                    painter.setFont(font_bold)
                    painter.setPen(sec_text_pen)
                    painter.drawText(QPointF(sec_axis_x + 5.0, plot_rect.top() + fm_bold.ascent() - 2),
                                     sec_scale.label_y)
                    painter.setFont(font_axis)
                break  # Chỉ vẽ thang phụ thứ hai trên cạnh phải để tránh chồng chữ

        # 7. Vẽ các đường cong dữ liệu (Curves)
        # CHỈ vẽ khi có điểm dữ liệu THỰC (curve.points không rỗng). trước đây design-mode
        # preview vẽ sine wave minh họa → gây hiểu nhầm đồ thị "đã có sẵn 2 đường" sau khi nạp .pap.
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

            # Vẽ đoạn thẳng nối các điểm nếu lines_on được bật (hỗ trợ kiểu nét đứt curve.dashes)
            if curve.lines_on and len(pts) >= 2:
                painter.setBrush(Qt.BrushStyle.NoBrush)
                c_pen = QPen(c_color, curve.line_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
                c_dash = parse_dash_pattern(getattr(curve, "dashes", "") or "")
                if c_dash:
                    c_pen.setDashPattern(c_dash)
                painter.setPen(c_pen)
                curve_path = QPainterPath()
                curve_path.moveTo(scale.to_screen(pts[0][0], pts[0][1], plot_rect))
                for px, py in pts[1:]:
                    curve_path.lineTo(scale.to_screen(px, py, plot_rect))
                painter.drawPath(curve_path)

            # Vẽ các điểm dấu (Marker dots)
            d_color = QColor(curve.dot_color)
            sz = curve.dot_size

            for px, py in pts:
                s_pt = scale.to_screen(px, py, plot_rect)
                if plot_rect.contains(s_pt):
                    self._draw_marker(painter, curve.dot_shape, s_pt, sz, d_color)
        painter.restore()

        # 8. Legend tên đường cong ở góc trên-trái: vẽ theo baseline và giãn
        #    theo bề rộng đo thật của chữ -> không mất chữ, không chồng nhau.
        painter.setFont(font_bold)
        fm_legend = painter.fontMetrics()
        legend_x = plot_rect.left() + 6
        legend_y = plot_rect.top() + fm_legend.ascent() + 3
        for c in self.curves:
            painter.setPen(QPen(QColor(c.line_color)))
            fn_title = f"{c.name}: {c.term_y_func}" if c.term_y_func else c.name
            painter.drawText(QPointF(legend_x, legend_y), fn_title)
            legend_x += fm_legend.horizontalAdvance(fn_title) + 12

        painter.restore()

    def _draw_marker(self, painter: QPainter, shape: int, pt: QPointF, sz: float, color: QColor):
        """Vẽ điểm dữ liệu chuẩn 1:1 theo CurvePainter.java của JPAKMA."""
        px, py = pt.x(), pt.y()
        c = color if isinstance(color, QColor) else QColor(color)

        if shape == 0:  # SHAPE_CIRCLE_FILLED ("Filled circle")
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c.darker(120), 1.0))
            painter.drawEllipse(pt, sz, sz)
        elif shape == 1:  # SHAPE_CIRCLE_OUTLINED ("Circle")
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(c, 1.5))
            painter.drawEllipse(pt, sz, sz)
        elif shape == 2:  # SHAPE_SQUARE_FILLED ("Filled square")
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c.darker(120), 1.0))
            painter.drawRect(QRectF(px - sz, py - sz, sz * 2, sz * 2))
        elif shape == 3:  # SHAPE_SQUARE_OUTLINED ("Square")
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(c, 1.5))
            painter.drawRect(QRectF(px - sz, py - sz, sz * 2, sz * 2))
        elif shape == 4:  # SHAPE_TRIANGLE_FILLED ("Filled triangle")
            poly = QPolygonF([QPointF(px, py - sz), QPointF(px - sz, py + sz), QPointF(px + sz, py + sz)])
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c.darker(120), 1.0))
            painter.drawPolygon(poly)
        elif shape == 5:  # SHAPE_TRIANGLE_OUTLINED ("Triangle")
            poly = QPolygonF([QPointF(px, py - sz), QPointF(px - sz, py + sz), QPointF(px + sz, py + sz)])
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(c, 1.5))
            painter.drawPolygon(poly)
        elif shape == 6:  # SHAPE_X_CROSS ("X cross")
            painter.setPen(QPen(c, 1.5))
            painter.drawLine(QPointF(px - sz, py - sz), QPointF(px + sz, py + sz))
            painter.drawLine(QPointF(px - sz, py + sz), QPointF(px + sz, py - sz))
        elif shape == 7:  # SHAPE_PLUS_CROSS ("+ cross")
            painter.setPen(QPen(c, 1.5))
            painter.drawLine(QPointF(px - sz, py), QPointF(px + sz, py))
            painter.drawLine(QPointF(px, py - sz), QPointF(px, py + sz))
        elif shape == 8:  # SHAPE_RHOMBUS_FILLED ("Filled diamond")
            poly = QPolygonF([QPointF(px, py - sz), QPointF(px + sz, py), QPointF(px, py + sz), QPointF(px - sz, py)])
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c.darker(120), 1.0))
            painter.drawPolygon(poly)
        elif shape == 9:  # SHAPE_RHOMBUS_OUTLINED ("Diamond")
            poly = QPolygonF([QPointF(px, py - sz), QPointF(px + sz, py), QPointF(px, py + sz), QPointF(px - sz, py)])
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(c, 1.5))
            painter.drawPolygon(poly)
        elif shape == 10:  # SHAPE_DOT ("Dot")
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c, 1.0))
            painter.drawEllipse(pt, 1.5, 1.5)
        elif shape == 11:  # SHAPE_NO_DOT ("No dot")
            pass
        elif shape == 12:  # SHAPE_STAR ("Star")
            painter.setPen(QPen(c, 1.5))
            painter.drawLine(QPointF(px - sz, py), QPointF(px + sz, py))
            painter.drawLine(QPointF(px, py - sz), QPointF(px, py + sz))
            d = sz * 0.7071
            painter.drawLine(QPointF(px - d, py - d), QPointF(px + d, py + d))
            painter.drawLine(QPointF(px - d, py + d), QPointF(px + d, py - d))
        else:
            # Fallback
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c.darker(120), 1.0))
            painter.drawEllipse(pt, sz, sz)

    def reset_graph(self):
        """Xóa sạch các điểm dữ liệu của tất cả đường cong trên đồ thị (Ánh xạ ClearGraphWidgetAction.java)."""
        for curve in self.curves:
            curve.clear()
        for scale in self.scales:
            scale._auto_bounds_initialized = False
        self.update()

    def clear_graph(self):
        """Bí danh cho reset_graph (tương thích PASCL script clearGraph)."""
        self.reset_graph()

    def _axis_text_metrics(self):
        """Cỡ chữ và kích thước một nhãn số trục theo chuẩn JPAKMA (cố định 8pt).

        Dùng chung cho paint và get_plot_rect để lề vùng vẽ luôn khớp đúng cỡ chữ.
        """
        fs = 8
        fm = QFontMetrics(QFont("Segoe UI", fs))
        return fs, fm.horizontalAdvance("-100.0") + 6, fm.height()

    def get_plot_rect(self) -> QRectF:
        """Vùng vẽ đồ thị bên trong (Plot Viewport trừ đi lề số trục).

        Lề phụ thuộc chỗ đặt nhãn số (GraphScale.axis_padding) và mở rộng theo
        kích thước nhãn số thực tế, nên số trục không bị cắt khi phóng to.
        """
        r = self.rect()
        _, num_w, num_h = self._axis_text_metrics()
        pad_l, pad_t, pad_r, pad_b = 36.0, 16.0, 16.0, 26.0
        if self.scales:
            pad_l, pad_t, pad_r, pad_b = self.scales[0].axis_padding(num_w, num_h)
            if len(self.scales) > 1:
                pad_r = max(pad_r, num_w + 8.0)
        return QRectF(r.left() + pad_l, r.top() + pad_t,
                      max(20.0, r.width() - pad_l - pad_r),
                      max(20.0, r.height() - pad_t - pad_b))

    def to_screen(self, px: float, py: float = None, scale_idx: int = 0) -> tuple[float, float]:
        """
        Chuyển đổi tọa độ toán học (px, py) trên đồ thị sang tọa độ Canvas (Ánh xạ GraphWidgetTrans trong CoordinateTransform.java).
        Cho phép GraphWidget đóng vai trò là hệ quy chiếu coordsys cho các widget khác (ví dụ: transe5.pap).
        """
        from PyQt6.QtCore import QPointF
        if isinstance(px, QPointF):
            py = px.y()
            px = px.x()
        elif py is None:
            py = 0.0

        plot_rect = self.get_plot_rect()
        scale = self.get_scale(scale_idx)
        if not scale and self.scales:
            scale = self.scales[0]
        if not scale:
            return self.x() + float(px), self.y() + float(py)

        pt = scale.to_screen(float(px), float(py), plot_rect)
        return self.x() + pt.x(), self.y() + pt.y()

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
