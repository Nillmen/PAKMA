"""
Ánh xạ từ Plotter3DWidget.java, Engine3D.java & Scale3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Đồ thị 3D không gian hiển thị quỹ đạo 3 chiều và bề mặt mô phỏng vật lý (plotter3d.gif).
Hỗ trợ xoay góc nhìn 3D tương tác chuột thời gian thực (Mouse Drag Rotation),
vẽ mặt lưới 3D (Surface/Mesh) và quỹ đạo 3 chiều (3D Trajectory).
"""
import math
from typing import Optional, List, Tuple
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsSceneMouseEvent
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF, QPainterPath

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    PLOTTER3D_PREFIX, PLOTTER3D_DEFAULT_WIDTH, PLOTTER3D_DEFAULT_HEIGHT,
    PLOTTER3D_COLOR_BG, PLOTTER3D_COLOR_BORDER, PLOTTER3D_COLOR_GRID,
    PLOTTER3D_COLOR_AXIS_X, PLOTTER3D_COLOR_AXIS_Y, PLOTTER3D_COLOR_AXIS_Z,
    PLOTTER3D_COLOR_CURVE_DEFAULT, PLOTTER3D_COLOR_MARKER_BG, PLOTTER3D_COLOR_MARKER_BORDER,
    PLOTTER3D_COLOR_TITLE,
    ATTR_PLOT3D_NUM_X, ATTR_PLOT3D_NUM_Y, ATTR_PLOT3D_PTARRAY_PREFIX,
    PLOTTER3D_ROT_X_DEFAULT, PLOTTER3D_ROT_Z_DEFAULT
)


