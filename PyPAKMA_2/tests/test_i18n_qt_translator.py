# -*- coding: utf-8 -*-
"""Co che i18n thu hai cua Qt (QTranslator) + khoa chuoi cua nut In.

`util/i18n.py::I18nManager` song hai co che:
  (1) catalog JSON cua app (vi/en/de) cho chuoi do ta tu viet, va
  (2) QTranslator nap file .qm cua Qt cho widget chuan cua Qt (hop thoai
      In/Mo/Luu, QMessageBox, nut Cancel...).
 Cot (2) den tu luong tan_dev va TRUOC day chua co test bao phu nao.

Nhom loi can khoa:
  - Khoa JSON thieu -> nut In van hien "Print" o che do vi/de (fallback
    `default` im lang, khong bao loi). Da xay ra voi `ui.print`/`ui.print_tip`.
  - Quen `removeTranslator` khi doi ngon ngu -> dich de chong, ngon ngu cang
    doi cang lem.
  - Quen giu tham chieu QTranslator -> Python GC an mat ban dich (chay OK luc
    dau, lem sau vai lan doi).
  - Ngon ngu khong co san .qm (tieng Viet) phai bo sot ve tieng Anh, khong loi.
  - Thu tu: `.qm` phai cai dat XONG TRUOC khi phat `language_changed`, neu khong
    chu thich hoa goi mo hop thoai trong luc doi ngon ngu se dung ngon ngu cu.
"""
import ast
import gc
import io
import json
import os
import pathlib
import weakref

import pytest
from PyQt6.QtCore import (
    QCoreApplication, QLibraryInfo, QSettings, QTranslator
)
from PyQt6.QtWidgets import QFileDialog, QPushButton

from util.i18n import I18nManager, tr

APP_DIR = pathlib.Path(__file__).resolve().parents[1]
I18N_DIR = APP_DIR / "resources" / "i18n"
LANGS = ("vi", "en", "de")

# Chuoi thuat thu cua chinh Qt (KHONG nam trong catalog JSON) -> chi doi duoc khi
# QTranslator nap .qm that. "New Folder" cua QFileDialog duoc dich la
# "Neues Verzeichnis" trong qtbase_de.qm (da do bang scratch/probe_qt_translator.py).
QT_PROBE_CONTEXT = "QFileDialog"
QT_PROBE_SOURCE = "New Folder"
QT_PROBE_GERMAN = "Neues Verzeichnis"


@pytest.fixture
def mgr(qapp):
    """Manager singleton + phuc hoi ngon ngu/QSettings sau test (tranh do vao test khac)."""
    manager = I18nManager.get_instance()
    original = manager.get_language()
    yield manager
    # `set_language` la no-op khi ngon ngu khong doi, ma co test ghi tran
    # `current_lang` truc tiep (gia lap ma 'xx'/khong co catalog) nen trang thai
    # .qm co the lech khoi `current_lang` -> phai nap lai .qm vo dieu kien.
    manager.current_lang = original
    manager.set_language(original)
    manager._apply_qt_translator()
    QSettings("PAKMA", "PyPAKMA_2").remove("language")
    if original == "en":
        # Tieng Anh mac dinh cua Qt: khong duoc sot translator nao qua test khac.
        assert manager._qt_translators == []


def _qt_de_available() -> bool:
    """Co file dich .qm tieng Duc trong Qt dang cai dat khong (may nay co, CI co the khong)."""
    trans_dir = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    return any(os.path.isfile(os.path.join(trans_dir, base + "_de.qm"))
               for base in ("qtbase", "qt"))


def _load(lang: str) -> dict:
    with io.open(str(I18N_DIR / (lang + ".json")), encoding="utf-8") as f:
        return json.load(f)


def _lookup(cat: dict, key: str):
    cur = cat
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _flatten(cat: dict, prefix: str = "") -> set:
    keys = set()
    for k, v in cat.items():
        path = prefix + "." + k if prefix else k
        if isinstance(v, dict):
            keys |= _flatten(v, path)
        else:
            keys.add(path)
    return keys


