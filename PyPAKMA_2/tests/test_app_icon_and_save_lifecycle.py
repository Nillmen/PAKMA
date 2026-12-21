# -*- coding: utf-8 -*-
"""Kiểm thử biểu tượng ứng dụng (app_icon.ico) và vòng đời Lưu / Lưu thành / Trạng thái chưa lưu."""
import os
import pathlib
import pytest
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QCloseEvent, QKeySequence
from PyQt6.QtWidgets import QFileDialog, QToolButton


def test_app_icon_loaded_and_applied_to_main_frame(qtbot):
    """app_icon.ico tồn tại, nạp được đủ kích thước và được gắn vào MainFrame."""
    from gui.main_frame import MainFrame
    from util.constants import Icons
    from util.resource_manager import get_app_icon, get_image_path

    ico_path = pathlib.Path(get_image_path(Icons.APP_ICON))
    assert ico_path.is_file()

    app_icon = get_app_icon()
    assert not app_icon.isNull()
    assert len(app_icon.availableSizes()) >= 1

    frame = MainFrame()
    frame._skip_close_prompt = True
    qtbot.addWidget(frame)
    assert not frame.windowIcon().isNull()


def test_save_and_save_as_actions_separated_with_dropdown_and_shortcuts(qtbot, tmp_path, monkeypatch):
    """Ctrl+S lưu đè trực tiếp khi đã có file_path; Ctrl+Shift+S luôn mở hộp thoại Save As."""
    from gui.main_view import MainView
    from util.i18n import I18nManager

    mv = MainView()
    qtbot.addWidget(mv)

    assert mv.save_action is not None
    assert mv.save_as_action is not None
    assert mv.save_action.shortcut() == QKeySequence("Ctrl+S")
    assert mv.save_as_action.shortcut() == QKeySequence("Ctrl+Shift+S")

    save_btn = mv.toolbar.widgetForAction(mv.save_action)
    assert isinstance(save_btn, QToolButton)
    assert save_btn.objectName() == "SaveSplitButton"
    assert save_btn.popupMode() == QToolButton.ToolButtonPopupMode.MenuButtonPopup
    assert mv.save_action.menu() is not None
    menu_actions = mv.save_action.menu().actions()
    assert len(menu_actions) == 2
    assert menu_actions[0].shortcut() == QKeySequence("Ctrl+S")
    assert menu_actions[1] is mv.save_as_action
    assert menu_actions[1].shortcut() == QKeySequence("Ctrl+Shift+S")
    # Đảm bảo QSS chừa đủ chỗ cho mũi tên xổ xuống bên phải icon Save (không che icon)
    from util.resource_manager import load_stylesheet
    main_qss = load_stylesheet("main.qss")
    assert "QToolButton#SaveSplitButton::menu-button" in main_qss
    assert "QToolButton#SaveSplitButton::menu-arrow" in main_qss

    target1 = tmp_path / "exp_one.pap"
    target2 = tmp_path / "exp_two.pap"
    dialog_calls = []

    def fake_save_dialog(parent, title, directory, name_filter, *args, **kwargs):
        dialog_calls.append(directory)
        out = target1 if len(dialog_calls) == 1 else target2
        return str(out), "PAKMA Project (*.pap)"

    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(fake_save_dialog))

    # Lần đầu chưa có đường dẫn -> save_file() mở hộp thoại Save As
    assert mv.save_file() is True
    assert len(dialog_calls) == 1
    assert pathlib.Path(mv.document.file_path) == target1
    assert target1.is_file()

    # Lần sau đã có đường dẫn -> save_file() lưu đè trực tiếp KHÔNG mở hộp thoại
    assert mv.save_file() is True
    assert len(dialog_calls) == 1

    # Save As luôn mở hộp thoại và chuyển sang đường dẫn mới
    assert mv.save_file_as() is True
    assert len(dialog_calls) == 2
    assert pathlib.Path(mv.document.file_path) == target2
    assert target2.is_file()

    # Kiểm tra dịch nóng 3 ngôn ngữ cho Save & Save As
    mgr = I18nManager.get_instance()
    prev_lang = mgr.current_lang
    try:
        mgr.set_language("vi")
        assert mv.save_as_action.text() == "Lưu thành..."
        mgr.set_language("de")
        assert mv.save_as_action.text() == "Speichern unter..."
        mgr.set_language("en")
        assert mv.save_as_action.text() == "Save As..."
    finally:
        mgr.set_language(prev_lang)


