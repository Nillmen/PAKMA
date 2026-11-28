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
import os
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


def test_hop_thoai_luu_co_point_binding_live(store, qtbot, tmp_path):
    """Công tắc 'P1/P2 live' mặc định tắt và được lưu khi OK."""
    dlg = SettingsDialog(settings=store)
    qtbot.addWidget(dlg)
    assert dlg.chk_point_binding_live.isChecked() is False  # mặc định TẮT

    dlg.edit_dir.setText(str(tmp_path))
    dlg.chk_point_binding_live.setChecked(True)
    dlg.on_accept()
    assert store.point_binding_live() is True


def test_hop_thoai_luu_mau_lop_phu_canvas(store, qtbot, tmp_path):
    """Màu tên phần tử & nhãn điểm P1/P2 có mặc định chuẩn, lưu qua SettingsDialog."""
    from util.app_settings import DEFAULT_ELEMENT_NAME_COLOR, DEFAULT_POINT_MARKER_COLOR
    from gui.widget.widget import Widget

    assert store.element_name_color() == DEFAULT_ELEMENT_NAME_COLOR
    assert store.point_marker_color() == DEFAULT_POINT_MARKER_COLOR
    # Mã màu sai tự quay về mặc định
    store.set_element_name_color("not-a-color")
    assert store.element_name_color() == DEFAULT_ELEMENT_NAME_COLOR

    dlg = SettingsDialog(settings=store)
    qtbot.addWidget(dlg)
    dlg.edit_dir.setText(str(tmp_path))
    dlg._set_overlay_color("element_name", "#0D9488")
    dlg._set_overlay_color("point_marker", "#DC2626")
    dlg.on_accept()

    assert store.element_name_color() == "#0D9488"
    assert store.point_marker_color() == "#DC2626"

    old = AppSettings._instance
    AppSettings._instance = store
    try:
        assert Widget.point_marker_color().name().upper() == "#DC2626"
    finally:
        AppSettings._instance = old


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


def test_thu_muc_m_file_dung_cai_cua_un_g_dung(store, tmp_path):
    """Chua dung lan nao thi mo ra thu muc mac dinh trong hop Cai dat."""
    from gui.util import file_dialog

    store.set_default_dir(str(tmp_path))
    assert file_dialog.start_directory() == str(tmp_path)

    store.set_default_dir("")
    assert file_dialog.start_directory().endswith("demo-pap")


# ----------------------------------------------------------------------
# Nhớ thư mục vừa dùng (Open / Save)
# ----------------------------------------------------------------------

def test_nho_thu_moc_uu_tien_hon_cai_dat(store, tmp_path):
    """Mo ra cho guong dung lan truoc, du hop Cai dat van tro cho khac."""
    from gui.util import file_dialog

    gan_day = tmp_path / "mac_dinh"
    da_dung = tmp_path / "da_dung"
    gan_day.mkdir()
    da_dung.mkdir()
    store.set_default_dir(str(gan_day))

    file_dialog.remember_directory(str(da_dung), file_dialog.DIR_KIND_OPEN)
    assert file_dialog.start_directory(kind=file_dialog.DIR_KIND_OPEN) == str(da_dung)


def test_mo_va_luu_nho_rieng(store, tmp_path):
    """Thu muc cua hop Luu khong duoc ghi de len hop Mo (guong FileAction.java)."""
    from gui.util import file_dialog

    cho_mo = tmp_path / "_mo"
    cho_luu = tmp_path / "_luu"
    cho_mo.mkdir()
    cho_luu.mkdir()

    file_dialog.remember_directory(str(cho_mo), file_dialog.DIR_KIND_OPEN)
    file_dialog.remember_directory(str(cho_luu), file_dialog.DIR_KIND_SAVE)

    assert file_dialog.start_directory(kind=file_dialog.DIR_KIND_OPEN) == str(cho_mo)
    assert file_dialog.start_directory(kind=file_dialog.DIR_KIND_SAVE) == str(cho_luu)


