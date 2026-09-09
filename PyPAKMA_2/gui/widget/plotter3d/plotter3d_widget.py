"""
Ánh xạ từ Plotter3DWidget.java, Engine3D.java & Scale3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Đồ thị 3D không gian hiển thị quỹ đạo 3 chiều và bề mặt mô phỏng vật lý (plotter3d.gif).
Hỗ trợ chiếu không gian 3 chiều (Axonometric / Isometric projection), lưới mặt phẳng sàn, hệ trục Oxy-z và đường xoắn ốc 3D.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF, QPainterPath

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    PLOTTER3D_PREFIX, PLOTTER3D_DEFAULT_WIDTH, PLOTTER3D_DEFAULT_HEIGHT,
    PLOTTER3D_COLOR_BG, PLOTTER3D_COLOR_BORDER, PLOTTER3D_COLOR_GRID,
    PLOTTER3D_COLOR_AXIS_X, PLOTTER3D_COLOR_AXIS_Y, PLOTTER3D_COLOR_AXIS_Z,
    PLOTTER3D_COLOR_CURVE_DEFAULT, PLOTTER3D_COLOR_MARKER_BG, PLOTTER3D_COLOR_MARKER_BORDER,
    PLOTTER3D_COLOR_TITLE
)


class Plotter3DWidget(Widget):
    """
    Widget đồ thị 3D không gian (Ánh xạ từ Plotter3DWidget.java / plotter3d.gif).
    Không hiển thị tên biến nội bộ trên mặt đồ họa, co giãn toàn diện theo khung chọn.
    """
    PREFIX = PLOTTER3D_PREFIX

    def __init__(self, name: str = f"{PLOTTER3D_PREFIX}1", parent=None,
                 width: float = PLOTTER3D_DEFAULT_WIDTH, height: float = PLOTTER3D_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

    def boundingRect(self) -> QRectF:
        """Khung bao quanh bao gồm cả lề cho 8 điểm neo co giãn."""
        from util.constants import RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ không gian 3D trực quan, tự động thích ứng khi kéo giãn kích thước."""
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
        origin_y = r.bottom() - pad - inner_h * 0.28  # Gốc tọa độ O(0,0,0) ở phía dưới giữa

        # Tỷ lệ co giãn 3D theo kích thước Widget
        scale_x = inner_w * 0.38
        scale_y = inner_w * 0.38
        scale_z = inner_h * 0.55

        # Hàm chiếu 3D (Isometric Axonometric) từ (x, y, z) [-1, 1] sang QPointF trên Canvas
        cos30 = 0.866025
        sin30 = 0.5

        def project(x: float, y: float, z: float) -> QPointF:
            # x đi chếch xuống phải (+30 deg), y đi chếch xuống trái (-30 deg), z đi thẳng đứng lên trên
            sx = origin_x + (x * cos30 - y * cos30) * scale_x
            sy = origin_y + (x * sin30 + y * sin30) * (scale_y * 0.5) - z * scale_z
            return QPointF(sx, sy)

        # 4. Vẽ lưới mặt sàn Oxy (Floor Grid)
        grid_pen = QPen(QColor(PLOTTER3D_COLOR_GRID), 1.0, Qt.PenStyle.SolidLine)
        painter.setPen(grid_pen)

        steps = 4
        # Lưới song song trục Y
        for i in range(steps + 1):
            gx = -0.8 + i * 1.6 / steps
            p_start = project(gx, -0.8, 0.0)
            p_end = project(gx, 0.8, 0.0)
            painter.drawLine(p_start, p_end)

        # Lưới song song trục X
        for j in range(steps + 1):
            gy = -0.8 + j * 1.6 / steps
            p_start = project(-0.8, gy, 0.0)
            p_end = project(0.8, gy, 0.0)
            painter.drawLine(p_start, p_end)

        # 5. Vẽ hệ 3 trục tọa độ chính (Oxyz) với 3 màu chuẩn RGB
        o_pt = project(0.0, 0.0, 0.0)
        x_pt = project(0.95, 0.0, 0.0)
        y_pt = project(0.0, 0.95, 0.0)
        z_pt = project(0.0, 0.0, 0.95)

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

        # 6. Vẽ quỹ đạo 3D mẫu (Sample 3D Helix Trajectory)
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
            hz = 0.85 * (i / num_pts)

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
            0.85
        )
        painter.setBrush(QBrush(QColor(PLOTTER3D_COLOR_MARKER_BG)))
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_MARKER_BORDER), 1.2))
        painter.drawEllipse(last_pt, 3.5, 3.5)

        # 7. Nhãn biểu tượng 3D góc trên
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(PLOTTER3D_COLOR_TITLE)))
        painter.drawText(r.adjusted(10, 8, 0, 0), Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft, "Plot 3D")

        painter.restore()
