"""
Ánh xạ 1:1 từ Scale3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Biểu diễn khung hộp hệ tọa độ 3 chiều với lưới vạch chia (ticks) trên các mặt phẳng quay lưng (back walls).
"""
from typing import List
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtCore import Qt

from gui.widget.plotter3d.point3d import Point3D
from gui.widget.plotter3d.transform3d import Transform3D
from gui.widget.plotter3d.abstract_object3d import AbstractObject3D
from gui.widget.plotter3d.polygon3d import Polygon3D
from gui.widget.plotter3d.engine3d import Engine3D
from util.constants import (
    PLOTTER3D_MESH_SIZE, PLOTTER3D_DEFAULT_TICKS, PLOTTER3D_COLOR_SCALE_DEFAULT
)


class Scale3D(AbstractObject3D):
    """
    Hệ tọa độ hộp 3 chiều (Ánh xạ từ Scale3D.java).
    Khung lập phương bao gồm 6 mặt phẳng Face3D với lưới vạch chia.
    Chỉ hiển thị các mặt quay lưng về phía sau (normal.y > 0) để làm nền chuẩn cho đồ thị.
    """
    def __init__(self, engine: Engine3D, x_ticks: int = PLOTTER3D_DEFAULT_TICKS,
                 y_ticks: int = PLOTTER3D_DEFAULT_TICKS, z_ticks: int = PLOTTER3D_DEFAULT_TICKS):
        super().__init__(engine)
        self.x_ticks: int = x_ticks
        self.y_ticks: int = y_ticks
        self.z_ticks: int = z_ticks

        ms = PLOTTER3D_MESH_SIZE / 2.0  # 500.0

        # 8 đỉnh của khối lập phương bao quanh
        self.scale_points: List[Point3D] = [
            Point3D(-ms, -ms, -ms),  # 0
            Point3D( ms, -ms, -ms),  # 1
            Point3D( ms,  ms, -ms),  # 2
            Point3D(-ms,  ms, -ms),  # 3
            Point3D(-ms, -ms,  ms),  # 4
            Point3D( ms, -ms,  ms),  # 5
            Point3D( ms,  ms,  ms),  # 6
            Point3D(-ms,  ms,  ms),  # 7
        ]

        sp = self.scale_points
        # 6 mặt của khối lập phương (Face3D)
        self.scale_faces: List['Face3D'] = [
            Face3D(self.e, [sp[0], sp[1], sp[2], sp[3]], x_ticks, y_ticks),  # Unten (Đáy)
            Face3D(self.e, [sp[3], sp[2], sp[6], sp[7]], x_ticks, z_ticks),  # Hinten (Sau)
            Face3D(self.e, [sp[0], sp[3], sp[7], sp[4]], y_ticks, z_ticks),  # Links (Trái)
            Face3D(self.e, [sp[4], sp[7], sp[6], sp[5]], x_ticks, y_ticks),  # Oben (Đỉnh)
            Face3D(self.e, [sp[0], sp[4], sp[5], sp[1]], x_ticks, z_ticks),  # Vorne (Trước)
            Face3D(self.e, [sp[1], sp[5], sp[6], sp[2]], y_ticks, z_ticks),  # Rechts (Phải)
        ]

    def draw(self, painter: QPainter, color: QColor = None):
        """Vẽ các vách lưới phía sau của hộp tọa độ (khớp 1:1 Scale3D.java)."""
        pen_col = QColor(color) if (isinstance(color, QColor) and color.isValid()) else QColor(PLOTTER3D_COLOR_SCALE_DEFAULT)
        pen = QPen(pen_col, 1.0, Qt.PenStyle.SolidLine)
        pen.setCosmetic(True)
        painter.setPen(pen)

        for f in self.scale_faces:
            f.transform(self.tr)
            # Chỉ vẽ các mặt quay lưng về phía sau (normal.y > 0)
            if f.get_normal().y > 0:
                f.draw(painter)


