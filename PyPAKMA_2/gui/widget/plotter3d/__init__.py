"""
Package `gui.widget.plotter3d` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui.widget.plotter3d`).
Cung cấp các widget và phân hệ động cơ đồ họa không gian 3 chiều.
"""
from gui.widget.plotter3d.point3d import Point3D
from gui.widget.plotter3d.transform3d import Transform3D
from gui.widget.plotter3d.abstract_object3d import AbstractObject3D
from gui.widget.plotter3d.polygon3d import Polygon3D
from gui.widget.plotter3d.polygon3d_comparator import Polygon3DComparator
from gui.widget.plotter3d.engine3d import Engine3D
from gui.widget.plotter3d.scale3d import Scale3D
from gui.widget.plotter3d.graph3d import Graph3D
from gui.widget.plotter3d.plotter3d_widget import Plotter3DWidget

__all__ = [
    "Point3D",
    "Transform3D",
    "AbstractObject3D",
    "Polygon3D",
    "Polygon3DComparator",
    "Engine3D",
    "Scale3D",
    "Graph3D",
    "Plotter3DWidget",
]
