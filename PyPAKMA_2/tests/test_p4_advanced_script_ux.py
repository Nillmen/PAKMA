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
        assert mv.tabbed_pane.isTabVisible(2) is True

        # Tat tab Script qua SettingsDialog -> tab 2 an ngay va khong mat bao loi runtime
        sdlg = SettingsDialog(settings=app_settings)
        qtbot.addWidget(sdlg)
        assert sdlg.chk_show_script_tab.isChecked() is True
        sdlg.chk_show_script_tab.setChecked(False)
        sdlg.on_accept()

        assert app_settings.show_script_tab() is False
        assert mv.tabbed_pane.isTabVisible(2) is False
        assert mv.tabbed_pane.currentIndex() == 0

        # Loi runtime van hien ro qua runtime_error_bar du tab Script dang an
        mv._on_script_error("Undefined variable foo")
        assert mv.runtime_error_bar.isHidden() is False
        assert "Undefined variable foo" in mv._lbl_runtime_error.text()

        # Bat lai tab Script -> tab 2 hien lai
        app_settings.set_show_script_tab(True)
        assert mv.tabbed_pane.isTabVisible(2) is True
    finally:
        AppSettings.reset_instance()

