# -*- coding: utf-8 -*-
"""
Kiểm thử tự động cho gói 0.8.12 - lap day cac khoảng trong tab Script.

Bo nay NOI TIEP danh so TC7 (bat dau tu TC7-213, ke tu max 212 cua ban trc).

Noi dung (doi chieu gap-list nguoi dung + khat quao khao sat ma nguon JPAKMA):
  TC7-213  slice(): nhanh mang (gioi count-am cua Java) + nhanh chuoi (kep bien).
  TC7-214  sort(): 0/1/N doi so dung ba nhanh SortFunctionNode.java.
  TC7-215  WidgetWrapper.shear(): dau vao RADIAN -> model luu DO, goi wrap_shear_deg.
  TC7-216  WidgetWrapper.setPoint(): 3 dang doi so (x,y / [x,y] / x) luu vao model.
  TC7-217  WidgetWrapper.getColor(): ep moi dang mau tho -> so nguyen 0xAARRGGBB.
  TC7-218  createWidget(): scene.create_widget_by_class theo TEN LOP (thieu/du hau
           to 'Widget'), tra ve wrapper goi duoc method -> khong pha tier pme.
  TC7-219  FontChooser: nut Font... ap font cho ca 5 pane + luu QSettings;
           Huy dialog khong doi gi (khop FontAction cua ScriptView.java).
  TC7-220  Search: _do_find tim tren pane active, quay vong, ton trong Aa/Word.
  TC7-221  Replace: _do_replace_one thay 1 ket qua; _do_replace_all thay het va
           khong vong lap khi repl chua term (thuat toan vuot qua chuoi chen).
  TC7-222  Highlighter: tu khoa (EN va DE) duoc to mau, va bang tu khoa lay TU
           PASCLScanner.KEYWORDS (ngu duy nhat - khong hardcode).
  TC7-223  Khoa i18n moi (btn_font/find_*/replace_*/...) co du 3 ngan en/vi/de.
"""
import json
import pathlib

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QColor, QFont, QTextCursor
from PyQt6.QtWidgets import QFontDialog, QPlainTextEdit

from gui.script_view import ScriptView
from gui.input.pascl_highlighter import PasclHighlighter
from gui.input.find_replace_bar import FindReplaceBar
from gui.widget.widget_panel import WidgetPanel
from pme.script.ast_evaluator import ASTEvaluator
from pme.script.pascl_parser import PASCLParser
from pme.script.pascl_scanner import PASCLScanner
from pme.script.script_context import ScriptContext
from pme.script.widget_wrapper import WidgetWrapper, _java_rgb
from pme.script.dynamic_array import DynamicArray

I18N_DIR = pathlib.Path(__file__).resolve().parents[1] / "resources" / "i18n"
FONT_KEY = "script_editor_font"


# ---------------------------------------------------------------- gia

def _parse(code):
    parser = PASCLParser.from_source(code)
    prog = parser.parse()
    assert not parser.errors, parser.errors
    return prog


class _Ev:
    """Context gia cho ASTEvaluator: can scene=None + cac method du dung."""

    def __init__(self, scene=None):
        self.scene = scene
        self.lines = []

    def console_print(self, text):
        self.lines.append(text)

    def should_stop(self):
        return False

    def is_paused(self):
        return False

    def sleep(self, ms):
        pass


def _evaluator():
    return ASTEvaluator(_parse(""), _Ev())


class _FakeModel:
    def __init__(self):
        self._d = {}
        self._pts = {}

    def get(self, key, default=None):
        return self._d.get(key, default)

    def put(self, key, value):
        self._d[key] = value

    def set_point(self, key, x, y):
        self._pts[key] = (float(x), float(y))
        self._d[key] = (float(x), float(y))

    def get_point(self, key, default=None):
        return self._pts.get(key, default)


