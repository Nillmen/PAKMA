# -*- coding: utf-8 -*-
"""Kiểm thử toàn diện bộ cải tiến UX & Onboarding từ khảo sát người dùng P01-P07 (0.13.1).

Bao phủ:
  TC13-01  LiveValuesDialog: thanh hướng dẫn + nút Guide, lọc Biến chính (Primary),
           tooltip cho mọi nút/điều khiển/biến và hot-switch đa ngôn ngữ.
  TC13-02  EventBoardFrame: thanh hướng dẫn + nút Guide, tooltip đầy đủ, hiển thị
           ngữ cảnh đối tượng Canvas (owner -> targets) và phản hồi trạng thái khi Test/Reset preview.
  TC13-03  MainView & Model: phím tắt chuẩn Ctrl+N / Ctrl+O / F1, thanh Quick Start
           tự ẩn khi có đối tượng hoặc Presentation Mode, và gợi ý nhấn F9 sau khi sửa tham số Model.
  TC13-04  ScriptView: giải thích lỗi cú pháp PASCL dễ hiểu (giữ nguyên Line/Col nhảy dòng),
           Việt hóa thông báo Console và nút Khôi phục (Restore) bản chạy được gần nhất.
  TC13-05  MeasleSetupDialog: thanh hướng dẫn + nút Guide, phân biệt rõ trạng thái
           kết nối thành công (ok) / thất bại fallback Synthetic (error) / giả lập (info)
           và vẫn bảo toàn chiều cao Oscilloscope >= 190px.
  TC13-06  i18n Việt hóa: kiểm tra các nhãn tiếng Anh sót đã được dịch nhất quán trong vi.json.
"""
from __future__ import annotations

from PyQt6.QtCore import QObject, Qt, pyqtSignal

from gui.dlg.help_dialog import HelpDialog
from gui.dlg.live_values_dialog import LiveValuesDialog
from gui.dlg.measle_setup_dialog import MeasleSetupDialog
from gui.events.event_board_frame import EventBoardFrame
from gui.main_frame import MainFrame
from gui.main_view import MainView
from gui.script_view import ScriptView, format_friendly_pascl_error
from gui.widget.pm_constant_widget import PMConstantWidget
from gui.widget.shapes import ButtonWidget, RectWidget, TextWidget
from gui.widget.widget_panel import WidgetPanel
from measle.measle_manager import BACKEND_LABPRO, BACKEND_SERIAL, BACKEND_SYNTHETIC, MeasleManager
from model.document import Document
from model.widget_model import WidgetModel
from util.constants import ATTR_AUTO_SCRIPT
from util.i18n import I18nManager, tr
from util.resource_manager import load_all_stylesheets


class _FakeEngine(QObject):
    step_dispatched = pyqtSignal(float, dict)
    state_changed = pyqtSignal(str)
    simulation_finished = pyqtSignal()

    def __init__(self, doc: Document):
        super().__init__()
        self.doc = doc
        self.trace_buffer = type("TB", (), {"snapshots": []})()


