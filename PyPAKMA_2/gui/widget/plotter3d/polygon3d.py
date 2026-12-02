"""
Ánh xạ 1:1 từ Polygon3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Đại diện cho một đa giác phẳng trong không gian 3D (tam giác hoặc tứ giác).
"""
from typing import List, TYPE_CHECKING
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF
from PyQt6.QtCore import Qt

from gui.widget.plotter3d.point3d import Point3D
from gui.widget.plotter3d.transform3d import Transform3D
from gui.widget.plotter3d.abstract_object3d import AbstractObject3D
from util.constants import (
    ENGINE3D_WIREFRAME, ENGINE3D_HIDDEN_LINE_REMOVAL, ENGINE3D_FLAT_SHADING
)

if TYPE_CHECKING:
    from gui.widget.plotter3d.engine3d import Engine3D


class Polygon3D(AbstractObject3D):
    """
    Đa giác 3D trong không gian (Ánh xạ từ Polygon3D.java).
    Tự động tính vector pháp tuyến (normal) và độ sâu trung bình (depth) để phục vụ Painter's Algorithm.
    """
    def __init__(self, engine: 'Engine3D', draw_mode: int, polygon_points: List[Point3D]):
        super().__init__(engine)
        self.draw_mode: int = draw_mode
        self.polygon_points: List[Point3D] = polygon_points
        self.rotated_points: List[Point3D] = [pt.clone() for pt in polygon_points]
        self.normal: Point3D = self.calc_normal()
        self.depth: float = self.calc_depth()
        self.shade_col: QColor = QColor(128, 128, 128)

    def transform(self, tr: Transform3D):
        """Áp dụng biến đổi ma trận và cập nhật lại tọa độ quay, pháp tuyến và độ sâu."""
        super().transform(tr)
        self.rotated_points = self.e.transform_points(self.polygon_points, self.tr)
        self.normal = self.calc_normal()
        self.depth = self.calc_depth()

    def draw(self, painter: QPainter):
        """Vẽ đa giác 2D được chiếu lên QPainter theo chế độ hiển thị tương ứng."""
        p2d: QPolygonF = self.e.project_polygon(self)
        if p2d.isEmpty():
            return

        if self.draw_mode == ENGINE3D_FLAT_SHADING:
            # Tô màu bóng đổ phẳng (Flat Shading)
            painter.setBrush(QBrush(self.shade_col))
            pen = QPen(self.shade_col, 0.8)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.drawPolygon(p2d)

        elif self.draw_mode == ENGINE3D_HIDDEN_LINE_REMOVAL:
            # Khử nét khuất: tô mặt theo màu nền để che nét sau và vẽ viền theo màu bề mặt
            fill_c = getattr(self.e, "hlr_fill_color", QColor(Qt.GlobalColor.white))
            line_c = getattr(self.e, "surface_color", QColor(Qt.GlobalColor.black))
            painter.setBrush(QBrush(fill_c))
            pen = QPen(line_c, 1.1)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.drawPolygon(p2d)

        elif self.draw_mode == ENGINE3D_WIREFRAME:
            # Khung dây: chỉ vẽ đường viền theo màu bề mặt
            painter.setBrush(Qt.BrushStyle.NoBrush)
            line_c = getattr(self.e, "surface_color", QColor(Qt.GlobalColor.darkBlue))
            pen = QPen(line_c, 1.1)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.drawPolygon(p2d)

    def get_polygon_points(self) -> List[Point3D]:
        return self.rotated_points

    def getPolygonPoints(self) -> List[Point3D]:
        return self.get_polygon_points()

    def set_polygon_points(self, points: List[Point3D]):
        self.polygon_points = points
        self.depth = self.calc_depth()

    def get_normal(self) -> Point3D:
        return self.normal

    def getNormal(self) -> Point3D:
        return self.get_normal()

    def get_depth(self) -> float:
        return self.depth

    def getDepth(self) -> float:
        return self.get_depth()

    def get_draw_mode(self) -> int:
        return self.draw_mode

    def getDrawMode(self) -> int:
        return self.get_draw_mode()

    def get_shade_color(self) -> QColor:
        return self.shade_col

    def getShadeColor(self) -> QColor:
        return self.get_shade_color()

    def set_shade_color(self, col: QColor):
        self.shade_col = col

    def setShadeColor(self, col: QColor):
        self.set_shade_color(col)

    def calc_normal(self) -> Point3D:
        """Tính vector pháp tuyến vuông góc với mặt phẳng đa giác từ tích có hướng của 2 cạnh."""
        if len(self.rotated_points) < 3:
            return Point3D(0.0, 1.0, 0.0)

        a = self._subtract_vectors(self.rotated_points[0], self.rotated_points[-1])
        b = self._subtract_vectors(self.rotated_points[0], self.rotated_points[1])

        # Tích có hướng a x b
        x = (a.y * b.z) - (a.z * b.y)
        y = (a.z * b.x) - (a.x * b.z)
        z = (a.x * b.y) - (a.y * b.x)
        return Point3D(x, y, z)

    def calc_depth(self) -> float:
        """Xác định khoảng cách chiều sâu trung bình theo trục Y từ đối tượng đến mắt quan sát."""
        num_points = len(self.rotated_points)
        if num_points == 0:
            return 0.0
        depth = sum(pt.y for pt in self.rotated_points)
        return depth / num_points

    @staticmethod
    def _subtract_vectors(a: Point3D, b: Point3D) -> Point3D:
        return Point3D(a.x - b.x, a.y - b.y, a.z - b.z)
