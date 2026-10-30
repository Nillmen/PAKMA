# -*- coding: utf-8 -*-
"""Test cấu hình cấp ỨNG DỤNG: kho QSettings, hộp Cài đặt và các chỗ nối thật.

Hộp Cai dat la cap TOAN BO CHUONG TRINH (ngon ngu, co chu, thu muc mac dinh,
cach in, kich thuoc cua so) - khac voi Project Options la cau hinh cua TEP.
Vi the test can kiem: (1) gia tri mac dinh va chuyen doi cua kho, (2) hop thoai
nap/luu dung kho, (3) chuoi cua hop thoai co trong ca 3 tu dien, (4) ngon ngu
khong con nam trong Project Options nua.

Toan bo test dung FakeStore thay vi QSettings that de khong vit registry
(HKCU\\Software\\PAKMA\\PyPAKMA_2) cua nguoi dung.
"""
import json
import pathlib
import re

import pytest
from PyQt6.QtWidgets import QComboBox

from util.app_settings import (
    AppSettings, DEFAULT_UI_FONT_SIZE, UI_FONT_SIZE_MIN, UI_FONT_SIZE_MAX,
    KEY_UI_FONT_SIZE, KEY_DEFAULT_DIR, KEY_SHOW_PRINT_DIALOG,
    KEY_REMEMBER_WINDOW,
)
from util.i18n import I18nManager
from gui.dlg.settings_dialog import SettingsDialog

ROOT = pathlib.Path(__file__).resolve().parents[1]
I18N_DIR = ROOT / "resources" / "i18n"
LANGS = ("en", "vi", "de")


class FakeStore:
    """Kho gia theo Giao duc cua QSettings: value / setValue / remove / sync."""

    def __init__(self, initial=None):
        self.data = dict(initial or {})
        self.sync_count = 0

    def value(self, key, default=None):
        return self.data.get(key, default)

    def setValue(self, key, value):
        self.data[key] = value

    def remove(self, key):
        self.data.pop(key, None)

    def sync(self):
        self.sync_count += 1


@pytest.fixture
def store():
    """AppSettings dung kho gia, co ghi lap singleton (chuot test khong vit nhau)."""
    settings = AppSettings(store=FakeStore())
    AppSettings._instance = settings
    yield settings
    AppSettings._instance = None


# ----------------------------------------------------------------------
# Kho cấu hình
# ----------------------------------------------------------------------

def test_gia_tri_mac_dinh_cua_kho(store):
    assert store.ui_font_size() == DEFAULT_UI_FONT_SIZE
    assert store.default_dir() == ""
    assert store.show_print_dialog() is True
    assert store.remember_window_geometry() is True
    assert store.window_geometry() is None


def test_co_chu_bat_buoc_trong_gioi_han(store):
    store.set_ui_font_size(40)
    assert store.ui_font_size() == UI_FONT_SIZE_MAX
    store.set_ui_font_size(2)
    assert store.ui_font_size() == UI_FONT_SIZE_MIN


def test_doc_gia_tu_registry_dang_chuoi(store):
    """QSettings luu so/boolean du dang chuoi tuy nen: phai doc duoc ca 2 loi."""
    store.store.data.update({
        KEY_UI_FONT_SIZE: "12",
        KEY_SHOW_PRINT_DIALOG: "false",
        KEY_REMEMBER_WINDOW: "true",
    })
    assert store.ui_font_size() == 12
    assert store.show_print_dialog() is False
    assert store.remember_window_geometry() is True


def test_signal_changed_bao_ten_khoa_vua_doi(store):
    seen = []
    store.changed.connect(seen.append)
    store.set_default_dir("D:/tmp")
    assert seen == [KEY_DEFAULT_DIR]


def test_start_directory_bo_qua_thu_muc_khong_con_ton_tai(store, tmp_path):
    missing = str(tmp_path / "khong_co_thu_muc_nay")
    store.set_default_dir(missing)
    assert store.start_directory("D:/fallback") == "D:/fallback"

    store.set_default_dir(str(tmp_path))
    assert store.start_directory("D:/fallback") == str(tmp_path)


def test_tat_nho_cua_so_thi_xoa_du_lieu_cu(store):
    store.set_window_geometry(b"BYTES")
    assert store.window_geometry() == b"BYTES"
    store.set_remember_window_geometry(False)
    assert store.window_geometry() is None
    # Tat roi thi ghi bo qua, du goi truc tiep ham set.
    store.set_window_geometry(b"MOI")
    assert store.window_geometry() is None


def test_ngon_ngu_doc_dung_khoa_cua_i18n(store):
    """Khoa 'language' do I18nManager ghi; AppSettings chi doc ho o cung mot kho."""
    store.store.data["language"] = "DE"
    assert store.language() == "de"


def test_get_instance_tra_ve_dung_mot_object():
    assert AppSettings.get_instance() is AppSettings.get_instance()


# ----------------------------------------------------------------------
# Hộp thoại Cài đặt
# ----------------------------------------------------------------------