class Face3D(Polygon3D):
    """
    Một mặt phẳng kèm lưới vạch chia trong hệ tọa độ 3D (Ánh xạ từ inner class Face3D trong Scale3D.java).
    """
    def __init__(self, engine: Engine3D, face_points: List[Point3D], u_ticks: int, v_ticks: int):
        super().__init__(engine, Engine3D.WIREFRAME, face_points)
        self.u_ticks = max(1, u_ticks)
        self.v_ticks = max(1, v_ticks)

        self.u_points: List[Point3D] = []
        self.v_points: List[Point3D] = []
        self.u_points_rot: List[Point3D] = []
        self.v_points_rot: List[Point3D] = []

        # Tính bước nhảy theo hướng U
        u_x_inc_down = (face_points[1].x - face_points[0].x) / float(self.u_ticks)
        u_x_inc_up   = (face_points[2].x - face_points[3].x) / float(self.u_ticks)
        u_y_inc_down = (face_points[1].y - face_points[0].y) / float(self.u_ticks)
        u_y_inc_up   = (face_points[2].y - face_points[3].y) / float(self.u_ticks)
        u_z_inc_down = (face_points[1].z - face_points[0].z) / float(self.u_ticks)
        u_z_inc_up   = (face_points[2].z - face_points[3].z) / float(self.u_ticks)

        # Tính bước nhảy theo hướng V
        v_x_inc_down = (face_points[3].x - face_points[0].x) / float(self.v_ticks)
        v_x_inc_up   = (face_points[2].x - face_points[1].x) / float(self.v_ticks)
        v_y_inc_down = (face_points[3].y - face_points[0].y) / float(self.v_ticks)
        v_y_inc_up   = (face_points[2].y - face_points[1].y) / float(self.v_ticks)
        v_z_inc_down = (face_points[3].z - face_points[0].z) / float(self.v_ticks)
        v_z_inc_up   = (face_points[2].z - face_points[1].z) / float(self.v_ticks)

        # Sinh các cặp điểm đầu-cuối cho lưới U
        for i in range(self.u_ticks + 1):
            p_start = Point3D(
                face_points[0].x + i * u_x_inc_down,
                face_points[0].y + i * u_y_inc_down,
                face_points[0].z + i * u_z_inc_down
            )
            p_end = Point3D(
                face_points[3].x + i * u_x_inc_up,
                face_points[3].y + i * u_y_inc_up,
                face_points[3].z + i * u_z_inc_up
            )
            self.u_points.append(p_start)
            self.u_points.append(p_end)
            self.u_points_rot.append(p_start.clone())
            self.u_points_rot.append(p_end.clone())

        # Sinh các cặp điểm đầu-cuối cho lưới V
        for i in range(self.v_ticks + 1):
            p_start = Point3D(
                face_points[0].x + i * v_x_inc_down,
                face_points[0].y + i * v_y_inc_down,
                face_points[0].z + i * v_z_inc_down
            )
            p_end = Point3D(
                face_points[1].x + i * v_x_inc_up,
                face_points[1].y + i * v_y_inc_up,
                face_points[1].z + i * v_z_inc_up
            )
            self.v_points.append(p_start)
            self.v_points.append(p_end)
            self.v_points_rot.append(p_start.clone())
            self.v_points_rot.append(p_end.clone())

    def transform(self, tr: Transform3D):
        super().transform(tr)
        self.u_points_rot = self.e.transform_points(self.u_points, self.tr)
        self.v_points_rot = self.e.transform_points(self.v_points, self.tr)

    def draw(self, painter: QPainter):
        """Vẽ các đường lưới U và V của mặt phẳng."""
        # Đường lưới U
        for i in range(0, len(self.u_points_rot) - 1, 2):
            p1 = self.e.project(self.u_points_rot[i])
            p2 = self.e.project(self.u_points_rot[i + 1])
            painter.drawLine(p1, p2)

        # Đường lưới V
        for i in range(0, len(self.v_points_rot) - 1, 2):
            p1 = self.e.project(self.v_points_rot[i])
            p2 = self.e.project(self.v_points_rot[i + 1])
            painter.drawLine(p1, p2)
