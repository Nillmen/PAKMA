"""
Ánh xạ từ WidgetModel.java.
Mô hình dữ liệu thuần túy của một Widget trên Canvas (Tọa độ, Tên định danh, Công thức biểu thức, Kiểu dữ liệu, Thuộc tính).
Hoàn toàn tách biệt khỏi các thư viện GUI (PyQt6) và tương thích 100% với cây XML của Java JPAKMA.
"""
from typing import Any


class WidgetModel:
    """
    Lớp dữ liệu thuần túy đại diện cho Node trên mô hình vật lý hoặc đối tượng đồ họa (Ánh xạ từ WidgetModel.java).
    Hỗ trợ cả truy cập thuộc tính trực tiếp lẫn dạng từ điển linh hoạt để khớp với cấu trúc thuộc tính XML.
    """
    def __init__(self, name: str = "", widget_type: str = "", x: float = 0.0, y: float = 0.0):
        self.data: dict[str, Any] = {}
        self.name = name
        self.widget_type = widget_type
        self.x = x
        self.y = y
        self.width = 32.0
        self.height = 32.0
        self.expression = ""
        self.value = 0.0
        self.comment = ""
        self.properties: dict[str, Any] = {}

    def get(self, key: str, default: Any = None) -> Any:
        """Lấy giá trị thuộc tính theo khóa (tương thích Java Model.get)."""
        if key in self.data:
            return self.data[key]
        if hasattr(self, key):
            return getattr(self, key)
        return self.properties.get(key, default)

    def put(self, key: str, value: Any):
        """Thiết lập giá trị thuộc tính theo khóa (tương thích Java Model.put)."""
        self.data[key] = value
        if key in ("name", "__NAME__"):
            self.name = str(value)
        elif key in ("x", "y", "width", "height", "value"):
            try:
                setattr(self, key, float(value))
            except (ValueError, TypeError):
                pass
        elif key in ("className", "__CLASS__"):
            self.widget_type = str(value)
        elif key in ("formula", "expression"):
            self.expression = str(value)
        else:
            self.properties[key] = value

    def __getitem__(self, key: str) -> Any:
        return self.get(key)

    def __setitem__(self, key: str, value: Any):
        self.put(key, value)

    def __contains__(self, key: str) -> bool:
        return key in self.data or hasattr(self, key) or key in self.properties

    def to_dict(self) -> dict[str, Any]:
        """Tuần tự hóa thuộc tính thành dictionary."""
        result = dict(self.data)
        result.update({
            "name": self.name,
            "type": self.widget_type,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "expression": self.expression,
            "value": self.value,
            "comment": self.comment,
            "properties": dict(self.properties),
        })
        return result
