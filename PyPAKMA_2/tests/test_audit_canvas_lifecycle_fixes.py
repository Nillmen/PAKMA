# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy E2E cho các lỗi tương tác Canvas, Copy/Paste, đồng bộ Document và Undo/Redo."""
import pytest
from PyQt6 import sip
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtTest import QTest

from gui.action.clipboard_manager import ClipboardManager
from gui.control.polygon_drawing_strategy import PolygonDrawingStrategy
from gui.main_view import MainView
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.widget_panel import ANIMATION_WIDGET_MAP, PM_WIDGET_MAP
from util.app_settings import AppSettings
from util.constants import Icons


def _tool_by_class():
    return {cls.__name__: tid for tid, cls in {**ANIMATION_WIDGET_MAP, **PM_WIDGET_MAP}.items()}


def test_bug01_created_widgets_enter_design_mode_and_show_design_menus(qtbot):
    """Mọi widget mới tạo từ Palette đều nhận is_design_mode=True, kéo được và đủ menu thiết kế."""
    mv = MainView()
    qtbot.addWidget(mv)
    mv.resize(960, 680)
    mv.show()
    qtbot.wait(20)

    panel = mv.graph_view.canvas_scene
    view = mv.graph_view.canvas_view
    pm_panel = mv.pm_view.canvas_scene

    # Kiểm tra toàn bộ widget Animation & PM tạo qua create_widget_at
    for tid in ANIMATION_WIDGET_MAP:
        w = panel.create_widget_at(tid, QPointF(150, 150))
        assert w is not None
        assert w.is_design_mode is True, f"{w.__class__.__name__} missing is_design_mode=True"
        panel.removeItem(w)
    for tid in PM_WIDGET_MAP:
        w = pm_panel.create_widget_at(tid, QPointF(150, 150))
        assert w is not None
        assert w.is_design_mode is True, f"{w.__class__.__name__} missing is_design_mode=True"
        pm_panel.removeItem(w)

    by_cls = _tool_by_class()
    sb = panel.create_widget_at(by_cls["ScrollbarWidget"], QPointF(140, 140))
    tp = panel.create_widget_at(by_cls["TouchpadWidget"], QPointF(140, 280))
    btn = panel.create_widget_at(by_cls["ButtonWidget"], QPointF(340, 140))
    clk = panel.create_widget_at(by_cls["ClockWidget"], QPointF(460, 140))
    txt = panel.create_widget_at(by_cls["TextWidget"], QPointF(580, 140))
    qtbot.wait(10)

    # Kéo ScrollbarWidget và TouchpadWidget qua viewport() ngay sau khi tạo
    for w in (sb, tp):
        p0 = QPointF(w.pos())
        vp1 = view.mapFromScene(w.sceneBoundingRect().center())
        vp2 = view.mapFromScene(w.sceneBoundingRect().center() + QPointF(35, 20))
        QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, vp1)
        QTest.mouseMove(view.viewport(), vp2)
        QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, vp2)
        delta = w.pos() - p0
        assert abs(delta.x()) > 20.0 and abs(delta.y()) > 10.0, f"{w.__class__.__name__} did not move: {delta}"

    # Click ButtonWidget trong Design Mode không ghi giá trị runtime
    btn_before = getattr(btn, "value", 0)
    vp_btn = view.mapFromScene(btn.sceneBoundingRect().center())
    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, vp_btn)
    assert getattr(btn, "value", 0) == btn_before

    # Menu chuột phải của TextWidget / ClockWidget / PMConstantWidget có đầy đủ mục Design Mode
    txt_menu = txt.get_context_menu()
    txt_actions = [a.text().lower() for a in txt_menu.actions() if a.text()]
    assert any("event" in t or "sự kiện" in t or "ereignis" in t for t in txt_actions)
    assert any("fit" in t or "vừa" in t or "anpassen" in t for t in txt_actions)

    clk_menu = clk.get_context_menu()
    clk_actions = [a.text().lower() for a in clk_menu.actions() if a.text()]
    assert any("second" in t or "giây" in t or "sekund" in t for t in clk_actions)

    c1 = pm_panel.create_widget_at(by_cls["PMConstantWidget"], QPointF(120, 120))
    c2 = pm_panel.create_widget_at(by_cls["PMFunctionWidget"], QPointF(260, 120))
    pm_menu = c1.get_context_menu()
    pm_actions = [a.text().lower() for a in pm_menu.actions() if a.text()]
    assert any("link" in t or "liên kết" in t or "verknüpf" in t for t in pm_actions)
    assert c2 is not None


