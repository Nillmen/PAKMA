"""
Phân hệ Tài liệu & Hướng dẫn sử dụng PyPAKMA_2 (Data-driven User Guide & Help System).
Cung cấp mô hình dữ liệu, bộ quản lý tài liệu và giao diện tra cứu trực quan.
"""

from document.models import DocCategory, DocTopic, DocSection, DocItem
from document.manager import DocumentManager
from document.viewer_dialog import DocumentViewerDialog

__all__ = [
    "DocCategory",
    "DocTopic",
    "DocSection",
    "DocItem",
    "DocumentManager",
    "DocumentViewerDialog",
]
