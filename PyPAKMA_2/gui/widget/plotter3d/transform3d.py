"""
Ánh xạ 1:1 từ Transform3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Quản lý các phép biến đổi hình học không gian 3 chiều qua ma trận 4x4 (Rotation, Translation).
"""
import math
from typing import List, Optional
from gui.widget.plotter3d.point3d import Point3D


class Transform3D:
    """
    Ma trận biến đổi 3 chiều thuần nhất 4x4 (Ánh xạ từ Transform3D.java).
    Hỗ trợ quay quanh các trục tọa độ X, Y, Z và tịnh tiến không gian.
    """
    def __init__(self, matrix: Optional[List[List[float]]] = None):
        if matrix is not None:
            self.transform_matrix: List[List[float]] = [row[:] for row in matrix]
        else:
            self.transform_matrix: List[List[float]] = self.get_identity()

    @staticmethod
    def get_identity() -> List[List[float]]:
        """Tạo ma trận đơn vị 4x4."""
        return [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0]
        ]

    def concatenate(self, tr: 'Transform3D'):
        """Verknüpft zwei Transformationen (Ghép biến đổi)."""
        self.transform_matrix = self._m_mul(self.transform_matrix, tr.transform_matrix)

    @classmethod
    def get_rotate_x(cls, angle_x: float) -> 'Transform3D':
        """Tạo ma trận quay quanh trục X theo độ (getRotateX)."""
        rad = math.radians(angle_x)
        c = math.cos(rad)
        s = math.sin(rad)
        matrix = cls.get_identity()
        matrix[1][1] = c
        matrix[2][1] = -s
        matrix[1][2] = s
        matrix[2][2] = c
        return Transform3D(matrix)

    @classmethod
    def getRotateX(cls, angle_x: float) -> 'Transform3D':
        return cls.get_rotate_x(angle_x)

    @classmethod
    def get_rotate_y(cls, angle_y: float) -> 'Transform3D':
        """Tạo ma trận quay quanh trục Y theo độ (getRotateY)."""
        rad = math.radians(angle_y)
        c = math.cos(rad)
        s = math.sin(rad)
        matrix = cls.get_identity()
        matrix[0][0] = c
        matrix[2][0] = s
        matrix[0][2] = -s
        matrix[2][2] = c
        return Transform3D(matrix)

    @classmethod
    def getRotateY(cls, angle_y: float) -> 'Transform3D':
        return cls.get_rotate_y(angle_y)

    @classmethod
    def get_rotate_z(cls, angle_z: float) -> 'Transform3D':
        """Tạo ma trận quay quanh trục Z theo độ (getRotateZ)."""
        rad = math.radians(angle_z)
        c = math.cos(rad)
        s = math.sin(rad)
        matrix = cls.get_identity()
        matrix[0][0] = c
        matrix[1][0] = -s
        matrix[0][1] = s
        matrix[1][1] = c
        return Transform3D(matrix)

    @classmethod
    def getRotateZ(cls, angle_z: float) -> 'Transform3D':
        return cls.get_rotate_z(angle_z)

    @classmethod
    def get_translate(cls, dx: float, dy: float, dz: float) -> 'Transform3D':
        """Tạo ma trận tịnh tiến (getTranslate)."""
        matrix = cls.get_identity()
        matrix[0][3] = float(dx)
        matrix[1][3] = float(dy)
        matrix[2][3] = float(dz)
        return Transform3D(matrix)

    @classmethod
    def getTranslate(cls, dx: float, dy: float, dz: float) -> 'Transform3D':
        return cls.get_translate(dx, dy, dz)

    def rotate_x(self, angle_x: float):
        """Thêm phép quay quanh trục X."""
        tr = self.get_rotate_x(angle_x)
        self.concatenate(tr)

    def rotateX(self, angle_x: float):
        self.rotate_x(angle_x)

    def rotate_y(self, angle_y: float):
        """Thêm phép quay quanh trục Y."""
        tr = self.get_rotate_y(angle_y)
        self.concatenate(tr)

    def rotateY(self, angle_y: float):
        self.rotate_y(angle_y)

    def rotate_z(self, angle_z: float):
        """Thêm phép quay quanh trục Z."""
        tr = self.get_rotate_z(angle_z)
        self.concatenate(tr)

    def rotateZ(self, angle_z: float):
        self.rotate_z(angle_z)

    def translate(self, dx: float, dy: float, dz: float):
        """Thêm phép tịnh tiến."""
        tr = self.get_translate(dx, dy, dz)
        self.concatenate(tr)

    def transform(self, src: Point3D) -> Point3D:
        """Áp dụng biến đổi ma trận lên một Point3D."""
        src_array = [src.x, src.y, src.z, src.w]
        dest_array = [0.0, 0.0, 0.0, 0.0]

        for i in range(4):
            val = 0.0
            row = self.transform_matrix[i]
            for j in range(4):
                val += row[j] * src_array[j]
            dest_array[i] = val

        return Point3D(dest_array[0], dest_array[1], dest_array[2], dest_array[3])

    @staticmethod
    def _m_mul(m1: List[List[float]], m2: List[List[float]]) -> List[List[float]]:
        """Nhân hai ma trận 4x4 khớp 1:1 theo công thức Java mMul."""
        result = [
            [0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 0.0]
        ]
        for i in range(4):
            for j in range(4):
                val = 0.0
                for k in range(4):
                    val += m1[k][j] * m2[i][k]
                result[i][j] = val
        return result
