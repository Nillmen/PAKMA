# -*- coding: utf-8 -*-
"""TC9-17 (0.9.1): Kiểm thử điểm neo (Anchor Location) và tính ổn định vị trí của TriangleWidget.

Kiểm tra:
1. Đổi điểm neo trong OrtSheet (3x3 self-anchor) không làm dịch chuyển tam giác trên Canvas,
   cập nhật chính xác số trong ô X, Y theo điểm neo mới.
2. Mở và đóng PropertyDialog (cả OK lẫn Cancel/Reject) không làm trôi tọa độ dù chỉ 0.001px.
3. Tam giác 3 đỉnh tự do (kéo vertex handles) bảo toàn 100% hình dạng và tọa độ các đỉnh sau khi lưu PropertyDialog.
4. TriangleSheet chỉ xóa `is_custom_triangle` khi người dùng thực sự click thay đổi hướng đỉnh.
5. Điểm neo trực nhật (top, bottom, left, right) và neo đỉnh (p0, p1, p2, apex) bám đúng vào hình học tam giác.
6. Khi live preview di chuyển widget trong lúc gõ nhưng người dùng bấm Cancel, vị trí ban đầu được khôi phục nguyên vẹn.
"""
import pytest
from PyQt6.QtCore import QPointF
from PyQt6.QtWidgets import QGraphicsScene

from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.triangle_sheet import TriangleSheet
from gui.widget.triangle_widget import TriangleWidget
from util.coord_convention import y_scene_to_user


def test_triangle_click_anchor_keeps_widget_stationary_and_updates_xy(qtbot):
    """Click đổi điểm neo khi X/Y là số tĩnh: tam giác ĐỨNG YÊN trên canvas,
    2 ô X/Y cập nhật sang đúng tọa độ của điểm neo mới (chuẩn Figma/CAD).

    Tam giác có 4 nút neo: apex (đỉnh trên) + center + p2 (đỉnh dưới-trái) + p1 (dưới-phải)."""
    from util.constants import POS_SOURCE_LOCATION

    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(200.0, 300.0)

    pd = tri.create_property_dialog()
    qtbot.addWidget(pd)
    ort = next(s for s in pd.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION)

    # Ban đầu anchor là center -> X=200, Y=-300 (Y-up)
    assert tri.pos() == QPointF(200.0, 300.0)
    assert float(ort.edit_x.text()) == pytest.approx(200.0)
    assert float(ort.edit_y.text()) == pytest.approx(-300.0)

    assert set(ort._anchor_buttons.keys()) == {"apex", "center", "p2", "p1"}

    # 'apex' (đỉnh trên) -> vật ĐỨNG YÊN; ô Y hiển thị đúng tọa độ đỉnh trên (cao hơn tâm -> Y-up lớn hơn -300).
    apex_scene = tri.mapToScene(tri.self_anchor_local_point("apex"))
    ort._anchor_buttons["apex"].click()
    assert tri.pos() == QPointF(200.0, 300.0)
    assert float(ort.edit_x.text()) == pytest.approx(apex_scene.x(), abs=1e-2)
    assert float(ort.edit_y.text()) == pytest.approx(y_scene_to_user(apex_scene.y()), abs=1e-2)

    # 'center' -> vẫn đứng yên, X/Y quay về (200, -300).
    ort._anchor_buttons["center"].click()
    assert tri.pos() == QPointF(200.0, 300.0)
    assert float(ort.edit_x.text()) == pytest.approx(200.0)
    assert float(ort.edit_y.text()) == pytest.approx(-300.0)

    # 'p1' (đỉnh dưới-phải) -> vật đứng yên, X/Y cập nhật đúng tọa độ đỉnh p1.
    p1_scene = tri.mapToScene(tri.self_anchor_local_point("p1"))
    ort._anchor_buttons["p1"].click()
    assert tri.pos() == QPointF(200.0, 300.0)
    assert float(ort.edit_x.text()) == pytest.approx(p1_scene.x(), abs=1e-2)
    assert float(ort.edit_y.text()) == pytest.approx(y_scene_to_user(p1_scene.y()), abs=1e-2)

    # Bấm OK rồi mở lại: không trôi dù chỉ 0.001px.
    pd.save_properties()
    tri.update_from_model()
    assert tri.pos().x() == pytest.approx(200.0, abs=1e-3)
    assert tri.pos().y() == pytest.approx(300.0, abs=1e-3)
    pd2 = tri.create_property_dialog()
    qtbot.addWidget(pd2)
    assert tri.pos().x() == pytest.approx(200.0, abs=1e-3)
    assert tri.pos().y() == pytest.approx(300.0, abs=1e-3)