def test_bug02_pm_constant_and_function_drag_center_moves_block_and_alt_detaches_label(qtbot):
    """Kéo từ tâm PMConstant/PMFunction dời cả khối; giữ Alt + kéo mới tách riêng nhãn."""
    mv = MainView()
    qtbot.addWidget(mv)
    mv.resize(960, 680)
    mv.tabbed_pane.setCurrentWidget(mv.pm_view)
    mv.show()
    qtbot.wait(20)

    by_cls = _tool_by_class()
    pm_panel = mv.pm_view.canvas_scene
    pm_view = mv.pm_view.canvas_view

    c1 = pm_panel.create_widget_at(by_cls["PMConstantWidget"], QPointF(200, 200))
    f1 = pm_panel.create_widget_at(by_cls["PMFunctionWidget"], QPointF(340, 200))
    qtbot.wait(20)

    for block in (c1, f1):
        old_block_pos = QPointF(block.pos())
        old_lbl_pos = QPointF(block.label_item.pos())
        vp1 = pm_view.mapFromScene(block.sceneBoundingRect().center())
        vp2 = pm_view.mapFromScene(block.sceneBoundingRect().center() + QPointF(50, 30))
        QTest.mousePress(pm_view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, vp1)
        QTest.mouseMove(pm_view.viewport(), vp2)
        QTest.mouseRelease(pm_view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, vp2)
        qtbot.wait(10)
        assert (block.pos() - old_block_pos).manhattanLength() > 40.0, f"{block.__class__.__name__} did not move"
        assert (block.label_item.pos() - old_lbl_pos).manhattanLength() < 1.0

    # Giữ Alt + kéo nhãn của PMConstantWidget -> tách nhãn khỏi tâm trong khi khối đứng yên
    block_pos_before = QPointF(c1.pos())
    lbl_pos_before = QPointF(c1.label_item.pos())
    vp1 = pm_view.mapFromScene(c1.sceneBoundingRect().center())
    vp2 = pm_view.mapFromScene(c1.sceneBoundingRect().center() + QPointF(0, 36))
    QTest.mousePress(pm_view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.AltModifier, vp1)
    QTest.mouseMove(pm_view.viewport(), vp2)
    QTest.mouseRelease(pm_view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.AltModifier, vp2)
    qtbot.wait(10)
    assert (c1.pos() - block_pos_before).manhattanLength() < 1.0
    assert (c1.label_item.pos() - lbl_pos_before).manhattanLength() > 20.0


def test_bug03_polygon_drawing_clicking_over_existing_widget_keeps_drawing(qtbot):
    """Đang vẽ đa giác (poly.gif), click đỉnh đè lên RectWidget không được hủy công cụ vẽ."""
    mv = MainView()
    qtbot.addWidget(mv)
    mv.resize(960, 680)
    mv.show()
    qtbot.wait(20)

    by_cls = _tool_by_class()
    panel = mv.graph_view.canvas_scene
    view = mv.graph_view.canvas_view

    panel.create_widget_at(by_cls["RectWidget"], QPointF(300, 300))
    panel.set_tool(Icons.SHAPE_POLYGON)
    qtbot.wait(10)

    p1 = view.mapFromScene(QPointF(120, 300))
    p2 = view.mapFromScene(QPointF(300, 300))  # đè lên RectWidget
    p3 = view.mapFromScene(QPointF(210, 180))

    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p1)
    assert panel.mouse_control.state == panel.mouse_control.STATE_POLYGON_DRAWING

    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p2)
    assert panel.mouse_control.state == panel.mouse_control.STATE_POLYGON_DRAWING
    assert panel.mouse_control.polygon_strategy is not None
    assert len(panel.mouse_control.polygon_strategy.points) == 2

    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p3)
    panel.mouse_control.polygon_strategy.finish_drawing(is_closed=True)
    polys = [w for w in panel.items() if isinstance(w, PolygonWidget)]
    assert len(polys) == 1


def test_bug04_polygon_vertex_edit_shape_contains_all_vertices(qtbot):
    """Trong _vertex_edit_mode, PolygonWidget.shape() không còn lỗ rỗng XOR tại các đỉnh."""
    for closed in (True, False):
        poly = PolygonWidget(f"poly_hole_{closed}", width=120.0, height=90.0)
        poly.model.put("is_closed", 1 if closed else 0)
        poly.update_from_model()
        poly._vertex_edit_mode = True
        sh = poly.shape()
        assert sh.fillRule() == Qt.FillRule.WindingFill
        for i, pt in enumerate(poly.get_points()):
            assert sh.contains(pt) is True, f"Hole at vertex {i} (closed={closed})"


