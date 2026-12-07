# -*- coding: utf-8 -*-
"""Test P4: Extensions trong ProjectOptionsDialog, banner bao loi runtime ngoai
tab Script, va tuy chon AppSettings an/hien tab Script (Che do nang cao)."""
from gui.dlg.project_options_dialog import ProjectOptionsDialog
from gui.dlg.settings_dialog import SettingsDialog
from gui.main_view import MainView
from model.settings_model import SettingsModel
from util.app_settings import AppSettings, KEY_SHOW_SCRIPT_TAB
from util.constants import (
    ATTR_SETUP_SCRIPT,
    ATTR_SUBS_SCRIPT,
    ATTR_TIDYUP_SCRIPT,
    ATTR_UPDATE_SCRIPT,
)


class _MemStore:
    def __init__(self):
        self._d = {}

    def value(self, key, default=None):
        return self._d.get(key, default)

    def setValue(self, key, val):
        self._d[key] = val

    def remove(self, key):
        self._d.pop(key, None)

    def sync(self):
        pass


def test_project_options_extensions_tab_loads_and_saves(qtbot):
    settings = SettingsModel()
    settings.put(ATTR_SETUP_SCRIPT, "a := 1;")
    settings.put(ATTR_UPDATE_SCRIPT, "b := 2;")
    settings.put(ATTR_TIDYUP_SCRIPT, "c := 3;")
    settings.put(ATTR_SUBS_SCRIPT, "sub f() begin end")

    dlg = ProjectOptionsDialog(settings)
    qtbot.addWidget(dlg)

    assert dlg.tab_widget.count() == 3
    assert dlg.extensions_editor.txt_setup.toPlainText() == "a := 1;"
    assert dlg.extensions_editor.txt_update.toPlainText() == "b := 2;"
    assert dlg.extensions_editor.txt_tidyup.toPlainText() == "c := 3;"
    assert dlg.extensions_editor.txt_subs.toPlainText() == "sub f() begin end"

    dlg.extensions_editor.txt_setup.setPlainText("x := 99;")
    dlg.save_to_model(settings)
    assert settings.get(ATTR_SETUP_SCRIPT) == "x := 99;"


def test_settings_dialog_and_main_view_toggle_script_tab_and_error_banner(qtbot):
    AppSettings.reset_instance()
    store = _MemStore()
    app_settings = AppSettings(store=store)
    AppSettings._instance = app_settings
    try:
        mv = MainView()
        qtbot.addWidget(mv)
        # Mặc định ẩn tab Script (chế độ no-code gọn)
        assert app_settings.show_script_tab() is False
        assert mv.tabbed_pane.isTabVisible(2) is False

        # Lỗi runtime vẫn hiện rõ qua runtime_error_bar dù tab Script đang ẩn
        mv._on_script_error("Undefined variable foo")
        assert mv.runtime_error_bar.isHidden() is False
        assert "Undefined variable foo" in mv._lbl_runtime_error.text()

        # Bật tab Script qua SettingsDialog -> tab 2 hiện ra và vẫn khóa chỉ đọc mặc định
        sdlg = SettingsDialog(settings=app_settings)
        qtbot.addWidget(sdlg)
        assert sdlg.chk_show_script_tab.isChecked() is False
        sdlg.chk_show_script_tab.setChecked(True)
        sdlg.on_accept()

        assert app_settings.show_script_tab() is True
        assert mv.tabbed_pane.isTabVisible(2) is True
        assert mv.script_view.is_editing_enabled() is False

        # Tắt lại tab Script -> tab 2 ẩn và tự quay về tab Animation
        mv.tabbed_pane.setCurrentIndex(2)
        app_settings.set_show_script_tab(False)
        assert mv.tabbed_pane.isTabVisible(2) is False
        assert mv.tabbed_pane.currentIndex() == 0
    finally:
        AppSettings.reset_instance()