def test_hop_thoai_nap_gia_tri_tu_kho(store, qtbot):
    store.set_ui_font_size(12)
    store.set_default_dir("D:/demo")
    store.set_show_print_dialog(False)
    store.set_remember_window_geometry(False)

    dlg = SettingsDialog(settings=store)
    qtbot.addWidget(dlg)
    assert isinstance(dlg.combo_language, QComboBox)
    assert dlg.spin_font_size.value() == 12
    assert dlg.edit_dir.text() == "D:/demo"
    assert dlg.chk_print_dialog.isChecked() is False
    assert dlg.chk_remember_window.isChecked() is False


def test_hop_thoai_ok_luu_du_cau_hinh(store, qtbot, tmp_path, monkeypatch):
    applied = []
    monkeypatch.setattr(
        I18nManager, "set_language",
        lambda self, code: (applied.append(code), True)[1])

    dlg = SettingsDialog(settings=store)
    qtbot.addWidget(dlg)
    thu_muc = str(tmp_path)
    dlg.spin_font_size.setValue(14)
    dlg.edit_dir.setText(thu_muc)
    dlg.chk_print_dialog.setChecked(False)
    dlg.chk_remember_window.setChecked(True)
    dlg.on_accept()

    assert store.ui_font_size() == 14
    assert store.default_dir() == thu_muc
    assert store.show_print_dialog() is False
    assert store.remember_window_geometry() is True
    assert applied, "phai goi I18nManager.set_language khi OK"


def test_hop_thoai_tu_choi_thu_muc_khong_ton_tai(store, qtbot, monkeypatch):
    """Thu muc sai bi chan lai: khong duoc ghi vao kho, khong dong hop thoai."""
    dlg = SettingsDialog(settings=store)
    qtbot.addWidget(dlg)
    dlg.edit_dir.setText("D:/khong_co_thu_muc_nay")
    warned = []
    monkeypatch.setattr(
        "PyQt6.QtWidgets.QMessageBox.warning",
        lambda *a, **k: warned.append(a))
    dlg.on_accept()
    assert warned, "phai canh bao khi thu muc khong ton tai"
    assert store.default_dir() == ""


# ----------------------------------------------------------------------
# Chuỗi i18n và chỗ nối thật
# ----------------------------------------------------------------------

BIND_RE = re.compile(r'bind_(?:text|tip|title)\(\s*\w+\s*,\s*"([a-z0-9_.]+)"')
TR_RE = re.compile(r'\btr\(\s*"([a-z0-9_.]+)"')


def _flatten(data, prefix=""):
    out = {}
    for key, value in data.items():
        full = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            out.update(_flatten(value, full))
        else:
            out[full] = value
    return out


def test_moi_chuoi_cua_hop_cai_dat_deu_co_trong_ca_ba_tu_dien():
    source = (ROOT / "gui" / "dlg" / "settings_dialog.py").read_text(encoding="utf-8")
    keys = set(BIND_RE.findall(source)) | set(TR_RE.findall(source)) | {
        "ui.settings", "ui.settings_tip"          # nhan nut tren toolbar
    }
    assert keys, "tinh duoc chuoi khoa nao tu settings_dialog.py"

    catalogs = {}
    for lang in LANGS:
        with open(I18N_DIR / f"{lang}.json", encoding="utf-8") as f:
            catalogs[lang] = _flatten(json.load(f))

    for key in sorted(keys):
        for lang in LANGS:
            assert key in catalogs[lang], f"{lang}.json thieu khoa {key}"
            assert str(catalogs[lang][key]).strip(), f"{lang}.json {key} rong"


def test_nut_cai_dat_co_tren_toolbar_va_dich_theo_ngon_ngu(qtbot):
    from gui.main_view import MainView

    view = MainView()
    qtbot.addWidget(view)
    actions = [a for a in view.toolbar.actions() if a.text()]
    mgr = I18nManager.get_instance()
    mgr.set_language("en")
    nut = [a for a in actions if a.text() == "Settings"]
    assert len(nut) == 1, "phai co dung mot nut Settings tren toolbar"
    mgr.set_language("vi")
    assert nut[0].text() == "Cài đặt"
    mgr.set_language("de")
    assert nut[0].text() == "Einstellungen"
    mgr.set_language("en")


def test_thu_muc_m_file_dung_cai_cua_un_g_dung(qtbot, store, tmp_path):
    """MainView.project_folder() phai lay thu muc mac dinh tu hop Cai dat."""
    from gui.main_view import MainView

    view = MainView()
    qtbot.addWidget(view)
    store.set_default_dir(str(tmp_path))
    assert view.project_folder() == str(tmp_path)

    store.set_default_dir("")
    assert view.project_folder().endswith("demo-pap")


def test_project_options_khong_con_muc_ngon_ngu_nua(qtbot):
    """Ngôn ngữ đã về hộp Cài đặt; Project Options chỉ còn cấu hình của tệp."""
    from gui.dlg.project_options_dialog import ProjectOptionsDialog
    from model.settings_model import SettingsModel

    dlg = ProjectOptionsDialog(SettingsModel())
    qtbot.addWidget(dlg)
    assert not hasattr(dlg, "combo_language")


def test_icon_banh_rang_cua_nut_cai_dat_doc_duoc():
    """Icon phai ton tai trong resources/images, neu khong nut chi con o trang."""
    from util.constants import Icons
    from util.resource_manager import get_image_path, get_icon

    assert pathlib.Path(get_image_path(Icons.SETTINGS)).exists()
    assert not get_icon(Icons.SETTINGS).isNull()