def test_bug05_polygon_finish_drawing_sets_doc_design_mode_and_keeps_pos(qtbot):
    """PolygonDrawingStrategy.finish_drawing gắn doc, is_design_mode và giữ vị trí ổn định sau update_from_model."""
    mv = MainView()
    qtbot.addWidget(mv)
    panel = mv.graph_view.canvas_scene

    strat = PolygonDrawingStrategy(panel, QPointF(100, 100))
    strat.points = [QPointF(100, 100), QPointF(200, 100), QPointF(200, 200)]
    strat.finish_drawing(is_closed=True)

    pw = next(w for w in panel.items() if isinstance(w, PolygonWidget))
    pos_before = QPointF(pw.pos())
    assert pw.doc is panel.document
    assert pw.model.doc is panel.document
    assert pw.is_design_mode is True

    pw.update_from_model()
    assert pw.pos().x() == pytest.approx(pos_before.x(), abs=1e-3)
    assert pw.pos().y() == pytest.approx(pos_before.y(), abs=1e-3)


def test_bug07_clipboard_copy_paste_preserves_offset_doc_and_design_mode(qtbot):
    """Copy/Paste bảo toàn vị trí dịch (dx, dy) không nhảy w/2, h/2 và gắn đủ doc + is_design_mode."""
    mv = MainView()
    qtbot.addWidget(mv)
    by_cls = _tool_by_class()
    panel = mv.graph_view.canvas_scene
    pm_panel = mv.pm_view.canvas_scene

    # 1. RectWidget (đã đổi kích thước khác mặc định)
    rect = panel.create_widget_at(by_cls["RectWidget"], QPointF(200, 200))
    rect.setRect(QRectF(-70.0, -40.0, 140.0, 80.0), update_pivot=True)
    rect.sync_model_position_from_geometry()
    cb = ClipboardManager()
    cb.copy_widgets([rect])
    cmd = cb.paste_widgets(panel, offset=QPointF(20.0, 20.0))
    pasted = cmd.widgets[0]
    assert pasted.pos().x() == pytest.approx(220.0, abs=1e-3)
    assert pasted.pos().y() == pytest.approx(220.0, abs=1e-3)
    assert pasted.doc is panel.document
    assert pasted.model.doc is panel.document
    assert pasted.is_design_mode is True
    assert not pasted.model.contains("Pos")
    pasted.update_from_model()
    assert pasted.pos().x() == pytest.approx(220.0, abs=1e-3)
    assert pasted.pos().y() == pytest.approx(220.0, abs=1e-3)

    # 2. ArrowWidget (widget 2 điểm mút)
    arrow = panel.create_widget_at(by_cls["ArrowWidget"], QPointF(300, 180))
    orig_from = arrow.mapToScene(arrow.p_from)
    orig_to = arrow.mapToScene(arrow.p_to)
    cb2 = ClipboardManager()
    cb2.copy_widgets([arrow])
    cmd2 = cb2.paste_widgets(panel, offset=QPointF(25.0, 15.0))
    p_arrow = cmd2.widgets[0]
    new_from = p_arrow.mapToScene(p_arrow.p_from)
    new_to = p_arrow.mapToScene(p_arrow.p_to)
    assert new_from.x() == pytest.approx(orig_from.x() + 25.0, abs=1e-3)
    assert new_from.y() == pytest.approx(orig_from.y() + 15.0, abs=1e-3)
    assert new_to.x() == pytest.approx(orig_to.x() + 25.0, abs=1e-3)
    assert new_to.y() == pytest.approx(orig_to.y() + 15.0, abs=1e-3)
    assert p_arrow.is_design_mode is True

    # 3. PMConstantWidget trên Tab Model
    c1 = pm_panel.create_widget_at(by_cls["PMConstantWidget"], QPointF(160, 160))
    cb3 = ClipboardManager()
    cb3.copy_widgets([c1])
    cmd3 = cb3.paste_widgets(pm_panel, offset=QPointF(20.0, 20.0))
    p_pm = cmd3.widgets[0]
    assert p_pm.pos().x() == pytest.approx(180.0, abs=1e-3)
    assert p_pm.pos().y() == pytest.approx(180.0, abs=1e-3)
    assert p_pm.doc is mv.document
    assert p_pm.is_design_mode is True


def test_bug08_sync_document_from_views_clears_when_views_emptied(qtbot):
    """Xóa hết đối tượng trên cả hai tab rồi sync_document_from_views phải xóa sạch trong Document."""
    mv = MainView()
    qtbot.addWidget(mv)
    by_cls = _tool_by_class()
    panel = mv.graph_view.canvas_scene
    pm_panel = mv.pm_view.canvas_scene

    panel.create_widget_at(by_cls["RectWidget"], QPointF(120, 120))
    pm_panel.create_widget_at(by_cls["PMConstantWidget"], QPointF(120, 120))
    mv.sync_document_from_views()
    assert len(mv.document.animation_elements) == 1
    assert len(mv.document.model.widgets) == 1

    panel.delete_all()
    pm_panel.delete_all()
    mv.sync_document_from_views()
    assert mv.document.animation_elements == []
    assert mv.document.model.widgets == {}
    assert mv.document.connections_data == []