def test_dirty_state_tracks_canvas_undo_redo_script_and_title_asterisk(qtbot, tmp_path):
    """Dấu * trên MainFrame phản ánh đúng thao tác Canvas, Undo/Redo về mốc sạch, Save và Script."""
    from gui.main_frame import MainFrame
    from util.constants import Icons

    frame = MainFrame()
    frame._skip_close_prompt = True
    qtbot.addWidget(frame)
    mv = frame.main_view
    panel = mv.graph_view.canvas_scene

    assert mv.document.is_dirty is False
    assert not frame.windowTitle().endswith(" *")

    # Tạo hình trên Canvas -> dirty + hiện * kể cả khi dự án chưa đặt tên
    panel.create_widget_at(Icons.SHAPE_RECT, QPointF(120, 120))
    assert mv.document.is_dirty is True
    assert frame.document_dirty is True
    assert frame.windowTitle().endswith(" *")

    # Hoàn tác về đúng mốc ban đầu -> tự sạch lại và bỏ dấu *
    assert panel.command_processor.undo() is True
    assert mv.document.is_dirty is False
    assert frame.document_dirty is False
    assert not frame.windowTitle().endswith(" *")

    # Làm lại -> dirty trở lại
    assert panel.command_processor.redo() is True
    assert mv.document.is_dirty is True
    assert frame.windowTitle().endswith(" *")

    # Lưu xuống file -> sạch và cập nhật mốc clean_index
    out_file = tmp_path / "dirty_track.pap"
    mv.document.file_path = str(out_file)
    assert mv.save_file() is True
    assert mv.document.is_dirty is False
    assert frame.document_dirty is False
    assert not frame.windowTitle().endswith(" *")

    # Thêm 1 đối tượng nữa rồi Undo 1 bước -> quay lại đúng mốc đã lưu -> sạch
    panel.create_widget_at(Icons.SHAPE_OVAL, QPointF(220, 160))
    assert mv.document.is_dirty is True
    assert panel.command_processor.undo() is True
    assert mv.document.is_dirty is False

    # set_editor_text_silently không làm bẩn tài liệu sạch
    mv.script_view.set_editor_text_silently(mv.script_view.text_pane, "// auto generated")
    assert mv.document.is_dirty is False

    # Người dùng gõ vào trình soạn thảo Script -> đánh dấu dirty
    mv.script_view.set_editing_enabled(True)
    mv.script_view.text_pane.insertPlainText("\n// user edit")
    assert mv.document.is_dirty is True
    assert frame.windowTitle().endswith(" *")


def test_unsaved_changes_prompt_guards_new_open_and_close(qtbot, tmp_path, monkeypatch):
    """Khi có thay đổi chưa lưu, Close / New / Open đều hỏi xác nhận và tôn trọng Cancel / Save / Discard."""
    from gui.main_frame import MainFrame
    from util.constants import Icons

    frame = MainFrame()
    qtbot.addWidget(frame)
    mv = frame.main_view
    panel = mv.graph_view.canvas_scene

    panel.create_widget_at(Icons.SHAPE_RECT, QPointF(100, 100))
    assert mv.document.is_dirty is True

    # 1. Close + Cancel -> từ chối đóng cửa sổ
    monkeypatch.setattr(mv, "_ask_unsaved_changes_choice", lambda _name: "cancel")
    ev_cancel = QCloseEvent()
    frame.closeEvent(ev_cancel)
    assert not ev_cancel.isAccepted()

    # 2. request_new_project + Cancel -> giữ nguyên dự án cũ
    old_doc = mv.document
    mv.request_new_project()
    assert mv.document is old_doc

    # 3. open_file_dialog + Cancel -> không mở hộp thoại chọn tệp
    open_called = []
    monkeypatch.setattr(
        QFileDialog,
        "getOpenFileName",
        staticmethod(lambda *a, **kw: (open_called.append(True) or "", "")),
    )
    mv.open_file_dialog()
    assert open_called == []

    # 4. Chọn Save nhưng hủy hộp thoại Save As -> confirm_unsaved_changes trả False (không làm mất bài)
    monkeypatch.setattr(mv, "_ask_unsaved_changes_choice", lambda _name: "save")
    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda *a, **kw: ("", "")))
    assert mv.confirm_unsaved_changes() is False
    assert mv.document.is_dirty is True

    # 5. Chọn Save với đường dẫn hợp lệ -> lưu xong và cho phép đóng
    out_file = tmp_path / "prompt_saved.pap"
    mv.document.file_path = str(out_file)
    ev_save = QCloseEvent()
    frame.closeEvent(ev_save)
    assert ev_save.isAccepted()
    assert out_file.is_file()
    assert mv.document.is_dirty is False

    # 6. Tạo dự án mới sau khi bẩn + chọn Discard -> tạo mới sạch sẽ
    frame2 = MainFrame()
    frame2._skip_close_prompt = True
    qtbot.addWidget(frame2)
    mv2 = frame2.main_view
    mv2.graph_view.canvas_scene.create_widget_at(Icons.SHAPE_RECT, QPointF(80, 80))
    assert mv2.document.is_dirty is True
    monkeypatch.setattr(mv2, "_ask_unsaved_changes_choice", lambda _name: "discard")
    mv2.request_new_project()
    assert mv2.document.is_dirty is False
    assert len(mv2.graph_view.animation_widgets) == 0


