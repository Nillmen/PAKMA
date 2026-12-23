"""
Module Quản lý Tài nguyên Thống nhất (Unified Resource Manager) cho PyPAKMA_2.
Chứa 100% LOGIC xử lý tài nguyên (I/O, cache, resolution, loader).
Toàn bộ tên file, thư mục và danh mục Icons được nạp từ util.constants.
"""
import os
import re
from PyQt6.QtGui import QIcon, QPalette, QColor, QPixmap, QImage, QPainter
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

from util.constants import (
    DIR_RESOURCES, DIR_IMAGES, DIR_STYLE,
    FILE_MAIN_QSS, EXT_QSS,
    Icons,
    PALETTE_WINDOW, PALETTE_WINDOW_TEXT, PALETTE_BASE, PALETTE_TEXT,
    PALETTE_ALTERNATE_BASE,
    PALETTE_BUTTON, PALETTE_BUTTON_TEXT, PALETTE_HIGHLIGHT, PALETTE_HIGHLIGHTED_TEXT,
    PALETTE_TOOLTIP_BASE, PALETTE_TOOLTIP_TEXT, PALETTE_PLACEHOLDER_TEXT,
    PALETTE_DISABLED_TEXT, PALETTE_DISABLED_HIGHLIGHT, PALETTE_TOOLTIP_BORDER,
    PALETTE_LIGHT, PALETTE_MIDLIGHT, PALETTE_MID, PALETTE_DARK, PALETTE_SHADOW,
    PALETTE_LINK, PALETTE_LINK_VISITED, PALETTE_BRIGHT_TEXT,
)

