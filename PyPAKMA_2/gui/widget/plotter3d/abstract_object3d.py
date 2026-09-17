"""
Ánh xạ 1:1 từ AbstractObject3D.java trong de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.
Lớp cơ sở trừu tượng cho tất cả các đối tượng hình học 3 chiều.
"""
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from PyQt6.QtGui import QPainter
from gui.widget.plotter3d.transform3d import Transform3D

if TYPE_CHECKING:
    from gui.widget.plotter3d.engine3d import Engine3D


class AbstractObject3D(ABC):
    """
    Lớp cơ sở cho các đối tượng không gian 3 chiều (Ánh xạ từ AbstractObject3D.java).
    Chứa tham chiếu đến Engine3D và ma trận biến đổi Transform3D hiện tại.
    """
    def __init__(self, engine: 'Engine3D'):
        self.e: 'Engine3D' = engine
        self.tr: Transform3D = Transform3D()

    def transform(self, tr: Transform3D):
        """Áp dụng ma trận biến đổi không gian cho đối tượng."""
        self.tr = tr

    @abstractmethod
    def draw(self, painter: QPainter):
        """Vẽ đối tượng 3 chiều lên ngữ cảnh đồ họa QPainter."""
        pass
