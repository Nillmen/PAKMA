"""
Ánh xạ 1:1 từ Engine3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Động cơ đồ họa 3D thực hiện phép chiếu phối cảnh, tính toán ma trận và nội suy chiếu sáng phẳng (Flat Shading).
"""
import math
from typing import List, Optional, Tuple, TYPE_CHECKING
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QPolygonF, QColor

from gui.widget.plotter3d.point3d import Point3D
from gui.widget.plotter3d.transform3d import Transform3D
from util.constants import (
    ENGINE3D_WIREFRAME, ENGINE3D_HIDDEN_LINE_REMOVAL, ENGINE3D_FLAT_SHADING,
    PLOTTER3D_DEFAULT_APERTURE
)

if TYPE_CHECKING:
    from gui.widget.plotter3d.polygon3d import Polygon3D


class Engine3D:
    """
    Động cơ 3D (Ánh xạ từ Engine3D.java).
    Xử lý chiếu phối cảnh (Perspective Projection) và tính toán bóng đổ cho các Polygon3D.
    """
    WIREFRAME = ENGINE3D_WIREFRAME
    HIDDEN_LINE_REMOVAL = ENGINE3D_HIDDEN_LINE_REMOVAL
    FLAT_SHADING = ENGINE3D_FLAT_SHADING

    def __init__(self, aperture: float = PLOTTER3D_DEFAULT_APERTURE, light: Optional[Point3D] = None):
        self.aperture: float = float(aperture)
        if light is not None:
            self.light: Point3D = light.clone()
        else:
            self.light = Point3D(1.0, 0.0, 1.0)
        self.light.norm()

        self.surface_color: QColor = QColor("#4F86C6")
        self.hlr_fill_color: QColor = QColor("#FFFFFF")
        self.dark_color: QColor = QColor(26, 26, 26)     # ~ 0.1 * 255
        self.light_color: QColor = QColor(230, 230, 230) # ~ 0.9 * 255
        self.r_diff: int = self.light_color.red() - self.dark_color.red()
        self.g_diff: int = self.light_color.green() - self.dark_color.green()
        self.b_diff: int = self.light_color.blue() - self.dark_color.blue()
        self.set_surface_color(self.surface_color)

    def set_surface_color(self, c: QColor):
        """Đặt màu chủ đạo cho bề mặt 3D và tự sinh cặp màu tối/sáng cho Flat Shading."""
        col = QColor(c) if (isinstance(c, QColor) and c.isValid()) else QColor("#4F86C6")
        self.surface_color = col
        r, g, b = col.red(), col.green(), col.blue()
        dark = QColor(int(r * 0.22), int(g * 0.22), int(b * 0.22))
        light = QColor(
            min(255, int(r * 1.15 + 35)),
            min(255, int(g * 1.15 + 35)),
            min(255, int(b * 1.15 + 35)),
        )
        self.set_dark_color(dark)
        self.set_light_color(light)

    def set_dark_color(self, c: QColor):
        self.dark_color = QColor(c)
        if hasattr(self, 'light_color') and self.light_color is not None:
            self.r_diff = self.light_color.red() - self.dark_color.red()
            self.g_diff = self.light_color.green() - self.dark_color.green()
            self.b_diff = self.light_color.blue() - self.dark_color.blue()

    def setDarkColor(self, c: QColor):
        self.set_dark_color(c)

    def set_light_color(self, c: QColor):
        self.light_color = QColor(c)
        if hasattr(self, 'dark_color') and self.dark_color is not None:
            self.r_diff = self.light_color.red() - self.dark_color.red()
            self.g_diff = self.light_color.green() - self.dark_color.green()
            self.b_diff = self.light_color.blue() - self.dark_color.blue()

    def setLightColor(self, c: QColor):
        self.set_light_color(c)

    def transform(self, point: Point3D, tr: Transform3D) -> Point3D:
        return tr.transform(point)

    def transform_points(self, point_array: List[Point3D], tr: Transform3D) -> List[Point3D]:
        """Transformiert ein eindimensionales Feld von Punkten."""
        return [tr.transform(p) for p in point_array]

    def transform_grid(self, point_grid: List[List[Point3D]], tr: Transform3D) -> List[List[Point3D]]:
        """Transformiert ein zweidimensionales Feld von Punkten."""
        return [[tr.transform(p) for p in row] for row in point_grid]

    def project(self, src: Point3D) -> QPointF:
        """
        Chiếu phối cảnh một điểm 3D lên mặt phẳng màn hình 2D:
        x = (aperture * src.getX()) / (src.getY() + aperture)
        y = - (aperture * src.getZ()) / (src.getY() + aperture)
        """
        denom = src.y + self.aperture
        if abs(denom) < 1e-6:
            denom = 1e-6 if denom >= 0 else -1e-6

        x = (self.aperture * src.x) / denom
        y = -(self.aperture * src.z) / denom  # Âm vì trục Y màn hình hướng xuống
        return QPointF(x, y)

    def project_polygon(self, polygon: 'Polygon3D') -> QPolygonF:
        """Projeziert ein Polygon3D in ein zeichenbares Polygon."""
        pts3d = polygon.get_polygon_points()
        p2d = QPolygonF()
        for pt in pts3d:
            p2d.append(self.project(pt))

        if polygon.get_draw_mode() == ENGINE3D_FLAT_SHADING:
            polygon.set_shade_color(self.shade_polygon(polygon))

        return p2d

    def shade_polygon(self, poly: 'Polygon3D') -> QColor:
        """
        Nội suy màu bóng đổ Flat Shading dựa trên góc hợp bởi vector nguồn sáng và pháp tuyến.
        i = abs(skalarMul(light, normal))
        """
        normal = poly.get_normal().clone()
        normal.norm()
        i = abs(Point3D.skalar_mul(self.light, normal))

        r = self.dark_color.red() + int(self.r_diff * i)
        g = self.dark_color.green() + int(self.g_diff * i)
        b = self.dark_color.blue() + int(self.b_diff * i)

        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))
        return QColor(r, g, b)
