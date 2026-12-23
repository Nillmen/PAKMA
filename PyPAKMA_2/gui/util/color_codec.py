"""
Chuyển đổi mã màu của JPAKMA (Java) sang QColor.

Tách khỏi model/ để tầng Business Logic không phụ thuộc PyQt6: model chỉ lưu
màu dưới dạng chuỗi/tên (set_color) hoặc số nguyên, còn việc dựng đối tượng
màu của Qt thuộc lớp trình diễn.

Ánh xạ getColor()/decodeColorInt() của WidgetModel.java.
"""
from PyQt6.QtGui import QColor


def decode_color_int(u_val: int) -> QColor:
    """Giải mã số nguyên màu theo chuẩn Java JPAKMA.

    Java lưu màu theo hai dạng:
      - Color.getRGB()  -> 0xAARRGGBB (byte alpha = 0xFF với màu đục).
      - Color(int rgb)  -> 0xRRGGBB   (KHÔNG có byte alpha, mặc định ĐỤC).
    Khi byte alpha = 0x00, đó là dạng 0xRRGGBB của Java (alpha ngầm định
    = 255), KHÔNG phải màu trong suốt. Ép alpha về 255 để khớp hiển thị
    Java; nếu không văn bản/màu sẽ bị trong suốt và vô hình trên Canvas.
    """
    u_val = int(u_val) & 0xFFFFFFFF
    a = (u_val >> 24) & 0xFF
    r = (u_val >> 16) & 0xFF
    g = (u_val >> 8) & 0xFF
    b = u_val & 0xFF
    if a == 0:
        a = 255
    return QColor(r, g, b, a)


def to_qcolor(val, default=None):
    """Đổi một giá trị màu thô (QColor / số nguyên / chuỗi) thành QColor."""
    if val is None:
        return default
    if hasattr(val, "red"):
        return val
    if isinstance(val, (int, float)):
        return decode_color_int(int(val))
    if isinstance(val, str):
        if val.startswith("#") or val.isalpha():
            return QColor(val)
        try:
            return decode_color_int(int(val))
        except ValueError:
            pass
    if isinstance(val, (tuple, list)) and len(val) >= 3:
        return QColor(*val)
    return default


def get_color(model, key: str, default=None):
    """Lấy thuộc tính màu của `model` dưới dạng QColor (tương thích getColor)."""
    return to_qcolor(model.get(key, default), default)
