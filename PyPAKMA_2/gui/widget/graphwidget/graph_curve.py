"""
Ánh xạ từ GraphCurve.java trong de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.
Quản lý dữ liệu và định dạng hiển thị của một đường cong đồ thị khoa học (Curve).
"""
from typing import List, Tuple
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QColor

from gui.util.color_codec import get_color

from util.constants import (
    ATTR_CURVE_ANAME, ATTR_CURVE_ATTACHED_SCALE, ATTR_CURVE_LINES_ON,
    ATTR_CURVE_LINE_COLOR, ATTR_CURVE_LINE_WIDTH,
    ATTR_CURVE_DOT_SHAPE, ATTR_CURVE_DOT_COLOR, ATTR_CURVE_DOT_SIZE,
    ATTR_CURVE_TERM_X, ATTR_CURVE_TERM_Y,
    DOT_SHAPE_CIRCLE, GRAPH_DEFAULT_CURVE_COLOR
)


class GraphCurve:
    """
    Biểu diễn một đường cong vật lý (Curve) thuộc GraphWidget.
    Mỗi đường cong gắn kèm với một Thang đo (attached_scale), lưu trữ chuỗi điểm dữ liệu (x, y)
    và có các hàm gán biến động học termxfunc, termyfunc.
    """

    def __init__(self, name: str = "curve1", attached_scale: int = 0):
        self.name: str = name
        self.attached_scale: int = attached_scale

        # Kiểu hiển thị đoạn thẳng (Lines)
        self.lines_on: bool = True
        self.line_color: str = GRAPH_DEFAULT_CURVE_COLOR
        self.line_width: float = 1.8
        self.dashes: str = ""

        # Kiểu hiển thị điểm dữ liệu (Dots / Markers)
        self.dot_shape: int = DOT_SHAPE_CIRCLE
        self.dot_color: str = GRAPH_DEFAULT_CURVE_COLOR
        self.dot_size: float = 3.5

        # Bieu thuc tinh toan dong hoc thoi gian thuc
        # Mac dinh RONG theo dung JPAKMA (GraphenProperties.java: attribute
        # termxfunc/termyfunc chi ton tai khi nguoi dung nhap vao).
        # Tung port tu choi dien mau "t"/"y" -> "y" la bien khong ton tai
        # nen bao do ngay lan dau mo hop thoai va chan nut OK.
        self.term_x_func: str = ""
        self.term_y_func: str = ""

        # Dữ liệu điểm số học [(x0, y0), (x1, y1), ...]
        self.points: List[Tuple[float, float]] = []
        # Cache QPainterPath tăng dần (do GraphWidget quản lý khi vẽ).
        self._cached_path = None
        self._cached_path_key = None
        self._cached_path_len: int = 0
        self._cached_path_first = None
        self._cached_path_last = None

    def invalidate_path_cache(self):
        """Xóa cache QPainterPath khi tập điểm bị reset hoặc thay thế."""
        self._cached_path = None
        self._cached_path_key = None
        self._cached_path_len = 0
        self._cached_path_first = None
        self._cached_path_last = None

    def add_point(self, x: float, y: float):
        """Thêm một điểm tọa độ vật lý mới vào đường cong."""
        self.points.append((x, y))

    def clear(self):
        """Xóa toàn bộ điểm dữ liệu trên đường cong."""
        self.points.clear()
        self.invalidate_path_cache()

    def set_data(self, points: List[Tuple[float, float]]):
        """Gán trực tiếp mảng các điểm dữ liệu."""
        self.points = list(points)
        self.invalidate_path_cache()

    def load_from_model(self, model, prefix: str):
        """Nạp thuộc tính từ WidgetModel với tiền tố curve{index}_."""
        self.name = str(model.get(f"{prefix}_{ATTR_CURVE_ANAME}", self.name))
        self.attached_scale = int(model.get(f"{prefix}_{ATTR_CURVE_ATTACHED_SCALE}", self.attached_scale))
        self.lines_on = bool(int(model.get(f"{prefix}_{ATTR_CURVE_LINES_ON}", 1 if self.lines_on else 0)))
        l_col = get_color(model, f"{prefix}_linescolor", None) or get_color(model, f"{prefix}_{ATTR_CURVE_LINE_COLOR}", None)
        if l_col:
            self.line_color = l_col.name() if hasattr(l_col, "name") else str(l_col)
        self.line_width = float(model.get(f"{prefix}_lineswidth", model.get(f"{prefix}_{ATTR_CURVE_LINE_WIDTH}", self.line_width)))
        self.dashes = str(model.get(f"{prefix}_dashes", self.dashes) or "")

        self.dot_shape = int(model.get(f"{prefix}_pointshape", model.get(f"{prefix}_{ATTR_CURVE_DOT_SHAPE}", self.dot_shape)))
        d_col = get_color(model, f"{prefix}_pointcolor", None) or get_color(model, f"{prefix}_{ATTR_CURVE_DOT_COLOR}", None)
        if d_col:
            self.dot_color = d_col.name() if hasattr(d_col, "name") else str(d_col)
        self.dot_size = float(model.get(f"{prefix}_pointsize", model.get(f"{prefix}_{ATTR_CURVE_DOT_SIZE}", self.dot_size)))

        self.term_x_func = str(model.get(f"{prefix}_{ATTR_CURVE_TERM_X}", self.term_x_func))
        self.term_y_func = str(model.get(f"{prefix}_{ATTR_CURVE_TERM_Y}", self.term_y_func))

    def save_to_model(self, model, prefix: str):
        """Lưu thuộc tính vào WidgetModel với tiền tố curve{index}_."""
        model.put(f"{prefix}_{ATTR_CURVE_ANAME}", self.name)
        model.put(f"{prefix}_{ATTR_CURVE_ATTACHED_SCALE}", self.attached_scale)
        model.put(f"{prefix}_{ATTR_CURVE_LINES_ON}", 1 if self.lines_on else 0)
        # Lưu cả linescolor (chuẩn XML JPAKMA) và ATTR_CURVE_LINE_COLOR
        model.put(f"{prefix}_linescolor", self.line_color)
        model.put(f"{prefix}_{ATTR_CURVE_LINE_COLOR}", self.line_color)
        model.put(f"{prefix}_lineswidth", self.line_width)
        model.put(f"{prefix}_{ATTR_CURVE_LINE_WIDTH}", self.line_width)
        if self.dashes:
            model.put(f"{prefix}_dashes", self.dashes)
        else:
            model.remove(f"{prefix}_dashes")

        model.put(f"{prefix}_pointshape", self.dot_shape)
        model.put(f"{prefix}_{ATTR_CURVE_DOT_SHAPE}", self.dot_shape)
        model.put(f"{prefix}_pointcolor", self.dot_color)
        model.put(f"{prefix}_{ATTR_CURVE_DOT_COLOR}", self.dot_color)
        model.put(f"{prefix}_pointsize", self.dot_size)
        model.put(f"{prefix}_{ATTR_CURVE_DOT_SIZE}", self.dot_size)

        model.put(f"{prefix}_{ATTR_CURVE_TERM_X}", self.term_x_func)
        model.put(f"{prefix}_{ATTR_CURVE_TERM_Y}", self.term_y_func)
