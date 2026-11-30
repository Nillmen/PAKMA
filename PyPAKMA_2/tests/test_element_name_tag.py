# -*- coding: utf-8 -*-
"""Kiểm thử lớp phủ tên phần tử (Show element names - ElementNameTagItem):
1. Không để lại vết hằn (0 ghost pixels) trên WidgetView khi kéo vật hoặc kéo nhãn.
2. Kéo thả tự do vị trí nhãn tên, giữ nguyên độ lệch tương đối khi kéo vật chủ,
   nhấp đúp để đưa nhãn về vị trí mặc định.
3. Vẽ đường gạch nét đứt ánh vào đối tượng khi ấn chuột, di chuột hoặc kéo nhãn ra xa;
   boundingRect() luôn bao trọn cả hộp nhãn lẫn đường gạch nối.
4. Dọn sạch nhãn khi tắt show_names, xóa vật hoặc đổi tên vật.
"""
import pytest
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent, QGraphicsView

from gui.widget.element_name_tag import ElementNameTagItem
from gui.widget.rect_widget import RectWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.widget_panel import WidgetPanel
from gui.widget.widget_view import WidgetView


def _count_non_bg_pixels(img: QImage, rect: QRectF, bg: QColor) -> int:
    x0 = max(0, int(rect.left()))
    y0 = max(0, int(rect.top()))
    x1 = min(img.width(), int(rect.right()))
    y1 = min(img.height(), int(rect.bottom()))
    br, bg_g, bb = bg.red(), bg.green(), bg.blue()
    count = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = img.pixelColor(x, y)
            if abs(c.red() - br) + abs(c.green() - bg_g) + abs(c.blue() - bb) > 15:
                count += 1
    return count


def test_show_names_creates_draggable_tags_and_cleans_up(qtbot):
    """Bật show_names tạo ElementNameTagItem; tắt hoặc xóa vật tự dọn sạch nhãn."""
    panel = WidgetPanel()
    r1 = RectWidget("box1")
    sp1 = SpringWidget("spring1")
    panel.addItem(r1)
    panel.addItem(sp1)
    r1.setPos(100.0, 100.0)
    sp1.set_endpoints(QPointF(220.0, 120.0), QPointF(340.0, 180.0))

    assert panel._name_tags == {}
    panel.show_names = True
    assert set(panel._name_tags.keys()) == {r1, sp1}
    tag_r = panel._name_tags[r1]
    assert isinstance(tag_r, ElementNameTagItem)
    assert tag_r._is_modifier is True
    assert tag_r._text == "box1"

    # Đổi tên -> nhãn cập nhật ngay
    r1.model.name = "khoi_hop_1"
    r1.update_from_model()
    assert tag_r._text == "khoi_hop_1"

    # Xóa vật -> nhãn bị gỡ khỏi scene
    panel.removeItem(sp1)
    assert sp1 not in panel._name_tags

    # Tắt show_names -> gỡ toàn bộ nhãn
    panel.show_names = False
    assert panel._name_tags == {}
    assert not any(isinstance(it, ElementNameTagItem) for it in panel.items())


def test_name_tag_drag_preserves_offset_and_double_click_resets(qtbot):
    """Kéo nhãn giữ độ lệch tương đối theo vật chủ; nhấp đúp trả về vị trí mặc định."""
    panel = WidgetPanel()
    r1 = RectWidget("rectA")
    panel.addItem(r1)
    r1.setPos(150.0, 150.0)
    panel.show_names = True

    tag = panel._name_tags[r1]
    default_pos = QPointF(tag.pos())
    assert tag.is_moved() is False

    # Kéo nhãn lệch sang phải +80, lên trên -40
    tag.setPos(default_pos + QPointF(80.0, -40.0))
    assert tag.is_moved() is True
    assert tag.should_draw_leader() is True
    saved_offset = QPointF(tag._offset)

    # Kéo vật chủ sang (300, 260) -> nhãn tự trượt theo giữ nguyên offset
    r1.setPos(300.0, 260.0)
    expected_pos = tag.owner_anchor_scene() + saved_offset
    assert tag.pos().x() == pytest.approx(expected_pos.x(), abs=1e-4)
    assert tag.pos().y() == pytest.approx(expected_pos.y(), abs=1e-4)

    # Nhấp đúp -> trả nhãn về mặc định phía trên vật
    tag.reset_position()
    assert tag.is_moved() is False
    assert tag.should_draw_leader() is False


def test_name_tag_press_activates_leader_line_and_bounding_rect_covers_anchor(qtbot):
    """Ấn chuột thật lên nhãn trên WidgetView bật đường gạch nối ánh vào vật chủ; boundingRect bao trọn cả neo."""
    panel = WidgetPanel(width=600, height=400)
    view = WidgetView(panel)
    view.resize(600, 400)
    view.setSceneRect(0, 0, 600, 400)
    qtbot.addWidget(view)
    view.show()
    qtbot.wait(20)

    sp = SpringWidget("spring1")
    panel.addItem(sp)
    sp.set_endpoints(QPointF(140.0, 140.0), QPointF(280.0, 200.0))
    panel.show_names = True
    qtbot.wait(20)

    tag = panel._name_tags[sp]
    assert tag.should_draw_leader() is False

    # Ấn chuột trái thật ngay tại tâm hộp nhãn trên WidgetView
    vp_pt = view.mapFromScene(tag.scenePos())
    qtbot.mousePress(view.viewport(), Qt.MouseButton.LeftButton, pos=vp_pt)
    qtbot.wait(10)
    assert tag._pressed is True
    assert tag.should_draw_leader() is True
    # Không được kích hoạt kéo thân widget hay hộp chọn marquee
    assert panel.mouse_control.widget_design_control.is_dragging is False

    # boundingRect() phải bao trọn cả hộp nhãn lẫn điểm neo của vật chủ
    br_scene = tag.mapRectToScene(tag.boundingRect())
    anchor = tag.owner_anchor_scene()
    assert br_scene.contains(anchor)

    qtbot.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, pos=vp_pt)
    qtbot.wait(10)
    assert tag._pressed is False


