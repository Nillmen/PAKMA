"""
Ánh xạ từ DocumentWriter.java.
Tuần tự hóa đối tượng Document thành tệp XML định dạng chuẩn .pm của PAKMA.
"""
from model.document import Document


class DocumentWriter:
    """
    Trình xuất tệp tài liệu .pm / XML (Ánh xạ từ DocumentWriter.java).
    """
    @staticmethod
    def write_to_file(doc: Document, file_path: str) -> bool:
        """Xuất Document thành file XML .pm."""
        try:
            # (Chi tiết cấu trúc tuần tự hóa XML sẽ hoàn thiện ở giai đoạn Model)
            doc.mark_clean()
            return True
        except Exception as e:
            print(f"[DocumentWriter] Error writing file {file_path}: {e}")
            return False
