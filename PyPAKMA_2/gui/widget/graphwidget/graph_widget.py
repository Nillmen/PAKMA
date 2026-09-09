"""
Ánh xạ từ GraphWidget.java, GraphCurve.java & GraphScale.java trong de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.
Đồ thị 2D thời gian thực hiển thị dữ liệu mô phỏng vật lý và tín hiệu từ cảm biến phần cứng (graph.gif).
Hỗ trợ co giãn kích thước động 8 chiều, hệ trục tọa độ Oxy, lưới tọa độ, vạch chia số học và đường cong vật lý mượt mà.
"""
import math
from typing import Optional, List, Dict, Any
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPainterPath

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL,
    GRAPH_PREFIX, GRAPH_DEFAULT_WIDTH, GRAPH_DEFAULT_HEIGHT, GRAPH_DEFAULT_CURVE_COLOR,
    GRAPH_COLOR_BG, GRAPH_COLOR_BORDER, GRAPH_COLOR_GRID, GRAPH_COLOR_AXIS,
    GRAPH_COLOR_TEXT, GRAPH_COLOR_CURVE_DEFAULT
)


class GraphWidget(Widget):
    """
    Widget đồ thị 2D thời gian thực trên Canvas (Ánh xạ từ GraphWidget.java / graph.gif).
    Không hiển thị tên biến nội bộ trên mặt đồ họa, co giãn toàn diện theo khung chọn.
    """
    PREFIX = GRAPH_PREFIX

    def __init__(self, name: str = f"{GRAPH_PREFIX}1", parent=None,
                 width: float = GRAPH_DEFAULT_WIDTH, height: float = GRAPH_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()
        self.curves: List[Dict[str, Any]] = []

        # Cấu hình thang đo mặc định
        if not self.model.contains("x_min"):
            self.model.put("x_min", -10.0)
            self.model.put("x_max", 10.0)
            self.model.put("y_min", -10.0)
            self.model.put("y_max", 10.0)
            self.model.put("grid_on", True)
            self.model.put("axes_on", True)

    def add_curve(self, name: str, color: str = GRAPH_DEFAULT_CURVE_COLOR):
        """Bổ sung một đường cong đồ thị mới."""
        self.curves.append({"name": name, "color": color, "points": []})

    def add_point(self, curve_idx: int, x: float, y: float):
        """Thêm điểm dữ liệu vào đường cong chỉ định."""
        if 0 <= curve_idx < len(self.curves):
            self.curves[curve_idx]["points"].append((x, y))
            self.update()

    def clear_curve(self, curve_idx: int = -1):
        """Xóa dữ liệu các điểm trên đường cong."""
        if curve_idx == -1:
            for c in self.curves:
                c["points"].clear()
        elif 0 <= curve_idx < len(self.curves):
            self.curves[curve_idx]["points"].clear()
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

        # 1. Khung nền Card bên ngoài
        bg_col = self.color if self.color else QColor(GRAPH_COLOR_BG)
        painter.setBrush(QBrush(bg_col))
        painter.setPen(QPen(QColor(GRAPH_COLOR_BORDER), 1.2))
        painter.drawRoundedRect(r, 6.0, 6.0)

        # 2. Khung viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 6.0, 6.0)

        # 3. Vùng vẽ đồ thị bên trong (Plot Viewport)
        pad_l, pad_t, pad_r, pad_b = 32.0, 14.0, 14.0, 24.0
        plot_rect = QRectF(r.left() + pad_l, r.top() + pad_t,
                           max(20.0, r.width() - pad_l - pad_r),
                           max(20.0, r.height() - pad_t - pad_b))

        # Nền trắng của vùng đồ thị
        painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
        painter.setPen(QPen(QColor(GRAPH_COLOR_BORDER), 1.0))
        painter.drawRect(plot_rect)

        # 4. Lấy thang đo từ model
        x_min = float(self.model.get("x_min", -10.0))
        x_max = float(self.model.get("x_max", 10.0))
        y_min = float(self.model.get("y_min", -10.0))
        y_max = float(self.model.get("y_max", 10.0))
        if x_max <= x_min:
            x_max = x_min + 1.0
        if y_max <= y_min:
            y_max = y_min + 1.0

        # Hàm ánh xạ từ tọa độ vật lý sang tọa độ pixel cục bộ trên plot_rect
        def to_screen(px: float, py: float) -> QPointF:
            sx = plot_rect.left() + (px - x_min) / (x_max - x_min) * plot_rect.width()
            sy = plot_rect.bottom() - (py - y_min) / (y_max - y_min) * plot_rect.height()
            return QPointF(sx, sy)

        # 5. Vẽ lưới tọa độ (Grid)
        font_axis = QFont("Segoe UI", 7)
        painter.setFont(font_axis)

        grid_pen = QPen(QColor(GRAPH_COLOR_GRID), 1.0, Qt.PenStyle.DotLine)
        text_pen = QPen(QColor(GRAPH_COLOR_TEXT))

        num_divs = 4
        # Các đường lưới dọc & nhãn trục X
        for i in range(num_divs + 1):
            val_x = x_min + i * (x_max - x_min) / num_divs
            sx = plot_rect.left() + i * plot_rect.width() / num_divs
            painter.setPen(grid_pen)
            painter.drawLine(QPointF(sx, plot_rect.top()), QPointF(sx, plot_rect.bottom()))

            # Vạch chia nhỏ và nhãn số trục X
            painter.setPen(QPen(QColor(GRAPH_COLOR_BORDER), 1.0))
            painter.drawLine(QPointF(sx, plot_rect.bottom()), QPointF(sx, plot_rect.bottom() + 3))

            painter.setPen(text_pen)
            painter.drawText(QRectF(sx - 15, plot_rect.bottom() + 4, 30, 14),
                             Qt.AlignmentFlag.AlignCenter, f"{val_x:.0f}")

        # Các đường lưới ngang & nhãn trục Y
        for i in range(num_divs + 1):
            val_y = y_min + i * (y_max - y_min) / num_divs
            sy = plot_rect.bottom() - i * plot_rect.height() / num_divs
            painter.setPen(grid_pen)
            painter.drawLine(QPointF(plot_rect.left(), sy), QPointF(plot_rect.right(), sy))

            # Vạch chia nhỏ và nhãn số trục Y
            painter.setPen(QPen(QColor(GRAPH_COLOR_BORDER), 1.0))
            painter.drawLine(QPointF(plot_rect.left() - 3, sy), QPointF(plot_rect.left(), sy))

            painter.setPen(text_pen)
            painter.drawText(QRectF(plot_rect.left() - 28, sy - 7, 24, 14),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f"{val_y:.0f}")

        # 6. Vẽ trục tọa độ chính (Axes) nếu đường 0 nằm trong dải
        axis_pen = QPen(QColor(GRAPH_COLOR_AXIS), 1.2)
        painter.setPen(axis_pen)

        if x_min <= 0.0 <= x_max:
            zero_x = to_screen(0.0, 0.0).x()
            painter.drawLine(QPointF(zero_x, plot_rect.top()), QPointF(zero_x, plot_rect.bottom()))
        if y_min <= 0.0 <= y_max:
            zero_y = to_screen(0.0, 0.0).y()
            painter.drawLine(QPointF(plot_rect.left(), zero_y), QPointF(plot_rect.right(), zero_y))

        # 7. Vẽ đường cong dữ liệu (Curves)
        has_curve_data = any(len(c.get("points", [])) > 1 for c in self.curves)

        if has_curve_data:
            # Vẽ dữ liệu từ curves
            for c in self.curves:
                pts = c.get("points", [])
                if len(pts) < 2:
                    continue
                c_color = QColor(c.get("color", GRAPH_DEFAULT_CURVE_COLOR))
                painter.setPen(QPen(c_color, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                curve_path = QPainterPath()
                first = True
                for px, py in pts:
                    s_pt = to_screen(px, py)
                    if first:
                        curve_path.moveTo(s_pt)
                        first = False
                    else:
                        curve_path.lineTo(s_pt)
                painter.drawPath(curve_path)
        else:
            # Nếu chưa có dữ liệu nạp: Vẽ đường cong mô phỏng dao động điều hòa mẫu
            sample_color = QColor(GRAPH_COLOR_CURVE_DEFAULT)
            painter.setPen(QPen(sample_color, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            curve_path = QPainterPath()

            steps = 60
            for i in range(steps + 1):
                cur_x = x_min + i * (x_max - x_min) / steps
                # Phương trình sóng dao động tắt dần mẫu: y = 7 * sin(x) * cos(0.2*x)
                cur_y = 6.5 * math.sin(cur_x * 0.5) * math.cos(cur_x * 0.15)
                s_pt = to_screen(cur_x, cur_y)
                if i == 0:
                    curve_path.moveTo(s_pt)
                else:
                    curve_path.lineTo(s_pt)

            painter.drawPath(curve_path)

            # Vẽ một số điểm neo lấy mẫu (Sample Points)
            painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
            painter.setPen(QPen(sample_color, 1.2))
            for i in range(0, steps + 1, 10):
                cur_x = x_min + i * (x_max - x_min) / steps
                cur_y = 6.5 * math.sin(cur_x * 0.5) * math.cos(cur_x * 0.15)
                s_pt = to_screen(cur_x, cur_y)
                painter.drawEllipse(s_pt, 2.5, 2.5)

        # 8. Nhãn tiêu đề đồ thị nhỏ gọn ở góc trên
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(GRAPH_COLOR_CURVE_DEFAULT)))
        painter.drawText(plot_rect.adjusted(6, 4, -6, 0),
                         Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft, "f(x)")

        painter.restore()
