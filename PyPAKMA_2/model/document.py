"""
Ánh xạ từ Document.java.
Đại diện cho toàn bộ tệp dự án PAKMA (.pap / .pm / .xml) chứa Model vật lý, Script PASCL, và Cấu hình Hoạt họa.
Hỗ trợ đầy đủ siêu dữ liệu (metadata) và bảo toàn trạng thái 100% tương thích với Java JPAKMA.
"""
from typing import Any
from model.model import Model
from model.notification_center import NotificationCenter


class Document:
    """
    Tài liệu làm việc chính của phiên làm việc (Ánh xạ từ Document.java).
    Bao gồm siêu dữ liệu dự án, mô hình vật lý Model, mã kịch bản Script, các đối tượng hoạt họa Animation,
    và danh sách các kết nối mũi tên (kèm chốt bẻ góc via#).
    """
    def __init__(self, file_path: str = ""):
        self.file_path: str = file_path
        self.is_dirty: bool = False
        self.title: str = ""
        self.author: str = ""
        self.creator: str = "PyPAKMA 2"
        self.date: str = ""
        self.keywords: str = ""

        self.model: Model = Model()
        self.script_content: str = ""
        self.animation_elements: list[dict[str, Any]] = []
        self.connections_data: list[dict[str, Any]] = []
        self.raw_widgets: list[dict[str, Any]] = []

    def mark_dirty(self):
        """Đánh dấu tài liệu có thay đổi chưa lưu."""
        self.is_dirty = True
        NotificationCenter.default_center().post_notification("document_dirty", self)

    def mark_clean(self):
        """Đánh dấu tài liệu đã được lưu."""
        self.is_dirty = False
        NotificationCenter.default_center().post_notification("document_clean", self)

    def clear(self):
        """Xóa trắng nội dung tài liệu về trạng thái ban đầu."""
        self.file_path = ""
        self.is_dirty = False
        self.title = ""
        self.author = ""
        self.script_content = ""
        self.animation_elements.clear()
        self.connections_data.clear()
        self.raw_widgets.clear()
        self.model.clear()
        self.mark_clean()