def _static_i18n_keys_in_code() -> set:
    """AST-parsing toan bo code ung dung, lay cac khoa i18n dang chuoi tinh.

    Nho: `reg(action, "text_key", text_default, "tip_key", tip_default)` ->
    khoa nam o chi so 1 va 3 (chi so 2, 4 la chuoi fallback, KHONG phai khoa).
    """
    skip_dirs = {"__pycache__", "build", "dist", "tests", "resources", "scratch", ".git"}
    found = set()

    def is_str(node):
        return isinstance(node, ast.Constant) and isinstance(node.value, str)

    for dirpath, dirnames, filenames in os.walk(str(APP_DIR)):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            try:
                tree = ast.parse(io.open(os.path.join(dirpath, fn), encoding="utf-8").read())
            except (SyntaxError, UnicodeDecodeError):
                continue
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                name = node.func.id if isinstance(node.func, ast.Name) else (
                    node.func.attr if isinstance(node.func, ast.Attribute) else None)
                args = node.args
                if name in ("tr", "translate") and args and is_str(args[0]):
                    found.add(args[0].value)
                elif name in ("bind_text", "bind_tip") and len(args) >= 2 and is_str(args[1]):
                    found.add(args[1].value)
                elif name == "reg":
                    for idx in (1, 3):
                        if idx < len(args) and is_str(args[idx]):
                            found.add(args[idx].value)
    return found


def _file_dialog_buttons(qtbot) -> list:
    """Doc chuoi nut cua hop thoai Mo file chuan cua Qt (ban cua Qt, khong phai cua ta).

    Buoc DontUseNativeDialog de Qt dung widget cua no (hop thoai go native cua
    Windows KHONG do QTranslator dich).
    """
    dlg = QFileDialog(None, "Open", str(APP_DIR))
    qtbot.addWidget(dlg)
    dlg.setOption(QFileDialog.Option.DontUseNativeDialog, True)
    return [b.text() for b in dlg.findChildren(QPushButton)]


# ----------------------------------------------------------------------
# (1) Catalog JSON: khoa nut In + bat buoc ba ngon ngu bang phan khoa
# ----------------------------------------------------------------------
def test_khoa_in_co_du_trong_ba_catalog():
    """`ui.print`/`ui.print_tip` tung thieu o CA BA catalog (lac khi merge tan_dev)."""
    for lang in LANGS:
        cat = _load(lang)
        for key in ("ui.print", "ui.print_tip"):
            val = _lookup(cat, key)
            assert isinstance(val, str) and val.strip(), "%s thieu trong catalog %s" % (key, lang)


def test_ba_catalog_phai_trung_khop_tap_hop_khoa():
    """Khong duoc dich che: them key vao mot ngon ngu thi phai co o moi ngon ngu."""
    sets = {lang: _flatten(_load(lang)) for lang in LANGS}
    baseline = sets["en"]
    for lang, keys in sets.items():
        assert keys == baseline, "%s lech %d key so voi en" % (
            lang, len(keys ^ baseline))


def test_moi_khoa_tr_trong_code_deu_nam_trong_catalog():
    """Bat dung lop loi "code dung khoa ma catalog khong co" (nut In mac dich nghia vay)."""
    keys = _static_i18n_keys_in_code()
    assert keys, "AST khong tim thay khoa i18n nao - co dieu gi do sai trong phan tich"
    catalogs = {lang: _load(lang) for lang in LANGS}
    missing = {key: [lang for lang in LANGS if _lookup(catalogs[lang], key) is None]
               for key in keys}
    missing = {k: v for k, v in missing.items() if v}
    assert not missing, "Thieu key: %s" % sorted(missing.items())


def test_tr_tra_chuoi_dich_cua_nut_in_theo_tung_ngon_ngu(monkeypatch, mgr):
    """Sau khi bo key, `tr` khong duoc roi ve fallback "Print" nua (vi: "In", de: "Drucken")."""
    expect = {"vi": "In", "de": "Drucken", "en": "Print"}
    for lang, wanted in expect.items():
        monkeypatch.setattr(mgr, "current_lang", lang)
        assert tr("ui.print") == wanted
        assert "[" in tr("ui.print_tip") and "Ctrl" in tr("ui.print_tip").replace("Strg", "Ctrl")


# ----------------------------------------------------------------------
# (2) QTranslator .qm: so luong, thu tu, GC, bo sot khi thieu file dich
# ----------------------------------------------------------------------
def test_doi_ngon_ngu_lap_lai_khong_de_translator_chong_doi(mgr):
    """Quen `removeTranslator` thi moi lan doi ngon ngu lai them 2 translator -> lem dan."""
    mgr.set_language("en")
    assert mgr._qt_translators == []
    if not _qt_de_available():
        pytest.skip("Qt cai dat nay khong co qtbase_de.qm")

    mgr.set_language("de")
    cap = len(mgr._qt_translators)
    assert cap >= 1
    for _ in range(4):
        mgr.set_language("de")
        mgr.set_language("en")
        assert mgr._qt_translators == []
        mgr.set_language("de")
        assert len(mgr._qt_translators) == cap, "translator tich luy (%d > %d)" % (
            len(mgr._qt_translators), cap)


