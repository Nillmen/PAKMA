"""Tiện ích tính khung vẽ ảnh GIỮ TỈ LỆ bên trong một khung cho trước.

Dùng cho các widget hiển thị ảnh (Image, ...) để ảnh người/xe/đồ vật không bị
kéo méo khi khung không cùng tỉ lệ với ảnh gốc — đúng góp ý "không nên co
giãn tuỳ ý" (PAKMA Delphi vẽ bitmap ở đúng kích thước nội dung).
"""
from PyQt6.QtCore import QRectF


def fit_keep_aspect(target: QRectF, src_width: int, src_height: int) -> QRectF:
    """Trả về khung con của `target` giữ tỉ lệ `src_width x src_height`, canh giữa."""
    if (src_width <= 0 or src_height <= 0
            or target.width() <= 0 or target.height() <= 0):
        return target
    factor = min(target.width() / src_width, target.height() / src_height)
    width = src_width * factor
    height = src_height * factor
    return QRectF(target.center().x() - width / 2.0,
                  target.center().y() - height / 2.0,
                  width, height)
