# -*- coding: utf-8 -*-
"""Kiểm thử tính đồng nhất khung cửa sổ (title bar, icon, nút phóng to/thu nhỏ) của mọi hộp thoại PyPAKMA 2."""
import sys
import ctypes
import pytest
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtWidgets import QApplication


_GWL_STYLE = -16
_GWL_EXSTYLE = -20
_WS_MAXIMIZEBOX = 0x00010000
_WS_MINIMIZEBOX = 0x00020000
_WS_THICKFRAME = 0x00040000
_WS_EX_TOOLWINDOW = 0x00000080


def _win32_flags(widget):
    hwnd = int(widget.winId())
    user32 = ctypes.windll.user32
    st = user32.GetWindowLongW(hwnd, _GWL_STYLE) & 0xFFFFFFFF
    ex = user32.GetWindowLongW(hwnd, _GWL_EXSTYLE) & 0xFFFFFFFF
    return {
        "min": bool(st & _WS_MINIMIZEBOX),
        "max": bool(st & _WS_MAXIMIZEBOX),
        "thk": bool(st & _WS_THICKFRAME),
        "tool": bool(ex & _WS_EX_TOOLWINDOW),
    }


def _build_all_dialogs(mv):
    """Khởi tạo đủ 21 hộp thoại & cửa sổ phụ của ứng dụng phân theo 2 khuôn chuẩn."""
    from util.constants import Icons
    from measle.measle_manager import get_shared_measle_manager
    from gui.dlg.project_options_dialog import ProjectOptionsDialog
    from gui.dlg.settings_dialog import SettingsDialog
    from gui.dlg.data_table_dialog import ModelDataTableDialog
    from gui.dlg.help_dialog import HelpDialog
    from gui.dlg.help_viewer import DocumentViewerDialog
    from gui.dlg.pm_consistency_dialog import PMConsistencyDialog
    from gui.dlg.pm_constant_dialog import PMConstantDialog
    from gui.dlg.live_values_dialog import LiveValuesDialog
    from gui.dlg.code_history_log_dialog import CodeHistoryLogDialog
    from gui.dlg.version_dialog import VersionHistoryDialog
    from gui.dlg.inspector_dialog import InspectorDialog
    from gui.dlg.measle_setup_dialog import MeasleSetupDialog
    from gui.dlg.snippet_picker_dialog import SnippetPickerDialog
    from gui.dlg.graphen_properties import GraphenProperties
    from gui.dlg.skalen_properties import SkalenProperties
    from gui.dlg.polygon_vertex_picker import PolygonZoomPickerDialog
    from gui.dlg.input_assistance_dialog import InputAssistanceDialog
    from gui.events.event_board_frame import EventBoardFrame
    from gui.group_frame import GroupFrame
    from gui.widget_control_frame import WidgetControlFrame

    rect = mv.graph_view.canvas_scene.create_widget_at(Icons.SHAPE_RECT, QPointF(100, 100))
    pm_c = mv.pm_view.canvas_scene.create_widget_at(Icons.PM_CONSTANT, QPointF(100, 100))
    graph = mv.graph_view.canvas_scene.create_widget_at(Icons.GAUGE_GRAPH, QPointF(220, 200))

    compact = [
        ("PropertyDialog", rect.create_property_dialog(parent=mv), False),
        ("PMConstantDialog", PMConstantDialog(pm_c, parent=mv), False),
        ("ProjectOptionsDialog", ProjectOptionsDialog(mv.document.settings, mv), False),
        ("SettingsDialog", SettingsDialog(mv), False),
        ("GraphenProperties", GraphenProperties(graph.curves[0], ["scale1"], mv), False),
        ("SkalenProperties", SkalenProperties(graph.scales[0], mv), False),
        ("HelpDialog", HelpDialog(mv), False),
        ("PMConsistencyDialog", PMConsistencyDialog(0, 2, 0, 0, mv), True),
        ("SnippetPickerDialog", SnippetPickerDialog(mv), False),
        ("PolygonZoomPickerDialog", PolygonZoomPickerDialog(mv), False),
        ("InputAssistanceDialog", InputAssistanceDialog(parent=mv), False),
        ("InspectorDialog", InspectorDialog(mv.graph_view.canvas_scene, mv), False),
    ]
    expandable = [
        ("EventBoardFrame", EventBoardFrame(mv.document, mv.graph_view.canvas_scene, parent=mv)),
        ("WidgetControlFrame", WidgetControlFrame(mv.graph_view.canvas_scene, mv)),
        ("GroupFrame", GroupFrame(mv.graph_view.canvas_scene, mv)),
        ("LiveValuesDialog", LiveValuesDialog(mv.pme_engine, mv)),
        ("ModelDataTableDialog", ModelDataTableDialog(None, parent=mv)),
        ("MeasleSetupDialog", MeasleSetupDialog(get_shared_measle_manager(), parent=mv, doc=mv.document)),
        ("DocumentViewerDialog", DocumentViewerDialog(mv)),
        ("VersionHistoryDialog", VersionHistoryDialog(mv)),
        ("CodeHistoryLogDialog", CodeHistoryLogDialog([], "", mv)),
    ]
    return compact, expandable


