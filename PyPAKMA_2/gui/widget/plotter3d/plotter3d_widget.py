"""
Ánh xạ từ Plotter3DWidget.java & Engine3D.java.
Đồ thị 3D không gian hiển thị quỹ đạo 3 chiều của các vật thể mô phỏng.
"""
from gui.widget.widget import Widget


class Plotter3DWidget(Widget):
    """
    Widget đồ thị 3D không gian (Ánh xạ từ Plotter3DWidget.java).
    """
    def __init__(self, name: str = "plotter3d_1", parent=None, width: float = 240.0, height: float = 200.0):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()
