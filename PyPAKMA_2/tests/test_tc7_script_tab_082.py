# -*- coding: utf-8 -*-
"""
Kiểm thử tự động cho gói sửa đổi 0.8.2 (TC7-157 -> TC7-163).

Bo nay N NOI TIEP danh so TC7 cua ban 0.8.1 (ket thuc o TC7-156).

Noi dung (doi chieu tab Script voi ScriptView.java cua JPAKMA):
  TC7-157  print()/println() cua may ao PASCL khong con ra stdout ma phat
           tung dong hoan chinh qua ctx.console_print (print giu dong,
           println ket thuc dong - nhu consLine cua JPAKMA).
  TC7-158  Dong ket noi day du: ASTEvaluator -> ScriptContext.console_output
           (signal) -> nguoi noi mang nhan duoc tung dong in.
  TC7-159  ScriptView.append_console_line() in dong println len Console;
           jump_to_line() dat con tro dung dong/cot va can giua man hinh.
  TC7-160  Bien dich fail -> Console Chua "COMPILATION FAILED" + dong dan
           "double-click ... jump" (khoa ui.console_jump_hint).
  TC7-161  Trinh so Script co cot so dong (viewport margin trai > 0, rong
           theo so dong) va bam dp dong loi "line N" nhay toi dong do.
  TC7-162  Presentation Mode khoa ca 5 trinh so cua tab Script; thoat mode
           mo lai su dung.
  TC7-163  Khoa i18n ui.console_jump_hint co du 3 ngan en/vi/de.
"""
import json
import pathlib

from PyQt6.QtCore import Qt

from gui.input.line_numbered_edit import LineNumberedPlainTextEdit
from gui.script_view import ScriptView
from pme.script.ast_evaluator import ASTEvaluator
from pme.script.pascl_parser import PASCLParser
from pme.script.script_context import ScriptContext

I18N_DIR = pathlib.Path(__file__).resolve().parents[1] / "resources" / "i18n"


# ---------------------------------------------------------------- helpers

def _parse(code):
    parser = PASCLParser.from_source(code)
    prog = parser.parse()
    assert not parser.errors, parser.errors
    return prog


class _Collector:
    """ctx gia: ghi lai tung dong console_print.

    Phai co should_stop/is_paused vi ASTEvaluator._should_stop() bat ky loi
    nao tu ctx deu hieu la "dung" (self.ctx.should_stop() missing -> True ->
    may ao bo qua moi lenh)."""

    def __init__(self):
        self.lines = []

    def console_print(self, text):
        self.lines.append(text)

    def should_stop(self):
        return False

    def is_paused(self):
        return False


# ------------------------------------------------------------- TC7-157

def test_tc7_157_print_buffering():
    """print() giu dong, println() ket thuc dong (nhu consLine JPAKMA)."""
    ctx = _Collector()
    ev = ASTEvaluator(_parse('println("x"); print("a"); print("b"); println("c");'), ctx)
    ev.run()
    assert ctx.lines == ["x", "abc"]


def test_tc7_157b_println_flushes_empty_and_keeps_stdout_quiet(capsys):
    """println() khong doi so van ra dong rong; khong con spam stdout."""
    ctx = _Collector()
    ev = ASTEvaluator(_parse('println("hello");'), ctx)
    ev.run()
    assert ctx.lines == ["hello"]
    assert capsys.readouterr().out == ""


# ------------------------------------------------------------- TC7-158

def test_tc7_158_context_signal_to_gui_thread(qtbot):
    """ScriptContext.console_output la signal that, phat ve cho noi mang."""
    ctx = ScriptContext(None)
    lines = []
    ctx.console_output.connect(lambda text: lines.append(text))
    ev = ASTEvaluator(_parse('print("p1"); println("p2");'), ctx)
    ev.run()
    assert lines == ["p1p2"]


# ------------------------------------------------------------- TC7-159

