"""
Cấu hình cấp ỨNG DỤNG (không thuộc về một dự án .pap cụ thể).

PAKMA 2002 có hộp thoại "PAKMA-Einstellungen" (Sources/fpakeig.pas) lưu vào
PAKMA.INI; JPAKMA không có (ngôn ngữ lấy đại diện từ Locale của hệ điều hành).
PyPAKMA_2 gom lại thành một nút "Cài đặt" duy nhất và giữ giá trị trong
QSettings("PAKMA", "PyPAKMA_2") - cùng chỗ mà util/i18n.py vẫn dùng cho khoá
"language", nên đổi ngôn ngữ một lần là các lần sau vẫn giữ nguyên.

Phân biệt rõ với Project Options: cái nào thuộc về TỆP (bước nhảy dt, định dạng
số, script...) phải nằm trong SettingsModel để round-trip cùng file .pap; cái nào
thuộc về MÁY/NGƯỜI DÙNG (ngôn ngữ, cỡ chữ, thư mục mặc định, cách in, kích thước
cửa sổ) mới nằm ở đây.

Test có thể thay kho lưu bằng object giả qua AppSettings(store=...), nhờ vậy
không đụng tới registry thật của người dùng.
"""
from typing import Any, Optional

from PyQt6.QtCore import QObject, pyqtSignal, QSettings

from util.constants import APP_FONT_SIZE

# Tổ chức/ứng dụng dùng chung với util/i18n.py (đừng để lệch tên, sẽ thành 2 hồ sơ).
ORG_NAME = "PAKMA"
APP_NAME = "PyPAKMA_2"

# --- Khoá trong QSettings ---
KEY_LANGUAGE = "language"                # do I18nManager ghi, chỗ này chỉ đọc
KEY_UI_FONT_SIZE = "ui_font_size"
KEY_DEFAULT_DIR = "default_dir"
KEY_SHOW_PRINT_DIALOG = "show_print_dialog"
KEY_REMEMBER_WINDOW = "remember_window_geometry"
KEY_WINDOW_GEOMETRY = "window_geometry"

# --- Giá trị mặc định (lần chạy đầu, chưa có mục nào trong QSettings) ---
DEFAULT_UI_FONT_SIZE = APP_FONT_SIZE
UI_FONT_SIZE_MIN = 7
UI_FONT_SIZE_MAX = 16
DEFAULT_SHOW_PRINT_DIALOG = True         # vẫn hỏi máy in trước khi in như hiện tại
DEFAULT_REMEMBER_WINDOW = True


def _to_bool(value: Any, default: bool = False) -> bool:
    """QSettings trả chuỗi ('true'/'false'/'0'/'1') tuỳ nền tảng -> ép về bool."""
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in ("true", "1", "yes", "on"):
        return True
    if text in ("false", "0", "no", "off", ""):
        return False
    return default


def _to_int(value: Any, default: int) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


