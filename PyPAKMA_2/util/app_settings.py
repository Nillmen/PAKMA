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
import os
import re
from typing import Any, Optional

from PyQt6 import sip
from PyQt6.QtCore import QObject, pyqtSignal, QSettings

from util.constants import (
    APP_FONT_SIZE,
    DEFAULT_ELEMENT_NAME_COLOR,
    DEFAULT_POINT_MARKER_COLOR,
)

# Tổ chức/ứng dụng dùng chung với util/i18n.py (đừng để lệch tên, sẽ thành 2 hồ sơ).
ORG_NAME = "PAKMA"
APP_NAME = "PyPAKMA_2"

# --- Khoá trong QSettings ---
KEY_LANGUAGE = "language"                # do I18nManager ghi, chỗ này chỉ đọc
KEY_UI_FONT_SIZE = "ui_font_size"
KEY_DEFAULT_DIR = "default_dir"
KEY_LAST_OPEN_DIR = "last_open_dir"      # thu muc dung lan truoc khi MO tep
KEY_LAST_SAVE_DIR = "last_save_dir"      # thu muc dung lan truoc khi LUU tep
KEY_SHOW_PRINT_DIALOG = "show_print_dialog"
KEY_REMEMBER_WINDOW = "remember_window_geometry"
KEY_WINDOW_GEOMETRY = "window_geometry"
KEY_SHOW_SCRIPT_TAB = "show_script_tab"
# Phase 3 (thử nghiệm): giải lại ràng buộc P1/P2 mỗi frame khi chạy mô phỏng.
# Mặc định TẮT để giữ hành vi snapshot cũ; bật mới có "Following/Rel-to live".
KEY_POINT_BINDING_LIVE = "point_binding_live"
# Màu lớp phủ thiết kế trên canvas (tên phần tử & nhãn điểm P1/P2/P3).
KEY_ELEMENT_NAME_COLOR = "element_name_color"
KEY_POINT_MARKER_COLOR = "point_marker_color"

# Hộp MO va hop LUU nho rieng, giong FileAction.defaultInDir/defaultOutDir trong
# JPAKMA (khong pha lan nhau khi luu xong mo tiep tep khac o cho khac).
DIR_KIND_OPEN = "open"
DIR_KIND_SAVE = "save"
_LAST_DIR_KEYS = {DIR_KIND_OPEN: KEY_LAST_OPEN_DIR, DIR_KIND_SAVE: KEY_LAST_SAVE_DIR}

# --- Giá trị mặc định (lần chạy đầu, chưa có mục nào trong QSettings) ---
DEFAULT_UI_FONT_SIZE = APP_FONT_SIZE
UI_FONT_SIZE_MIN = 7
UI_FONT_SIZE_MAX = 16
DEFAULT_SHOW_PRINT_DIALOG = True         # vẫn hỏi máy in trước khi in như hiện tại
DEFAULT_REMEMBER_WINDOW = True
DEFAULT_SHOW_SCRIPT_TAB = False          # an mac dinh cho che do no-code gon; bat trong Settings khi can xem/sua PASCL
DEFAULT_POINT_BINDING_LIVE = False       # P1/P2 live: thu nghiem, mac dinh tat
# DEFAULT_ELEMENT_NAME_COLOR & DEFAULT_POINT_MARKER_COLOR imported from util.constants

