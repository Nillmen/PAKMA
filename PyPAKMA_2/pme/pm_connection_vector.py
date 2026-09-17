"""
Ánh xạ 1:1 từ PMConnectionVector.java.
Đại diện cho một node nguồn và danh sách các node đích nhận liên kết từ nó trong sơ đồ mô hình vật lý PME.
"""
from typing import Optional
from model.widget_model import WidgetModel


class PMConnectionVector:
    """
    Đại diện cho một node nguồn và danh sách các node đích nhận liên kết từ nó
    (Ánh xạ từ PMConnectionVector.java).
    """
    def __init__(self, wm: WidgetModel):
        self.wm: WidgetModel = wm
        self.to_cv: list[WidgetModel] = []
        self.list_of_dependents_1: list[WidgetModel] = []  # Chỉ chứa PMFunctionWidget
        self.list_of_dependents_2: list[WidgetModel] = []  # PMFunctionWidget + PMAdoptWidget
        self.list_of_dependents_3: list[WidgetModel] = []  # Function + Adopt + Cumulate
        self.list_of_dependents_4: list[WidgetModel] = []  # Phụ thuộc bắt nguồn từ Variation

    def wm_is(self, other_wm: WidgetModel) -> bool:
        if self.wm is None or other_wm is None:
            return False
        return self.wm == other_wm or self.wm.name == other_wm.name

    def to_cv_contains(self, other_wm: WidgetModel) -> bool:
        if other_wm is None:
            return False
        return any(m == other_wm or m.name == other_wm.name for m in self.to_cv)

    def get_wm(self) -> WidgetModel:
        return self.wm

    def get_to_cv(self) -> list[WidgetModel]:
        return self.to_cv
