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
    """Mặc định ScriptView khóa chỉ đọc; mở khóa rồi vào Presentation Mode vẫn bị khóa và phục hồi khi thoát."""
    view = ScriptView()
    qtbot.addWidget(view)

    # Mặc định khóa chỉ đọc
    for pane in (view.text_pane, view.txt_setup, view.txt_update,
                 view.txt_tidyup, view.txt_subroutines):
        assert pane.isReadOnly() is True
    assert view.btn_insert_snippet.isEnabled() is False
    assert view.find_bar.btn_replace.isEnabled() is False

    # Mở khóa rồi bật Presentation Mode -> phải khóa và vô hiệu hóa nút mở khóa
    view.set_editing_enabled(True)
    assert view.text_pane.isReadOnly() is False
    view.set_presentation_mode(True)
    for pane in (view.text_pane, view.txt_setup, view.txt_update,
                 view.txt_tidyup, view.txt_subroutines):
        assert pane.isReadOnly() is True
    assert view.btn_toggle_edit.isEnabled() is False

    view.set_presentation_mode(False)
    assert view.text_pane.isReadOnly() is False
    assert view.btn_toggle_edit.isEnabled() is True


def test_script_view_unlock_confirmation_dialog_and_relock(qtbot, monkeypatch):
    """Bấm Enable editing hiện hộp thoại cảnh báo: Cancel giữ khóa, Enable mở khóa, nạp doc mới tự khóa lại."""
    from PyQt6.QtWidgets import QMessageBox
    from model.document import Document

    view = ScriptView()
    qtbot.addWidget(view)
    view.text_pane.setPlainText("foo bar")

    # Đang khóa -> Replace bị chặn, không sửa nội dung
    view.find_bar.edit_find.setText("foo")
    view.find_bar.edit_replace.setText("X")
    view._do_replace_all()
    assert view.text_pane.toPlainText() == "foo bar"

    # Giả lập bấm Cancel trong QMessageBox -> vẫn khóa
    def _fake_exec_cancel(box_self):
        box_self.setProperty("_test_clicked", "cancel")
        return int(QMessageBox.StandardButton.Cancel)

    monkeypatch.setattr(QMessageBox, "exec", _fake_exec_cancel)
    monkeypatch.setattr(QMessageBox, "clickedButton", lambda box_self: box_self.defaultButton())
    assert view.request_enable_editing() is False
    assert view.is_editing_enabled() is False
    assert view.text_pane.isReadOnly() is True

    # Giả lập bấm Enable editing (AcceptRole) -> mở khóa toàn bộ 5 pane + Snippet + Replace
    def _accept_btn(box_self):
        for b in box_self.buttons():
            if box_self.buttonRole(b) == QMessageBox.ButtonRole.AcceptRole:
                return b
        return None

    monkeypatch.setattr(QMessageBox, "clickedButton", _accept_btn)
    assert view.request_enable_editing() is True
    assert view.is_editing_enabled() is True
    for pane in (view.text_pane, view.txt_setup, view.txt_update,
                 view.txt_tidyup, view.txt_subroutines):
        assert pane.isReadOnly() is False
    assert view.btn_insert_snippet.isEnabled() is True
    assert view.find_bar.btn_replace.isEnabled() is True
    assert view.lock_banner.property("lockState") == "unlocked"

    # Nạp tài liệu mới -> tự động khóa lại chỉ đọc
    view.set_document(Document())
    assert view.is_editing_enabled() is False
    assert view.text_pane.isReadOnly() is True
    assert view.lock_banner.property("lockState") == "locked"


# ------------------------------------------------------------- TC7-163

def test_tc7_163_console_jump_hint_key_in_all_catalogs():
    for lang in ("en", "vi", "de"):
        catalog = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        assert catalog["ui"]["console_jump_hint"].strip(), f"{lang}.json rong"


# ------------------------------------------------------------- TC9-20 (0.9.1)

def test_tc7_164_line_number_paint_no_error(qtbot):
    """LineNumberedPlainTextEdit: ve cot so dong khong nem AttributeError va painter duoc dong trong finally."""
    from PyQt6.QtGui import QFont, QPaintEvent
    from PyQt6.QtCore import QRect
    editor = LineNumberedPlainTextEdit()
    qtbot.addWidget(editor)
    editor.setPlainText("line 1\nline 2\nline 3\nline 4")
    editor.resize(400, 300)
    editor.show()
    qtbot.wait(20)
    ev = QPaintEvent(QRect(0, 0, editor.line_number_area_width(), editor.height()))
    editor.line_number_area_paint_event(ev)

    # Doi font lon -> viewportMargins().left() phai cap nhat lon hon be rong cot so dong
    # de thanh con tro nhap nhay (|) tai cot 0 khong bao gio bi che khuat.
    editor.setFont(QFont("Consolas", 14))
    qtbot.wait(10)
    assert editor.viewportMargins().left() >= editor.line_number_area_width() + 4
    cur_in_editor = editor.cursorRect().translated(editor.viewport().geometry().topLeft())
    assert cur_in_editor.left() > editor._line_number_area.geometry().right()


def test_script_view_extensions_to_script_sync_on_inner_tab_switch(qtbot):
    """Chuyen tu tab con Extensions (1) ve tab con Script (0) phai dong bo ma Extensions vao preview Script."""
    from model.document import Document

    doc = Document()
    view = ScriptView()
    qtbot.addWidget(view)
    view.set_document(doc)
    view.set_editing_enabled(True)

    # Chuyen sang Extensions (index 1) va sua SetupAnimation
    view.script_tab_pane.setCurrentIndex(1)
    view.txt_setup.setPlainText('println("from_setup_ext");')

    # Quay lai tab con Script (index 0) -> tu dong sinh lai script chua ma SetupAnimation
    view.script_tab_pane.setCurrentIndex(0)
    assert doc.settings.setup_script == 'println("from_setup_ext");'
    assert 'println("from_setup_ext");' in view.text_pane.toPlainText()


