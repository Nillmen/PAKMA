"""
Ánh xạ từ GraphScale.java trong de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.
Quản lý hệ thống thang đo tọa độ khoa học (Tọa độ X/Y, min, max, vạch chia, lưới tọa độ, màu sắc).
"""
from typing import Tuple
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QColor

from gui.util.color_codec import get_color

from util.constants import (
    ATTR_SCALE_ANAME, ATTR_SCALE_XMIN, ATTR_SCALE_XMAX, ATTR_SCALE_XSTEP,
    ATTR_SCALE_YMIN, ATTR_SCALE_YMAX, ATTR_SCALE_YSTEP,
    ATTR_SCALE_POS_X_AXIS, ATTR_SCALE_POS_Y_AXIS,
    ATTR_SCALE_LABEL_X, ATTR_SCALE_LABEL_Y,
    ATTR_SCALE_SCHRIFT_X, ATTR_SCALE_SCHRIFT_Y,
    ATTR_SCALE_GRID_X, ATTR_SCALE_GRID_Y, ATTR_SCALE_GENTLE_GRID,
    ATTR_SCALE_AUTOSCALING, ATTR_SCALE_AXES_COLOR, ATTR_SCALE_GRID_COLOR, ATTR_SCALE_TEXT_COLOR,
    GRAPH_COLOR_AXIS, GRAPH_COLOR_GRID, GRAPH_COLOR_TEXT
)