def test_project_options_hides_extensions_on_fresh_and_readonly_redirect(qtbot, monkeypatch):
    """Du an moi an tab Extensions (2 tab); file cu co Extensions -> 3 tab chi doc + dieu huong + xoa sach."""
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QMessageBox

    AppSettings.reset_instance()
    app_settings = AppSettings(store=_MemStore())
    AppSettings._instance = app_settings
    try:
        # 1. Du an moi (khong co ma Extensions) -> chi co 2 tab General, Calculation
        fresh = SettingsModel()
        dlg_fresh = ProjectOptionsDialog(fresh)
        qtbot.addWidget(dlg_fresh)
        assert dlg_fresh.tab_widget.count() == 2
        assert dlg_fresh.extensions_editor.isHidden() is True

        # 2. File cu co updateScript -> tu hien tab Extensions o che do chi doc + chon dung tab con co ma
        legacy = SettingsModel()
        legacy.put(ATTR_UPDATE_SCRIPT, "<Rect1>.rotate(t);")
        dlg_leg = ProjectOptionsDialog(legacy)
        qtbot.addWidget(dlg_leg)
        assert dlg_leg.tab_widget.count() == 3
        ext = dlg_leg.extensions_editor
        assert ext.legacy_banner.isHidden() is False
        assert ext.tabs.currentIndex() == 1
        for ed in (ext.txt_setup, ext.txt_update, ext.txt_tidyup, ext.txt_subs):
            assert ed.isReadOnly() is True

        # 3. Nhan chuot / go phim sua -> hien QMessageBox dieu huong sang Settings (co nut Open Settings...)
        notices = []

        def _fake_exec(box_self):
            notices.append((box_self.text(), [b.text() for b in box_self.buttons()]))
            return int(QMessageBox.StandardButton.Ok)

        monkeypatch.setattr(QMessageBox, "exec", _fake_exec)
        monkeypatch.setattr(QMessageBox, "clickedButton", lambda box_self: box_self.defaultButton())

        dlg_leg.tab_widget.setCurrentIndex(2)
        dlg_leg.show()
        qtbot.wait(10)
        qtbot.mousePress(ext.txt_update.viewport(), Qt.MouseButton.LeftButton)
        assert len(notices) == 1
        assert any("Settings" in lbl for lbl in notices[0][1])

        # Ctrl+C (sao chep) duoc phep, KHONG kich hoat thong bao
        qtbot.keyClick(ext.txt_update, Qt.Key.Key_C, Qt.KeyboardModifier.ControlModifier)
        assert len(notices) == 1

        # Go ky tu thuong -> kich hoat thong bao
        qtbot.keyClick(ext.txt_update, Qt.Key.Key_A)
        assert len(notices) == 2

        # Khi da bat Show Script tab -> thong bao khong con nut Open Settings...
        app_settings.set_show_script_tab(True)
        qtbot.keyClick(ext.txt_update, Qt.Key.Key_Backspace)
        assert len(notices) == 3
        assert not any("Settings" in lbl for lbl in notices[2][1])

        # 4. Bam Clear extensions -> luu -> lan mo sau an han tab Extensions
        ext.btn_clear_legacy.click()
        assert ext.txt_update.toPlainText() == ""
        assert ext.legacy_banner.isHidden() is True
        dlg_leg.save_to_model(legacy)
        assert legacy.get(ATTR_UPDATE_SCRIPT) == ""

        dlg_after = ProjectOptionsDialog(legacy)
        qtbot.addWidget(dlg_after)
        assert dlg_after.tab_widget.count() == 2
    finally:
        AppSettings.reset_instance()