def test_triangle_open_close_properties_stable_position(qtbot):
    """Mở và đóng Properties nhiều lần không làm trôi tọa độ tam giác."""
    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(150.0, 250.0)

    initial_pos = QPointF(tri.pos())

    # Mở và đóng OK 3 lần liên tiếp
    for _ in range(3):
        pd = tri.create_property_dialog()
        qtbot.addWidget(pd)
        assert tri.pos() == initial_pos
        pd.save_properties()
        tri.update_from_model()
        assert tri.pos() == initial_pos

    # Mở và bấm Cancel (reject) 3 lần liên tiếp
    for _ in range(3):
        pd = tri.create_property_dialog()
        qtbot.addWidget(pd)
        assert tri.pos() == initial_pos
        pd.reject()
        assert tri.pos() == initial_pos


def test_custom_triangle_keeps_vertices_after_properties_dialog(qtbot):
    """Kéo 3 đỉnh tam giác tự do rồi mở/lưu Properties không bị mất hình dạng và không bị dịch vị trí."""
    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(200.0, 300.0)

    # Kéo đỉnh 1 (dưới phải) sang phải
    tri.vertex_handle_moved(1, QPointF(65.0, 40.0))
    tri.vertex_handle_released(1)

    assert tri.model.get_bool("is_custom_triangle", False) is True
    pos_after_drag = QPointF(tri.pos())
    pts_after_drag = [QPointF(p) for p in tri.polygon()]

    # Mở Properties, lưu và đóng dialog
    pd = tri.create_property_dialog()
    qtbot.addWidget(pd)
    assert tri.pos() == pos_after_drag

    pd.save_properties()
    tri.update_from_model()

    assert tri.model.get_bool("is_custom_triangle", False) is True
    assert tri.pos() == pos_after_drag
    pts_after_save = [QPointF(p) for p in tri.polygon()]
    for p_save, p_drag in zip(pts_after_save, pts_after_drag):
        assert p_save.x() == pytest.approx(p_drag.x(), abs=1e-3)
        assert p_save.y() == pytest.approx(p_drag.y(), abs=1e-3)


def test_triangle_change_orientation_resets_custom(qtbot):
    """Khi người dùng thực sự click đổi hướng đỉnh trong TriangleSheet thì mới reset đỉnh tự do."""
    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(200.0, 300.0)

    # Đặt thành tam giác tự do
    tri.vertex_handle_moved(1, QPointF(65.0, 40.0))
    tri.vertex_handle_released(1)
    assert tri.model.get_bool("is_custom_triangle", False) is True

    pd = tri.create_property_dialog()
    qtbot.addWidget(pd)
    tri_sheet = next(s for s in pd.sheets if isinstance(s, TriangleSheet))

    # Click chọn hướng "down"
    tri_sheet.radios["down"].click()
    pd.save_properties()
    tri.update_from_model()

    assert tri.model.get_bool("is_custom_triangle", False) is False
    assert tri.model.get_string("orientation", "") == "down"
    assert tri.orientation() == "down"


def test_triangle_specific_anchor_tokens(qtbot):
    """Các điểm neo của tam giác (apex, p0, p1, p2, top, bottom, left, right) phản ánh đúng hình học."""
    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(200.0, 300.0)

    # 1. Hỗ trợ các token neo mới trong anchor_names
    names = tri.anchor_names()
    for token in ("p0", "p1", "p2", "apex", "top", "bottom", "left", "right"):
        assert token in names

    poly = tri.polygon()
    # 2. Neo p0, p1, p2 tương ứng với 3 đỉnh
    assert tri.get_anchor_scene_pos("p0") == tri.mapToScene(poly[0])
    assert tri.get_anchor_scene_pos("p1") == tri.mapToScene(poly[1])
    assert tri.get_anchor_scene_pos("p2") == tri.mapToScene(poly[2])

    # 3. Tam giác hướng UP:
    # apex và top là đỉnh nhọn p0
    assert tri.get_anchor_scene_pos("apex") == tri.mapToScene(poly[0])
    assert tri.get_anchor_scene_pos("top") == tri.mapToScene(poly[0])
    # bottom là trung điểm đáy giữa p1 và p2
    mid_bottom = QPointF((poly[1].x() + poly[2].x()) / 2.0, poly[1].y())
    assert tri.get_anchor_scene_pos("bottom") == tri.mapToScene(mid_bottom)
    # left là đỉnh đáy trái p2, right là đỉnh đáy phải p1
    assert tri.get_anchor_scene_pos("left") == tri.mapToScene(poly[2])
    assert tri.get_anchor_scene_pos("right") == tri.mapToScene(poly[1])


