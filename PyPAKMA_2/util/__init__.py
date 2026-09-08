"""
Package `util` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.util`).
Chứa các mô-đun dùng chung của toàn ứng dụng:
- constants: Single Source of Truth chứa 100% hằng số, cấu hình, mã màu và hình ảnh.
- resource_manager: Quản lý nạp ảnh .gif, cache bộ nhớ và nạp CSS/QSS.
"""
from util.constants import *
from util.resource_manager import (
    get_icon, get_image_path, get_style_path,
    load_stylesheet, apply_app_stylesheet
)

__all__ = [
    "get_icon",
    "get_image_path",
    "get_style_path",
    "load_stylesheet",
    "apply_app_stylesheet",
]