class GraphScale:
    """
    Hệ trục và thang đo tọa độ của GraphWidget.
    Hỗ trợ chuyển đổi qua lại giữa tọa độ vật lý (World) và tọa độ hiển thị màn hình (Screen).
    """

    def __init__(self, name: str = "scale1"):
        self.name: str = name
        self.x_min: float = -10.0
        self.x_max: float = 10.0
        self.x_step: float = 0.0
        self.y_min: float = -10.0
        self.y_max: float = 10.0
        self.y_step: float = 0.0

        # Vị trí hiển thị trục (0: ẩn, 1: trên/trái, 2: dưới/phải, 3: tại điểm 0)
        self.pos_x_axis: int = 2
        self.pos_y_axis: int = 1

        # Nhãn tên trục
        self.label_x: str = "x"
        self.label_y: str = "y"

        # Hiển thị số vạch chia
        self.schrift_x: int = 1
        self.schrift_y: int = 1

        # Lưới tọa độ
        self.grid_x: float = 0.0
        self.grid_y: float = 0.0
        self.show_grid: bool = True
        self.gentle_grid: bool = False
        self.auto_scale: bool = False

        # Màu sắc hiển thị
        self.axes_color: str = GRAPH_COLOR_AXIS
        self.grid_color: str = GRAPH_COLOR_GRID
        self.text_color: str = GRAPH_COLOR_TEXT

    def to_screen(self, px: float, py: float, plot_rect: QRectF) -> QPointF:
        """Chuyển đổi tọa độ vật lý (px, py) sang tọa độ màn hình QPointF(sx, sy) trong plot_rect."""
        dx = self.x_max - self.x_min
        dy = self.y_max - self.y_min
        if dx <= 0.0:
            dx = 1.0
        if dy <= 0.0:
            dy = 1.0

        sx = plot_rect.left() + (px - self.x_min) / dx * plot_rect.width()
        sy = plot_rect.bottom() - (py - self.y_min) / dy * plot_rect.height()
        return QPointF(sx, sy)

    def to_world(self, sx: float, sy: float, plot_rect: QRectF) -> Tuple[float, float]:
        """Chuyển đổi tọa độ màn hình pixel (sx, sy) sang tọa độ vật lý (px, py)."""
        w = max(1.0, plot_rect.width())
        h = max(1.0, plot_rect.height())

        px = self.x_min + (sx - plot_rect.left()) / w * (self.x_max - self.x_min)
        py = self.y_min + (plot_rect.bottom() - sy) / h * (self.y_max - self.y_min)
        return (px, py)

    def load_from_model(self, model, prefix: str):
        """Nạp thuộc tính từ WidgetModel với tiền tố scale{index}_."""
        self.name = str(model.get(f"{prefix}_{ATTR_SCALE_ANAME}", self.name))
        self.x_min = float(model.get(f"{prefix}_{ATTR_SCALE_XMIN}", self.x_min))
        self.x_max = float(model.get(f"{prefix}_{ATTR_SCALE_XMAX}", self.x_max))
        self.x_step = float(model.get(f"{prefix}_{ATTR_SCALE_XSTEP}", self.x_step))
        self.y_min = float(model.get(f"{prefix}_{ATTR_SCALE_YMIN}", self.y_min))
        self.y_max = float(model.get(f"{prefix}_{ATTR_SCALE_YMAX}", self.y_max))
        self.y_step = float(model.get(f"{prefix}_{ATTR_SCALE_YSTEP}", self.y_step))

        self.pos_x_axis = int(model.get(f"{prefix}_{ATTR_SCALE_POS_X_AXIS}", self.pos_x_axis))
        self.pos_y_axis = int(model.get(f"{prefix}_{ATTR_SCALE_POS_Y_AXIS}", self.pos_y_axis))
        self.label_x = str(model.get(f"{prefix}_textxachse", model.get(f"{prefix}_{ATTR_SCALE_LABEL_X}", self.label_x)))
        self.label_y = str(model.get(f"{prefix}_textyachse", model.get(f"{prefix}_{ATTR_SCALE_LABEL_Y}", self.label_y)))

        self.schrift_x = int(model.get(f"{prefix}_{ATTR_SCALE_SCHRIFT_X}", self.schrift_x))
        self.schrift_y = int(model.get(f"{prefix}_{ATTR_SCALE_SCHRIFT_Y}", self.schrift_y))

        self.grid_x = float(model.get(f"{prefix}_{ATTR_SCALE_GRID_X}", self.grid_x))
        self.grid_y = float(model.get(f"{prefix}_{ATTR_SCALE_GRID_Y}", self.grid_y))
        self.gentle_grid = bool(int(model.get(f"{prefix}_{ATTR_SCALE_GENTLE_GRID}", 1 if self.gentle_grid else 0)))
        grid_val = model.get(f"{prefix}_gridon", None)
        if grid_val is not None:
            self.show_grid = bool(int(grid_val))
        auto_val = model.get(f"{prefix}_{ATTR_SCALE_AUTOSCALING}", None)
        if auto_val is None:
            auto_val = model.get(f"{prefix}_automarginon", 1 if self.auto_scale else 0)
        self.auto_scale = bool(int(auto_val))
        self._auto_bounds_initialized = False

        ax_col = get_color(model, f"{prefix}_coloraxis", None) or get_color(model, f"{prefix}_{ATTR_SCALE_AXES_COLOR}", None)
        if ax_col:
            self.axes_color = ax_col.name()

        gr_col = get_color(model, f"{prefix}_colorgrid", None) or get_color(model, f"{prefix}_{ATTR_SCALE_GRID_COLOR}", None)
        if gr_col:
            self.grid_color = gr_col.name()

        tx_col = get_color(model, f"{prefix}_colortext", None) or get_color(model, f"{prefix}_{ATTR_SCALE_TEXT_COLOR}", None)
        if tx_col:
            self.text_color = tx_col.name()

    def update_auto_bounds(self, px: float, py: float):
        """Tự động mở rộng biên trục tọa độ theo dữ liệu (Ánh xạ từ GraphScale.java updateKOS)."""
        if getattr(self, "_auto_bounds_initialized", False):
            if px < self.x_min:
                self.x_min = px
            elif px > self.x_max:
                self.x_max = px
            if py < self.y_min:
                self.y_min = py
            elif py > self.y_max:
                self.y_max = py
        else:
            self._auto_bounds_initialized = True
            margin_x = max(1.0, abs(px) * 0.2)
            margin_y = max(0.1, abs(py) * 0.2)
            self.x_min = min(0.0, px - margin_x)
            self.x_max = max(1.0, px + margin_x)
            self.y_min = min(-0.1, py - margin_y)
            self.y_max = max(0.1, py + margin_y)

    def save_to_model(self, model, prefix: str):
        """Lưu thuộc tính vào WidgetModel với tiền tố scale{index}_."""
        model.put(f"{prefix}_{ATTR_SCALE_ANAME}", self.name)
        model.put(f"{prefix}_{ATTR_SCALE_XMIN}", self.x_min)
        model.put(f"{prefix}_{ATTR_SCALE_XMAX}", self.x_max)
        model.put(f"{prefix}_{ATTR_SCALE_XSTEP}", self.x_step)
        model.put(f"{prefix}_{ATTR_SCALE_YMIN}", self.y_min)
        model.put(f"{prefix}_{ATTR_SCALE_YMAX}", self.y_max)
        model.put(f"{prefix}_{ATTR_SCALE_YSTEP}", self.y_step)

        model.put(f"{prefix}_{ATTR_SCALE_POS_X_AXIS}", self.pos_x_axis)
        model.put(f"{prefix}_{ATTR_SCALE_POS_Y_AXIS}", self.pos_y_axis)
        model.put(f"{prefix}_coloraxis", self.axes_color)
        model.put(f"{prefix}_{ATTR_SCALE_AXES_COLOR}", self.axes_color)
        model.put(f"{prefix}_colorgrid", self.grid_color)
        model.put(f"{prefix}_{ATTR_SCALE_GRID_COLOR}", self.grid_color)
        model.put(f"{prefix}_colortext", self.text_color)
        model.put(f"{prefix}_{ATTR_SCALE_TEXT_COLOR}", self.text_color)

        model.put(f"{prefix}_textxachse", self.label_x)
        model.put(f"{prefix}_{ATTR_SCALE_LABEL_X}", self.label_x)
        model.put(f"{prefix}_textyachse", self.label_y)
        model.put(f"{prefix}_{ATTR_SCALE_LABEL_Y}", self.label_y)

        model.put(f"{prefix}_gridon", 1 if self.show_grid else 0)
        model.put(f"{prefix}_gentlegridon", 1 if self.gentle_grid else 0)
        model.put(f"{prefix}_{ATTR_SCALE_GENTLE_GRID}", 1 if self.gentle_grid else 0)
        model.put(f"{prefix}_automarginon", 1 if self.auto_scale else 0)
        model.put(f"{prefix}_{ATTR_SCALE_AUTOSCALING}", 1 if self.auto_scale else 0)
