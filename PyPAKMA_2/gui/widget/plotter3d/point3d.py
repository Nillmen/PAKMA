"""
Ánh xạ 1:1 từ Point3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Đại diện cho một điểm trong không gian 3 chiều với tọa độ thuần nhất (Homogeneous Coordinates).
"""
import math
from typing import Optional


class Point3D:
    """
    Điểm trong không gian 3 chiều với tọa độ thuần nhất (x, y, z, w).
    Ánh xạ từ Point3D.java.
    """
    def __init__(self, x: float = 0.0, y: float = 0.0, z: float = 0.0, w: float = 1.0):
        if isinstance(x, Point3D):
            other = x
            self.x = float(other.x)
            self.y = float(other.y)
            self.z = float(other.z)
            self.w = float(other.w)
        else:
            self.x = float(x)
            self.y = float(y)
            self.z = float(z)
            self.w = float(w)

    def clone(self) -> 'Point3D':
        return Point3D(self.x, self.y, self.z, self.w)

    def get_x(self) -> float:
        return self.x

    def get_y(self) -> float:
        return self.y

    def get_z(self) -> float:
        return self.z

    def get_w(self) -> float:
        return self.w

    def getX(self) -> float:
        return self.x

    def getY(self) -> float:
        return self.y

    def getZ(self) -> float:
        return self.z

    def getW(self) -> float:
        return self.w

    def set(self, x: float, y: float, z: float):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def set_x(self, x: float):
        self.x = float(x)

    def set_y(self, y: float):
        self.y = float(y)

    def set_z(self, z: float):
        self.z = float(z)

    def set_w(self, w: float):
        self.w = float(w)

    def setX(self, x: float):
        self.x = float(x)

    def setY(self, y: float):
        self.y = float(y)

    def setZ(self, z: float):
        self.z = float(z)

    def setW(self, w: float):
        self.w = float(w)

    @classmethod
    def skalar_mul(cls, p1: 'Point3D', p2: 'Point3D') -> float:
        """Tích vô hướng của hai vector (skalarMul trong Java)."""
        return float((p1.x * p2.x) + (p1.y * p2.y) + (p1.z * p2.z))

    @classmethod
    def skalarMul(cls, p1: 'Point3D', p2: 'Point3D') -> float:
        return cls.skalar_mul(p1, p2)

    def norm(self):
        """Chuẩn hóa vector về độ dài 1 (Unit Vector)."""
        betrag = math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)
        if betrag > 1e-12:
            self.x = self.x / betrag
            self.y = self.y / betrag
            self.z = self.z / betrag

    def __repr__(self) -> str:
        return f"Point3D({self.x:.3f}, {self.y:.3f}, {self.z:.3f}, {self.w:.3f})"
