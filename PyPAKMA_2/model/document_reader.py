"""
Ánh xạ từ DocumentReader.java.
Phân tích cú pháp tệp XML (.pm) của dự án JPAKMA gốc và nạp vào đối tượng Document.
"""
import xml.etree.ElementTree as ET
from model.document import Document
from model.widget_model import WidgetModel


class DocumentReader:
    """
    Trình đọc tệp tài liệu .pm / XML (Ánh xạ từ DocumentReader.java).
    """
    @staticmethod
    def read_from_file(file_path: str) -> Document:
        """Đọc và khởi tạo Document từ file XML .pm."""
        doc = Document(file_path=file_path)
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            # Khởi tạo mô hình và các node từ XML
            # (Chi tiết ánh xạ XML sẽ được triển khai đầy đủ ở giai đoạn Model)
        except Exception as e:
            print(f"[DocumentReader] Error reading file {file_path}: {e}")
        return doc
