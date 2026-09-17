"""
Ánh xạ 1:1 từ Graph3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Biểu diễn bề mặt đồ thị 3 chiều được tam giác hóa từ ma trận số liệu z = f(x, y).
"""
from typing import List, Optional
from PyQt6.QtGui import QPainter

from gui.widget.plotter3d.point3d import Point3D
from gui.widget.plotter3d.transform3d import Transform3D
from gui.widget.plotter3d.abstract_object3d import AbstractObject3D
from gui.widget.plotter3d.polygon3d import Polygon3D
from gui.widget.plotter3d.polygon3d_comparator import Polygon3DComparator
from gui.widget.plotter3d.engine3d import Engine3D
from util.constants import (
    PLOTTER3D_MESH_SIZE, ENGINE3D_FLAT_SHADING
)


class Graph3D(AbstractObject3D):
    """
    Đồ thị không gian 3 chiều (Ánh xạ từ Graph3D.java).
    Nhận ma trận dữ liệu z = f(x, y), sinh lưới điểm Point3D và mảng tam giác Polygon3D.
    Sắp xếp các tam giác theo độ sâu (Painter's Algorithm) để vẽ bề mặt khử nét khuất hoàn hảo.
    """
    def __init__(self, engine: Engine3D, draw_mode: int = ENGINE3D_FLAT_SHADING,
                 wert_array: Optional[List[List[float]]] = None):
        super().__init__(engine)
        self.draw_mode: int = draw_mode
        self.num_x: int = len(wert_array) if wert_array and len(wert_array) > 0 else 10
        self.num_y: int = len(wert_array[0]) if wert_array and len(wert_array[0]) > 0 else 10

        self.graph_points: List[List[Point3D]] = []
        self.graph_polygons: List[Polygon3D] = []

        self._init_graph()
        if wert_array:
            self.update_data(wert_array)

    def _init_graph(self):
        """Khởi tạo mảng điểm và mảng đa giác tam giác."""
        self.graph_points = [
            [Point3D(0.0, 0.0, 0.0) for _ in range(self.num_y)]
            for _ in range(self.num_x)
        ]
        self._generate_polygons()

    def _generate_polygons(self):
        """
        Chia mỗi ô vuông trong lưới điểm thành 2 tam giác để đảm bảo tính đồng phẳng:
        Tam giác 1: (x, y) -> (x+1, y) -> (x+1, y+1)
        Tam giác 2: (x, y) -> (x+1, y+1) -> (x, y+1)
        """
        polygons = []
        for y in range(self.num_y - 1):
            for x in range(self.num_x - 1):
                p1 = [
                    self.graph_points[x][y],
                    self.graph_points[x + 1][y],
                    self.graph_points[x + 1][y + 1]
                ]
                polygons.append(Polygon3D(self.e, self.draw_mode, p1))

                p2 = [
                    self.graph_points[x][y],
                    self.graph_points[x + 1][y + 1],
                    self.graph_points[x][y + 1]
                ]
                polygons.append(Polygon3D(self.e, self.draw_mode, p2))

        self.graph_polygons = polygons

    def update_data(self, wert_array: List[List[float]]):
        """Cập nhật dữ liệu từ ma trận đo z = f(x, y) (updateData trong Java)."""
        if not wert_array or len(wert_array) == 0 or len(wert_array[0]) == 0:
            return

        array_x = len(wert_array)
        array_y = len(wert_array[0])

        if self.num_x != array_x or self.num_y != array_y:
            self.num_x = array_x
            self.num_y = array_y
            self._init_graph()

        step_size = PLOTTER3D_MESH_SIZE / float(self.num_x - 1)
        width_half = PLOTTER3D_MESH_SIZE / 2.0
        depth_half = (step_size * float(self.num_y - 1)) / 2.0

        for y in range(self.num_y):
            for x in range(self.num_x):
                x_kor = (step_size * x) - width_half
                y_kor = (step_size * y) - depth_half
                z_kor = float(wert_array[x][y]) * step_size
                self.graph_points[x][y].set(x_kor, y_kor, z_kor)

    def draw(self, painter: QPainter):
        """
        Biến đổi không gian, sắp xếp theo thuật toán Painter's Algorithm và vẽ từng tam giác.
        """
        # 1. Biến đổi tất cả đa giác trước
        for poly in self.graph_polygons:
            poly.transform(self.tr)

        # 2. Sắp xếp theo chiều sâu depth giảm dần (từ xa tới gần)
        sorted_polys = sorted(self.graph_polygons, key=Polygon3DComparator.sort_key)

        # 3. Vẽ từng tam giác đã được khử mặt khuất
        for poly in sorted_polys:
            poly.draw(painter)