def test_hop_thoai_chuan_cua_Qt_doi_chu_theo_ngon_ngu(mgr, qtbot):
    """Nut cua hop thoai Qt (&Open/Cancel) phai theo ngon ngu, do .qm - khong qua JSON."""
    if not _qt_de_available():
        pytest.skip("Qt cai dat nay khong co qtbase_de.qm")
    mgr.set_language("de")
    assert len(mgr._qt_translators) >= 1
    de_buttons = _file_dialog_buttons(qtbot)
    assert "&\u00d6ffnen" in de_buttons, de_buttons
    assert "Abbrechen" in de_buttons, de_buttons

    mgr.set_language("en")
    en_buttons = _file_dialog_buttons(qtbot)
    assert "&Open" in en_buttons, en_buttons
    assert "Cancel" in en_buttons, en_buttons


def test_ve_en_phai_go_het_translator_khong_sot_ban_dich_cu(mgr):
    """Doi nguoc lai en ma van con tieng Duc = `removeTranslator` chua chay du."""
    if not _qt_de_available():
        pytest.skip("Qt cai dat nay khong co qtbase_de.qm")
    mgr.set_language("de")
    assert QCoreApplication.translate(QT_PROBE_CONTEXT, QT_PROBE_SOURCE) == QT_PROBE_GERMAN
    mgr.set_language("en")
    assert mgr._qt_translators == []
    assert QCoreApplication.translate(QT_PROBE_CONTEXT, QT_PROBE_SOURCE) == QT_PROBE_SOURCE


def test_ngon_ngu_khong_co_file_dich_phai_bo_sot_ve_tieng_Anh(mgr):
    """Tieng Viet khong co qtbase_vi.qm: widget cua Qt giu tieng Anh, khong duong loi."""
    trans_dir = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if os.path.isfile(os.path.join(trans_dir, "qtbase_vi.qm")):
        pytest.skip("Qt cai dat nay DA co qtbase_vi.qm - khong con la truong hop thieu file")
    mgr.set_language("vi")
    # Tieng Viet khong co qtbase_vi.qm nen KHONG nap duoc file .qm; chi co bang
    # dich du phong cua app (util/qt_builtin_translations.py) voi vai chuoi.
    from util.qt_builtin_translations import QtBuiltinTranslator
    assert all(isinstance(t, QtBuiltinTranslator) for t in mgr._qt_translators)
    assert QCoreApplication.translate(QT_PROBE_CONTEXT, QT_PROBE_SOURCE) == QT_PROBE_SOURCE


def test_giu_tham_chieu_de_GC_khong_an_mat_ban_dich(mgr):
    """Phai giu QTranslator trong `self._qt_translators`; mat ref la ban dich bi an.

    Co doi chieu (control): mot QTranslator khong ai tro se bi GC thu hoi that,
    nen viec `mgr._qt_translators` con song sau gc.collect() la no co y nghia
    (chu khong phai do GC lam nguyen lieu).
    """
    if not _qt_de_available():
        pytest.skip("Qt cai dat nay khong co qtbase_de.qm")

    loose = QTranslator()
    loose_ref = weakref.ref(loose)
    del loose
    gc.collect()
    assert loose_ref() is None, "GC khong thu hoi QTranslator -> test duoi day rong"

    mgr.set_language("de")
    kept = [weakref.ref(t) for t in mgr._qt_translators]
    assert kept, "set_language('de') khong cai dat translator nao"
    for _ in range(3):
        gc.collect()
    assert all(r() is not None for r in kept), \
        "QTranslator bi GC thu hoi vi khong duoc giu tham chieu"
    assert QCoreApplication.translate(QT_PROBE_CONTEXT, QT_PROBE_SOURCE) == QT_PROBE_GERMAN


