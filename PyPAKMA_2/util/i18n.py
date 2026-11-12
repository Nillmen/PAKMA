"""
Hệ thống Đa ngôn ngữ (i18n - Internationalization) cho PyPAKMA_2.
Cung cấp bộ điều phối I18nManager (Singleton) tra cứu từ điển O(1) trong bộ nhớ,
cơ chế Fallback 3 tầng an toàn tuyệt đối và hỗ trợ Hot-switch thời gian thực qua Qt Signal.
"""
from typing import Any, Dict, Optional
import os
import json
import weakref
from PyQt6.QtCore import (
    QObject, pyqtSignal, QSettings, QTranslator, QLibraryInfo, QCoreApplication
)
from util.qt_builtin_translations import QT_BUILTIN_TABLES, QtBuiltinTranslator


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

    def __init__(self, default_lang: str = "en"):
        super().__init__()
        self.fallback_lang: str = "en"
        self._catalogs: Dict[str, Dict[str, Any]] = {}
        # Danh sach muc tieu can dich lai khi doi ngon ngu (weakref de tu don khi bi huy).
        self._retranslate_targets: list = []
        # Cac "r rang" chuoi don le: (weakref(widget), kind, key, default).
        self._bindings: list = []
        # Cac QTranslator dang cai dat cho hop thoai chuan cua Qt (giu tham chieu de khong bi GC thu hoi).
        self._qt_translators: list = []
        self._load_catalogs()

        # Ngôn ngữ được nhớ giữa các lần chạy: đổi một lần qua Project Options
        # là lần sau mở app vẫn giữ nguyên (lưu trong QSettings, xem set_language).
        # Lần đầu chưa có lựa chọn -> default_lang; mã đã lưu không còn từ điển
        # (file json bị xóa/đổi tên) -> quay về default_lang để app vẫn khởi động.
        settings = QSettings("PAKMA", "PyPAKMA_2")
        saved_lang = str(settings.value("language", "") or "").lower()
        if saved_lang in self._catalogs:
            self.current_lang: str = saved_lang
        elif default_lang in self._catalogs:
            self.current_lang: str = default_lang
        else:
            self.current_lang = "en"

        # Cai dat QTranslator cua Qt theo ngon ngu khoi dong (an toan neu khong co file dich).
        self._apply_qt_translator()

        # Tu dong dich lai toan bo UI da dang ky khi ngon ngu thay doi (khong can khoi dong lai).
        self.language_changed.connect(self._apply_retranslate_all)

    @classmethod
    def get_instance(cls) -> "I18nManager":
        try:
            if cls._instance is not None:
                _ = cls._instance.objectName()
        except RuntimeError:
            cls._instance = None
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
            self._apply_qt_translator()
            self.language_changed.emit(code)
        return True

    def _get_app_translation_dir(self) -> str:
        """Thư mục .qm riêng của app (nếu có file thả vào), ưu tiên hơn của Qt."""
        util_dir = os.path.dirname(os.path.abspath(__file__))
        app_dir = os.path.dirname(util_dir)
        return os.path.join(app_dir, "resources", "qt_translations")

    def _apply_qt_translator(self) -> None:
        """Cai dat QTranslator de hop thoai chuan cua Qt (Print, Open/Save, MessageBox...)
        theo ngon ngu hien tai.

        App tu quan ly chuoi cua no qua catalog JSON; rieng widget cua Qt dung bo
        dich .qm do Qt cung cap. Neu ngon ngu khong co file .qm (vi du tieng Viet
        khong co qtbase_vi.qm) thi dung bang dich Python trong
        util/qt_builtin_translations.py (menu chuot phai, nut hop thoai chuan).
        """
        app = QCoreApplication.instance()
        if app is None:
            return

        # Go cac translator cu de khong de chong khi nguoi dung doi ngon ngu lien tiep.
        for translator in self._qt_translators:
            app.removeTranslator(translator)
        self._qt_translators.clear()

        if self.current_lang == "en":
            return  # Tieng Anh la mac dinh cua Qt, khong can nap them.

        trans_dirs = (
            self._get_app_translation_dir(),
            QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath),
        )
        for directory in trans_dirs:
            for base in ("qtbase", "qt"):
                translator = QTranslator()
                if translator.load(f"{base}_{self.current_lang}.qm", directory):
                    app.installTranslator(translator)
                    # Phai giu tham chieu, neu khong Python GC se thu hoi va mat ban dich.
                    self._qt_translators.append(translator)

        if not self._qt_translators:
            table = QT_BUILTIN_TABLES.get(self.current_lang)
            if table:
                translator = QtBuiltinTranslator(table)
                app.installTranslator(translator)
                self._qt_translators.append(translator)

    def get_available_languages(self) -> Dict[str, str]:
        """Tra ve danh muc cac ngon ng ho tro: {'vi': 'Tiếng Việt', ...}.

        Ten hien thi duoc doc tu khoa 'language_name' ben trong chinh file JSON cua tung
        ngon ngu, nen viec them mot ngon ngu moi chi can tha them 1 file va.json (khong
        sua code). Neu file khong co 'language_name' thi fallback theo LANGUAGE_NAMES.
        """
        res = {}
        for code in self._catalogs.keys():
            catalog = self._catalogs.get(code) or {}
            display = catalog.get("language_name") or self.LANGUAGE_NAMES.get(code, code.upper())
            res[code] = display
        return res

    # ------------------------------------------------------------------
    # Co che Hot-Switch (dich lai UI truc tiep, khong khoi dong lai app)
    # ------------------------------------------------------------------
    def register_retranslate_target(self, obj) -> None:
        """Dang ky mot object (co ham retranslate_ui()) de tu dong dich lai khi doi ngon ngu.

        Goi ngay retranslate_ui() lan dau de giao dien khoi dong dung ngon ngu dang chon.
        D dung weakref: object bi huy se tu dong ngung duoc goi, khong gay roi bo nho.
        """
        if obj is None or not hasattr(obj, "retranslate_ui"):
            return
        for r in self._retranslate_targets:
            if r() is obj:
                return  # da dang ky
        ref = weakref.ref(obj, lambda _r: self._prune_targets())
        self._retranslate_targets.append(ref)
        obj.retranslate_ui()  # ap dung ngon ngu hien tai ngay lan dau

    def _prune_targets(self) -> None:
        self._retranslate_targets = [r for r in self._retranslate_targets if r() is not None]
        self._bindings = [b for b in self._bindings if b[0]() is not None]

    def bind_text(self, widget, key: str, default: str, kind: str = "tooltip") -> None:
        """Rang buoc mot chuoi cua widget/action voi khoa i18n va tu dong doi khi hot-switch.

        Ap dung ngay tr() hien tai va moi lan language_changed (khong can khoi dong lai).
        kind: "tooltip" (setToolTip), "text" (setText - QAction/QLabel/QPushButton...)
        hoac "title" (setTitle - tieu de QGroupBox).
        Day la cach ngan nhat de code tuong lai them chuoi dau vao i18n ma khong can
        viet retranslate_ui() thu cong.
        """
        if widget is None:
            return
        ref = weakref.ref(widget, lambda _r: self._prune_targets())
        self._bindings.append((ref, kind, key, default))
        self._apply_binding(ref(), kind, key, default)

    @staticmethod
    def _apply_binding(widget, kind: str, key: str, default: str) -> None:
        if widget is None:
            return
        text = I18nManager.get_instance().translate(key, default=default)
        try:
            if kind == "text":
                widget.setText(text)
            elif kind == "title":
                widget.setTitle(text)
            else:
                widget.setToolTip(text)
        except RuntimeError:
            pass  # C++ object da bi huy

    def bind_call(self, obj, method_name: str) -> None:
        """Goi ``obj.method_name()`` moi lan ngon ngu thay doi, an toan khi obj bi huy.

        Dung cho cac Action co nhan/tooltip tinh theo trang thai (Run/Stop, Undo co
        the hoan tac...) nen khong the chi bind_text mot chuoi tinh.
        Ly do khong dung lambda dan: lambda giu tham chieu manh den chinh no nen
        khong tu huy khi Qt xoa bo C++ object, lan doi ngon ngu ke tiep se nom
        RuntimeError tu vat da chet.
        """
        ref = weakref.ref(obj, lambda _r: self._prune_targets())

        def _invoke(*_args) -> None:
            target = ref()
            if target is None:
                return
            try:
                getattr(target, method_name)()
            except RuntimeError:
                pass  # C++ object da bi huy

        self.language_changed.connect(_invoke)

    def _apply_retranslate_all(self, *_args) -> None:
        """Duoc goi khi language_changed: chay retranslate_ui() muc tieu + cap nhat moi binding."""
        self._prune_targets()
        for ref, kind, key, default in list(self._bindings):
            self._apply_binding(ref(), kind, key, default)
        for ref in list(self._retranslate_targets):
            obj = ref()
            if obj is None:
                continue
            try:
                obj.retranslate_ui()
            except Exception as e:  # khong de 1 widget loi lam gay chop toan bo
                print(f"[i18n] Lỗi retranslate_ui cua {type(obj).__name__}: {e}")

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


def bind_text(widget, key: str, default: str) -> None:
    """Rang buoc setText cua widget/action voi khoa i18n + tu dong doi khi hot-switch."""
    I18nManager.get_instance().bind_text(widget, key, default, kind="text")


def bind_tip(widget, key: str, default: str) -> None:
    """Rang buoc setToolTip cua widget/action voi khoa i18n + tu dong doi khi hot-switch."""
    I18nManager.get_instance().bind_text(widget, key, default, kind="tooltip")


def bind_title(widget, key: str, default: str) -> None:
    """Rang buoc setTitle cua QGroupBox voi khoa i18n + tu dong doi khi hot-switch."""
    I18nManager.get_instance().bind_text(widget, key, default, kind="title")


def bind_call(obj, method_name: str) -> None:
    """Goi ham cua obj moi lan ngon ngu doi, ty bo qua neu obj da bi huy."""
    I18nManager.get_instance().bind_call(obj, method_name)