# ---------------------------------------------------------------------------
# TC13-01: LiveValuesDialog — Guide, Primary filter, Tooltips & i18n
# ---------------------------------------------------------------------------
def test_tc13_01_live_values_guide_primary_filter_and_tooltips(qtbot):
    doc = Document()
    wm_x = WidgetModel("x", "de.uniwuerzburg.physik.pakma.gui.widget.PMCumulateWidget")
    wm_v = WidgetModel("v", "de.uniwuerzburg.physik.pakma.gui.widget.PMFunctionWidget")
    wm_g = WidgetModel("g", "de.uniwuerzburg.physik.pakma.gui.widget.PMConstantWidget")
    for wm in (wm_x, wm_v, wm_g):
        doc.model.add_widget(wm)

    eng = _FakeEngine(doc)
    mgr = I18nManager.get_instance()
    prev_lang = mgr.get_language()
    try:
        mgr.set_language("en")
        dlg = LiveValuesDialog(eng)
        qtbot.addWidget(dlg)

        # Thanh hướng dẫn tại chỗ + nút Guide
        assert dlg.guide_banner is not None
        assert dlg.lbl_guide.text().strip()
        assert dlg.btn_help.toolTip().strip()

        # Mọi nút và điều khiển đều có tooltip không rỗng
        for ctrl in (
            dlg.combo_track_var,
            dlg.spin_interval,
            dlg.spin_offset,
            dlg.combo_orientation,
            dlg.btn_select_all,
            dlg.btn_primary_only,
            dlg.btn_deselect_all,
            dlg.btn_freeze,
            dlg.btn_clear,
            dlg.btn_export,
            dlg.btn_close,
        ):
            assert ctrl.toolTip().strip(), f"Thiếu tooltip cho {ctrl}"

        # Mặc định tất cả biến đều hiển thị
        assert dlg.is_variable_visible("t")
        assert dlg.is_variable_visible("x")
        assert dlg.is_variable_visible("v")
        assert dlg.is_variable_visible("g")

        # Bấm Biến chính (Primary) -> ẩn hằng số g, giữ t, x, v
        dlg.select_primary_variables()
        assert dlg.is_variable_visible("t")
        assert dlg.is_variable_visible("x")
        assert dlg.is_variable_visible("v")
        assert not dlg.is_variable_visible("g")

        # Bấm All -> hiện lại đầy đủ
        dlg.select_all_variables()
        assert dlg.is_variable_visible("g")

        # Tooltip mô tả loại biến trên checklist & bảng
        tips = [dlg.list_vars.item(i).toolTip() for i in range(dlg.list_vars.count())]
        assert any("Cumulate" in t for t in tips)
        assert any("Constant" in t for t in tips)

        # Hot-switch sang tiếng Việt cập nhật chữ và tooltip
        mgr.set_language("vi")
        assert "Biến chính" in dlg.btn_primary_only.text()
        assert "hằng số" in dlg.btn_primary_only.toolTip().lower()
        dlg.close()
    finally:
        mgr.set_language(prev_lang)


# ---------------------------------------------------------------------------
# TC13-02: EventBoardFrame — Guide, Tooltips & Live Canvas Context/Preview
# ---------------------------------------------------------------------------
def test_tc13_02_event_board_guide_tooltips_and_canvas_feedback(qtbot):
    doc = Document()
    panel = WidgetPanel()
    panel.document = doc
    btn_w = ButtonWidget(WidgetModel("Btn1", "de.pakma.widgets.ButtonWidget"))
    txt_w = TextWidget(WidgetModel("Txt1", "de.pakma.widgets.TextWidget"))
    panel.addItem(btn_w)
    panel.addItem(txt_w)

    mgr = I18nManager.get_instance()
    prev_lang = mgr.get_language()
    try:
        mgr.set_language("en")
        board = EventBoardFrame(doc=doc, panel=panel)
        qtbot.addWidget(board)

        assert board.guide_banner is not None
        assert board.lbl_guide.text().strip()
        for ctrl in (
            board.btn_help,
            board.cmb_filter,
            board.btn_add,
            board.btn_presets,
            board.btn_duplicate,
            board.btn_test,
            board.btn_reset_preview,
            board.btn_delete,
            board.btn_compact,
            board.btn_apply,
        ):
            assert ctrl.toolTip().strip(), f"Thiếu tooltip cho {ctrl}"

        # Thêm luật mẫu -> status hiển thị rõ ngữ cảnh liên kết trên Canvas
        board.add_preset_rule("click_text")
        assert "Txt1" in board.lbl_status.text()

        # Bấm Test -> cập nhật trạng thái xem trước trên Canvas + bật nút Reset preview
        board.test_selected_rule()
        assert board.btn_reset_preview.isVisible() or board._preview_snapshot is not None
        assert "Preview applied" in board.lbl_status.text()

        # Bấm Reset preview -> thông báo đã khôi phục Canvas
        board.reset_preview()
        assert "restored" in board.lbl_status.text().lower()

        # Hot-switch sang tiếng Việt
        mgr.set_language("vi")
        assert "Hướng dẫn" in board.btn_help.text()
        assert "Canvas" in board.lbl_guide.text()
        board.close()
    finally:
        mgr.set_language(prev_lang)