def test_save_resets_paused_simulation_to_design_state_before_writing(qtbot, tmp_path):
    """Lưu khi mô phỏng đang tạm dừng/kết thúc phải gọi reset() để không ghi nhầm vị trí giữa chừng."""
    from gui.main_view import MainView
    from model.document_reader import DocumentReader
    from util.constants import Icons, SIM_STATE_PAUSED, SIM_STATE_STOPPED

    mv = MainView()
    qtbot.addWidget(mv)
    panel = mv.graph_view.canvas_scene
    rect = panel.create_widget_at(Icons.SHAPE_RECT, QPointF(150, 120))
    design_top_left = rect.pos() + rect.rect().topLeft()

    # Chụp snapshot thiết kế giống lúc nhấn Run, rồi dịch vật ra vị trí runtime và đặt PAUSED
    mv.pme_engine._snapshot_design_geometry()
    rect.setPos(rect.pos() + QPointF(240, 180))
    mv.pme_engine.state = SIM_STATE_PAUSED

    out_file = tmp_path / "design_preserved.pap"
    mv.document.file_path = str(out_file)
    assert mv.save_file() is True
    assert mv.pme_engine.state == SIM_STATE_STOPPED

    reloaded = DocumentReader.read_from_file(str(out_file))
    assert reloaded is not None
    assert len(reloaded.animation_elements) == 1
    saved = reloaded.animation_elements[0]
    assert abs(float(saved["x"]) - design_top_left.x()) < 1.0
    assert abs(float(saved["y"]) - design_top_left.y()) < 1.0


def test_atomic_write_preserves_existing_file_on_write_failure(tmp_path, monkeypatch):
    """Khi ghi gặp lỗi giữa chừng, tệp .pap gốc vẫn nguyên vẹn và không còn tệp tạm sót lại."""
    from model.document import Document
    from model.document_writer import DocumentWriter

    target = tmp_path / "atomic_test.pap"
    doc = Document()
    doc.title = "OriginalTitle"
    assert DocumentWriter.write_to_file(doc, str(target), compress=True) is True
    original_bytes = target.read_bytes()

    # Mô phỏng lỗi khi thay thế tệp tạm
    def boom_replace(src, dst):
        raise OSError("Simulated disk failure")

    monkeypatch.setattr(os, "replace", boom_replace)

    doc2 = Document()
    doc2.title = "CorruptedOverwrite"
    assert DocumentWriter.write_to_file(doc2, str(target), compress=True) is False

    # Tệp cũ còn nguyên 100% và không sót file .tmp
    assert target.read_bytes() == original_bytes
    leftovers = list(tmp_path.glob(".pakma_save_*.tmp"))
    assert leftovers == []


def test_opening_and_running_demo_pap_does_not_mark_dirty_or_prompt_on_close(qtbot, monkeypatch):
    """Mở tệp .pap mẫu, chuyển tab và chạy thử mô phỏng không được làm bẩn tài liệu hay hỏi lưu khi đóng."""
    from gui.main_frame import MainFrame

    demo_pap = pathlib.Path(__file__).resolve().parents[2] / "demo-pap" / "gekpendel.pap"
    if not demo_pap.is_file():
        pytest.skip("demo-pap/gekpendel.pap not found")

    frame = MainFrame()
    qtbot.addWidget(frame)
    mv = frame.main_view

    prompt_called = []
    monkeypatch.setattr(
        mv,
        "_ask_unsaved_changes_choice",
        lambda name: prompt_called.append(name) or "cancel",
    )

    mv.load_file(str(demo_pap))
    assert mv.document.is_dirty is False

    mv.tabbed_pane.setCurrentIndex(1)
    mv.tabbed_pane.setCurrentIndex(2)
    mv.tabbed_pane.setCurrentIndex(0)

    mv.run_action.trigger()
    qtbot.wait(30)
    mv.pause_action.trigger()
    assert mv.document.is_dirty is False
    assert not frame.windowTitle().endswith(" *")

    mv.reset_action.trigger()
    assert mv.document.is_dirty is False

    ev = QCloseEvent()
    frame.closeEvent(ev)
    assert ev.isAccepted()
    assert prompt_called == []

