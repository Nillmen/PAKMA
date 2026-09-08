"""
Ánh xạ từ Document.java.
Đại diện cho toàn bộ tệp dự án PAKMA (.pm / .xml) chứa Model, Script PASCL, và Cấu hình Hoạt họa.
"""
from model.model import Model
from model.notification_center import NotificationCenter


class Document:
    """
    Tài liệu làm việc chính của phiên làm việc (Ánh xạ từ Document.java).
    Bao gồm mô hình vật lý Model, mã kịch bản Script và đường dẫn file lưu trữ.
    """
    def __init__(self, file_path: str = ""):
        self.file_path: str = file_path
        self.is_dirty: bool = False
        self.model: Model = Model()
        self.script_content: str = ""
        self.animation_elements: list[dict] = []

    def mark_dirty(self):
        """Đánh dấu tài liệu có thay đổi chưa lưu."""
        self.is_dirty = True
        NotificationCenter.default_center().post_notification("document_dirty", self)

    def mark_clean(self):
        """Đánh dấu tài liệu đã được lưu."""
        self.is_dirty = False
        NotificationCenter.default_center().post_notification("document_clean", self)
