"""
Ánh xạ 1:1 từ Polygon3DComparator.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Bộ so sánh phục vụ thuật toán Painter's Algorithm: sắp xếp đa giác theo thứ tự độ sâu giảm dần.
"""
from typing import Any
from gui.widget.plotter3d.polygon3d import Polygon3D


class Polygon3DComparator:
    """
    So sánh hai Polygon3D theo độ sâu depth (Ánh xạ từ Polygon3DComparator.java).
    Đa giác ở xa hơn (depth lớn hơn) sẽ được vẽ trước, đa giác ở gần (depth nhỏ hơn) sẽ được vẽ đè lên trên.
    """
    @staticmethod
    def compare(t1: Polygon3D, t2: Polygon3D) -> int:
        diff = t2.get_depth() - t1.get_depth()
        if diff == 0:
            return 0
        return 1 if diff > 0 else -1

    @staticmethod
    def sort_key(poly: Polygon3D) -> float:
        """Khóa sắp xếp Python: -depth để đối tượng có depth lớn nhất (ở xa nhất) xếp đầu tiên."""
        return -poly.get_depth()