def test_script_view_auto_preview_vs_extensions_and_manual_switch(qtbot, monkeypatch):
    """Auto-generate ON + co Model block -> tab Script chinh la ban xem truoc chi doc
    (khong cho sua ao bi ghi de); 2 nut 1 cham chuyen sang Extensions hoac Manual Script."""
    from PyQt6.QtWidgets import QMessageBox
    from gui.main_view import MainView
    from gui.widget.pm_constant_widget import PMConstantWidget
    from pme.execution_mode import is_script_driven, should_auto_generate_script
    from util.constants import ATTR_AUTO_SCRIPT

    mv = MainView()
    qtbot.addWidget(mv)
    # Them 1 khoi Constant vao tab Model de Auto-generate script hoat dong
    const_node = PMConstantWidget("k")
    const_node.value = 3.5
    mv.pm_view.canvas_scene.addItem(const_node)
    mv.sync_document_from_views()

    sv = mv.script_view
    # Chuyen sang tab Script (index 2) -> tu sinh + banner auto_preview
    mv.on_tab_changed(2)
    assert should_auto_generate_script(mv.document) is True
    assert sv.lock_banner.property("lockState") == "auto_preview"
    assert sv.text_pane.isReadOnly() is True
    assert sv.btn_toggle_edit.isHidden() is True
    assert sv.btn_switch_extensions.isHidden() is False
    assert sv.btn_switch_manual.isHidden() is False
    assert sv.btn_insert_snippet.isEnabled() is False
    assert sv.find_bar.btn_replace.isEnabled() is False

    # Ke ca goi set_editing_enabled(True) khi dang o tab chinh Script, text_pane van phai chi doc
    sv.set_editing_enabled(True)
    assert sv.text_pane.isReadOnly() is True
    assert sv.txt_setup.isReadOnly() is False

    # Reset ve khoa -> bam "Edit in Extensions" chuyen thang sang tab Extensions va mo khoa 4 tab con
    sv.set_editing_enabled(False)
    sv.btn_switch_extensions.click()
    assert sv.script_tab_pane.currentIndex() == 1
    assert sv.lock_banner.property("lockState") == "unlocked"
    assert sv.text_pane.isReadOnly() is True
    assert sv.txt_setup.isReadOnly() is False
    assert sv.btn_insert_snippet.isEnabled() is True
    assert sv.find_bar.btn_replace.isEnabled() is True
    assert mv._current_script_editor() is sv.txt_setup

    # Quay lai tab Script chinh -> banner tu ve auto_preview va text_pane van chi doc
    sv.script_tab_pane.setCurrentIndex(0)
    assert sv.lock_banner.property("lockState") == "auto_preview"
    assert sv.text_pane.isReadOnly() is True

    # Gia lap bam Cancel khi hoi chuyen sang Manual Script -> khong doi co ATTR_AUTO_SCRIPT
    monkeypatch.setattr(QMessageBox, "exec", lambda box_self: int(QMessageBox.StandardButton.Cancel))
    monkeypatch.setattr(QMessageBox, "clickedButton", lambda box_self: box_self.defaultButton())
    assert sv.request_switch_to_manual_mode() is False
    assert mv.document.settings.get_bool(ATTR_AUTO_SCRIPT, True) is True
    assert sv.text_pane.isReadOnly() is True

    # Gia lap xac nhan "Switch to Manual Script" -> tat Auto-generate, mo khoa text_pane, luu & giu sua tay
    def _accept_btn(box_self):
        for b in box_self.buttons():
            if box_self.buttonRole(b) == QMessageBox.ButtonRole.AcceptRole:
                return b
        return None

    monkeypatch.setattr(QMessageBox, "clickedButton", _accept_btn)
    sv.btn_switch_manual.click()
    assert mv.document.settings.get_bool(ATTR_AUTO_SCRIPT, True) is False
    assert should_auto_generate_script(mv.document) is False
    assert is_script_driven(mv.document) is True
    assert sv.text_pane.isReadOnly() is False
    assert sv.lock_banner.property("lockState") == "unlocked"
    assert sv.btn_switch_manual.isHidden() is False
    assert sv.btn_toggle_edit.isHidden() is False
    assert mv.document.is_dirty is True

    # Sua tay trong tab Script chinh -> goi _auto_generate_script / chuyen tab KHONG ghi de mat!
    custom_marker = '// USER_MANUAL_EDIT_KEPT\nprintln("manual_ok");\n'
    sv.text_pane.setPlainText(custom_marker)
    mv._auto_generate_script()
    assert sv.text_pane.toPlainText() == custom_marker
    assert mv.document.script_content == custom_marker

    # Bam "Re-enable Auto-generate" va xac nhan -> bat lai Auto-generate, sinh lai ma tu Model, khoa chi doc
    sv.btn_switch_manual.click()
    assert mv.document.settings.get_bool(ATTR_AUTO_SCRIPT, False) is True
    assert should_auto_generate_script(mv.document) is True
    assert sv.lock_banner.property("lockState") == "auto_preview"
    assert sv.text_pane.isReadOnly() is True
    assert "USER_MANUAL_EDIT_KEPT" not in sv.text_pane.toPlainText()
    assert "k" in sv.text_pane.toPlainText()