class _FakeWidget:
    def __init__(self, supports_shear=False):
        self.model = _FakeModel()
        self.supports_shear = supports_shear
        self.shear_deg = None
        self.updated = 0

    def set_shear_deg(self, deg):
        self.shear_deg = deg

    def update(self):
        self.updated += 1


class _DirectCtx:
    """dispatch_to_gui goi ham truc tiep (khong qua signal queue) de test dong bo."""

    def __init__(self):
        self.dirty = []

    def dispatch_to_gui(self, func, *args):
        func(*args)

    def mark_widget_dirty(self, widget):
        self.dirty.append(widget)


def _wrapper(widget=None):
    widget = widget or _FakeWidget()
    return WidgetWrapper(widget, None, _DirectCtx()), widget


# ------------------------------------------------------------- TC7-213 slice

def test_tc7_213_slice_array_and_string():
    ev = _evaluator()
    # Nhánh mảng: slice(arr, from, count) 0-based, lay 'count' tu 'from'.
    arr = DynamicArray([10, 20, 30, 40])
    out = ev._fn_slice(arr, 1, 2)
    assert out.to_list() == [20, 30]
    # count AM (idiom dem nguoc tu cuoi): from += count, count = -count.
    out_neg = ev._fn_slice(arr, 2, -2)
    assert out_neg.to_list() == [10, 20]
    # Nhánh chuoi + kep bien (count vuot do dai -> cat den het).
    assert ev._fn_slice("Hello", 1, 3) == "ell"
    assert ev._fn_slice("Hello", 0, 99) == "Hello"
    # from ngoai pham vi -> ep ve 0 (nhat tri SliceFunctionNode.java:299).
    assert ev._fn_slice("Hello", 99, 2) == "He"
    # slice(None) -> None (DataObj.NULL).
    assert ev._fn_slice(None, 0, 1) is None


# ------------------------------------------------------------- TC7-214 sort

def test_tc7_214_sort_three_arms():
    ev = _evaluator()
    # 0 doi so -> NULL/None.
    assert ev._fn_sort() is None
    # 1 doi so la mang -> BAN SAO da sap xep, khong dong mang goc.
    a = DynamicArray([3, 1, 2])
    s = ev._fn_sort(a)
    assert s.to_list() == [1, 2, 3]
    assert a.to_list() == [3, 1, 2]        # goc khong bi doi
    # 1 doi so khong phai mang -> tra nguyen van.
    assert ev._fn_sort(5) == 5
    # N doi so -> sap xep chinh cac doi so, tra mang moi.
    multi = ev._fn_sort(3, 1, 2)
    assert isinstance(multi, DynamicArray)
    assert multi.to_list() == [1, 2, 3]


# ------------------------------------------------------------- TC7-215 shear

def test_tc7_215_shear_radians_to_wrapped_degrees():
    import math
    w = _FakeWidget(supports_shear=True)
    wrap, _ = _wrapper(w)
    # dau vao radian: pi/4 = 45 do (trong dai (-90,90] va <=80 -> giu nguyen 45).
    wrap.shear(math.pi / 4)
    assert w.model.get("shearangle") == pytest.approx(45.0)
    assert w.shear_deg == pytest.approx(45.0)
    # 2 radian -> 114.59 do -> wrap_shear_deg goi ve (-90,90]: 114.59-180 = -65.41.
    wrap.shear(2.0)
    assert w.model.get("shearangle") == pytest.approx(-65.409, rel=1e-3)


def test_tc7_215b_shear_skipped_when_unsupported():
    w = _FakeWidget(supports_shear=False)
    wrap, _ = _wrapper(w)
    wrap.shear(0.5)
    # model van ghi (Kha nang Java proto.getShearCommand==null bo qua ve hinh),
    # nhung widget khong support thi set_shear_deg KHONG duoc goi -> hinh khong xieng.
    assert w.shear_deg is None


# ------------------------------------------------------------- TC7-216 setPoint

