"""
Ánh xạ 1:1 từ PMWMTimeVector.java.
Quản lý cấp độ chỉ số thời gian (time_index) cho các PM Node trong mô hình PME.
Xác định bậc vi phân cao nhất (maxTime).
"""
from typing import Optional
from model.widget_model import WidgetModel
from model.document import Document
from pme.pm_connection_table import PMConnectionTable


class PMWMTimeVector:
    """
    Quản lý cấp độ chỉ số thời gian (time_index) cho các PM Node (Ánh xạ từ PMWMTimeVector.java).
    Xác định bậc vi phân cao nhất (maxTime).
    """
    def __init__(self):
        self.time_indices: dict[str, int] = {}

    def get_time_index(self, wm: WidgetModel) -> int:
        if wm is None:
            return 0
        return self.time_indices.get(wm.name, 0)

    def set_time_index(self, wm: WidgetModel, value: int):
        if wm is not None:
            self.time_indices[wm.name] = value

    def inc_time_index(self, wm: WidgetModel, amount: int = 1):
        if wm is not None:
            cur = self.get_time_index(wm)
            self.set_time_index(wm, cur + amount)

    def setup_time(self, connection_table: PMConnectionTable):
        """Thiết lập chỉ số thời gian từ ListOfDependents4."""
        for idx in range(connection_table.size()):
            cv = connection_table.get(idx)
            for wm in cv.list_of_dependents_4:
                t = (wm.widget_type or "").lower()
                if "variation" in t:
                    self.inc_time_index(wm, 1)

    def setup_dependents_time(self, connection_table: PMConnectionTable):
        """Thiết lập chỉ số thời gian cho các đại lượng phụ thuộc."""
        for idx in range(connection_table.size()):
            cv = connection_table.get(idx)
            wm_v = cv.get_wm()
            t_v = (wm_v.widget_type or "").lower()
            if "variation" in t_v:
                ti_v = self.get_time_index(wm_v)
                for wm in cv.list_of_dependents_4:
                    t_dep = (wm.widget_type or "").lower()
                    if "variation" not in t_dep:
                        if ti_v >= self.get_time_index(wm):
                            self.set_time_index(wm, ti_v + 1)

    def get_max_time(self, doc: Document) -> int:
        """Tính toán chỉ số thời gian cực đại (maxTime)."""
        max_val = 0
        for wm in doc.model.widgets.values():
            idx = self.get_time_index(wm)
            t = (wm.widget_type or "").lower()
            if "variation" in t:
                idx += 1
            if idx > max_val:
                max_val = idx
        return max_val

    def build(self, doc: Document, connection_table: PMConnectionTable) -> int:
        """Khởi tạo toàn bộ chỉ số thời gian và trả về maxTime."""
        self.time_indices.clear()
        if hasattr(doc, "model") and hasattr(doc.model, "widgets"):
            for wm in doc.model.widgets.values():
                self.time_indices[wm.name] = 0

        self.setup_time(connection_table)
        self.setup_dependents_time(connection_table)
        return self.get_max_time(doc)