def test_thu_moc_khong_con_ton_tai_bi_bo_qua(store, tmp_path):
    """Xoa thu muc di roi thi hop thoai khong mo ra cho ma, quay ve cai dat."""
    from gui.util import file_dialog

    bien_mat = tmp_path / "bien_mat"
    bien_mat.mkdir()
    file_dialog.remember_directory(str(bien_mat), file_dialog.DIR_KIND_OPEN)
    assert store.last_dir(file_dialog.DIR_KIND_OPEN) == str(bien_mat)

    bien_mat.rmdir()
    # Gia tri cu van con trong kho (khong co dip ghi lai) nhung bi bo qua khi mo:
    assert store.last_dir(file_dialog.DIR_KIND_OPEN) == str(bien_mat)
    assert file_dialog.start_directory(kind=file_dialog.DIR_KIND_OPEN).endswith("demo-pap")

    con_lai = tmp_path / "con_lai"
    con_lai.mkdir()
    store.set_default_dir(str(con_lai))
    assert file_dialog.start_directory(kind=file_dialog.DIR_KIND_OPEN) == str(con_lai)


def test_toi_u_dang_mo_the_nho_lan_truoc(store, tmp_path):
    """Dang mo a.png thi hop chon anh ke do mo dung cho cua a.png."""
    from gui.util import file_dialog

    ngoai = tmp_path / "ngoai"
    cua_a = tmp_path / "cua_a"
    ngoai.mkdir()
    cua_a.mkdir()
    file_dialog.remember_directory(str(ngoai), file_dialog.DIR_KIND_OPEN)

    tep = cua_a / "anh.png"
    tep.write_bytes(b"")
    assert file_dialog.start_directory(hint=str(tep)) == str(cua_a)

    # Ten tep chua ton tai van mo dung cho cua no (dang luu bai ben canh):
    assert file_dialog.start_directory(hint=str(cua_a / "moi.png")) == str(cua_a)

    # Hint vo nghia (ca thu muc cung khong con) -> quay ve cai da nho
    vong = str(tmp_path / "khong_co" / "anh.png")
    assert file_dialog.start_directory(hint=vong) == str(ngoai)


def test_huy_hop_thoai_khong_lam_mat_nho(store, tmp_path):
    """Nguoi dung bam Cancel (duong dan rong) thi thu muc da nho van nguyen ven."""
    from gui.util import file_dialog

    da_dung = tmp_path / "da_dung"
    da_dung.mkdir()
    file_dialog.remember_directory(str(da_dung), file_dialog.DIR_KIND_SAVE)

    file_dialog.remember_directory("", file_dialog.DIR_KIND_SAVE)
    assert store.last_dir(file_dialog.DIR_KIND_SAVE) == str(da_dung)


def test_luu_ten_tep_moi_ghe_vao_thu_moc_da_nho(store, tmp_path, monkeypatch):
    """get_save_file_name ghep ten du dinh vao thu muc gan nhat chu khong bo tro."""
    from PyQt6.QtWidgets import QFileDialog
    from gui.util import file_dialog

    da_dung = tmp_path / "de_luu"
    da_dung.mkdir()
    file_dialog.remember_directory(str(da_dung), file_dialog.DIR_KIND_SAVE)

    seen = {}

    def fake_save(parent, title, directory, name_filter, *args, **kwargs):
        seen["directory"] = directory
        return str(da_dung / "ket_qua.pap"), "PAKMA Project (*.pap)"

    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(fake_save))
    path, _ = file_dialog.get_save_file_name(
        None, "Save", "PAKMA Project (*.pap)", hint="untitled.pap")

    assert seen["directory"] == os.path.join(str(da_dung), "untitled.pap")
    assert path == str(da_dung / "ket_qua.pap")
    assert store.last_dir(file_dialog.DIR_KIND_SAVE) == str(da_dung)


def test_main_view_mo_file_nho_thu_moc_vua_dung(qtbot, store, tmp_path, monkeypatch):
    """Noi that cua hop Mo trong MainView: lan dau cho demo, lan sau cho da dung."""
    from PyQt6.QtWidgets import QFileDialog
    from gui.main_view import MainView
    from gui.util import file_dialog

    cong_viec = tmp_path / "cong_viec"
    cong_viec.mkdir()
    seen = []

    def fake_open(parent, title, directory, name_filter, *args, **kwargs):
        seen.append(directory)
        return "", ""              # bam Cancel de khong tai tep nao

    monkeypatch.setattr(QFileDialog, "getOpenFileName", staticmethod(fake_open))
    view = MainView()
    qtbot.addWidget(view)

    view.open_file_dialog()
    assert seen[0] == file_dialog.demo_project_dir()

    file_dialog.remember_directory(str(cong_viec), file_dialog.DIR_KIND_OPEN)
    view.open_file_dialog()
    assert seen[1] == str(cong_viec)

    # Cancel khong duoc xoa bo nho da co
    view.open_file_dialog()
    assert seen[2] == str(cong_viec)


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
