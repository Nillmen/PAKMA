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
    def __init__(self, name: Any = "", widget_type: str = "", x: float = 0.0, y: float = 0.0):
        self.data: dict[str, Any] = {}
        self.doc = None
        if not isinstance(name, str):
            # Hỗ trợ cú pháp khởi tạo Java: WidgetModel(doc, name)
            self.doc = name
            name = str(widget_type) if widget_type else ""
            widget_type = ""

        self.name = str(name)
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
        for k, v in self.data.items():
            if k.lower() == str(key).lower():
                return v
        if hasattr(self, key):
            return getattr(self, key)
        for k, v in self.properties.items():
            if k.lower() == str(key).lower():
                return v
        return default

    def put(self, key: str, value: Any):
        """Thiết lập giá trị thuộc tính theo khóa (tương thích Java Model.put)."""
        self.data[key] = value
        if key == "name":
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

    def set(self, key: str, value: Any):
        """Thiết lập giá trị thuộc tính (alias cho put/setitem)."""
        self.put(key, value)

    def contains(self, key: str) -> bool:
        """Kiểm tra thuộc tính có tồn tại trong model không (tương thích contains trong Java)."""
        return key in self.data or hasattr(self, key) or key in self.properties

    def __contains__(self, key: str) -> bool:
        return self.contains(key)

    def __getitem__(self, key: str) -> Any:
        return self.get(key)

    def __setitem__(self, key: str, value: Any):
        self.put(key, value)

    def get_string(self, key: str, default: str = "") -> str:
        """Lấy giá trị chuỗi (tương thích getString trong Java)."""
        val = self.get(key, default)
        return str(val) if val is not None else default

    def get_int(self, key: str, default: int = 0) -> int:
        """Lấy giá trị số nguyên (tương thích getInt trong Java)."""
        val = self.get(key, default)
        try:
            return int(float(val))
        except (ValueError, TypeError):
            return default

    def get_double(self, key: str, default: float = 0.0) -> float:
        """Lấy giá trị số thực (tương thích getDouble trong Java)."""
        val = self.get(key, default)
        try:
            return float(val)
        except (ValueError, TypeError):
            return default

    def set_double(self, key: str, value: float):
        """Lưu giá trị số thực (tương thích setDouble trong Java)."""
        self.put(key, float(value))

    def set_int(self, key: str, value: int):
        """Lưu giá trị số nguyên (tương thích setInt trong Java)."""
        self.put(key, int(value))

    def set_string(self, key: str, value: str):
        """Lưu giá trị chuỗi (tương thích setString trong Java)."""
        self.put(key, str(value))

    def get_bool(self, key: str, default: bool = False) -> bool:
        """Lấy giá trị boolean (tương thích getBoolean trong Java)."""
        val = self.get(key, default)
        if isinstance(val, bool):
            return val
        if isinstance(val, (int, float)):
            return bool(val)
        if isinstance(val, str):
            return val.lower() in ("true", "1", "yes", "on")
        return bool(default)

    def get_boolean(self, key: str, default: bool = False) -> bool:
        """Bí danh cho get_bool khớp 1:1 tên hàm getBoolean trong Java."""
        return self.get_bool(key, default)

    def set_bool(self, key: str, value: bool):
        """Lưu giá trị boolean (tương thích setBoolean trong Java)."""
        self.put(key, bool(value))

    def set_boolean(self, key: str, value: bool):
        """Bí danh cho set_bool khớp 1:1 tên hàm setBoolean trong Java."""
        self.set_bool(key, value)



    def get_point(self, key: str, default=(0.0, 0.0)) -> tuple[float, float]:
        """Lấy tọa độ điểm Point2D (tương thích getPoint trong Java)."""
        val = self.get(key, default)
        if isinstance(val, (tuple, list)) and len(val) >= 2:
            try:
                return (float(val[0]), float(val[1]))
            except (ValueError, TypeError):
                return default
        if isinstance(val, dict):
            return (float(val.get("x", 0.0)), float(val.get("y", 0.0)))
        if isinstance(val, str):
            cleaned = val.strip("()[]{} ")
            parts = cleaned.split(",")
            if len(parts) >= 2:
                try:
                    return (float(parts[0].strip()), float(parts[1].strip()))
                except (ValueError, TypeError):
                    return default
        return default

    def set_point(self, key: str, x: float, y: float):
        """Lưu tọa độ điểm Point2D (tương thích setPoint trong Java)."""
        self.put(key, (float(x), float(y)))

    @staticmethod
    def _decode_color_int(u_val: int):
        """Giải mã số nguyên màu theo chuẩn Java JPAKMA.

        Java lưu màu theo hai dạng:
          - Color.getRGB()  -> 0xAARRGGBB (byte alpha = 0xFF với màu đục).
          - Color(int rgb)  -> 0xRRGGBB   (KHÔNG có byte alpha, mặc định ĐỤC).
        Khi byte alpha = 0x00, đó là dạng 0xRRGGBB của Java (alpha ngầm định
        = 255), KHÔNG phải màu trong suốt. Ép alpha về 255 để khớp hiển thị
        Java; nếu không văn bản/màu sẽ bị trong suốt và vô hình trên Canvas.
        """
        from PyQt6.QtGui import QColor
        u_val = int(u_val) & 0xFFFFFFFF
        a = (u_val >> 24) & 0xFF
        r = (u_val >> 16) & 0xFF
        g = (u_val >> 8) & 0xFF
        b = u_val & 0xFF
        if a == 0:
            a = 255
        return QColor(r, g, b, a)

    def get_color(self, key: str, default=None):
        """Lấy giá trị màu sắc QColor (tương thích getColor trong Java)."""
        val = self.get(key, default)
        if val is None:
            return default
        if hasattr(val, "red"):
            return val
        from PyQt6.QtGui import QColor
        if isinstance(val, (int, float)):
            return self._decode_color_int(int(val))
        if isinstance(val, str):
            try:
                return self._decode_color_int(int(val))
            except ValueError:
                pass
            if val.startswith("#") or val.isalpha():
                return QColor(val)
        if isinstance(val, (tuple, list)) and len(val) >= 3:
            return QColor(*val)
        return default

    def set_color(self, key: str, color):
        """Lưu giá trị màu sắc (tương thích setColor trong Java)."""
        if hasattr(color, "name"):
            self.put(key, color.name())
        else:
            self.put(key, str(color))

    def remove(self, key: str):
        """Xóa một thuộc tính (tương thích remove trong Java)."""
        self.data.pop(key, None)
        self.properties.pop(key, None)

    def keys(self):
        """Trả về danh sách các khóa thuộc tính."""
        return list(self.data.keys())

    def __contains__(self, key: str) -> bool:
        return key in self.data or hasattr(self, key) or key in self.properties

    @property
    def class_name(self) -> str:
        return self.widget_type or self.get("className") or self.get("__CLASS__") or ""

    def get_class_name(self) -> str:
        return self.class_name

    def getClassName(self) -> str:
        return self.class_name

    @property
    def display_name(self) -> str:
        # Ánh xạ từ WidgetModel.java getDisplayName():
        # Ưu tiên thuộc tính __NAME__, sau đó đến toplabel hoặc tên định danh name
        val = self.get("__NAME__") or self.get("toplabel") or self.name
        return str(val) if val else self.name

    def get_display_name(self) -> str:
        return self.display_name

    def getDisplayName(self) -> str:
        return self.display_name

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
