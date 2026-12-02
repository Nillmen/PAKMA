"""
Ánh xạ 1:1 từ Plotter3DWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Widget đồ thị không gian 3 chiều hiển thị bề mặt hàm số vật lý z = f(x, y) và hệ trục tọa độ 3D.
Tích hợp Engine3D, Scale3D, Graph3D và Transform3D cho phép tương tác xoay góc nhìn chuột thời gian thực.
"""
from typing import Optional, List, Union, Any
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsSceneMouseEvent
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from model.widget_model import WidgetModel
from util.i18n import tr
from gui.widget.plotter3d.point3d import Point3D
from gui.widget.plotter3d.transform3d import Transform3D
from gui.widget.plotter3d.engine3d import Engine3D
from gui.widget.plotter3d.scale3d import Scale3D
from gui.widget.plotter3d.graph3d import Graph3D
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN,
    PLOTTER3D_PREFIX, PLOTTER3D_DEFAULT_WIDTH, PLOTTER3D_DEFAULT_HEIGHT,
    PLOTTER3D_MESH_SIZE, PLOTTER3D_DEFAULT_APERTURE, PLOTTER3D_DEFAULT_TICKS,
    PLOTTER3D_COLOR_BG, PLOTTER3D_COLOR_BORDER,
    PLOTTER3D_ORBIT_BTN_SIZE, PLOTTER3D_ORBIT_BTN_MARGIN,
    PLOTTER3D_ORBIT_BTN_RADIUS, PLOTTER3D_ORBIT_BTN_TEXT,
    PLOTTER3D_ORBIT_BTN_BG_ACTIVE, PLOTTER3D_ORBIT_BTN_TEXT_ACTIVE, PLOTTER3D_ORBIT_BTN_BORDER_ACTIVE,
    PLOTTER3D_ORBIT_BTN_BG_INACTIVE, PLOTTER3D_ORBIT_BTN_TEXT_INACTIVE, PLOTTER3D_ORBIT_BTN_BORDER_INACTIVE,
    ENGINE3D_FLAT_SHADING, ENGINE3D_WIREFRAME,
    ATTR_PLOT3D_NUM_X, ATTR_PLOT3D_NUM_Y, ATTR_PLOT3D_PTARRAY_PREFIX,
    ATTR_PLOT3D_DRAW_MODE, ATTR_CLASS, ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width as _border_width