def test_event_script_tab_readonly_streamlined_and_redirect(qtbot, monkeypatch):
    """Properties -> Event script cua file .pap cu an mode_row, chi doc, hien Event Board va dieu huong."""
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QMessageBox
    from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
    from gui.widget.button_widget import ButtonWidget
    from util.constants import ATTR_ONCHANGE_SCRIPT

    AppSettings.reset_instance()
    app_settings = AppSettings(store=_MemStore())
    AppSettings._instance = app_settings
    try:
        btn = ButtonWidget("Button1")
        btn.model.put(ATTR_ONCHANGE_SCRIPT, "<Rect1>.setVisible(0);")
        btn.model.put("onChangeScript", "<Rect1>.setVisible(0);")

        dlg = btn.create_property_dialog(parent=None)
        qtbot.addWidget(dlg)
        sheet = next(s for s in dlg.sheets if isinstance(s, OnChangeScriptSheet))

        assert sheet.is_advanced() is True
        assert sheet.edit_script.isReadOnly() is True
        assert sheet.mode_row.isHidden() is True
        assert sheet.lbl_adv_hint.isHidden() is True
        assert sheet.adv_btns.isHidden() is True
        assert sheet.legacy_banner.isHidden() is False
        assert sheet.shared_bar.isHidden() is False
        assert sheet.btn_open_board.isHidden() is False
        assert sheet.has_input_assistance() is False

        shown = []
        monkeypatch.setattr(QMessageBox, "exec", lambda box_self: (shown.append(box_self.text()), int(QMessageBox.StandardButton.Ok))[1])
        monkeypatch.setattr(QMessageBox, "clickedButton", lambda box_self: box_self.defaultButton())

        dlg.tab_widget.setCurrentIndex(dlg.tab_widget.count() - 1)
        dlg.show()
        qtbot.wait(10)
        qtbot.mousePress(sheet.edit_script.viewport(), Qt.MouseButton.LeftButton)
        assert len(shown) == 1

        # Clear legacy script -> luu xoa sach ca 2 khoa
        sheet.btn_clear_legacy.click()
        dlg.save_properties()
        assert not btn.model.contains(ATTR_ONCHANGE_SCRIPT)
        assert not btn.model.contains("onChangeScript")
    finally:
        AppSettings.reset_instance()