def test_nap_qm_xong_truoc_khi_phat_language_changed(mgr, monkeypatch):
    """Thu tu trong `set_language`: .qm phai cai dat TRUOC khi phat signal.

    Neu nguoc lai, chu thich hoa mo hop thoai Qt ngay trong luc doi ngon ngu (hoac
    `retranslate_ui` cua widget doc chuoi Qt) se con dung ngon ngu cu.
    """
    if not _qt_de_available():
        pytest.skip("Qt cai dat nay khong co qtbase_de.qm")
    seen = {}

    def on_changed(code):
        seen["qt_text"] = QCoreApplication.translate(QT_PROBE_CONTEXT, QT_PROBE_SOURCE)
        seen["installed"] = len(mgr._qt_translators)

    mgr.set_language("en")
    mgr.language_changed.connect(on_changed)
    try:
        mgr.set_language("de")
    finally:
        mgr.language_changed.disconnect(on_changed)
    assert seen["installed"] >= 1
    assert seen["qt_text"] == QT_PROBE_GERMAN


def test_khong_co_file_dich_thi_bo_sot_khong_lam_chop(mgr, tmp_path):
    """`_apply_qt_translator` phai an toan khi file dich khong ton tai.

    Hai kieu: (a) `QTranslator.load` chi vao thu muc rong -> tra ve False chu
    khong ngoai le; (b) ma ngon ngu khong co .qm nao (vi du 'xx') -> 0 cai dat,
    app van chay. Doi so cua `QLibraryInfo.path` la enum nen khong monkeypatch
    duoc duong dan; dung cach dat ngon ngu gia ma.
    """
    original = list(mgr._qt_translators)
    try:
        mgr._qt_translators.clear()
        for bogus_dir in (str(tmp_path), str(tmp_path / "khong_ton_tai"), ""):
            assert QTranslator().load("qtbase_de.qm", bogus_dir) is False
        mgr.current_lang = "xx"
        mgr._apply_qt_translator()
        assert mgr._qt_translators == []
    finally:
        app = QCoreApplication.instance()
        for translator in mgr._qt_translators:
            app.removeTranslator(translator)
        mgr._qt_translators[:] = original


def test_chuoi_cua_hop_thoai_in_doi_theo_ngon_ngu(mgr):
    """Hop thoai In cua Qt (nut "Print") do .qm dich, khong phai catalog JSON.

    KHONG thu dung QPrinter/QPrintDialog that trong pytest: do la loi COM
    0x80040155 (REGDB_E_CLASSNOTREG) may khong co driver may in + offscreen
    (da do truc tiep tren may nay), con ngoai le C++ thi khong test nao bat
    duoc. O day chi kiem chuoi ma hop thoai In se dung khi no duoc mo.
    """
    if not _qt_de_available():
        pytest.skip("Qt cai dat nay khong co qtbase_de.qm")

    def print_label():
        return QCoreApplication.translate("QPrintDialog", "Print")

    mgr.set_language("en")
    assert print_label() == "Print"
    mgr.set_language("de")
    assert print_label() == "Drucken"
    mgr.set_language("vi")
    # Tieng Viet khong co qtbase_vi.qm -> chuoi cua Qt dung tieng Anh mac dinh;
    # co the con bang dich du phong cua app nhung khong cham toi QPrintDialog.
    from util.qt_builtin_translations import QtBuiltinTranslator
    assert all(isinstance(t, QtBuiltinTranslator) for t in mgr._qt_translators)
    assert print_label() == "Print"


def test_nut_in_tren_MainView_that_doi_theo_ngon_ngu(mgr, qtbot):
    """Khoa ca duong noi ket that: `tr` + `reg` + `retranslate_ui` cua MainView.

    Cac test o tren chi kiem tung tang mot; test nay dung MainView that (toolbar
    26 action, khoi dong ~0.8 s) de dam bao nut In THAY DOI chu that khi hot-switch,
    va ma ngon ngu khong co catalog phai bi tu choi chu khong pha UI dang hien.
    """
    from gui.main_view import MainView

    view = MainView()
    qtbot.addWidget(view)
    actions = [a for a in view.toolbar.actions() if a.shortcut().toString() == "Ctrl+P"]
    assert len(actions) == 1, "nut In (Ctrl+P) phai co dung mot tren toolbar"
    act = actions[0]

    cases = (
        ("en", "Print", "Print the active window [Ctrl+P]"),
        ("vi", "In", "In cửa sổ đang hiển thị [Ctrl+P]"),
        ("de", "Drucken", "Aktives Fenster drucken [Strg+P]"),
    )
    for lang, want_text, want_tip in cases:
        assert mgr.set_language(lang), "khong chap nhan ma ngon ngu %s" % lang
        assert act.text() == want_text, (lang, act.text())
        assert act.toolTip() == want_tip, (lang, act.toolTip())

    # Ma ngon ngu la (khong co catalog): set_language phai tra False va khong doi UI.
    assert mgr.set_language("xx") is False
    assert act.text() == "Drucken"