def test_tc7_216_setpoint_three_forms():
    # Quy uoc script 0.9.0: Y HUONG LEN nen model luu -y (dao tai _transform_point).
    w = _FakeWidget()
    wrap, _ = _wrapper(w)
    wrap.setPoint("from", 3, 4)
    assert w.model.get_point("from") == (3.0, -4.0)
    # dang mang [x, y] (ArrayDataObj trong Java).
    wrap.setPoint("to", DynamicArray([7, 8]))
    assert w.model.get_point("to") == (7.0, -8.0)
    # dang chi 1 so -> y mac dinh 0 (SetPointFunctionNode.java:405).
    wrap.setPoint("center", 5)
    assert w.model.get_point("center") == (5.0, 0.0)


# ------------------------------------------------------------- TC7-217 getColor

def test_tc7_217_getcolor_packs_all_forms():
    w = _FakeWidget()
    wrap, _ = _wrapper(w)
    # So nguyen dong go san (0xAARRGGBB) -> tra chinh no (khop getRGB Java).
    w.model.put("color", 0xFF112233)
    assert wrap.getColor() == 0xFF112233
    # Chuoi hex/so -> ep ve so.
    w.model.put("color", "0x00FF0000")
    assert wrap.getColor() == 0x00FF0000
    # Tuple (r,g,b) -> dong go alpha 255.
    w.model.put("color", (255, 0, 0))
    assert wrap.getColor() == ((255 << 24) | (255 << 16))
    # Thu color khong phai 'color'.
    w.model.put("fgColor", 12345)
    assert wrap.getColor("fgColor") == 12345


def test_tc7_217b_java_rgb_helper():
    assert _java_rgb(None) == 0
    assert _java_rgb((0, 255, 0)) == ((255 << 24) | (0 << 16) | (255 << 8) | 0)
    assert _java_rgb(0xFF0000FF) == 0xFF0000FF


# ------------------------------------------------------------- TC7-218 createWidget

def test_tc7_218_create_widget_by_class(qtbot):
    scene = WidgetPanel(width=1000, height=800)
    before = len([it for it in scene.items() if getattr(it, "model", None)])
    # Thieu hau to 'Widget' ('Rect') van trung RectWidget.
    w = scene.create_widget_by_class("Rect", 10, 20, 50, 60)
    assert w is not None and w.__class__.__name__ == "RectWidget"
    after = len([it for it in scene.items() if getattr(it, "model", None)])
    assert after == before + 1
    # Du hau to cung trung.
    assert scene.create_widget_by_class("RectWidget", 0, 0, 10, 10) is not None
    # Ten khong phai widget -> None (Java: proto==null).
    assert scene.create_widget_by_class("NoSuchThing", 0, 0, 5, 5) is None


def test_tc7_218b_create_widget_via_evaluator_returns_wrapper(qtbot):
    scene = WidgetPanel(width=1000, height=800)
    ctx = ScriptContext(scene)
    ev = ASTEvaluator(_parse('w := createWidget("Rect", 5, 5, 40, 30);'), ctx)
    ev.run()
    # Sau khi chay: co them RectWidget va bien 'w' la WidgetWrapper goi duoc method.
    rects = [it for it in scene.items() if it.__class__.__name__ == "RectWidget"]
    assert len(rects) >= 1
    w = ev.globals.get("w")
    assert isinstance(w, WidgetWrapper)
    w.resize(50, 50)  # khong duoc crash


# ------------------------------------------------------------- TC7-219 FontChooser