def test_all_dialogs_follow_two_unified_window_modes(qtbot):
    """Mọi hộp thoại đều gắn đúng khuôn compact hoặc expandable, có icon app và không còn kiểu Tool."""
    from gui.main_frame import MainFrame
    from gui.util.window_chrome import WINDOW_MODE_COMPACT, WINDOW_MODE_EXPANDABLE

    frame = MainFrame()
    frame._skip_close_prompt = True
    qtbot.addWidget(frame)
    frame.show()
    qtbot.wait(10)

    compact, expandable = _build_all_dialogs(frame.main_view)

    is_win32_gui = (sys.platform == "win32" and QApplication.platformName().lower() == "windows")

    for name, dlg, is_fixed in compact:
        qtbot.addWidget(dlg)
        dlg.show()
        qtbot.wait(5)
        assert dlg.property("_pakma_window_mode") == WINDOW_MODE_COMPACT, name
        assert bool(dlg.property("_pakma_window_fixed")) is is_fixed, name
        assert not dlg.windowIcon().isNull(), f"{name} thiếu icon ứng dụng"
        assert (dlg.windowFlags() & Qt.WindowType.Tool) != Qt.WindowType.Tool, f"{name} vẫn dùng WindowType.Tool"
        assert not bool(dlg.windowFlags() & Qt.WindowType.WindowMaximizeButtonHint), f"{name} không nên có MaximizeHint"
        assert not bool(dlg.windowFlags() & Qt.WindowType.WindowMinimizeButtonHint), f"{name} không nên có MinimizeHint"
        if is_win32_gui:
            w32 = _win32_flags(dlg)
            assert w32["tool"] is False, name
            assert w32["max"] is False, f"{name} vẫn hiện nút Phóng to trên Windows"
            assert w32["min"] is False, f"{name} vẫn hiện nút Thu nhỏ trên Windows"
            assert w32["thk"] is (not is_fixed), f"{name} sai trạng thái kéo giãn viền"
        dlg.close()

    for name, win in expandable:
        qtbot.addWidget(win)
        win.show()
        qtbot.wait(5)
        assert win.property("_pakma_window_mode") == WINDOW_MODE_EXPANDABLE, name
        assert not win.windowIcon().isNull(), f"{name} thiếu icon ứng dụng"
        assert (win.windowFlags() & Qt.WindowType.Tool) != Qt.WindowType.Tool, f"{name} vẫn dùng WindowType.Tool"
        assert bool(win.windowFlags() & Qt.WindowType.WindowMaximizeButtonHint), f"{name} thiếu MaximizeHint"
        assert bool(win.windowFlags() & Qt.WindowType.WindowMinimizeButtonHint), f"{name} thiếu MinimizeHint"
        if is_win32_gui:
            w32 = _win32_flags(win)
            assert w32["tool"] is False, name
            assert w32["max"] is True, f"{name} phải cho phép Phóng to toàn màn hình"
            assert w32["min"] is True, f"{name} phải có nút Thu nhỏ"
            assert w32["thk"] is True, f"{name} phải kéo giãn được"
        win.close()


def test_input_assistance_dialog_stays_non_modal_compact_child_of_property_dialog(qtbot):
    """InputAssistanceDialog mở từ PropertyDialog vẫn là non-modal, có icon và chèn được công thức."""
    from gui.main_view import MainView
    from gui.dlg.input_assistance_dialog import InputAssistanceDialog
    from util.constants import Icons
    from PyQt6.QtWidgets import QLineEdit

    mv = MainView()
    qtbot.addWidget(mv)
    rect = mv.graph_view.canvas_scene.create_widget_at(Icons.SHAPE_RECT, QPointF(100, 100))
    pd = rect.create_property_dialog(parent=mv)
    qtbot.addWidget(pd)

    target_edit = QLineEdit(pd)
    ia = InputAssistanceDialog(pd)
    qtbot.addWidget(ia)
    assert not ia.isModal()
    assert not ia.windowIcon().isNull()
    ia.set_target(target_edit)
    ia.edit_calc.setText("2+3")
    ia._on_insert_result()
    assert target_edit.text() == "5"