class Plotter3DWidget(Widget):
    """
    Widget đồ thị 3D không gian (Ánh xạ từ Plotter3DWidget.java).
    Kế thừa Widget, quản lý hệ thống chiếu phối cảnh 3D với Scale3D và Graph3D.
    """
    PREFIX = PLOTTER3D_PREFIX

    def __init__(self, name: Union[WidgetModel, str, Any] = f"{PLOTTER3D_PREFIX}1",
                 parent=None,
                 width: float = PLOTTER3D_DEFAULT_WIDTH,
                 height: float = PLOTTER3D_DEFAULT_HEIGHT,
                 model: Optional[WidgetModel] = None,
                 aperture: float = PLOTTER3D_DEFAULT_APERTURE,
                 draw_mode: int = ENGINE3D_FLAT_SHADING,
                 light: Optional[Point3D] = None,
                 x_ticks: int = PLOTTER3D_DEFAULT_TICKS,
                 y_ticks: int = PLOTTER3D_DEFAULT_TICKS,
                 z_ticks: int = PLOTTER3D_DEFAULT_TICKS,
                 **kwargs):
        super().__init__(name=name, parent=parent, width=width, height=height, model=model)
        self.is_resizable = True
        self.supports_shear = True

        # Màu/viền khung mặc định khớp 100% giữa canvas và Preview ở tab Display (FarbSheet)
        self.fill_color = QColor(PLOTTER3D_COLOR_BG)
        self.border_color = QColor(PLOTTER3D_COLOR_BORDER)
        self.border_width = 1.0
        self.surface_color = QColor("#4F86C6")
        self.scale_color: Optional[QColor] = None

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if not self.model.contains(ATTR_COLOR):
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if not self.model.contains(ATTR_BORDER_COLOR):
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if not self.model.contains(ATTR_BORDER):
                self.model.put(ATTR_BORDER, 1)
            if ATTR_PLOT3D_NUM_X not in self.model.data:
                self.model.put(ATTR_PLOT3D_NUM_X, 10)
            if ATTR_PLOT3D_NUM_Y not in self.model.data:
                self.model.put(ATTR_PLOT3D_NUM_Y, 10)

        self._init_handles()

        self.aperture: float = aperture
        self.draw_mode: int = draw_mode
        self.light: Point3D = light if light is not None else Point3D(1.0, 0.0, 1.0)
        self.x_ticks: int = x_ticks
        self.y_ticks: int = y_ticks
        self.z_ticks: int = z_ticks

        # Khởi tạo ma trận quay không gian 3D (Khớp 1:1 dòng 56-57 Plotter3DWidget.java)
        self.world_transform: Transform3D = Transform3D()
        self.world_transform.rotate_z(35.0)
        self.world_transform.rotate_x(-35.0)

        # Khởi tạo Engine, Scale và Graph
        self.engine: Engine3D = Engine3D(self.aperture, self.light)
        self.scale: Scale3D = Scale3D(self.engine, self.x_ticks, self.y_ticks, self.z_ticks)

        # Mảng dữ liệu 2D z = f(x, y)
        self.data_matrix: Optional[List[List[float]]] = None
        self.graph: Graph3D = Graph3D(self.engine, self.draw_mode, None)

        # Trạng thái xoay tương tác chuột
        self._is_rotating_3d: bool = False
        self._last_mouse_pos: Optional[QPointF] = None
        self._orbit_mode: bool = False

        self.setToolTip(tr(
            "ui.plotter3d_tip",
            "3D Graph:\n"
            "• Drag with the left mouse button to move the widget on the canvas\n"
            "• Drag with the right button (or Alt+left) to rotate the view in 3D\n"
            "• Click the '3D' button at the top right to toggle left-drag rotation"
        ))

        self.sync_from_model()

    def update_from_model(self):
        """Cập nhật kích thước, vị trí và nạp dữ liệu ma trận từ WidgetModel."""
        super().update_from_model()
        self.sync_from_model()

    def sync_from_model(self):
        """
        Nạp cấu hình 3D (drawmode, aperture, light, zformula hoặc ptarrayx{x}y{y}) từ model.
        """
        if not hasattr(self, "model") or not self.model:
            return

        # 0. Đồng bộ màu khung (Display), màu bề mặt 3D (surfacecolor) và màu lưới trục 3D (scalecolor)
        c = get_color(self.model, ATTR_COLOR, None) or get_color(self.model, "bgcolor", None)
        if c:
            self.fill_color = QColor(c)
        bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
              or get_color(self.model, "bordercolor", None))
        if bc:
            self.border_color = QColor(bc)
        self.border_width = _border_width(self.model, 1.0)

        sc = get_color(self.model, "surfacecolor", None)
        self.surface_color = QColor(sc) if sc else QColor("#4F86C6")
        self.engine.set_surface_color(self.surface_color)

        grid_c = get_color(self.model, "scalecolor", None)
        self.scale_color = QColor(grid_c) if grid_c else None

        # 1. Chế độ vẽ, khẩu độ phối cảnh và vector nguồn sáng
        new_mode = self.model.get_int(ATTR_PLOT3D_DRAW_MODE, self.draw_mode)
        if new_mode != self.draw_mode:
            self.draw_mode = new_mode
            self.graph.draw_mode = new_mode
            self.graph._generate_polygons()

        ap = self.model.get_double("aperture", self.aperture)
        if ap >= 100.0:
            self.aperture = ap
            self.engine.aperture = ap

        if self.model.contains("lightx") or self.model.contains("lighty") or self.model.contains("lightz"):
            lx = self.model.get_double("lightx", 1.0)
            ly = self.model.get_double("lighty", 0.0)
            lz = self.model.get_double("lightz", 1.0)
            if abs(lx) > 1e-9 or abs(ly) > 1e-9 or abs(lz) > 1e-9:
                self.light = Point3D(lx, ly, lz)
                self.light.norm()
                self.engine.light = self.light.clone()

        # 2. Lưới điểm: ưu tiên công thức z = f(x, y) nếu có, nếu không đọc ptarray
        zformula = (self.model.get_string("zformula", "") or "").strip()
        if zformula:
            self._eval_surface_formula(zformula, {"t": 0.0})
        else:
            num_x = self.model.get_int(ATTR_PLOT3D_NUM_X, 0)
            num_y = self.model.get_int(ATTR_PLOT3D_NUM_Y, 0)

            if num_x > 1 and num_y > 1:
                matrix = []
                for x in range(num_x):
                    row = []
                    for y in range(num_y):
                        # Thử định dạng ptarrayx{x}y{y} hoặc ptarray{x}y{y}
                        key = f"{ATTR_PLOT3D_PTARRAY_PREFIX}x{x}y{y}"
                        if not self.model.contains(key):
                            key = f"{ATTR_PLOT3D_PTARRAY_PREFIX}{x}y{y}"
                        val = self.model.get_double(key, 0.0)
                        row.append(val)
                    matrix.append(row)

                self.data_matrix = matrix
                self.graph.update_data(matrix)

        self.update()

    def _eval_surface_formula(self, expr: str, base_ctx: dict) -> bool:
        """Tính ma trận bề mặt z = f(x, y) từ biểu thức công thức."""
        import math
        from util.math_util import eval_math_term

        num_x = max(2, min(60, self.model.get_int(ATTR_PLOT3D_NUM_X, 10)))
        num_y = max(2, min(60, self.model.get_int(ATTR_PLOT3D_NUM_Y, 10)))
        xmin = self.model.get_double("xmin", -3.14)
        xmax = self.model.get_double("xmax", 3.14)
        ymin = self.model.get_double("ymin", -3.14)
        ymax = self.model.get_double("ymax", 3.14)
        if xmax <= xmin:
            xmax = xmin + 1.0
        if ymax <= ymin:
            ymax = ymin + 1.0

        dx = (xmax - xmin) / float(num_x - 1)
        dy = (ymax - ymin) / float(num_y - 1)
        ctx = dict(base_ctx)
        matrix = []
        for ix in range(num_x):
            row = []
            ctx["x"] = xmin + ix * dx
            for iy in range(num_y):
                ctx["y"] = ymin + iy * dy
                val = eval_math_term(expr, ctx)
                try:
                    fv = float(val) if val is not None else 0.0
                    if not math.isfinite(fv):
                        fv = 0.0
                except (TypeError, ValueError):
                    fv = 0.0
                row.append(fv)
            matrix.append(row)
        self.data_matrix = matrix
        self.graph.update_data(matrix)
        return True

    def apply_simulation_step(self, t: float, variables: Optional[dict] = None,
                              *, skip_graph: bool = False):
        super().apply_simulation_step(t, variables, skip_graph=skip_graph)
        if hasattr(self, "model") and self.model:
            zformula = (self.model.get_string("zformula", "") or "").strip()
            if zformula:
                ctx = dict(variables) if variables else {}
                ctx["t"] = t
                if self._eval_surface_formula(zformula, ctx):
                    self.update()

    def set_data_matrix(self, matrix: List[List[float]]):
        """Gán ma trận dữ liệu 3D và lưu lại vào model."""
        self.data_matrix = matrix
        if matrix and len(matrix) > 0 and len(matrix[0]) > 0:
            num_x = len(matrix)
            num_y = len(matrix[0])
            self.model.put(ATTR_PLOT3D_NUM_X, num_x)
            self.model.put(ATTR_PLOT3D_NUM_Y, num_y)
            for x in range(num_x):
                for y in range(num_y):
                    self.model.put(f"{ATTR_PLOT3D_PTARRAY_PREFIX}x{x}y{y}", float(matrix[x][y]))
            self.graph.update_data(matrix)
        self.update()

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính 3D thực thụ cho Plotter3DWidget (Plotter3DSheet, OrtSheet, FarbSheet, CoordinateSystemSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.plotter3d_sheet import Plotter3DSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(Plotter3DSheet(pd), PropertyDialog.FRONT)
        return pd

    def boundingRect(self) -> QRectF:
        """
        Khung bao quanh chuẩn xác bao gồm cả lề cho 8 điểm neo co giãn.
        Tất cả nội dung 3D được cắt gọn (clip) bên trong self._rect nên hoàn toàn không tràn lề.
        """
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def react_on_mouse(self, delta_x: float, delta_y: float):
        """
        Cập nhật góc quay theo tỉ lệ vi sai chuột (Ánh xạ 1:1 từ reactOnMouse trong Plotter3DWidget.java).
        """
        r = self.rect()
        w = max(40.0, r.width())
        h = max(40.0, r.height())
        mouse_x_factor = 180.0 / w
        mouse_y_factor = 180.0 / h

        # Áp dụng vi sai quay theo trục X và Z (khớp lines 237-238 Plotter3DWidget.java)
        self.world_transform.rotate_x(-delta_y * mouse_y_factor)
        self.world_transform.rotate_z(-delta_x * mouse_x_factor)
        self.update()

    def get_orbit_button_rect(self) -> QRectF:
        """Khu vực nút Orbit Mode Toggle ở góc trên bên phải."""
        r = self.rect()
        return QRectF(r.right() - PLOTTER3D_ORBIT_BTN_SIZE - PLOTTER3D_ORBIT_BTN_MARGIN,
                      r.top() + PLOTTER3D_ORBIT_BTN_MARGIN,
                      PLOTTER3D_ORBIT_BTN_SIZE,
                      PLOTTER3D_ORBIT_BTN_SIZE)

    def mousePressEvent(self, event: QGraphicsSceneMouseEvent):
        """
        Xử lý sự kiện nhấn chuột:
        1. Nhấp vào nút '3D' ở góc trên-phải: Bật/Tắt chế độ Orbit xoay 3D trực tiếp.
        2. Kéo chuột phải (Right Button) HOẶC giữ Alt/Ctrl/Shift + Chuột trái: Xoay không gian 3D.
        3. Nếu đang bật Orbit Mode: Chuột trái xoay 3D.
        4. Mặc định: Chuột trái chọn và kéo thả di chuyển vị trí widget trên Canvas (Drag Move).
        """
        btn = event.button()
        pos = event.pos()

        # 1. Nhấp vào nút Orbit Toggle
        if btn == Qt.MouseButton.LeftButton and self.get_orbit_button_rect().contains(pos):
            self._orbit_mode = not getattr(self, "_orbit_mode", False)
            if self._orbit_mode:
                self.setCursor(Qt.CursorShape.OpenHandCursor)
            else:
                self.unsetCursor()
            self.update()
            event.accept()
            return

        # 2. Xác định xem có xoay 3D hay không
        modifiers = event.modifiers()
        is_modifier = bool(modifiers & (Qt.KeyboardModifier.ControlModifier | 
                                        Qt.KeyboardModifier.AltModifier | 
                                        Qt.KeyboardModifier.ShiftModifier))

        should_rotate = (btn == Qt.MouseButton.RightButton) or \
                        (is_modifier and btn == Qt.MouseButton.LeftButton) or \
                        (getattr(self, "_orbit_mode", False) and btn == Qt.MouseButton.LeftButton)

        if should_rotate:
            self._is_rotating_3d = True
            self._last_mouse_pos = event.pos()
            if getattr(self, "_orbit_mode", False):
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QGraphicsSceneMouseEvent):
        """Kéo rê chuột để xoay không gian 3D mượt mà khi đang ở chế độ xoay."""
        if self._is_rotating_3d and self._last_mouse_pos is not None:
            delta = event.pos() - self._last_mouse_pos
            self.react_on_mouse(delta.x(), delta.y())
            self._last_mouse_pos = event.pos()
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QGraphicsSceneMouseEvent):
        """Kết thúc thao tác xoay 3D hoặc kéo thả di chuyển."""
        if self._is_rotating_3d:
            self._is_rotating_3d = False
            self._last_mouse_pos = None
            if getattr(self, "_orbit_mode", False):
                self.setCursor(Qt.CursorShape.OpenHandCursor)
            else:
                self.unsetCursor()
            event.accept()
            return

        super().mouseReleaseEvent(event)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """
        Vẽ toàn bộ không gian 3D (Ánh xạ 1:1 từ paintComponent trong Plotter3DWidget.java).
        Sử dụng setClipRect để đảm bảo 100% không để lại bất kỳ vệt bẩn hay bóng mờ nào.
        """
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Nền & viền widget (ưu tiên màu từ Display / màu động; fallback bgcolor cũ nếu có)
        bg_col = (
            self.color
            or get_color(self.model, "bgcolor", None)
            or QColor(self.fill_color)
        )
        painter.setBrush(QBrush(bg_col))
        b_col = (
            get_color(self.model, ATTR_BORDER_COLOR, None)
            or get_color(self.model, "bordercolor", None)
            or QColor(self.border_color)
        )
        b_w = _border_width(self.model, 1.0)
        if b_w > 0:
            pen = QPen(b_col, b_w)
            dashes = self.model.get_string(ATTR_DASHES, "") or ""
            if dashes:
                pat = parse_dash_pattern(dashes)
                if pat:
                    pen.setDashPattern(pat)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRect(r)

        # 2. Khung viền chọn khi đối tượng được chọn trên Canvas
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r)

        # 3. CHẶN TRÀN BIÊN (Clip to rect): Đảm bảo tuyệt đối không có pixel nào vẽ ra ngoài bounds
        painter.setClipRect(r)

        # 4. Tịnh tiến về tâm widget (Khớp dòng 197 Plotter3DWidget.java: translate(width/2, height/2))
        painter.translate(r.center())

        # 5. Phóng tỉ lệ vừa vặn với kích thước (Khớp dòng 199-201 Plotter3DWidget.java)
        mindim = min(max(20.0, r.width()), max(20.0, r.height()))
        proj_factor = (self.aperture * PLOTTER3D_MESH_SIZE) / (self.aperture + PLOTTER3D_MESH_SIZE)
        scl = 0.5 * (mindim / proj_factor)
        painter.scale(scl, scl)

        # 6. Đẩy đối tượng ra xa vào trường nhìn (Khớp dòng 204 Plotter3DWidget.java: translate(0, MESH_SIZE, 0))
        self.world_transform.translate(0.0, PLOTTER3D_MESH_SIZE, 0.0)

        # 7. Vẽ hệ tọa độ 3D trước (tự tương phản nền sáng/tối nếu người dùng không chọn màu lưới riêng)
        luma = 0.299 * bg_col.red() + 0.587 * bg_col.green() + 0.114 * bg_col.blue()
        if self.scale_color is not None and self.scale_color.isValid():
            grid_col = self.scale_color
        else:
            grid_col = QColor(203, 213, 225, 165) if luma < 128.0 else QColor(148, 163, 184, 185)
        self.scale.transform(self.world_transform)
        self.scale.draw(painter, color=grid_col)

        # 8. Vẽ bề mặt đồ thị 3D với Flat Shading / HLR / Wireframe theo màu bề mặt đã chọn
        self.engine.hlr_fill_color = QColor(bg_col)
        self.graph.transform(self.world_transform)
        self.graph.draw(painter)

        # 9. Hoàn tác tịnh tiến trục Y (Khớp dòng 215 Plotter3DWidget.java: translate(0, -MESH_SIZE, 0))
        self.world_transform.translate(0.0, -PLOTTER3D_MESH_SIZE, 0.0)

        painter.restore()

        # 10. Vẽ nút Orbit Toggle (3D) ở góc trên bên phải (vẽ trong hệ tọa độ phẳng 2D của Widget)
        btn_rect = self.get_orbit_button_rect()
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        is_orbit = getattr(self, "_orbit_mode", False)

        if is_orbit:
            btn_bg = QColor(PLOTTER3D_ORBIT_BTN_BG_ACTIVE)
            text_col = QColor(PLOTTER3D_ORBIT_BTN_TEXT_ACTIVE)
            border_col = QColor(PLOTTER3D_ORBIT_BTN_BORDER_ACTIVE)
        else:
            btn_bg = QColor(PLOTTER3D_ORBIT_BTN_BG_INACTIVE)
            text_col = QColor(PLOTTER3D_ORBIT_BTN_TEXT_INACTIVE)
            border_col = QColor(PLOTTER3D_ORBIT_BTN_BORDER_INACTIVE)

        painter.setBrush(QBrush(btn_bg))
        painter.setPen(QPen(border_col, 1.0))
        painter.drawRoundedRect(btn_rect, PLOTTER3D_ORBIT_BTN_RADIUS, PLOTTER3D_ORBIT_BTN_RADIUS)

        font = painter.font()
        font.setPointSize(8)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(text_col))
        painter.drawText(btn_rect, Qt.AlignmentFlag.AlignCenter, PLOTTER3D_ORBIT_BTN_TEXT)
        painter.restore()