class AppSettings(QObject):
    """Đọc/ghi cấu hình ứng dụng và báo cho UI biết một mục vừa đổi.

    Signal ``changed(str)`` phát tên khoá vừa thay đổi: MainFrame nghe để áp cỡ
    chữ ngay, MainView nghe để dùng thư mục/máy in mới ở lần kế tiếp - người dùng
    không phải khởi động lại.
    """

    changed = pyqtSignal(str)

    _instance: Optional["AppSettings"] = None

    def __init__(self, store=None, parent=None):
        super().__init__(parent)
        # store = object có value()/setValue() (QSettings thật hoặc kho giả trong test).
        self._store = store

    @classmethod
    def get_instance(cls) -> "AppSettings":
        if cls._instance is None:
            cls._instance = AppSettings()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Cho phép test dựng lại singleton (không rò rỉ kho giả sang test khác)."""
        cls._instance = None

    @property
    def store(self):
        if self._store is None:
            self._store = QSettings(ORG_NAME, APP_NAME)
        return self._store

    # ------------------------------------------------------------------
    # Lớp cơ bản
    # ------------------------------------------------------------------
    def get(self, key: str, default: Any = None) -> Any:
        value = self.store.value(key, default)
        return default if value is None else value

    def set(self, key: str, value: Any) -> None:
        if value is None:
            self.store.remove(key)
        else:
            self.store.setValue(key, value)
        self.store.sync()
        self.changed.emit(key)

    # ------------------------------------------------------------------
    # Cỡ chữ của toàn bộ giao diện
    # ------------------------------------------------------------------
    def ui_font_size(self) -> int:
        size = _to_int(self.get(KEY_UI_FONT_SIZE), DEFAULT_UI_FONT_SIZE)
        return min(max(size, UI_FONT_SIZE_MIN), UI_FONT_SIZE_MAX)

    def set_ui_font_size(self, point_size: int) -> None:
        size = min(max(_to_int(point_size, DEFAULT_UI_FONT_SIZE),
                       UI_FONT_SIZE_MIN), UI_FONT_SIZE_MAX)
        if size == self.ui_font_size():
            return
        self.set(KEY_UI_FONT_SIZE, size)

    # ------------------------------------------------------------------
    # Thư mục mặc định khi Mở / Lưu / Snapshot
    # ------------------------------------------------------------------
    def default_dir(self) -> str:
        """Đường dẫn thư mục mặc định; rỗng = chưa đặt (nơi gọi tự chọn fallback)."""
        return str(self.get(KEY_DEFAULT_DIR, "") or "")

    def set_default_dir(self, path: str) -> None:
        text = str(path or "").strip()
        self.set(KEY_DEFAULT_DIR, text)

    def start_directory(self, fallback: str = "") -> str:
        """Thư mục nên mở ra: ưu tiên thư mục người dùng đặt (nếu còn tồn tại)."""
        saved = self.default_dir()
        if saved:
            import os
            if os.path.isdir(saved):
                return saved
        return fallback or ""

    # ------------------------------------------------------------------
    # Cách in
    # ------------------------------------------------------------------
    def show_print_dialog(self) -> bool:
        return _to_bool(self.get(KEY_SHOW_PRINT_DIALOG), DEFAULT_SHOW_PRINT_DIALOG)

    def set_show_print_dialog(self, enabled: bool) -> None:
        self.set(KEY_SHOW_PRINT_DIALOG, bool(enabled))

    def printer_name(self) -> str:
        """Máy in được nhớ từ lần in trước (rỗng = dùng máy in mặc định của hệ)."""
        return str(self.get("printer_name", "") or "")

    def set_printer_name(self, name: str) -> None:
        self.set("printer_name", str(name or ""))

    # ------------------------------------------------------------------
    # Kích thước / vị trí cửa sổ chính
    # ------------------------------------------------------------------
    def remember_window_geometry(self) -> bool:
        return _to_bool(self.get(KEY_REMEMBER_WINDOW), DEFAULT_REMEMBER_WINDOW)

    def set_remember_window_geometry(self, enabled: bool) -> None:
        enabled = bool(enabled)
        if not enabled:
            self.store.remove(KEY_WINDOW_GEOMETRY)  # tắt là xoá dữ liệu cũ
        self.set(KEY_REMEMBER_WINDOW, enabled)

    def window_geometry(self):
        """Byte array do QMainWindow.saveGeometry() tạo; None nếu chưa có."""
        value = self.get(KEY_WINDOW_GEOMETRY)
        return value if value else None

    def set_window_geometry(self, data) -> None:
        if not self.remember_window_geometry():
            return
        self.set(KEY_WINDOW_GEOMETRY, data)

    # ------------------------------------------------------------------
    # Ngôn ngữ (I18nManager là chủ sở hữu khoá này, đây chỉ là chỗ đọc hộ)
    # ------------------------------------------------------------------
    def language(self) -> str:
        return str(self.get(KEY_LANGUAGE, "") or "").lower()
