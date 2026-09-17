"""
Ánh xạ 1:1 từ PMModelsList.java.
Danh sách quản lý các WidgetModel theo từng phân loại Node trong mô hình PME.
Hỗ trợ thuật toán sắp xếp Topo (Topological Sort) cho các khối Function.
"""
from typing import Optional
from model.widget_model import WidgetModel
from model.document import Document
from pme.pm_connection_table import PMConnectionTable


class PMModelsList:
    """
    Danh sách các WidgetModel theo từng phân loại (Ánh xạ từ PMModelsList.java).
    Hỗ trợ sắp xếp Topo cho các khối Function.
    """
    def __init__(self):
        self.models: list[WidgetModel] = []
        self.v_from_wm: list[WidgetModel] = []
        self.v_to_wm: list[WidgetModel] = []

    def size(self) -> int:
        return len(self.models)

    def get(self, index: int) -> WidgetModel:
        return self.models[index]

    def contains(self, wm: WidgetModel) -> bool:
        if wm is None:
            return False
        return any(m == wm or m.name == wm.name for m in self.models)

    def add(self, wm: WidgetModel):
        if wm not in self.models:
            self.models.append(wm)

    def clear(self):
        self.models.clear()
        self.v_from_wm.clear()
        self.v_to_wm.clear()

    def build(self, doc: Document, class_suffix: str):
        """Thu thập các WidgetModel có class_name khớp với class_suffix."""
        self.clear()
        suffix_clean = class_suffix.lower().replace("widget", "")
        # Lấy từ doc.model.widgets
        if hasattr(doc, "model") and hasattr(doc.model, "widgets"):
            for wm in doc.model.widgets.values():
                w_type = (wm.widget_type or "").lower()
                cls_n = (wm.class_name or "").lower()
                if suffix_clean in w_type or suffix_clean in cls_n:
                    self.add(wm)

    def build_adopt(self, doc: Document, connection_table: PMConnectionTable, class_suffix: str):
        """Thu thập các node Adopt kèm node nguồn (from) và node đích (to)."""
        self.clear()
        suffix_clean = class_suffix.lower().replace("widget", "")
        if hasattr(doc, "model") and hasattr(doc.model, "widgets"):
            for wm in doc.model.widgets.values():
                w_type = (wm.widget_type or "").lower()
                cls_n = (wm.class_name or "").lower()
                if suffix_clean in w_type or suffix_clean in cls_n:
                    self.add(wm)
                    # Tìm from_wm
                    from_wm = wm
                    for idx in range(connection_table.size()):
                        cv = connection_table.get(idx)
                        if cv.to_cv_contains(wm):
                            from_wm = cv.get_wm()
                            break
                    self.v_from_wm.append(from_wm)

                    # Tìm to_wm
                    to_wm = wm
                    idx_wm = connection_table.index_of_wm(wm)
                    if idx_wm > -1 and connection_table.get(idx_wm).to_cv:
                        to_wm = connection_table.get(idx_wm).to_cv[0]
                    self.v_to_wm.append(to_wm)

    def swap(self, i: int, j: int):
        self.models[i], self.models[j] = self.models[j], self.models[i]

    def sort(self, connection_table: PMConnectionTable):
        """
        Sắp xếp Topo (Topological Sort) thứ tự đánh giá của danh sách Function
        (Ánh xạ 1:1 từ thuật toán Bubble-Sort trong PMModelsList.sort của Java).
        """
        n = len(self.models)
        for a in range(n):
            for b in range(a, n):
                wm_a = self.models[a]
                wm_b = self.models[b]
                idx_a = connection_table.index_of_wm(wm_a)
                idx_b = connection_table.index_of_wm(wm_b)

                # Điều kiện 1: wm_a nằm trong Dependents1 của wm_b và ngược lại không
                if (connection_table.contains_wm_at_index(wm_a, idx_b, 1) and
                        not connection_table.contains_wm_at_index(wm_b, idx_a, 1)):
                    self.swap(a, b)
                else:
                    # Điều kiện 2: wm_a nằm trong Dependents2 của wm_b
                    if (connection_table.contains_wm_at_index(wm_a, idx_b, 2) and
                            not connection_table.contains_wm_at_index(wm_b, idx_b, 2)):
                        self.swap(a, b)
                    else:
                        # Điều kiện 3: wm_a nằm trong Dependents3 của wm_b
                        if (connection_table.contains_wm_at_index(wm_a, idx_b, 3) and
                                not connection_table.contains_wm_at_index(wm_b, idx_a, 3)):
                            self.swap(a, b)