def test_script_view_get_current_code_and_dedup_on_real_demos(qtbot):
    """Get current code keo dung than setup/update/subs (gom onChange_*) va chong trung ma khi bien dich."""
    import pathlib
    from gui.script_view import ScriptView
    from model.document_reader import DocumentReader
    from pme.pms_script_generator import (
        PMScriptGenerator,
        extract_extension_sections_from_source,
    )
    from pme.script.pascl_interpreter import PASCLInterpreter

    demo_dir = pathlib.Path(__file__).resolve().parents[2] / "demo-pap"

    # 1. gekpendel.pap: UpdateAnimation (rong ban dau) + SetupAnimation (co san setupScript + clearGraph)
    gek_path = demo_dir / "gekpendel.pap"
    if gek_path.is_file():
        doc_gek = DocumentReader().read_from_file(str(gek_path))
        sv = ScriptView()
        qtbot.addWidget(sv)
        sv.set_document(doc_gek)
        sv.set_editing_enabled(True)
        sv.script_tab_pane.setCurrentIndex(1)

        # Pull UpdateAnimation
        sv.extensions_tabs.setCurrentIndex(1)
        assert sv.txt_update.toPlainText().strip() == ""
        assert sv.get_current_extension_code() is True
        upd_txt = sv.txt_update.toPlainText()
        assert "<PinWidget2>.rotate(phi2);" in upd_txt
        assert "<GraphWidget1>.addGraphPoint(0, t, phi1);" in upd_txt

        # Pull SetupAnimation (ghi de khong hoi trong test)
        sv.extensions_tabs.setCurrentIndex(0)
        assert sv.get_current_extension_code(confirm_overwrite=False) is True
        setup_txt = sv.txt_setup.toPlainText()
        assert "<GraphWidget1>.clearGraph();" in setup_txt
        assert "btn := <ButtonWidget1>.getValue();" in setup_txt

        # Sinh lai kich ban -> khong trung dong tu sinh va bien dich thanh cong
        regen = PMScriptGenerator(doc_gek).generate_script()
        assert regen.count("<GraphWidget1>.clearGraph();") == 1
        assert regen.count("<PinWidget2>.rotate(phi2);") == 1
        interp = PASCLInterpreter()
        assert interp.compile(regen) is True, interp.compile_errors

    # 2. esks.pap: Subroutines keo duoc sub onChange_ChoiceWidget1() (co case..of..end), sua va bien dich OK
    esks_path = demo_dir / "esks.pap"
    if esks_path.is_file():
        doc_esks = DocumentReader().read_from_file(str(esks_path))
        sv2 = ScriptView()
        qtbot.addWidget(sv2)
        sv2.set_document(doc_esks)
        sv2.set_editing_enabled(True)
        sv2.script_tab_pane.setCurrentIndex(1)
        sv2.extensions_tabs.setCurrentIndex(3)

        assert sv2.get_current_extension_code() is True
        subs_txt = sv2.txt_subroutines.toPlainText()
        assert "sub onChange_ChoiceWidget1()" in subs_txt
        assert "case <ChoiceWidget1>.getValue() of" in subs_txt

        # Sua than ham trong Subroutines -> PMScriptGenerator bo ban tu sinh cu, khong trung ten sub
        edited = subs_txt.replace("<RectWidget1>.setVisible( 1 );", "<RectWidget1>.setVisible( 0 ); // edited", 1)
        sv2.txt_subroutines.setPlainText(edited)
        doc_esks.settings.subs_script = edited

        regen_esks = PMScriptGenerator(doc_esks).generate_script()
        assert regen_esks.count("sub onChange_ChoiceWidget1()") == 1
        assert "// edited" in regen_esks
        interp2 = PASCLInterpreter()
        assert interp2.compile(regen_esks) is True, interp2.compile_errors

    # 3. Fallback trich xuat tu ma nguon PASCL thu cong (case..of..end & begin..end long nhau)
    sample = (
        "sub setupAnimation()\nbegin\n    x := 1;\n    if x = 1 then begin\n        y := 2;\n    end\nend\n\n"
        "sub helper()\nbegin\n    case x of\n    1: begin\n        y := 3;\n    end\n    end\nend\n"
    )
    parsed = extract_extension_sections_from_source(sample)
    assert "x := 1;" in parsed["setup"] and "y := 2;" in parsed["setup"]
    assert "sub helper()" in parsed["subs"] and "y := 3;" in parsed["subs"]


