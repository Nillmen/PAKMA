"""
Ánh xạ từ Plotter3DWidget.java & Engine3D.java.
Đồ thị 3D không gian hiển thị quỹ đạo 3 chiều của các vật thể mô phỏng.
"""
from gui.widget.widget import Widget
from util.constants import (
    PLOTTER3D_PREFIX, PLOTTER3D_DEFAULT_WIDTH, PLOTTER3D_DEFAULT_HEIGHT
)


class Plotter3DWidget(Widget):
    """
    Widget đồ thị 3D không gian (Ánh xạ từ Plotter3DWidget.java).
    """
    PREFIX = PLOTTER3D_PREFIX

    def __init__(self, name: str = f"{PLOTTER3D_PREFIX}1", parent=None,
                 width: float = PLOTTER3D_DEFAULT_WIDTH, height: float = PLOTTER3D_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()