def test_tc7_219_font_chooser_applies_and_persists(qtbot, monkeypatch):
    store = QSettings("PAKMA", "PyPAKMA_2")
    old = store.value(FONT_KEY, None)
    store.remove(FONT_KEY)
    try:
        view = ScriptView()
        qtbot.addWidget(view)
        # Consolas mac dinh (di san 0.8.11) khi chua tung chon.
        assert view.text_pane.font().family() == "Consolas"

        # Gia lap nguoi dung chon Arial 14 va OK.
        chosen = QFont("Arial", 14)
        monkeypatch.setattr(QFontDialog, "getFont",
                            staticmethod(lambda start, parent, title, *_a, **_kw: (chosen, True)))
        view.open_font_chooser()

        for pane in (view.text_pane, view.txt_setup, view.txt_update,
                     view.txt_tidyup, view.txt_subroutines):
            assert pane.font().family() == "Arial"
        assert store.value(FONT_KEY).family() == "Arial"
    finally:
        if old is None:
            store.remove(FONT_KEY)
        else:
            store.setValue(FONT_KEY, old)


def test_tc7_219b_font_cancel_keeps_current(qtbot, monkeypatch):
    view = ScriptView()
    qtbot.addWidget(view)
    before = view.text_pane.font().family()
    # Gia lap Huy (ok=False): khong doi, khong luu.
    monkeypatch.setattr(QFontDialog, "getFont",
                        staticmethod(lambda start, parent, title, *_a, **_kw: (QFont("Impact", 9), False)))
    view.open_font_chooser()
    assert view.text_pane.font().family() == before


def test_tc7_219c_font_button_exists_in_console_bar(qtbot):
    view = ScriptView()
    qtbot.addWidget(view)
    assert hasattr(view, "btn_font")
    assert view.btn_font.text() in ("Font...", "Phông chữ...", "Schrift...")


# ------------------------------------------------------------- TC7-220 Search

def test_tc7_220_find_on_active_pane(qtbot):
    view = ScriptView()
    qtbot.addWidget(view)
    view.text_pane.setPlainText("alpha beta alpha gamma")
    view.find_bar.edit_find.setText("alpha")
    # Lan dau (backward=False) tim ket qua ke cursor -> cuon vong tim duoc.
    assert view._do_find(backward=False) is True
    # Tu khoa khong ton tai -> False.
    view.find_bar.edit_find.setText("zzz")
    assert view._do_find(backward=False) is False


def test_tc7_220b_find_case_and_word_flags(qtbot):
    view = ScriptView()
    qtbot.addWidget(view)
    view.text_pane.setPlainText("Cat cat category")
    view.find_bar.edit_find.setText("cat")
    # Khong bat Aa: 'cat' khop 'Cat' o vi tri 0 -> True.
    view.find_bar.check_case.setChecked(False)
    assert view._do_find(backward=False) is True
    # Bat Word: 'cat' la tu nguyen ven o 'cat' vi tri 4 -> van tim duoc.
    view.find_bar.check_word.setChecked(True)
    assert view._do_find(backward=False) is True
    # 'at' voi Word -> khong co tu nguyen ven 'at' -> False.
    view.find_bar.edit_find.setText("at")
    assert view._do_find(backward=False) is False
    view.find_bar.check_word.setChecked(False)


# ------------------------------------------------------------- TC7-221 Replace

def test_tc7_221_replace_one_and_all(qtbot):
    view = ScriptView()
    qtbot.addWidget(view)
    view.set_editing_enabled(True)
    view.text_pane.setPlainText("foo bar foo baz foo")
    view.find_bar.edit_find.setText("foo")
    view.find_bar.edit_replace.setText("X")

    # Thay tat ca: 3 lan 'foo' -> 'X'.
    view._do_replace_all()
    assert view.text_pane.toPlainText() == "X bar X baz X"
    assert "Replaced 3 occurrence(s)" in view.msg_list.toPlainText()


def test_tc7_221b_replace_all_no_infinite_loop_when_repl_contains_term(qtbot):
    view = ScriptView()
    qtbot.addWidget(view)
    view.set_editing_enabled(True)
    view.text_pane.setPlainText("aaa")
    view.find_bar.edit_find.setText("a")
    view.find_bar.edit_replace.setText("aa")  # repl chua term -> de vong lap
    view._do_replace_all()
    # Moi 'a' -> 'aa', ket qua 'aaaaaa' (3 x 2), khong dung vong lap vo han.
    assert view.text_pane.toPlainText() == "aaaaaa"


