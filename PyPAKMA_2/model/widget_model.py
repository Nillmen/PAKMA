"""
Ánh xạ từ WidgetModel.java.
Mô hình dữ liệu thuần túy của một Widget trên Canvas (Tọa độ, Tên định danh, Công thức biểu thức, Kiểu dữ liệu).
Hoàn toàn tách biệt khỏi các thư viện GUI (PyQt6).
"""
from typing import Any


class WidgetModel:
    """
    Lớp dữ liệu thuần túy đại diện cho Node trên mô hình vật lý (Ánh xạ từ WidgetModel.java).
    Lưu trữ tên, loại đối tượng, tọa độ x, y, công thức hoặc giá trị số học.
    """
    def __init__(self, name: str, widget_type: str, x: float = 0.0, y: float = 0.0):
        self.name: str = name
        self.widget_type: str = widget_type
        self.x: float = x
        self.y: float = y
        self.width: float = 32.0
        self.height: float = 32.0
        self.expression: str = ""
        self.value: float = 0.0
        self.comment: str = ""
        self.properties: dict[str, Any] = {}

    def to_dict(self) -> dict[str, Any]:
        """Tuần tự hóa thuộc tính thành dictionary."""
        return {
            "name": self.name,
            "type": self.widget_type,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "expression": self.expression,
            "value": self.value,
            "comment": self.comment,
            "properties": self.properties,
        }