def test_name_tag_zero_ghosting_on_widget_view_drag(qtbot):
    """Di chuyển vật và kéo nhãn trên WidgetView (MinimalViewportUpdate) không để lại 1 pixel vết hằn nào."""
    panel = WidgetPanel(width=600, height=400)
    panel.show_grid = False
    view = WidgetView(panel)
    view.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.MinimalViewportUpdate)
    view.resize(600, 400)
    view.setSceneRect(0, 0, 600, 400)
    qtbot.addWidget(view)
    view.show()
    qtbot.wait(30)

    r1 = RectWidget("rect_no_ghost")
    panel.addItem(r1)
    r1.setPos(120.0, 140.0)
    panel.show_names = True
    qtbot.wait(30)

    tag = panel._name_tags[r1]
    old_tag_scene_rect = tag.mapRectToScene(tag.boundingRect()).adjusted(-4, -4, 4, 4)

    # Kéo nhãn ra xa (tạo leader line) rồi kéo vật sang vị trí hoàn toàn mới
    tag.setPos(tag.pos() + QPointF(90.0, -50.0))
    qtbot.wait(20)
    old_moved_rect = tag.mapRectToScene(tag.boundingRect()).adjusted(-4, -4, 4, 4)

    r1.setPos(440.0, 300.0)
    qtbot.wait(30)

    shot = view.viewport().grab().toImage()
    bg = shot.pixelColor(5, 5)
    # Chuyển 2 vùng cũ sang tọa độ viewport và xác nhận 0 pixel tàn dư
    for old_sr in (old_tag_scene_rect, old_moved_rect):
        vp_poly = view.mapFromScene(old_sr)
        vp_rect = QRectF(vp_poly.boundingRect())
        ghost_px = _count_non_bg_pixels(shot, vp_rect, bg)
        assert ghost_px == 0, f"Phát hiện {ghost_px} pixel vết hằn nhãn tên tại {vp_rect}"


def test_name_tag_drag_does_not_move_other_selected_widgets_or_trigger_marquee(qtbot):
    """Kéo nhãn tên chỉ di chuyển riêng nhãn đó: KHÔNG kéo lây vật đang chọn và KHÔNG bật Marquee khi không giữ Shift."""
    from PyQt6.QtCore import QPoint
    from PyQt6.QtTest import QTest

    panel = WidgetPanel(width=700, height=500)
    view = WidgetView(panel)
    view.resize(700, 500)
    view.setSceneRect(0, 0, 700, 500)
    qtbot.addWidget(view)
    view.show()
    qtbot.wait(20)

    r1 = RectWidget("rect1")
    r2 = RectWidget("rect2")
    r1.setPos(120.0, 140.0)
    r2.setPos(300.0, 140.0)
    panel.addItem(r1)
    panel.addItem(r2)
    panel.show_names = True
    qtbot.wait(20)

    # Chọn r1, sau đó kéo nhãn tên của r2 sang phải +50, xuống +25
    r1.setSelected(True)
    t2 = panel._name_tags[r2]
    orig_r1 = QPointF(r1.pos())
    orig_r2 = QPointF(r2.pos())
    orig_t2 = QPointF(t2.pos())

    p_start = view.mapFromScene(t2.scenePos())
    p_end = p_start + QPoint(50, 25)
    QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p_start)
    QTest.mouseMove(view.viewport(), p_end)
    QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p_end)
    qtbot.wait(20)

    # Nhãn t2 di chuyển đúng, còn r1 và r2 ĐỨNG YÊN tuyệt đối (không kéo lây r1!)
    assert (t2.pos() - orig_t2).manhattanLength() > 40.0
    assert r1.pos() == orig_r1, f"r1 bị kéo lây theo nhãn tên t2: {orig_r1} -> {r1.pos()}"
    assert r2.pos() == orig_r2
    assert panel.selectedItems() == [r1]
    assert panel.mouse_control.state != panel.mouse_control.STATE_MARQUEE

    # Nhấp/kéo sát mép nhãn tên khi KHÔNG giữ Shift không bao giờ bật Marquee chọn nhiều
    edge_scene = t2.scenePos() + QPointF(t2._pill_rect.right() + 0.5, 0.0)
    p_edge = view.mapFromScene(edge_scene)
    p_drag = p_edge + QPoint(-220, 80)
    QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p_edge)
    QTest.mouseMove(view.viewport(), p_drag)
    assert panel.mouse_control.state != panel.mouse_control.STATE_MARQUEE
    QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p_drag)
    qtbot.wait(10)
    assert len(panel.selectedItems()) <= 1

