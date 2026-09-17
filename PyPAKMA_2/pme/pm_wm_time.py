"""
Ánh xạ 1:1 từ PMWMTime.java.
Container cho WidgetModel cùng với chỉ số thời gian vi phân (timeIndex).
"""
from typing import Optional
from model.widget_model import WidgetModel


class PMWMTime:
    """
    Container cho WidgetModel cùng với chỉ số thời gian vi phân (Ánh xạ từ PMWMTime.java).
    """
    def __init__(self, wm: Optional[WidgetModel] = None, time_index: int = 0):
        self.wm: Optional[WidgetModel] = wm
        self.time_index: int = time_index

    def get_wm(self) -> Optional[WidgetModel]:
        return self.wm

    def set_wm(self, wm: WidgetModel):
        self.wm = wm

    def get_time_index(self) -> int:
        return self.time_index

    def set_time_index(self, time_index: int):
        self.time_index = time_index
