"""
Hệ thống Đa ngôn ngữ (i18n - Internationalization) cho PyPAKMA_2.
Cung cấp bộ điều phối I18nManager (Singleton) tra cứu từ điển O(1) trong bộ nhớ,
cơ chế Fallback 3 tầng an toàn tuyệt đối và hỗ trợ Hot-switch thời gian thực qua Qt Signal.
"""
from typing import Any, Dict, Optional
import os
import json
from PyQt6.QtCore import QObject, pyqtSignal, QSettings


class I18nManager(QObject):
    """
    Bộ quản lý ngôn ngữ toàn cục (Singleton).
    """
    language_changed = pyqtSignal(str)
    _instance: Optional["I18nManager"] = None

    LANGUAGE_NAMES = {
        "vi": "Tiếng Việt",
        "en": "English",
        "de": "Deutsch (JPAKMA)"
    }

    def __init__(self, default_lang: str = "vi"):
        super().__init__()
        self.fallback_lang: str = "en"
        self._catalogs: Dict[str, Dict[str, Any]] = {}
        self._load_catalogs()

        # Đọc cấu hình đã lưu từ QSettings nếu có
        settings = QSettings("PAKMA", "PyPAKMA_2")
        saved_lang = settings.value("language", default_lang, type=str)
        if saved_lang in self._catalogs:
            self.current_lang: str = saved_lang
        elif default_lang in self._catalogs:
            self.current_lang = default_lang
        else:
            self.current_lang = "en"

    @classmethod
    def get_instance(cls) -> "I18nManager":
        if cls._instance is None:
            cls._instance = I18nManager()
        return cls._instance

    def _get_i18n_dir(self) -> str:
        """Xác định đường dẫn tuyệt đối tới thư mục resources/i18n."""
        util_dir = os.path.dirname(os.path.abspath(__file__))
        app_dir = os.path.dirname(util_dir)
        return os.path.join(app_dir, "resources", "i18n")

    def _load_catalogs(self):
        """Nạp toàn bộ các file từ điển json vào bộ nhớ đệm RAM O(1)."""
        i18n_dir = self._get_i18n_dir()
        if not os.path.isdir(i18n_dir):
            return

        for fname in os.listdir(i18n_dir):
            if fname.endswith(".json"):
                lang_code = fname[:-5].lower()
                fpath = os.path.join(i18n_dir, fname)
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        self._catalogs[lang_code] = json.load(f)
                except Exception as e:
                    print(f"[i18n] Lỗi nạp từ điển {fname}: {e}")

    def get_language(self) -> str:
        """Lấy mã ngôn ngữ hiện tại ('vi', 'en', 'de')."""
        return self.current_lang

    def set_language(self, lang_code: str) -> bool:
        """Thiết lập ngôn ngữ hiện tại và phát tín hiệu language_changed."""
        code = lang_code.lower()
        if code not in self._catalogs:
            return False

        if code != self.current_lang:
            self.current_lang = code
            settings = QSettings("PAKMA", "PyPAKMA_2")
            settings.setValue("language", code)
            self.language_changed.emit(code)
        return True

    def get_available_languages(self) -> Dict[str, str]:
        """Trả về danh mục các ngôn ngữ hỗ trợ: {'vi': 'Tiếng Việt', ...}."""
        res = {}
        for code in self._catalogs.keys():
            res[code] = self.LANGUAGE_NAMES.get(code, code.upper())
        return res

    def _lookup(self, lang: str, key_path: str) -> Optional[Any]:
        """Tra cứu một key dạng phân cấp 'formula.err_undefined_var' trong từ điển."""
        catalog = self._catalogs.get(lang)
        if not catalog:
            return None

        parts = key_path.split(".")
        curr: Any = catalog
        for part in parts:
            if isinstance(curr, dict) and part in curr:
                curr = curr[part]
            else:
                return None
        return curr

    def translate(self, key: str, default: Optional[str] = None, **kwargs) -> str:
        """
        Tra cứu chuỗi ngôn ngữ với 3 tầng Fallback an toàn:
          Tầng 1: Ngôn ngữ hiện tại (current_lang).
          Tầng 2: Ngôn ngữ mặc định fallback (fallback_lang, mặc định 'en').
          Tầng 3: Chuỗi mặc định (default) hoặc chính khóa 'key'.
        Tự động format tham số an toàn nếu có kwargs.
        """
        val = self._lookup(self.current_lang, key)
        if val is None and self.current_lang != self.fallback_lang:
            val = self._lookup(self.fallback_lang, key)

        if val is None:
            val = default if default is not None else key

        if kwargs and isinstance(val, str):
            try:
                return val.format(**kwargs)
            except Exception:
                return val
        return str(val)


def tr(key: str, default: Optional[str] = None, **kwargs) -> str:
    """
    Hàm dịch thuật toàn cục tiện ích:
      tr("formula.err_undefined_var", vars="x")
      tr("common.ok")
    """
    return I18nManager.get_instance().translate(key, default=default, **kwargs)