class Plotter3DWidget(Widget):
    """
    Widget đồ thị 3D không gian (Ánh xạ từ Plotter3DWidget.java / plotter3d.gif).
    Hỗ trợ xoay không gian 3D tương tác chuột trực tiếp (reactOnMouse),
    vẽ hệ trục Oxyz RGB, mặt sàn Oxy, bề mặt hàm số z = f(x, y) và quỹ đạo chuyển động.
    """
    PREFIX = PLOTTER3D_PREFIX

    def __init__(self, name: str = f"{PLOTTER3D_PREFIX}1", parent=None,
                 width: float = PLOTTER3D_DEFAULT_WIDTH, height: float = PLOTTER3D_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

        # Góc xoay không gian 3D (độ)
        self.rot_x: float = PLOTTER3D_ROT_X_DEFAULT
        self.rot_z: float = PLOTTER3D_ROT_Z_DEFAULT

        # Trạng thái xoay chuột
        self._is_rotating_3d: bool = False
        self._last_mouse_pos: Optional[QPointF] = None

        # Ma trận dữ liệu mặt cong 3D z = f(x, y)
        self.data_matrix: Optional[List[List[float]]] = None
        self.sync_from_model()

    def sync_from_model(self):
        """Nạp dữ liệu mảng điểm ptarrayx{x}y{y} từ model nếu có."""
        num_x = int(self.model.get(ATTR_PLOT3D_NUM_X, 0))
        num_y = int(self.model.get(ATTR_PLOT3D_NUM_Y, 0))

        if num_x > 1 and num_y > 1:
            matrix = []
            for x in range(num_x):
                row = []
                for y in range(num_y):
                    key = f"{ATTR_PLOT3D_PTARRAY_PREFIX}{x}y{y}"
                    val = float(self.model.get(key, 0.0))
                    row.append(val)
                matrix.append(row)
            self.data_matrix = matrix

    def set_data_matrix(self, matrix: List[List[float]]):
        """Gán ma trận dữ liệu 3D bề mặt và lưu vào model."""
        self.data_matrix = matrix
        if matrix and len(matrix) > 0:
            num_x = len(matrix)
            num_y = len(matrix[0])
            self.model.put(ATTR_PLOT3D_NUM_X, num_x)
            self.model.put(ATTR_PLOT3D_NUM_Y, num_y)
            for x in range(num_x):
                for y in range(num_y):
                    self.model.put(f"{ATTR_PLOT3D_PTARRAY_PREFIX}{x}y{y}", matrix[x][y])
        self.update()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại cấu hình thuộc tính đồ thị GraphenPlotterSheet."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.graphen_plotter_sheet import GraphenPlotterSheet

        pd = PropertyDialog(self.model, parent=parent)
        sheet = GraphenPlotterSheet(pd)
        pd.add_sheet(sheet, PropertyDialog.FRONT)
        return pd

    def boundingRect(self) -> QRectF:
        """Khung bao quanh bao gồm cả lề cho 8 điểm neo co giãn."""
        from util.constants import RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def mousePressEvent(self, event: QGraphicsSceneMouseEvent):
        """Kích hoạt xoay góc 3D nếu nhấp vào vùng vẽ bên trong."""
        if event.button() == Qt.MouseButton.LeftButton and not self.is_design_mode:
            r = self.rect().adjusted(16, 16, -16, -16)
            if r.contains(event.pos()):
                self._is_rotating_3d = True
                self._last_mouse_pos = event.pos()
                event.accept()
                return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QGraphicsSceneMouseEvent):
        """Kéo rê chuột để xoay không gian 3D mượt mà."""
        if self._is_rotating_3d and self._last_mouse_pos is not None:
            delta = event.pos() - self._last_mouse_pos
            r = self.rect()
            w = max(40.0, r.width())
            h = max(40.0, r.height())

            # Cập nhật góc quay theo tỉ lệ vi sai chuột (khớp Plotter3DWidget.java)
            self.rot_z -= delta.x() * (180.0 / w)
            self.rot_x -= delta.y() * (180.0 / h)

            # Giới hạn góc x trong khoảng [-85, 85] tránh lật ngược camera
            self.rot_x = max(-85.0, min(85.0, self.rot_x))

            self._last_mouse_pos = event.pos()
            self.update()
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QGraphicsSceneMouseEvent):
        """Kết thúc xoay 3D."""
        if self._is_rotating_3d:
            self._is_rotating_3d = False
            self._last_mouse_pos = None
            event.accept()
            return

        super().mouseReleaseEvent(event)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ không gian 3D tương tác với bóng đổ và lưới thích ứng."""
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Khung nền Card bên ngoài
        bg_col = self.color if self.color else QColor(PLOTTER3D_COLOR_BG)
        painter.setBrush(QBrush(bg_col))
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_BORDER), 1.2))
        painter.drawRoundedRect(r, 6.0, 6.0)

        # 2. Khung viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 6.0, 6.0)

        # 3. Vùng chiếu 3D bên trong
        pad = 12.0
        inner_w = max(40.0, r.width() - 2 * pad)
        inner_h = max(40.0, r.height() - 2 * pad)
        origin_x = r.center().x()
        origin_y = r.center().y() + inner_h * 0.1

        scale_x = inner_w * 0.42
        scale_y = inner_w * 0.42
        scale_z = inner_h * 0.50

        # Chuyển đổi góc xoay sang radians
        rz = math.radians(self.rot_z)
        rx = math.radians(self.rot_x)
        cos_rz = math.cos(rz)
        sin_rz = math.sin(rz)
        cos_rx = math.cos(rx)
        sin_rx = math.sin(rx)

        def project(x: float, y: float, z: float) -> QPointF:
            # 1. Xoay quanh trục Z
            x1 = x * cos_rz - y * sin_rz
            y1 = x * sin_rz + y * cos_rz
            z1 = z

            # 2. Xoay quanh trục X
            x2 = x1
            y2 = y1 * cos_rx - z1 * sin_rx
            z2 = y1 * sin_rx + z1 * cos_rx

            # 3. Chiếu trực giao (Axonometric) lên màn hình 2D
            sx = origin_x + x2 * scale_x
            sy = origin_y - z2 * scale_z + y2 * (scale_y * 0.35)
            return QPointF(sx, sy)

        # 4. Vẽ lưới mặt sàn Oxy (Floor Grid) tại z = -0.8
        grid_pen = QPen(QColor(PLOTTER3D_COLOR_GRID), 1.0, Qt.PenStyle.SolidLine)
        painter.setPen(grid_pen)

        steps = 4
        z_floor = -0.8
        for i in range(steps + 1):
            gx = -0.8 + i * 1.6 / steps
            painter.drawLine(project(gx, -0.8, z_floor), project(gx, 0.8, z_floor))
        for j in range(steps + 1):
            gy = -0.8 + j * 1.6 / steps
            painter.drawLine(project(-0.8, gy, z_floor), project(0.8, gy, z_floor))

        # 5. Vẽ hệ 3 trục tọa độ chính (Oxyz) với 3 màu RGB
        o_pt = project(0.0, 0.0, 0.0)
        x_pt = project(0.9, 0.0, 0.0)
        y_pt = project(0.0, 0.9, 0.0)
        z_pt = project(0.0, 0.0, 0.9)

        # Trục X (Đỏ)
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_AXIS_X), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(o_pt, x_pt)
        # Trục Y (Xanh lá)
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_AXIS_Y), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(o_pt, y_pt)
        # Trục Z (Xanh dương)
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_AXIS_Z), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(o_pt, z_pt)

        # Nhãn tên các trục
        font_axes = QFont("Segoe UI", 7, QFont.Weight.Bold)
        painter.setFont(font_axes)

        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_AXIS_X)))
        painter.drawText(x_pt + QPointF(4, 3), "X")
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_AXIS_Y)))
        painter.drawText(y_pt + QPointF(-10, 3), "Y")
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_AXIS_Z)))
        painter.drawText(z_pt + QPointF(-4, -4), "Z")

        # 6. Vẽ bề mặt dữ liệu (Surface Mesh) hoặc Quỹ đạo 3D (3D Trajectory)
        if self.data_matrix and len(self.data_matrix) > 1 and len(self.data_matrix[0]) > 1:
            # Vẽ mặt cong 3D từ mảng số liệu z = f(x, y)
            nx = len(self.data_matrix)
            ny = len(self.data_matrix[0])

            mesh_pen = QPen(QColor(PLOTTER3D_COLOR_CURVE_DEFAULT), 1.2)
            painter.setPen(mesh_pen)

            # Vẽ các đường lưới dọc theo X
            for xi in range(nx):
                x_norm = -0.8 + xi * 1.6 / (nx - 1)
                path = QPainterPath()
                p0 = project(x_norm, -0.8, self.data_matrix[xi][0] * 0.6)
                path.moveTo(p0)
                for yj in range(1, ny):
                    y_norm = -0.8 + yj * 1.6 / (ny - 1)
                    pt = project(x_norm, y_norm, self.data_matrix[xi][yj] * 0.6)
                    path.lineTo(pt)
                painter.drawPath(path)

            # Vẽ các đường lưới dọc theo Y
            for yj in range(ny):
                y_norm = -0.8 + yj * 1.6 / (ny - 1)
                path = QPainterPath()
                p0 = project(-0.8, y_norm, self.data_matrix[0][yj] * 0.6)
                path.moveTo(p0)
                for xi in range(1, nx):
                    x_norm = -0.8 + xi * 1.6 / (nx - 1)
                    pt = project(x_norm, y_norm, self.data_matrix[xi][yj] * 0.6)
                    path.lineTo(pt)
                painter.drawPath(path)
        else:
            # Vẽ đường cong xoắn ốc 3D mẫu (Sample 3D Helix)
            curve_pen = QPen(QColor(PLOTTER3D_COLOR_CURVE_DEFAULT), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            painter.setPen(curve_pen)
            helix_path = QPainterPath()

            num_pts = 70
            t_max = 3.5 * math.pi
            first = True

            for i in range(num_pts + 1):
                t = i * t_max / num_pts
                radius = 0.55 * (0.4 + 0.6 * (i / num_pts))
                hx = radius * math.cos(t)
                hy = radius * math.sin(t)
                hz = -0.5 + 1.2 * (i / num_pts)

                pt = project(hx, hy, hz)
                if first:
                    helix_path.moveTo(pt)
                    first = False
                else:
                    helix_path.lineTo(pt)

            painter.drawPath(helix_path)

            # Điểm cuối cùng trên quỹ đạo (Point marker)
            last_pt = project(
                0.55 * math.cos(t_max),
                0.55 * math.sin(t_max),
                0.7
            )
            painter.setBrush(QBrush(QColor(PLOTTER3D_COLOR_MARKER_BG)))
            painter.setPen(QPen(QColor(PLOTTER3D_COLOR_MARKER_BORDER), 1.2))
            painter.drawEllipse(last_pt, 3.5, 3.5)

        # 7. Nhãn tiêu đề 3D góc trên kèm hiển thị góc nhìn
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_TITLE)))
        title_text = f"Plot 3D  [{self.rot_z:.0f}°, {self.rot_x:.0f}°]"
        painter.drawText(r.adjusted(10, 8, 0, 0), Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft, title_text)

        painter.restore()