def test_triangle_dialog_cancel_restores_position_after_live_preview(qtbot):
    """Khi người dùng gõ số làm live preview dời widget nhưng bấm Cancel, vị trí ban đầu được khôi phục."""
    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(200.0, 300.0)
    initial_pos = QPointF(tri.pos())

    pd = tri.create_property_dialog()
    qtbot.addWidget(pd)
    ort = next(s for s in pd.sheets if isinstance(s, OrtSheet))
    from util.constants import POS_SOURCE_LOCATION
    ort.set_pos_source(POS_SOURCE_LOCATION)

    # Gõ số mới làm live preview dời tam giác tới X = 350
    ort.edit_x.setText("350")
    ort.edit_x._run_validation()
    assert tri.pos().x() == pytest.approx(350.0)

    # Bấm Cancel (reject) -> tam giác lập tức phục hồi về (200, 300)
    pd.reject()
    assert tri.pos() == initial_pos


def test_custom_and_rotated_triangle_non_center_anchor_no_shift_on_open_close(qtbot):
    """Tam giác tự do hoặc có góc xoay khi chọn neo khác center (top, bottomleft) đóng/mở Properties không bị lệch."""
    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(170.333333, 240.666667)

    # Kéo đỉnh 0 lệch sang trái để tạo custom triangle và đặt góc xoay 30 độ
    tri.vertex_handle_moved(0, QPointF(-25.0, -45.0))
    tri.vertex_handle_released(0)
    tri.set_angle_rad(0.5)
    pos_before = QPointF(tri.pos())

    # 1. Mở Properties, chọn neo 'top', lưu và đóng
    pd = tri.create_property_dialog()
    qtbot.addWidget(pd)
    pd.show()
    qtbot.wait(20)
    assert tri.pos().x() == pytest.approx(pos_before.x(), abs=1e-4)
    assert tri.pos().y() == pytest.approx(pos_before.y(), abs=1e-4)

    from util.constants import POS_SOURCE_LOCATION
    ort = next(s for s in pd.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION)
    apex_scene = tri.mapToScene(tri.self_anchor_local_point("apex"))
    ort._anchor_buttons["apex"].click()
    # 'apex' trên số tĩnh -> vật ĐỨNG YÊN; ô X/Y cập nhật đúng tọa độ đỉnh apex.
    assert tri.pos().x() == pytest.approx(pos_before.x(), abs=1e-4)
    assert tri.pos().y() == pytest.approx(pos_before.y(), abs=1e-4)
    assert float(ort.edit_x.text()) == pytest.approx(apex_scene.x(), abs=1e-2)
    assert float(ort.edit_y.text()) == pytest.approx(y_scene_to_user(apex_scene.y()), abs=1e-2)
    pd.save_properties()
    tri.update_from_model()

    # 2. Mở lại Properties (đang ở neo 'top') rồi đóng tiếp -> không dịch chuyển dù chỉ 0.0001px
    pos_saved = QPointF(tri.pos())
    pd2 = tri.create_property_dialog()
    qtbot.addWidget(pd2)
    pd2.show()
    qtbot.wait(20)
    assert tri.pos().x() == pytest.approx(pos_saved.x(), abs=1e-6)
    assert tri.pos().y() == pytest.approx(pos_saved.y(), abs=1e-6)
    pd2.save_properties()
    tri.update_from_model()
    assert tri.pos().x() == pytest.approx(pos_saved.x(), abs=1e-6)
    assert tri.pos().y() == pytest.approx(pos_saved.y(), abs=1e-6)


def test_triangle_vertex_and_apex_tokens_in_formula(qtbot):
    """Các token <tri1>.p0x, <tri1>.p0y, <tri1>.apexx, <tri1>.apexy hợp lệ và giải đúng tọa độ."""
    from gui.widget.rect_widget import RectWidget

    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(200.0, 300.0)

    rect = RectWidget("rect1")
    scene.addItem(rect)

    poly = tri.polygon()
    p0_scene = tri.mapToScene(poly[0])
    p1_scene = tri.mapToScene(poly[1])

    assert rect._eval_bound_term("<tri1>.p0x", {}, is_x=True) == pytest.approx(p0_scene.x())
    assert rect._eval_bound_term("<tri1>.p0y", {}, is_x=False) == pytest.approx(y_scene_to_user(p0_scene.y()))
    assert rect._eval_bound_term("<tri1>.apexx", {}, is_x=True) == pytest.approx(p0_scene.x())
    assert rect._eval_bound_term("<tri1>.apexy", {}, is_x=False) == pytest.approx(y_scene_to_user(p0_scene.y()))
    assert rect._eval_bound_term("<tri1>.p1x", {}, is_x=True) == pytest.approx(p1_scene.x())
