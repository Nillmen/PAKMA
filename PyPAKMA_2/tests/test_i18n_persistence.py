"""Ngôn ngữ đã chọn phải được nhớ giữa các lần chạy (QSettings).

Người dùng đổi ngôn ngữ một lần trong Project Options, lần sau mở app phải giữ
nguyên lựa chọn đó. Test ghi tạm giá trị vào QSettings rồi khôi phục lại sau khi
chạy để không làm đổi cấu hình thật của máy.
"""
import pytest
from PyQt6.QtCore import QCoreApplication, QSettings

from util.i18n import I18nManager


@pytest.fixture
def settings():
    store = QSettings("PAKMA", "PyPAKMA_2")
    old = store.value("language", None)
    yield store
    if old is None:
        store.remove("language")
    else:
        store.setValue("language", old)
    store.sync()


def _manager():
    """Tạo I18nManager mới (như lúc khởi động) và gỡ QTranslator vừa cài."""
    mgr = I18nManager()
    app = QCoreApplication.instance()
    if app is not None:
        for translator in mgr._qt_translators:
            app.removeTranslator(translator)
    mgr._qt_translators.clear()
    return mgr


def test_luu_ngon_ngu_da_chon(settings):
    settings.setValue("language", "vi")
    settings.sync()

    assert _manager().current_lang == "vi"


def test_ma_da_luu_khong_con_tu_dien_thi_ve_mac_dinh(settings):
    settings.setValue("language", "xx")
    settings.sync()

    assert _manager().current_lang == "en"


def test_lan_dau_chua_co_lua_chon_thi_la_tieng_anh(settings):
    settings.remove("language")
    settings.sync()

    assert _manager().current_lang == "en"