def test_tc7_221c_replace_one_replaces_selection_then_advances(qtbot):
    view = ScriptView()
    qtbot.addWidget(view)
    view.set_editing_enabled(True)
    view.text_pane.setPlainText("one two one")
    view.find_bar.edit_find.setText("one")
    view.find_bar.edit_replace.setText("1")
    # Dat cursor/chon khop ket qua dau tien bang find, roi Replace 1 lan.
    view._do_find(backward=False)          # chon 'one' dau
    view._do_replace_one()
    assert "1 two one" in view.text_pane.toPlainText()


# ------------------------------------------------------------- TC7-222 Highlighter

class _RecHighlighter(PasclHighlighter):
    """Ghi lai moi lan setFormat de kiem tra mau, khong ghi that vao document."""

    def __init__(self, doc):
        super().__init__(doc)
        self.records = []

    def setFormat(self, start, length, fmt):
        self.records.append((start, length, fmt))


def _rec_for(line):
    edit = QPlainTextEdit()
    h = _RecHighlighter(edit.document())
    h.highlightBlock(line)
    return h, edit


def test_tc7_222_highlighter_keywords_single_source():
    # Tu khoa ANH 'begin' va DUC 'wenn' (khong hardcode o highlighter) deu duoc to.
    h, _ = _rec_for("begin wenn x")
    keyword_color = QColor("#2980b9").name()
    colored_words = {
        "begin wenn"[s:s + l].strip()
        for s, l, f in h.records
        if f.foreground().color().name() == keyword_color
    }
    assert "begin" in colored_words and "wenn" in colored_words
    # Chung minh ngu duy nhat: ca hai nam trong PASCLScanner.KEYWORDS.
    assert "begin" in PASCLScanner.KEYWORDS and "wenn" in PASCLScanner.KEYWORDS


def test_tc7_222b_highlighter_comments_strings_numbers_widgets():
    h, _ = _rec_for('x := 42; /* block */ "str" <Rect>')
    colors = {f.foreground().color().name() for _s, l, f in h.records if l > 0}
    assert QColor("#7f8c8d").name() in colors   # comment
    assert QColor("#27ae60").name() in colors    # string
    assert QColor("#e67e22").name() in colors    # number
    assert QColor("#e74c3c").name() in colors    # widget ref


def test_tc7_222c_line_comment_shadows_rest_of_line():
    text = "println(1); // keyword begin here"
    h, _ = _rec_for(text)
    # 'begin' sau // KHONG duoc to keyword (nam trong vung comment bao ve).
    idx = text.index("begin")
    assert not any(s == idx for s, _l, _f in h.records)


# ------------------------------------------------------------- TC7-223 i18n keys

NEW_KEYS = [
    "btn_font", "btn_font_tip", "font_title",
    "find_label", "find_ph", "find_case", "find_case_tip", "find_word",
    "find_word_tip", "find_prev", "find_prev_tip", "find_next", "find_next_tip",
    "replace_label", "replace_ph", "btn_replace", "btn_replace_tip",
    "btn_replace_all", "btn_replace_all_tip", "btn_close_bar", "btn_close_tip",
    "replace_done",
]


def test_tc7_223_script_gap_keys_in_all_catalogs():
    for lang in ("en", "vi", "de"):
        catalog = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        ui = catalog["ui"]
        for key in NEW_KEYS:
            assert key in ui and str(ui[key]).strip(), f"{lang}.json thieu ui.{key}"
    # replace_done phai co placeholder {n} de code format so luong thay duoc.
    for lang in ("en", "vi", "de"):
        catalog = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        assert "{n}" in catalog["ui"]["replace_done"], f"{lang} replace_done thieu {{n}}"