# ---------------------------------------------------------------------------
# TC13-03: MainView Shortcuts, Quick Start Banner & PM Parameter Run Cue
# ---------------------------------------------------------------------------
def test_tc13_03_main_view_shortcuts_quick_start_and_pm_run_cue(qtbot, monkeypatch):
    mgr = I18nManager.get_instance()
    prev_lang = mgr.get_language()
    try:
        mgr.set_language("en")
        frame = MainFrame()
        frame.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        qtbot.addWidget(frame)
        mv = frame.main_view

        # Phím tắt chuẩn Ctrl+N / Ctrl+O / F1
        assert mv.new_action.shortcut().toString() == "Ctrl+N"
        assert mv.open_action.shortcut().toString() == "Ctrl+O"
        assert mv.help_action.shortcut().toString() == "F1"

        # HelpDialog có đủ tài liệu phím tắt mới
        hdlg = HelpDialog()
        qtbot.addWidget(hdlg)
        html = hdlg.browser.toHtml()
        for key_txt in ("Ctrl+N", "Ctrl+O", "F1", "F9"):
            assert key_txt in html
        hdlg.close()

        # Dự án mới trống -> thanh Quick Start hiện
        assert mv.quick_start_banner.isHidden() is False

        # Bật Presentation Mode -> thanh Quick Start ẩn
        mv.toggle_mode()
        assert mv.quick_start_banner.isHidden() is True
        mv.toggle_mode()
        assert mv.quick_start_banner.isHidden() is False

        # Thêm đối tượng vào Canvas -> thanh Quick Start tự ẩn
        r = RectWidget(WidgetModel("Rect1", "de.pakma.widgets.RectWidget"))
        mv.graph_view.canvas_scene.addItem(r)
        mv.refresh_quick_start_banner()
        assert mv.quick_start_banner.isHidden() is True

        # Sửa tham số khối PM (DIALOG_CLASS) -> hiện gợi ý nhấn F9 trên thanh trạng thái
        pm_w = PMConstantWidget(WidgetModel("g", "de.uniwuerzburg.physik.pakma.gui.widget.PMConstantWidget"))
        mv.pm_view.canvas_scene.addItem(pm_w)

        class _AcceptDlg:
            def __init__(self, _w, parent=None):
                pass

            def exec(self):
                return 1

        monkeypatch.setattr(pm_w, "DIALOG_CLASS", _AcceptDlg)
        pm_w.open_properties_dialog()
        assert "F9" in frame.statusBar().currentMessage()
        assert "g" in frame.statusBar().currentMessage()

        frame._skip_close_prompt = True
        frame.close()
    finally:
        mgr.set_language(prev_lang)


# ---------------------------------------------------------------------------
# TC13-04: ScriptView Friendly Errors, Localized Console & 1-Click Restore
# ---------------------------------------------------------------------------
def test_tc13_04_script_friendly_errors_i18n_and_restore(qtbot):
    mgr = I18nManager.get_instance()
    prev_lang = mgr.get_language()
    try:
        mgr.set_language("en")
        hinted = format_friendly_pascl_error("Line 3, col 12: Expected ';' after statement")
        assert "Line 3, col 12" in hinted
        assert "semicolon" in hinted.lower()

        mgr.set_language("vi")
        hinted_vi = format_friendly_pascl_error("Line 3, col 12: Expected ';' after statement")
        assert "Line 3, col 12" in hinted_vi
        assert "chấm phẩy" in hinted_vi.lower()

        doc = Document()
        doc.settings.put(ATTR_AUTO_SCRIPT, False)
        doc.script_content = "x := 1;\n"

        sv = ScriptView()
        qtbot.addWidget(sv)
        sv.set_document(doc)
        sv.set_editing_enabled(True)

        # Biên dịch bản hợp lệ -> lưu snapshot success + thông báo tiếng Việt
        assert sv.compile_script() is True
        assert "BIÊN DỊCH THÀNH CÔNG" in sv.msg_list.toPlainText()
        assert sv.btn_restore_last_valid.isEnabled() is True

        # Cố tình sửa lỗi cú pháp -> biên dịch báo lỗi tiếng Việt + gợi ý sửa
        sv.text_pane.setPlainText("x := (1 + 2;\n")
        assert sv.compile_script() is False
        console_vi = sv.msg_list.toPlainText()
        assert "BIÊN DỊCH THẤT BẠI" in console_vi
        assert "→" in console_vi

        # Bấm khôi phục bản chạy được gần nhất (không popup) -> trả lại code đúng
        assert sv.restore_last_valid_script(confirm=False) is True
        assert sv.text_pane.toPlainText().strip() == "x := 1;"
        assert "khôi phục" in sv.msg_list.toPlainText().lower()
        assert sv.compile_script() is True
    finally:
        mgr.set_language(prev_lang)


