"""
Package `model` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.model`).
Quản lý tầng dữ liệu của ứng dụng PAKMA:
- Document: Phiên làm việc và tài liệu tệp tin.
- Model: Cấu trúc mô hình bài toán vật lý, biến và liên kết quan hệ.
- WidgetModel: Mô hình dữ liệu phi giao diện của từng Node.
- NotificationCenter: Hệ thống phân phối thông báo Observer Pattern.
- DocumentReader, DocumentWriter: Trình đọc và ghi tệp XML định dạng chuẩn .pm.
"""
from model.notification_center import NotificationCenter
from model.widget_model import WidgetModel
from model.settings_model import SettingsModel
from model.model import Model
from model.document import Document
from model.document_reader import DocumentReader
from model.document_writer import DocumentWriter

__all__ = [
    "NotificationCenter",
    "WidgetModel",
    "SettingsModel",
    "Model",
    "Document",
    "DocumentReader",
    "DocumentWriter",
]