def test_edge_cases_undo_dedup_override_and_clear_last_legacy_script(qtbot):
    """Kiem thu cac tinh huong thao tac bien:
    1) Sua dong addGraphPoint keo ve tu Get current code khong sinh trung duong cong;
       nhanh if dieu kien van giu dong tu sinh.
    2) Get current code ho tro Ctrl+Z (Undo) va ton trong autoScript=0.
    3) jump_to_line() tu chuyen tu Extensions (1) ve Script (0).
    4) Xoa het ma PASCL cu tren du an khong PM -> xoa luon ghost script de Event Board chay.
    5) Bam Event Board... trong PropertyDialog modal -> luu & dong PropertyDialog truoc khi mo Event Board.
    """
    from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
    from gui.script_view import ScriptView
    from gui.widget.button_widget import ButtonWidget
    from model.document import Document
    from model.event_rules import EventRuleSet, serialize_event_rules
    from gui.events.behavior_presets import create_preset_rule
    from pme.execution_mode import resolve_run_mode, RUN_MODE_INTERACTIVE
    from pme.pms_script_generator import PMScriptGenerator
    from util.constants import ATTR_AUTO_SCRIPT, ATTR_ONCHANGE_SCRIPT

    # 1. Ghi de vo dieu kien vs nhanh dieu kien trong _dedup_auto_lines
    doc = Document()
    doc.animation_elements.append({
        "name": "Graph1", "__NAME__": "Graph1",
        "numcurves": 1, "curve0_termxfunc": "t", "curve0_termyfunc": "phi1",
    })
    doc.animation_elements.append({
        "name": "Ball1", "__NAME__": "Ball1",
        "xterm": "x", "yterm": "y", "x": 10, "y": 10, "width": 20, "height": 20,
    })
    doc.settings.update_script = (
        "<Graph1>.addGraphPoint(0, t, phi1 * 2);\n"
        "if t > 5 then begin\n"
        "  <Ball1>.moveCenterTo(0, 0);\n"
        "end\n"
    )
    gen = PMScriptGenerator(doc).generate_script()
    assert gen.count("<Graph1>.addGraphPoint(0,") == 1
    assert "<Graph1>.addGraphPoint(0, t, phi1 * 2);" in gen
    # Nhanh if co dieu kien -> van giu lenh di chuyen tu sinh goc cho t <= 5
    assert "<Ball1>.moveCenterTo(x, y);" in gen

    # 2 & 3. Get current code ho tro Undo (Ctrl+Z), autoScript=0, va jump_to_line() chuyen ve tab Script
    sv = ScriptView()
    qtbot.addWidget(sv)
    doc_manual = Document()
    doc_manual.settings.put(ATTR_AUTO_SCRIPT, 0)
    doc_manual.script_content = "sub setupAnimation()\nbegin\n    manual_flag := 42;\nend\n"
    sv.set_document(doc_manual)
    sv.set_editing_enabled(True)
    sv.script_tab_pane.setCurrentIndex(1)
    sv.extensions_tabs.setCurrentIndex(0)
    sv.txt_setup.setPlainText("old_code := 1;")
    assert sv.get_current_extension_code(confirm_overwrite=False) is True
    assert "manual_flag := 42;" in sv.txt_setup.toPlainText()
    sv.txt_setup.undo()
    assert sv.txt_setup.toPlainText() == "old_code := 1;"

    assert sv.jump_to_line(2, 1) is True
    assert sv.script_tab_pane.currentIndex() == 0

    # 4. Xoa sach legacy script cuoi cung (autoScript=1, khong PM) -> xoa ghost script, chuyen ve Event Board
    mv = MainView()
    qtbot.addWidget(mv)
    doc_leg = Document()
    doc_leg.settings.setup_script = "x := 1;"
    r1 = create_preset_rule("click_text", widget_names=["btn1", "txt1"], owner="btn1")
    doc_leg.settings.event_rules_json = serialize_event_rules(EventRuleSet(rules=[r1]))
    doc_leg.script_content = "sub setupAnimation()\nbegin\n  x := 1;\nend\n"
    mv.set_document(doc_leg)
    mv._had_extensions_before_projopt = True
    doc_leg.settings.setup_script = ""
    mv._on_project_options_saved(doc_leg.settings)
    assert mv.script_view.text_pane.toPlainText().strip() == ""
    assert mv.document.script_content.strip() == ""
    assert resolve_run_mode(mv.document) == RUN_MODE_INTERACTIVE

    # 5. Bam Event Board... trong PropertyDialog dang mo modal -> luu & dong PropertyDialog truoc khi mo
    opened_filters = []
    mv.graph_view.open_event_board = lambda owner_filter="": opened_filters.append(owner_filter)
    btn = ButtonWidget("BtnLegacy")
    btn.model.put(ATTR_ONCHANGE_SCRIPT, "beep();")
    dlg = btn.create_property_dialog(parent=mv)
    qtbot.addWidget(dlg)
    sheet = next(s for s in dlg.sheets if isinstance(s, OnChangeScriptSheet))
    dlg.show()
    qtbot.wait(10)
    assert dlg.isVisible() is True
    sheet.btn_clear_legacy.click()
    sheet._on_open_event_board()
    qtbot.wait(20)
    assert dlg.isVisible() is False
    assert not btn.model.contains(ATTR_ONCHANGE_SCRIPT)
    assert opened_filters == ["BtnLegacy"]



