"""Chuỗi do Qt tự vẽ phải đổi được sang tiếng Việt dù máy không có qtbase_vi.qm.

Áp dụng cho menu chuột phải của ô nhập/khung soạn thảo/khung trợ giúp và các nút
chuẩn trong hộp thoại màu, hộp thoại phông chữ, QMessageBox.
"""
import pytest
from PyQt6.QtCore import QCoreApplication

from util.i18n import I18nManager
from util.qt_builtin_translations import QT_BUILTIN_TABLES, QtBuiltinTranslator


@pytest.fixture
def installed():
    """Cài translator tạm rồi gỡ lại để không ảnh hưởng test khác."""
    app = QCoreApplication.instance()
    keep = []
    yield app, keep
    for translator in keep:
        app.removeTranslator(translator)


def test_bang_dich_phu_cac_menu_soan_thao():
    vi = QT_BUILTIN_TABLES["vi"]

    for context in ("QLineEdit", "QWidgetTextControl", "QTextEdit",
                    "QPlainTextEdit", "QTextBrowser"):
        assert vi[context]["&Undo"] == "&Hoàn tác"
        assert vi[context]["Select All"] == "Chọn tất cả"


def test_translator_tra_loi_qua_qcoreapplication(installed):
    app, keep = installed
    translator = QtBuiltinTranslator(QT_BUILTIN_TABLES["vi"])
    app.installTranslator(translator)
    keep.append(translator)

    assert QCoreApplication.translate("QWidgetTextControl", "&Undo") == "&Hoàn tác"
    assert QCoreApplication.translate("QPlatformTheme", "&Cancel") == "&Hủy"
    assert QCoreApplication.translate("QColorDialog", "Select Color") == "Chọn màu"


def test_chuoi_chua_dich_thi_giu_nguyen_ban_goc(installed):
    """Trả "" sẽ bị Qt coi là bản dịch rỗng -> mất chữ, nên phải trả nguyên bản."""
    app, keep = installed
    translator = QtBuiltinTranslator(QT_BUILTIN_TABLES["vi"])
    app.installTranslator(translator)
    keep.append(translator)

    assert translator.translate("QWidgetTextControl", "Không có trong bảng") == "Không có trong bảng"
    assert translator.translate("QComboBox", "Context chưa có") == "Context chưa có"
    assert QCoreApplication.translate(
        "QWidgetTextControl", "Không có trong bảng") == "Không có trong bảng"


def test_i18n_manager_cai_bang_dich_khi_chon_tieng_viet(installed):
    app, keep = installed
    manager = I18nManager()
    manager.current_lang = "vi"
    manager._apply_qt_translator()
    keep.extend(manager._qt_translators)

    assert manager._qt_translators, "tiếng Việt phải có translator thay cho .qm"
    assert QCoreApplication.translate("QWidgetTextControl", "&Copy") == "&Sao chép"


def test_tieng_anh_khong_cai_translator():
    manager = I18nManager()
    manager.current_lang = "en"
    manager._apply_qt_translator()

    assert manager._qt_translators == []
