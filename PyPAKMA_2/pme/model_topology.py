"""
Ánh xạ 1:1 từ ModelTopology.java trong JPAKMA.
Bộ phân tích tô-pô mô hình vật lý trung tâm (ModelTopology Coordinator).
Điều phối bảng nối dây, phân loại 8 loại PM Node, sắp xếp thứ tự đánh giá không trễ pha,
tính toán chỉ số vi phân thời gian và kiểm tra tính nhất quán trước khi giải số.
"""
from typing import Optional, Any
from model.widget_model import WidgetModel
from model.document import Document
from pme.pm_connection_vector import PMConnectionVector
from pme.pm_connection_table import PMConnectionTable
from pme.pm_models_list import PMModelsList
from pme.pm_wm_time import PMWMTime
from pme.pm_wm_time_vector import PMWMTimeVector

__all__ = [
    "ModelTopology",
    "PMConnectionVector",
    "PMConnectionTable",
    "PMModelsList",
    "PMWMTime",
    "PMWMTimeVector",
]


class ModelTopology:
    """
    Bộ phân tích tô-pô mô hình vật lý trung tâm (Ánh xạ từ ModelTopology.java).
    Điều phối bảng nối dây, phân loại 8 loại PM Node, sắp xếp thứ tự đánh giá,
    tính toán chỉ số vi phân và kiểm tra tính nhất quán trước khi giải số.
    """
    def __init__(self, doc: Optional[Document] = None):
        self.connection_table = PMConnectionTable()
        self.list_of_functions = PMModelsList()
        self.list_of_variations = PMModelsList()
        self.list_of_cumulates = PMModelsList()
        self.list_of_adopts = PMModelsList()
        self.list_of_constants = PMModelsList()
        self.list_of_measures = PMModelsList()
        self.list_of_steers = PMModelsList()
        self.list_of_triggers = PMModelsList()

        self.pm_wm_time_list = PMWMTimeVector()
        self.max_time: int = 0
        self.error_cycles: int = 0
        self.error_time_inconsistencies: int = 0

        # Tương thích với interface cũ (nếu truyền danh sách connections thô)
        if doc is not None:
            self.build_lists(doc)

    def build_lists(self, doc: Document):
        """
        Khởi tạo toàn bộ các bảng và danh sách từ Document (Ánh xạ 1:1 từ ModelTopology.buildLists).
        """
        # 1. Xây dựng bảng nối dây From - To
        self.connection_table.build(doc)

        # 2. Xây dựng danh sách phụ thuộc và kiểm tra Zirkelschluss & Zeitinkonsistenz
        self.error_cycles, self.error_time_inconsistencies = self.connection_table.build_lists()

        # 3. Phân loại 8 nhóm PM Node
        self.list_of_functions.build(doc, "PMFunctionWidget")
        self.list_of_variations.build(doc, "PMVariationWidget")
        self.list_of_cumulates.build(doc, "PMCumulateWidget")
        self.list_of_adopts.build_adopt(doc, self.connection_table, "PMAdoptWidget")
        self.list_of_constants.build(doc, "PMConstantWidget")
        self.list_of_measures.build(doc, "PMMeasureWidget")
        self.list_of_steers.build(doc, "PMSteerWidget")
        self.list_of_triggers.build(doc, "PMTriggerWidget")

        # 4. Sắp xếp tô-pô danh sách các hàm Function
        self.list_of_functions.sort(self.connection_table)

        # 5. Tính toán chỉ số thời gian vi phân và maxTime
        self.max_time = self.pm_wm_time_list.build(doc, self.connection_table)

    #: Callback hiển thị hộp thoại lỗi nhất quán, do lớp GUI gán vào:
    #: factory(iCS, iTI, parent) -> None. Tầng PME không tự import dialog.
    consistency_dialog_factory = None

    def check_consistency(self, show_dialog: bool = False, parent=None) -> bool:
        """
        Kiểm tra xem mô hình có đạt tính nhất quán không.
        Nếu vi phạm và có factory do GUI gán, gọi factory để hiển thị lỗi.
        """
        total_errors = self.error_cycles + self.error_time_inconsistencies
        if total_errors > 0:
            factory = self.consistency_dialog_factory
            if show_dialog and callable(factory):
                try:
                    factory(
                        self.error_cycles,
                        self.error_time_inconsistencies,
                        parent
                    )
                except Exception:
                    pass
            return False
        return True

    def has_cycle(self) -> bool:
        """Kiểm tra xem mô hình có bị vòng lặp tuần hoàn đại số cấm không."""
        return self.error_cycles > 0

    def sort(self, node_names: list[str]) -> list[str]:
        """
        Sắp xếp thứ tự các node theo luồng tính toán từ nguồn tới đích (Backward compatibility).
        """
        sorted_func_names = [wm.name for wm in self.list_of_functions.models]
        result = []
        # Cho các hàm theo thứ tự Topo đã sắp xếp
        for name in sorted_func_names:
            if name in node_names:
                result.append(name)
        # Các node còn lại giữ nguyên
        for name in node_names:
            if name not in result:
                result.append(name)
        return result