# ---------------------------------------------------------------------------
# TC13-05: MeasleSetupDialog Clear Connection Feedback & Non-Squashed Scope
# ---------------------------------------------------------------------------
def test_tc13_05_measle_setup_connection_feedback_and_guide(qtbot):
    mgr_i18n = I18nManager.get_instance()
    prev_lang = mgr_i18n.get_language()
    try:
        mgr_i18n.set_language("vi")
        dlg = MeasleSetupDialog(manager=MeasleManager())
        dlg.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        dlg.setStyleSheet(load_all_stylesheets())
        qtbot.addWidget(dlg)
        dlg.show()
        qtbot.wait(40)

        assert dlg.lbl_guide.text().strip()
        assert dlg.btn_help.toolTip().strip()
        assert dlg.lbl_status.property("statusState") == "info"
        assert dlg.oscilloscope.height() >= 190

        # Chọn Serial + cổng không tồn tại rồi bấm Kết nối -> báo thất bại rõ ràng (statusState=error)
        idx_ser = dlg.combo_backend.findData(BACKEND_SERIAL)
        dlg.combo_backend.setCurrentIndex(idx_ser)
        assert dlg.lbl_status.property("statusState") == "info"
        dlg.edit_port.setText("__NO_SUCH_COM_PORT__")
        dlg._apply_backend()
        assert dlg.lbl_status.property("statusState") == "error"
        assert "__NO_SUCH_COM_PORT__" in dlg.lbl_status.text()
        assert "thất bại" in dlg.lbl_status.text().lower()

        # Mô phỏng kết nối LabPro thành công -> statusState=ok
        dlg._requested_backend = BACKEND_LABPRO
        dlg._requested_port = "COM5"
        dlg._on_backend_connect_done(BACKEND_LABPRO, False)
        assert dlg.lbl_status.property("statusState") == "ok"
        assert "COM5" in dlg.lbl_status.text()

        # Đổi về Synthetic -> quay lại trạng thái info, giữ chiều cao Oscilloscope >= 190px khi thu nhỏ
        idx_syn = dlg.combo_backend.findData(BACKEND_SYNTHETIC)
        dlg.combo_backend.setCurrentIndex(idx_syn)
        assert dlg.lbl_status.property("statusState") == "info"
        dlg.resize(580, 480)
        qtbot.wait(30)
        assert dlg.oscilloscope.height() >= 190
        dlg.close()
    finally:
        mgr_i18n.set_language(prev_lang)


# ---------------------------------------------------------------------------
# TC13-06: Vietnamese Terminology & Leftover English Cleanup
# ---------------------------------------------------------------------------
def test_tc13_06_vietnamese_terminology_leftovers_fixed():
    mgr = I18nManager.get_instance()
    prev_lang = mgr.get_language()
    try:
        mgr.set_language("vi")
        assert tr("dialog.data_table_choose", "") == "Nhập CSV / TSV / XLSX..."
        assert tr("dialog.point_coord_cartesian", "") == "Đề-các (x, y)"
        assert tr("dialog.point_coord_cartesian_dxdy", "") == "Đề-các (dx, dy)"
        assert tr("dialog.point_coord_polar", "") == "Cực (r, φ)"
        assert tr("projopt.grp_modeling", "") == "Mô hình hóa"
    finally:
        mgr.set_language(prev_lang)