def test_bug09_new_project_clears_undo_resets_tool_cleans_name_tags_and_binds_pm_doc(qtbot):
    """new_project() dọn Undo stack, trả tool về POINTER, xóa sạch _name_tags; MainView init gắn pm_view.doc."""
    mv = MainView()
    qtbot.addWidget(mv)

    # init_ui đã gắn document cho pm_view ngay từ đầu
    assert mv.pm_view.doc is mv.document
    assert mv.pm_view.canvas_scene.document is mv.document

    by_cls = _tool_by_class()
    panel = mv.graph_view.canvas_scene
    pm_panel = mv.pm_view.canvas_scene

    panel.set_tool(by_cls["RectWidget"])
    panel.create_widget_at(by_cls["RectWidget"], QPointF(80, 80))
    panel._show_names = True
    panel.sync_name_tags()
    pm_panel.create_widget_at(by_cls["PMConstantWidget"], QPointF(80, 80))

    assert len(panel.command_processor.undo_stack) >= 1
    assert len(pm_panel.command_processor.undo_stack) >= 1
    assert len(panel._name_tags) == 1

    mv.new_project()
    assert panel.command_processor.undo_stack == []
    assert panel.command_processor.redo_stack == []
    assert pm_panel.command_processor.undo_stack == []
    assert panel.current_tool == Icons.POINTER
    assert pm_panel.current_tool == Icons.POINTER
    assert panel._name_tags == {}


def test_bug10_triangle_vertex_drag_pushes_undo_and_supports_redo(qtbot):
    """Kéo đỉnh TriangleVertexHandle đẩy lệnh Undo/Redo khôi phục đúng hình học tam giác."""
    mv = MainView()
    qtbot.addWidget(mv)
    by_cls = _tool_by_class()
    panel = mv.graph_view.canvas_scene

    tri = panel.create_widget_at(by_cls["TriangleWidget"], QPointF(220, 200))
    init_pts = [tri.mapToScene(p) for p in tri.polygon()]
    init_pos = QPointF(tri.pos())
    undo_before = len(panel.command_processor.undo_stack)

    # Kéo đỉnh 0 lệch (40, -15)
    tri._begin_vertex_drag()
    tri.vertex_handle_moved(0, tri.polygon()[0] + QPointF(40.0, -15.0))
    tri.vertex_handle_released(0)

    assert len(panel.command_processor.undo_stack) == undo_before + 1
    moved_p0 = tri.mapToScene(tri.polygon()[0])
    assert moved_p0.x() == pytest.approx(init_pts[0].x() + 40.0, abs=1e-2)
    assert moved_p0.y() == pytest.approx(init_pts[0].y() - 15.0, abs=1e-2)

    # Undo -> khôi phục nguyên 3 đỉnh và tâm ban đầu
    assert panel.command_processor.undo() is True
    assert tri.pos().x() == pytest.approx(init_pos.x(), abs=1e-2)
    assert tri.pos().y() == pytest.approx(init_pos.y(), abs=1e-2)
    for got, exp in zip([tri.mapToScene(p) for p in tri.polygon()], init_pts):
        assert got.x() == pytest.approx(exp.x(), abs=1e-2)
        assert got.y() == pytest.approx(exp.y(), abs=1e-2)

    # Redo -> áp lại vị trí đỉnh đã kéo
    assert panel.command_processor.redo() is True
    redone_p0 = tri.mapToScene(tri.polygon()[0])
    assert redone_p0.x() == pytest.approx(moved_p0.x(), abs=1e-2)
    assert redone_p0.y() == pytest.approx(moved_p0.y(), abs=1e-2)


def test_bug11_app_settings_recovers_if_qsettings_deleted(qtbot):
    """AppSettings.store tự khởi tạo lại QSettings nếu C++ object trước đó bị Qt hủy."""
    s = AppSettings()
    st = s.store
    sip.delete(st)
    assert sip.isdeleted(st)
    # Truy cập lại không được ném RuntimeError
    _ = s.get("ui_font_size", 9)
    assert not sip.isdeleted(s.store)


def test_bug12_settings_live_binding_tooltip_not_stale(qtbot):
    """Tooltip của Live point binding không còn ghi lỗi thời 'currently for rectangles'."""
    from gui.dlg.settings_dialog import SettingsDialog

    dlg = SettingsDialog()
    qtbot.addWidget(dlg)
    tip = dlg.chk_point_binding_live.toolTip().lower()
    assert "currently for rectangles" not in tip
    assert "hiện cho hình chữ nhật" not in tip
    assert "derzeit für rechtecke" not in tip
