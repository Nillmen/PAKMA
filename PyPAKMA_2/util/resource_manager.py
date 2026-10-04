"""
Module Quản lý Tài nguyên Thống nhất (Unified Resource Manager) cho PyPAKMA_2.
Chứa 100% LOGIC xử lý tài nguyên (I/O, cache, resolution, loader).
Toàn bộ tên file, thư mục và danh mục Icons được nạp từ util.constants.
"""
import os
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from util.constants import (
    DIR_RESOURCES, DIR_IMAGES, DIR_STYLE,
    FILE_MAIN_QSS, EXT_QSS,
    Icons
)

# Re-export Icons để các module tiện sử dụng
__all__ = [
    "Icons",
    "get_project_root", "get_resources_dir", "get_images_dir", "get_styles_dir",
    "get_image_path", "get_style_path",
    "get_icon",
    "load_stylesheet", "load_all_stylesheets", "apply_app_stylesheet",
    "validate_all_assets",
]

# ========== 1. QUẢN LÝ ĐƯỜNG DẪN (PATH RESOLUTION) ==========
import sys
if getattr(sys, "frozen", False):
    _PROJECT_ROOT = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
else:
    _PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_RESOURCES_DIR = os.path.join(_PROJECT_ROOT, DIR_RESOURCES)
_IMAGES_DIR = os.path.join(_RESOURCES_DIR, DIR_IMAGES)
_STYLES_DIR = os.path.join(_RESOURCES_DIR, DIR_STYLE)


def get_project_root() -> str:
    """Trả về đường dẫn thư mục gốc của dự án PyPAKMA_2."""
    return _PROJECT_ROOT


def get_resources_dir() -> str:
    """Trả về đường dẫn thư mục resources."""
    return _RESOURCES_DIR


def get_images_dir() -> str:
    """Trả về đường dẫn thư mục resources/images."""
    return _IMAGES_DIR


def get_styles_dir() -> str:
    """Trả về đường dẫn thư mục resources/style."""
    return _STYLES_DIR


def get_image_path(filename: str) -> str:
    """Trả về đường dẫn tuyệt đối tới file ảnh trong resources/images."""
    return os.path.join(_IMAGES_DIR, filename)


def get_style_path(filename: str = FILE_MAIN_QSS) -> str:
    """Trả về đường dẫn tuyệt đối tới file style trong resources/style."""
    return os.path.join(_STYLES_DIR, filename)


# ========== 2. QUẢN LÝ HÌNH ẢNH & BỘ NHỚ ĐỆM (IMAGE CACHE) ==========
_ICON_CACHE = {}


def get_icon(filename: str) -> QIcon:
    """
    Lấy đối tượng QIcon từ bộ nhớ đệm cache hoặc nạp mới từ đĩa.
    """
    if filename not in _ICON_CACHE:
        full_path = get_image_path(filename)
        _ICON_CACHE[filename] = QIcon(full_path)
    return _ICON_CACHE[filename]


# ========== 3. QUẢN LÝ STYLESHEET (CSS / QSS LOADER) ==========
def load_stylesheet(filename: str = FILE_MAIN_QSS) -> str:
    """
    Nạp nội dung của một file .qss cụ thể từ thư mục resources/style/.
    Tự động thay thế @IMAGES_DIR@ thành đường dẫn tuyệt đối chuẩn Qt (forward slashes).
    """
    file_path = get_style_path(filename)
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            img_dir = get_images_dir().replace("\\", "/")
            return content.replace("@IMAGES_DIR@", img_dir)
    return ""


def load_all_stylesheets() -> str:
    """
    Tự động quét và gộp nội dung của TẤT CẢ các file .qss trong thư mục resources/style/.
    """
    styles_dir = get_styles_dir()
    combined_css = []
    img_dir = get_images_dir().replace("\\", "/")
    if os.path.exists(styles_dir):
        for fname in sorted(os.listdir(styles_dir)):
            if fname.endswith(EXT_QSS):
                full_path = os.path.join(styles_dir, fname)
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        raw = f.read()
                        processed = raw.replace("@IMAGES_DIR@", img_dir)
                        combined_css.append(f"/* --- {fname} --- */\n" + processed)
                except Exception as e:
                    print(f"Lỗi khi nạp stylesheet {fname}: {e}")
    return "\n\n".join(combined_css)


def apply_app_stylesheet(app: QApplication, filename: str = None):
    """
    Áp dụng stylesheet cho toàn bộ ứng dụng:
    - Nếu truyền filename cụ thể -> nạp file đó.
    - Nếu filename=None (mặc định) -> tự động gộp tất cả file .qss trong resources/style/.
    """
    if filename:
        css = load_stylesheet(filename)
    else:
        css = load_all_stylesheets()

    if css:
        app.setStyleSheet(css)


# ========== 4. KIỂM THỬ TÀI NGUYÊN (VALIDATION) ==========
def validate_all_assets() -> bool:
    """
    Kiểm tra tính toàn vẹn của cả kho ảnh (Icons) và thư mục style.
    """
    missing = []
    for attr in dir(Icons):
        if attr.isupper():
            fname = getattr(Icons, attr)
            if isinstance(fname, str) and not os.path.exists(get_image_path(fname)):
                missing.append((attr, fname))
    if missing:
        print(f"[CẢNH BÁO] Phát hiện {len(missing)} icon chưa có file trên đĩa: {missing}")
        return False
    
    # Kiểm tra style chính
    if not os.path.exists(get_style_path(FILE_MAIN_QSS)):
        print(f"[CẢNH BÁO] Không tìm thấy file style chính: {FILE_MAIN_QSS}")
        return False

    return True