# Re-export Icons để các module tiện sử dụng
__all__ = [
    "Icons",
    "get_project_root", "get_resources_dir", "get_images_dir", "get_styles_dir",
    "get_image_path", "get_style_path",
    "get_icon", "get_app_icon",
    "load_stylesheet", "load_all_stylesheets", "apply_app_stylesheet",
    "ui_font_scale", "scale_css_font_sizes",
    "apply_light_palette",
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

# Muc do "mo" cua icon o trang thai DISABLED (0.0 = trong suot, 1.0 = nguyen ven).
# Fusion tu nhien chi lam nhe mau icon khi disable -> rat kho phan biet nut bam
# duoc / khong bam duoc. Ta sinh ban Disabled RIENG (xam nhat + opacity thap) de
# trang thai disable nhin RO HAN, dong nhat cho moi icon (toolbar/palette/dialog).
DISABLED_ICON_OPACITY = 0.40


def _build_disabled_variant(src_path: str):
    """Tao QPixmap trang thai Disabled (xam nhat + giam opacity) tu anh goc.

    Dung hoan toan C++ QImage/QPainter thay cho vong lap Python tung pixel
    (nhanh hon ~15-20x luc khoi dong), giu nguyen kenh alpha goc.
    """
    base = QPixmap(src_path)
    if base.isNull():
        return None
    src_img = base.toImage().convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
    gray_img = src_img.convertToFormat(QImage.Format.Format_Grayscale8).convertToFormat(
        QImage.Format.Format_ARGB32_Premultiplied
    )
    p_mask = QPainter(gray_img)
    p_mask.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
    p_mask.drawImage(0, 0, src_img)
    p_mask.end()

    out = QPixmap(base.size())
    out.fill(Qt.GlobalColor.transparent)
    p_out = QPainter(out)
    p_out.setOpacity(DISABLED_ICON_OPACITY)
    p_out.drawImage(0, 0, gray_img)
    p_out.end()
    return out


def get_icon(filename: str) -> QIcon:
    """
    Lay doi tuong QIcon tu bo nho dem cache hoac nap moi tu dia.
    Kiem theo ban Disabled tu sinh (mo ro hon mac dinh) de trang thai khong bam
    duoc phan biet de dang voi trang thai binh thuong.
    """
    if filename not in _ICON_CACHE:
        full_path = get_image_path(filename)
        icon = QIcon(full_path)
        disabled = _build_disabled_variant(full_path)
        if disabled is not None:
            icon.addPixmap(disabled, QIcon.Mode.Disabled)
        _ICON_CACHE[filename] = icon
    return _ICON_CACHE[filename]


_APP_ICON_CACHE = None


def get_app_icon() -> QIcon:
    """Lay bieu tuong ung dung da kich thuoc (.ico) cho cua so, hop thoai va thanh tac vu."""
    global _APP_ICON_CACHE
    if _APP_ICON_CACHE is None or _APP_ICON_CACHE.isNull():
        ico_path = get_image_path(Icons.APP_ICON)
        icon = QIcon(ico_path) if os.path.exists(ico_path) else QIcon()
        if icon.isNull():
            logo_path = get_image_path(Icons.LOGO)
            icon = QIcon(logo_path) if os.path.exists(logo_path) else QIcon()
        _APP_ICON_CACHE = icon
    return _APP_ICON_CACHE


# ========== 3. QUẢN LÝ STYLESHEET (CSS / QSS LOADER) ==========
# QSS chi dinh don vi px, nen moi gia tri `font-size: Npx` trong stylesheet
# KHONG he chay theo `app.setFont()` cua hop Cai dat: co chu 16pt thi nhan,
# khung, nut van nam o 11-12px -> lech noi dung va de choang nhau. Cac gia
# tri nay duoc phong theo ty le (co chu hien tai / co chu mac dinh cua thiet
# ke) ngay luc nap file, nen o co chu mac dinh khong doi gi ca.
_CSS_FONT_SIZE_RE = re.compile(r"(font-size\s*:\s*)(\d+)(px)")


def ui_font_scale() -> float:
    """Ty le giua co chu nguoi dung chon va co chu mac dinh cua thiet ke."""
    try:
        from util.app_settings import AppSettings, DEFAULT_UI_FONT_SIZE
        size = AppSettings.get_instance().ui_font_size()
    except Exception:
        return 1.0
    return size / float(DEFAULT_UI_FONT_SIZE)


def scale_css_font_sizes(css: str, factor: float = None) -> str:
    """Nhan ty le cac `font-size: Npx` trong noi dung QSS."""
    if not css:
        return css
    if factor is None:
        factor = ui_font_scale()
    if abs(factor - 1.0) < 1e-3:
        return css

    def _repl(m):
        px = max(1, int(round(int(m.group(2)) * factor)))
        return f"{m.group(1)}{px}px"

    return _CSS_FONT_SIZE_RE.sub(_repl, css)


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
            return scale_css_font_sizes(content.replace("@IMAGES_DIR@", img_dir))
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
                        combined_css.append(f"/* --- {fname} --- */\n"
                                            + scale_css_font_sizes(processed))
                except Exception as e:
                    print(f"Lỗi khi nạp stylesheet {fname}: {e}")
    return "\n\n".join(combined_css)


def tooltip_lock_css() -> str:
    """0.8.9: sinh quy tắc QToolTip TỪ các hằng màu ở gui_constants (nguồn duy
    nhất — palette cũng đọc đúng các hằng này, nên ô hint và phần còn lại của
    giao diện không bao giờ lệch màu). QSS có độ ưu tiên CAO HƠN palette và cao
    hơn theme tối của hệ điều hành, nên mọi Win10/Win11/Linux/macOS — kể cả máy
    bật dark mode — hint đều hiện nền vàng nhạt chữ gần đen như nhau."""
    return (f"QToolTip {{ background-color: {PALETTE_TOOLTIP_BASE}; "
            f"color: {PALETTE_TOOLTIP_TEXT}; "
            f"border: 1px solid {PALETTE_TOOLTIP_BORDER}; }}")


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

    # 0.8.9: chốt kiểu hint ở cuối stylesheet (ghi đè mọi theme OS — xem
    # tooltip_lock_css). Đặt cuối để độ ưu tiên QSS cao nhất, không sửa
    # từng file .qss và không trùng hex với palette.
    css = f"{css}\n{tooltip_lock_css()}" if css else tooltip_lock_css()

    if css:
        app.setStyleSheet(css)


def apply_light_palette(app: QApplication):
    """
    Ep mot palette SANG co dinh (hard-code mau) va khoa ColorScheme.Light cho toan ung dung.

    Ly do: Fusion tren Qt 6.5+ doc theo dark-mode cua Windows va tra ve palette TOI
    cung thanh tieu de toi (DWM). Khoa ColorScheme.Light + ghi de DU cac role QPalette
    (ke ca Light/Midlight/Mid/Dark/Shadow/Link) giup giao dien dong nhat tuyet doi
    tren moi may, bat chap theme OS.
    """
    try:
        if hasattr(Qt, "ColorScheme") and hasattr(app, "styleHints"):
            hints = app.styleHints()
            if hints is not None and hasattr(hints, "setColorScheme"):
                hints.setColorScheme(Qt.ColorScheme.Light)
    except Exception:
        pass

    pal = QPalette()

    def set_group(group, window, base, button, text, btn_text, highlight, hl_text):
        pal.setColor(group, QPalette.ColorRole.Window, QColor(window))
        pal.setColor(group, QPalette.ColorRole.WindowText, QColor(text))
        pal.setColor(group, QPalette.ColorRole.Base, QColor(base))
        pal.setColor(group, QPalette.ColorRole.AlternateBase, QColor(PALETTE_ALTERNATE_BASE))
        pal.setColor(group, QPalette.ColorRole.Text, QColor(text))
        pal.setColor(group, QPalette.ColorRole.Button, QColor(button))
        pal.setColor(group, QPalette.ColorRole.ButtonText, QColor(btn_text))
        pal.setColor(group, QPalette.ColorRole.BrightText, QColor(PALETTE_BRIGHT_TEXT))
        pal.setColor(group, QPalette.ColorRole.Highlight, QColor(highlight))
        pal.setColor(group, QPalette.ColorRole.HighlightedText, QColor(hl_text))
        pal.setColor(group, QPalette.ColorRole.Light, QColor(PALETTE_LIGHT))
        pal.setColor(group, QPalette.ColorRole.Midlight, QColor(PALETTE_MIDLIGHT))
        pal.setColor(group, QPalette.ColorRole.Mid, QColor(PALETTE_MID))
        pal.setColor(group, QPalette.ColorRole.Dark, QColor(PALETTE_DARK))
        pal.setColor(group, QPalette.ColorRole.Shadow, QColor(PALETTE_SHADOW))
        pal.setColor(group, QPalette.ColorRole.Link, QColor(PALETTE_LINK))
        pal.setColor(group, QPalette.ColorRole.LinkVisited, QColor(PALETTE_LINK_VISITED))
        pal.setColor(group, QPalette.ColorRole.PlaceholderText, QColor(PALETTE_PLACEHOLDER_TEXT))

    Active = QPalette.ColorGroup.Active
    Inactive = QPalette.ColorGroup.Inactive
    Disabled = QPalette.ColorGroup.Disabled

    set_group(Active, PALETTE_WINDOW, PALETTE_BASE, PALETTE_BUTTON,
              PALETTE_WINDOW_TEXT, PALETTE_BUTTON_TEXT, PALETTE_HIGHLIGHT, PALETTE_HIGHLIGHTED_TEXT)
    set_group(Inactive, PALETTE_WINDOW, PALETTE_BASE, PALETTE_BUTTON,
              PALETTE_WINDOW_TEXT, PALETTE_BUTTON_TEXT, PALETTE_HIGHLIGHT, PALETTE_HIGHLIGHTED_TEXT)
    set_group(Disabled, PALETTE_WINDOW, PALETTE_BASE, PALETTE_BUTTON,
              PALETTE_DISABLED_TEXT, PALETTE_DISABLED_TEXT, PALETTE_DISABLED_HIGHLIGHT, PALETTE_HIGHLIGHTED_TEXT)

    pal.setColor(QPalette.ColorRole.ToolTipBase, QColor(PALETTE_TOOLTIP_BASE))
    pal.setColor(QPalette.ColorRole.ToolTipText, QColor(PALETTE_TOOLTIP_TEXT))

    app.setPalette(pal)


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