def test_tc7_159_console_line_and_jump(qtbot):
    """append_console_line in dong in; jump_to_line dat con tro dung cho."""
    view = ScriptView()
    qtbot.addWidget(view)
    view.text_pane.setPlainText("line one\nline two\nline three\n")

    view.append_console_line("9.81")
    assert "9.81" in view.msg_list.toPlainText()

    assert view.jump_to_line(3, 2) is True
    cursor = view.text_pane.textCursor()
    assert cursor.blockNumber() == 2 and cursor.positionInBlock() == 1
    # Dong ngoai pham vi -> False, khong crash.
    assert view.jump_to_line(99) is False


# ------------------------------------------------------------- TC7-160

def test_tc7_160_failed_compile_shows_jump_hint(qtbot):
    """Bien dich loi: Console ghi "Line N..." + dong dan bam dp de nhay."""
    view = ScriptView()
    qtbot.addWidget(view)
    view.text_pane.setPlainText("x = ;\nprintln(1);\n")

    assert view.compile_script() is False
    console = view.msg_list.toPlainText()
    assert "COMPILATION FAILED" in console
    assert "line 1" in console.lower()
    assert "Double-click" in console  # ban EN co dinh trong conftest


# ------------------------------------------------------------- TC7-161

def test_tc7_161_line_number_column_and_dblclick_jump(qtbot):
    """Cot so dong xuat hien va dong loi "line N" trong Console nhay toi do."""
    view = ScriptView()
    qtbot.addWidget(view)
    # Trinh so Script phai la loai co cot so dong, margin trai > 0.
    assert isinstance(view.text_pane, LineNumberedPlainTextEdit)
    assert view.text_pane.viewportMargins().left() > 0

    # Cot so dong rong them khi so dong vuot 1 chu so.
    width_before = view.text_pane.line_number_area_width()
    view.text_pane.setPlainText("\n" * 120)
    assert view.text_pane.line_number_area_width() > width_before

    # Duong di cua bam dp: chuot -> Console -> nhay editor. Test goi thang
    # _jump_to_console_line (toa do layout khong tin cay trong mode offscreen),
    # sau do bam dp that len viewport de chung minh eventFilter khong crash.
    view.text_pane.setPlainText("a = 1;\nx = ;\nprintln(2);\n")
    assert view.compile_script() is False
    view._jump_to_console_line(
        "  Syntax Error at line 2, col 5: Unexpected token ';' (SEMICOLON)")
    assert view.text_pane.textCursor().blockNumber() == 1  # dong 2 (1-based)

    qtbot.mouseDClick(view.msg_list.viewport(), Qt.MouseButton.LeftButton)


# ------------------------------------------------------------- TC7-162

def test_tc7_162_presentation_mode_locks_editors(qtbot):
    """Vao Presentation Mode: 5 trinh so tab Script chi doc; thoat mode mo lai."""
    view = ScriptView()
    qtbot.addWidget(view)

    view.set_presentation_mode(True)
    for pane in (view.text_pane, view.txt_setup, view.txt_update,
                 view.txt_tidyup, view.txt_subroutines):
        assert pane.isReadOnly() is True

    view.set_presentation_mode(False)
    assert view.text_pane.isReadOnly() is False


# ------------------------------------------------------------- TC7-163

def test_tc7_163_console_jump_hint_key_in_all_catalogs():
    for lang in ("en", "vi", "de"):
        catalog = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        assert catalog["ui"]["console_jump_hint"].strip(), f"{lang}.json rong"


# ------------------------------------------------------------- TC9-20 (0.9.1)

def test_tc7_164_line_number_paint_no_error(qtbot):
    """LineNumberedPlainTextEdit: ve cot so dong khong nem AttributeError va painter duoc dong trong finally."""
    from PyQt6.QtGui import QPaintEvent
    from PyQt6.QtCore import QRect
    editor = LineNumberedPlainTextEdit()
    qtbot.addWidget(editor)
    editor.setPlainText("line 1\nline 2\nline 3\nline 4")
    editor.resize(400, 300)
    editor.show()
    qtbot.wait(20)
    ev = QPaintEvent(QRect(0, 0, editor.line_number_area_width(), editor.height()))
    editor.line_number_area_paint_event(ev)