# ---------------------------------------------------------------------------
# TC13-07: Contextual '? Guide' buttons across all major dialogs & views
# ---------------------------------------------------------------------------
def test_tc13_07_contextual_guide_buttons_across_dialogs(qtbot, monkeypatch):
    from gui.dlg.code_history_log_dialog import CodeHistoryLogDialog
    from gui.dlg.data_table_dialog import ModelDataTableDialog
    from gui.dlg.graphen_properties import GraphenProperties
    from gui.dlg.help_viewer import DocumentViewerDialog
    from gui.dlg.pm_cumulate_dialog import PMCumulateDialog
    from gui.dlg.project_options_dialog import ProjectOptionsDialog
    from gui.dlg.property_dialog import PropertyDialog
    from gui.dlg.settings_dialog import SettingsDialog
    from gui.dlg.skalen_properties import SkalenProperties
    from gui.group_frame import GroupFrame
    from gui.widget.graphwidget.graph_curve import GraphCurve
    from gui.widget.graphwidget.graph_scale import GraphScale
    from gui.widget.pm_cumulate_widget import PMCumulateWidget
    from gui.widget_control_frame import WidgetControlFrame
    from model.help_loader import DocumentManager

    opened_topics: list[str] = []

    def _fake_open_doc(cls_or_parent=None, parent=None, initial_topic=None):
        opened_topics.append(str(initial_topic or ""))
        return None

    monkeypatch.setattr(
        DocumentViewerDialog,
        "open_documentation",
        classmethod(lambda cls, parent=None, initial_topic=None: _fake_open_doc(parent=parent, initial_topic=initial_topic)),
    )

    doc_mgr = DocumentManager.get_instance()
    panel = WidgetPanel()

    # 1. PMCumulateDialog -> pm_cumulate
    pm_w = PMCumulateWidget(WidgetModel("x", "de.uniwuerzburg.physik.pakma.gui.widget.PMCumulateWidget"))
    panel.addItem(pm_w)
    dlg_pm = PMCumulateDialog(pm_w)
    qtbot.addWidget(dlg_pm)
    dlg_pm.btn_help.click()
    assert opened_topics[-1] == "pm_cumulate"
    dlg_pm.close()

    # 2. PropertyDialog (RectWidget) -> widget_rect
    rw = RectWidget(WidgetModel("Box1", "de.pakma.widgets.RectWidget"))
    panel.addItem(rw)
    dlg_prop = PropertyDialog(rw.model, widget=rw)
    qtbot.addWidget(dlg_prop)
    dlg_prop.btn_help.click()
    assert opened_topics[-1] == "widget_rect"
    dlg_prop.close()

    # 3. ScriptView -> tab_script
    sv = ScriptView()
    qtbot.addWidget(sv)
    sv.btn_help.click()
    assert opened_topics[-1] == "tab_script"

    # 4. ModelDataTableDialog -> dialog_data_table
    dlg_dt = ModelDataTableDialog()
    qtbot.addWidget(dlg_dt)
    dlg_dt.btn_help.click()
    assert opened_topics[-1] == "dialog_data_table"
    dlg_dt.close()

    # 5. ProjectOptionsDialog -> dialog_project_options (tab 0) & numerical_solvers (tab 1)
    dlg_po = ProjectOptionsDialog(Document().settings)
    qtbot.addWidget(dlg_po)
    dlg_po.tab_widget.setCurrentIndex(0)
    dlg_po.btn_help.click()
    assert opened_topics[-1] == "dialog_project_options"
    dlg_po.tab_widget.setCurrentIndex(1)
    dlg_po.btn_help.click()
    assert opened_topics[-1] == "numerical_solvers"
    dlg_po.close()

    # 6. SettingsDialog -> dialog_settings
    dlg_st = SettingsDialog()
    qtbot.addWidget(dlg_st)
    dlg_st.btn_help.click()
    assert opened_topics[-1] == "dialog_settings"
    dlg_st.close()

    # 7. GraphenProperties & SkalenProperties
    dlg_gp = GraphenProperties(GraphCurve("c1"), ["Scale 1"])
    qtbot.addWidget(dlg_gp)
    dlg_gp.btn_help.click()
    assert opened_topics[-1] == "dialog_graphen_properties"
    dlg_gp.close()

    dlg_sp = SkalenProperties(GraphScale("Scale 1"))
    qtbot.addWidget(dlg_sp)
    dlg_sp.btn_help.click()
    assert opened_topics[-1] == "dialog_skalen_properties"
    dlg_sp.close()

    # 8. CodeHistoryLogDialog -> dialog_script_history
    dlg_ch = CodeHistoryLogDialog(snapshots=[], current_code="")
    qtbot.addWidget(dlg_ch)
    dlg_ch.btn_help.click()
    assert opened_topics[-1] == "dialog_script_history"
    dlg_ch.close()

    # 9. WidgetControlFrame & GroupFrame -> dialog_wcc_groups
    wcc = WidgetControlFrame(panel)
    qtbot.addWidget(wcc)
    wcc.btn_help.click()
    assert opened_topics[-1] == "dialog_wcc_groups"
    wcc.close()

    gf = GroupFrame(panel)
    qtbot.addWidget(gf)
    gf.btn_help.click()
    assert opened_topics[-1] == "dialog_wcc_groups"
    gf.close()

    # Mọi topic mở ra đều tồn tại thật trong kho tài liệu hướng dẫn
    for tid in opened_topics:
        assert doc_mgr.get_topic(tid) is not None, f"Topic không tồn tại: {tid}"