_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _normalize_hex_color(value: Any, default: str) -> str:
    """Chuẩn hoá mã màu hex '#RRGGBB'; sai định dạng trả về mặc định."""
    text = str(value or "").strip()
    if _HEX_COLOR_RE.match(text):
        return text.upper()
    return default.upper()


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
        self._cache: dict[str, Any] = {}
        self._cache_store: Any = store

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
        if self._store is None or (isinstance(self._store, QObject) and sip.isdeleted(self._store)):
            self._store = QSettings(ORG_NAME, APP_NAME)
            self._cache.clear()
            self._cache_store = self._store
        elif self._store is not self._cache_store:
            self._cache.clear()
            self._cache_store = self._store
        return self._store

    # ------------------------------------------------------------------
    # Lớp cơ bản
    # ------------------------------------------------------------------
    def get(self, key: str, default: Any = None) -> Any:
        store = self.store
        # KEY_LANGUAGE do I18nManager ghi trực tiếp vào QSettings (không qua AppSettings.set).
        if key == KEY_LANGUAGE:
            value = store.value(key, default)
            return default if value is None else value
        if key in self._cache:
            cached = self._cache[key]
            return default if cached is None else cached
        value = store.value(key, None)
        self._cache[key] = value
        return default if value is None else value

    def set(self, key: str, value: Any) -> None:
        store = self.store
        if value is None:
            store.remove(key)
            self._cache.pop(key, None)
        else:
            store.setValue(key, value)
            if key != KEY_LANGUAGE:
                self._cache[key] = value
        store.sync()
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

    def last_dir(self, kind: str = DIR_KIND_OPEN) -> str:
        """Thư mục dùng ở lần trước của hộp Mở/Lưu loại `kind`; rỗng = chưa có."""
        key = _LAST_DIR_KEYS.get(kind, KEY_LAST_OPEN_DIR)
        return str(self.get(key, "") or "")

    def set_last_dir(self, kind: str, path: str) -> None:
        """Ghi thư mục vừa dùng; đường dẫn trống hoặc không còn tồn tại thì xoá khoá."""
        key = _LAST_DIR_KEYS.get(kind, KEY_LAST_OPEN_DIR)
        text = os.path.abspath(str(path or "").strip()) if path else ""
        if not text or not os.path.isdir(text):
            self.set(key, "")
            return
        if text == self.last_dir(kind):
            return                      # khong ghi lai de dung phat signal thua
        self.set(key, text)

    def start_directory(self, fallback: str = "", kind: str = DIR_KIND_OPEN) -> str:
        """Thư mục nên mở ra: lần gần nhất -> người dùng đặt -> `fallback`.

        Mục nào không còn tồn tại (xoá thư mục, cắm USB...) bị bỏ qua nên hộp
        thoại không mở ra chỗ ma.
        """
        for candidate in (self.last_dir(kind), self.default_dir()):
            if candidate and os.path.isdir(candidate):
                return candidate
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
            self._cache.pop(KEY_WINDOW_GEOMETRY, None)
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

    # ------------------------------------------------------------------
    # Chế độ nâng cao: hiện / ẩn tab Script PASCL
    # ------------------------------------------------------------------
    def show_script_tab(self) -> bool:
        return _to_bool(self.get(KEY_SHOW_SCRIPT_TAB), DEFAULT_SHOW_SCRIPT_TAB)

    def set_show_script_tab(self, enabled: bool) -> None:
        self.set(KEY_SHOW_SCRIPT_TAB, bool(enabled))

    # ------------------------------------------------------------------
    # Phase 3 (thử nghiệm): ràng buộc P1/P2 live khi chạy mô phỏng
    # ------------------------------------------------------------------
    def point_binding_live(self) -> bool:
        return _to_bool(self.get(KEY_POINT_BINDING_LIVE), DEFAULT_POINT_BINDING_LIVE)

    def set_point_binding_live(self, enabled: bool) -> None:
        self.set(KEY_POINT_BINDING_LIVE, bool(enabled))

    # ------------------------------------------------------------------
    # Màu lớp phủ thiết kế trên canvas (tên phần tử & nhãn điểm P1/P2/P3)
    # ------------------------------------------------------------------
    def element_name_color(self) -> str:
        return _normalize_hex_color(self.get(KEY_ELEMENT_NAME_COLOR), DEFAULT_ELEMENT_NAME_COLOR)

    def set_element_name_color(self, hex_color: str) -> None:
        norm = _normalize_hex_color(hex_color, DEFAULT_ELEMENT_NAME_COLOR)
        if norm == self.element_name_color() and self.get(KEY_ELEMENT_NAME_COLOR) is not None:
            return
        self.set(KEY_ELEMENT_NAME_COLOR, norm)

    def point_marker_color(self) -> str:
        return _normalize_hex_color(self.get(KEY_POINT_MARKER_COLOR), DEFAULT_POINT_MARKER_COLOR)

    def set_point_marker_color(self, hex_color: str) -> None:
        norm = _normalize_hex_color(hex_color, DEFAULT_POINT_MARKER_COLOR)
        if norm == self.point_marker_color() and self.get(KEY_POINT_MARKER_COLOR) is not None:
            return
        self.set(KEY_POINT_MARKER_COLOR, norm)
