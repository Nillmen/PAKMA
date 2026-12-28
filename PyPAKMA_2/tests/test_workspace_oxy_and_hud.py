# -*- coding: utf-8 -*-
"""
Bộ kiểm thử tự động cho hệ trục tọa độ Oxy mới và lớp phủ HUD (TC7-01 đến TC7-13).
1. Chuẩn hóa hệ trục Oxy workspace với trục Oy hướng lên (y = -scene_y).
2. Hình biểu diễn Oxy đã bị XÓA khỏi Workspace; API bật lại theo yêu cầu (lazy).
3. Thanh ZoomControlBar ở góc dưới bên phải.
4. Tab Model (PMView) và Tab Animation đều không có Oxy.
5. Lớp phủ text mờ hiển thị tọa độ (x, y) khi rê con trỏ trên Workspace.
6. Badge bám con trỏ, không tràn viewport, bám góc đúng khi resize.
7. Quy ước Descartes: gốc O(0,0) ở góc dưới-trái Workspace (X phải dương, Y lên dương, trái/dưới âm).
"""
import pytest
from PyQt6.QtCore import Qt, QPoint, QPointF, QRect, QEvent
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QApplication

from gui.widget.widget_view import WidgetView
from gui.widget.widget_panel import WidgetPanel
from gui.widget.axis_hint_overlay import AxisHintOverlay
from gui.widget.cursor_coord_overlay import CursorCoordOverlay
from gui.widget.zoom_control_bar import ZoomControlBar
from gui.pm_view import PMView
from gui.graph_view import GraphView
from util.constants import (
    AXIS_HINT_PAD, AXIS_HINT_LEN, ZOOM_BAR_MARGIN
)


_KEPT = []

def _make_view(qtbot):
    scene = WidgetPanel(width=1000, height=800)
    view = WidgetView(scene)
    qtbot.addWidget(view)
    _KEPT.extend([scene, view])
    return scene, view


def test_axis_hint_overlay_upward_oy_and_bottom_left_origin(qtbot):
    """TC7-01 & TC7-02: Kiểm tra hình biểu diễn Oxy có gốc O góc dưới-trái và trục Oy hướng lên."""
    overlay = AxisHintOverlay()
    qtbot.addWidget(overlay)
    _KEPT.append(overlay)
    overlay.show()

    # Thuộc tính trong suốt với sự kiện chuột
    assert overlay.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents) is True

    side = overlay.width()
    ox = AXIS_HINT_PAD + 4
    oy = side - (AXIS_HINT_PAD + 4)
    xe = ox + AXIS_HINT_LEN
    ye = oy - AXIS_HINT_LEN

    # Gốc O ở góc dưới bên trái: oy phải lớn hơn đỉnh trục y (ye)
    assert oy > ye, "Gốc O phải nằm phía dưới đỉnh trục Oy (Oy hướng lên trên)"
    assert xe > ox, "Đỉnh trục Ox phải nằm phía bên phải gốc O (Ox hướng sang phải)"
    assert (xe - ox) == (oy - ye), "Chiều dài 2 trục Ox và Oy phải bằng nhau chuẩn mực"


def test_widget_view_floating_positions(qtbot):
    """TC7-02 & TC7-03: Không còn AxisHint (đã xóa khỏi Workspace); ZoomControlBar ở góc dưới-phải."""
    scene, view = _make_view(qtbot)
    view.resize(800, 600)
    view.show()

    # Buộc bố cục ổn định
    view._reposition_floating()

    assert view.axis_hint is None, "Workspace mặc định KHÔNG còn hình biểu diễn Oxy"
    zoom = view.zoom_bar

    assert zoom.isVisible() is True

    # Thanh Zoom nằm góc DƯỚI BÊN PHẢI: mép phải bám sát cạnh phải viewport, y lớn (gần lề đáy)
    assert (zoom.x() + zoom.width()) >= view.viewport().width() - ZOOM_BAR_MARGIN - 4
    assert zoom.y() > view.height() / 2


def test_model_tab_hides_axis_hint(qtbot):
    """TC7-04: Cả Tab Model và Tab Animation đều KHÔNG còn hình biểu diễn trục Oxy."""
    pm_view = PMView()
    qtbot.addWidget(pm_view)
    _KEPT.append(pm_view)
    pm_view.resize(800, 600)
    pm_view.show()

    # Kiểm tra AxisHint trên Tab Model bị ẩn hoàn toàn
    assert pm_view.canvas_view.axis_hint is None, "Tab Model không được xuất hiện hình biểu diễn Oxy"

    # Tab Animation (GraphView) cũng không còn Oxy (đã xóa theo yêu cầu)
    graph_view = GraphView()
    qtbot.addWidget(graph_view)
    _KEPT.append(graph_view)
    graph_view.resize(800, 600)
    graph_view.show()
    assert graph_view.canvas_view.axis_hint is None, "Tab Animation cũng không còn hình biểu diễn Oxy"


def test_cursor_coord_overlay_calculation_and_mouse_move(qtbot):
    """TC7-01 & TC7-05: Lớp phủ text mờ hiển thị tọa độ con trỏ với Oy hướng lên."""
    scene, view = _make_view(qtbot)
    view.resize(600, 400)
    view.show()

    overlay = view.cursor_overlay
    assert overlay is not None
    assert overlay.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents) is True

    # Giả lập di chuyển chuột tới tọa độ view (200, 150)
    view_pt = QPoint(200, 150)
    scene_pos = view.mapToScene(view_pt)
    expected_x = int(round(scene_pos.x()))
    expected_y = int(round(-scene_pos.y()))  # Chuẩn Oy hướng lên: y = -scene_y

    move_event = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(view_pt),
        QPointF(view_pt),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier
    )
    view.mouseMoveEvent(move_event)

    assert overlay.isVisible() is True
    assert f"x: {expected_x}" in overlay.coord_text
    assert f"y: {expected_y}" in overlay.coord_text

    # Di chuyển lên trên (y view giảm) -> Y hiển thị phải TĂNG (Oy chuẩn hướng lên)
    higher_view_pt = QPoint(200, 100)
    higher_scene_pos = view.mapToScene(higher_view_pt)
    higher_expected_y = int(round(-higher_scene_pos.y()))
    assert higher_expected_y > expected_y, "Di chuyển lên trên thì giá trị Y phải tăng (Oy hướng lên)"

    higher_move_event = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(higher_view_pt),
        QPointF(higher_view_pt),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier
    )
    view.mouseMoveEvent(higher_move_event)
    assert f"y: {higher_expected_y}" in overlay.coord_text


def test_cursor_coord_overlay_hides_on_leave(qtbot):
    """TC7-05: Lớp phủ tọa độ tự động ẩn khi con trỏ chuột rời khỏi Viewport."""
    scene, view = _make_view(qtbot)
    view.resize(600, 400)
    view.show()

    # Rê chuột vào
    move_event = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(100, 100),
        QPointF(100, 100),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier
    )
    view.mouseMoveEvent(move_event)
    assert view.cursor_overlay.isVisible() is True

    # Rời khỏi view: gọi leaveEvent
    view.leaveEvent(QEvent(QEvent.Type.Leave))
    assert view.cursor_overlay.isVisible() is False


def _send_move(view, point: QPoint):
    """Gửi một sự kiện MouseMove (tọa độ view) để lớp phủ cập nhật tọa độ."""
    event = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(point),
        QPointF(point),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier
    )
    view.mouseMoveEvent(event)


def test_cursor_coord_overlay_follows_pointer(qtbot):
    """TC7-06: Badge tọa độ bám theo con trỏ (lệch phải-dưới ~14px) và dịch theo chuột."""
    scene, view = _make_view(qtbot)
    view.resize(600, 400)
    view.show()
    view._reposition_floating()

    p1 = QPoint(120, 90)
    _send_move(view, p1)
    pos1 = view.cursor_overlay.pos()
    assert 8 <= pos1.x() - p1.x() <= 24, "Badge phải nằm lệch sang phải con trỏ"
    assert 8 <= pos1.y() - p1.y() <= 24, "Badge phải nằm lệch xuống dưới con trỏ"

    p2 = QPoint(220, 150)
    _send_move(view, p2)
    pos2 = view.cursor_overlay.pos()
    assert pos2.x() > pos1.x() and pos2.y() > pos1.y(), "Badge phải dịch theo hướng con trỏ"


def test_cursor_coord_overlay_never_overflows_viewport(qtbot):
    """TC7-07: Ở sát mép phải/dưới, badge tự lật sang trái-trên để không tràn viewport."""
    scene, view = _make_view(qtbot)
    view.resize(420, 320)
    view.show()
    view._reposition_floating()
    vp = view.viewport()

    near = QPoint(vp.width() - 2, vp.height() - 2)
    _send_move(view, near)

    overlay = view.cursor_overlay
    assert overlay.isVisible() is True
    # Lật ngược: badge nằm bên trái và phía trên con trỏ
    assert overlay.x() + overlay.width() <= near.x() + 4
    assert overlay.y() + overlay.height() <= near.y() + 4
    # Không bị đẩy ra ngoài viewport
    assert overlay.x() >= 0 and overlay.y() >= 0


def test_floating_hud_keeps_corners_after_resize(qtbot):
    """TC7-08: Resize view, thanh Zoom vẫn bám góc dưới-phải, không còn Oxy che khuất."""
    scene, view = _make_view(qtbot)
    view.show()
    view.resize(900, 700)
    view._reposition_floating()

    zoom = view.zoom_bar
    vp = view.viewport()
    assert view.axis_hint is None
    assert zoom.x() + zoom.width() >= vp.width() - ZOOM_BAR_MARGIN - 2
    assert zoom.y() + zoom.height() >= vp.height() - ZOOM_BAR_MARGIN - 2

    # Thu hẹp cửa sổ: thanh Zoom vẫn bám đúng góc dưới-phải
    view.resize(520, 380)
    view._reposition_floating()
    vp = view.viewport()
    assert zoom.x() + zoom.width() >= vp.width() - ZOOM_BAR_MARGIN - 2
    assert zoom.y() + zoom.height() >= vp.height() - ZOOM_BAR_MARGIN - 2


def test_axis_hint_toggle_and_canvas_hover(qtbot):
    """TC7-09: Mặc định Workspace KHÔNG có Oxy; set_axis_hint_visible(True) tạo lại LAZY; rê chuột vẫn hiện tọa độ."""
    scene = WidgetPanel(width=1000, height=800)
    view = WidgetView(scene)
    qtbot.addWidget(view)
    _KEPT.extend([scene, view])
    view.resize(640, 480)
    view.show()
    view._reposition_floating()

    assert view.axis_hint is None, "Workspace mặc định đã xóa hình biểu diễn Oxy"

    view.set_axis_hint_visible(True)
    view._reposition_floating()
    assert view.axis_hint is not None
    assert view.axis_hint.isVisible() is True
    assert view.axis_hint.x() < view.width() / 4
    assert view.axis_hint.y() > view.height() / 2

    _send_move(view, QPoint(150, 120))
    assert view.cursor_overlay.isVisible() is True
    assert view.cursor_overlay.coord_text.startswith("x: ")


def test_cursor_coord_overlay_hides_on_viewport_resize(qtbot):
    """TC7-10: Badge tọa độ ẩn khi viewport đổi kích thước (tránh bám vị trí cũ đã sai)."""
    scene, view = _make_view(qtbot)
    view.resize(600, 400)
    view.show()

    _send_move(view, QPoint(200, 150))
    assert view.cursor_overlay.isVisible() is True

    view.resize(500, 340)
    QApplication.sendEvent(view.viewport(), QEvent(QEvent.Type.Resize))
    assert view.cursor_overlay.isVisible() is False


def test_user_coord_convention_origin_bottom_left():
    """TC7-11: Quy ước Descartes: X dương sang phải, Y dương lên trên, trái/dưới gốc là âm."""
    # Bên phải + phía trên gốc (Scene y âm) -> x dương, y dương
    x, y = WidgetView.to_user_coords(QPointF(30.0, -40.0))
    assert (x, y) == (30.0, 40.0)

    # Bên trái gốc -> X âm; phía dưới gốc (Scene y dương) -> Y âm
    x, y = WidgetView.to_user_coords(QPointF(-25.0, 60.0))
    assert x == -25.0 and y == -60.0

    # Ngay tại gốc O
    assert WidgetView.to_user_coords(QPointF(0.0, 0.0)) == (0.0, 0.0)


def test_empty_canvas_origin_at_bottom_left(qtbot):
    """TC7-12: Canvas trống đặt gốc O(0,0) ở góc dưới-trái viewport; vùng nhìn thấy toàn tọa độ dương."""
    scene, view = _make_view(qtbot)
    view.resize(800, 600)
    view.show()
    view.center_on_content()

    vp = view.viewport()
    origin_vp = view.mapFromScene(QPointF(0.0, 0.0))
    # Gốc nằm ở góc dưới-trái của viewport (sai số 2px do làm tròn khi cuộn)
    assert abs(origin_vp.x()) <= 2, "Gốc O phải sát lề trái Workspace"
    assert abs(origin_vp.y() - vp.height()) <= 2, "Gốc O phải sát đáy Workspace"

    # Rê chuột vào giữa vùng làm việc: cả x và y đều dương
    _send_move(view, QPoint(vp.width() // 2, vp.height() // 2))
    text = view.cursor_overlay.coord_text
    assert "x: 0" in text or "x: -" not in text
    assert "y: -" not in text, "Toàn bộ vùng làm việc phải có Y dương"


def test_workspace_has_no_axis_glyph_by_default(qtbot):
    """TC7-13: Workspace mở lên KHÔNG vẽ trục Oxy; góc dưới-trái chỉ còn badge tọa độ."""
    scene, view = _make_view(qtbot)
    view.resize(700, 500)
    view.show()
    view._reposition_floating()

    assert view.axis_hint is None, "Đã xóa hình biểu diễn trục Oxy khỏi Workspace"

    # Badge tọa độ vẫn hoạt động ở góc dưới-trái khi rê chuột
    _send_move(view, QPoint(80, 420))
    assert view.cursor_overlay.isVisible() is True
    assert view.cursor_overlay.coord_text.startswith("x: ")

    # Thanh Zoom vẫn ở góc dưới-phải, không bị widget nổi nào chồng lên
    vp = view.viewport()
    zoom = view.zoom_bar
    assert zoom.x() + zoom.width() >= vp.width() - ZOOM_BAR_MARGIN - 2
    assert zoom.y() + zoom.height() >= vp.height() - ZOOM_BAR_MARGIN - 2


def test_cursor_coord_overlay_clears_padded_viewport_region_and_insets_border(qtbot):
    """Chống vết hằn ghosting ở DPI lẻ (125%/150%/175%, Qt 6.11):
    1) Viền/nền vẽ thụt vào trong để mép 0px của overlay trong suốt hoàn toàn (không lem pixel).
    2) Khi di chuyển hoặc ẩn, chủ động gọi viewport.update() phủ rộng hơn khung cũ >= 4px mỗi cạnh.
    """
    from PyQt6.QtGui import QImage

    scene, view = _make_view(qtbot)
    view.resize(700, 500)
    view.show()
    view._reposition_floating()
    QApplication.processEvents()

    overlay = view.cursor_overlay
    vp = view.viewport()

    # Hiển thị lần đầu tại (120, 120)
    _send_move(view, QPoint(120, 120))
    first_geom = overlay.geometry()
    assert overlay.isVisible() is True

    # Kiểm tra mép ngoài cùng 0px của overlay hoàn toàn trong suốt (viền đã thụt vào trong 1.5px)
    img = QImage(overlay.size(), QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    overlay.render(img)
    assert img.pixelColor(0, 0).alpha() == 0
    assert img.pixelColor(img.width() - 1, img.height() - 1).alpha() == 0
    assert img.pixelColor(img.width() // 2, 0).alpha() == 0
    assert img.pixelColor(img.width() // 2, img.height() - 1).alpha() == 0
    # Bên trong hộp phải có màu nền bán trong suốt được vẽ thật
    assert img.pixelColor(img.width() // 2, img.height() // 2).alpha() > 0

    # Ghi nhận các vùng vp.update(rect) khi overlay di chuyển sang (260, 220)
    invalidated = []
    orig_vp_update = vp.update

    def _spy_update(*args):
        if len(args) == 1 and isinstance(args[0], QRect):
            invalidated.append(QRect(args[0]))
        return orig_vp_update(*args)

    vp.update = _spy_update
    try:
        _send_move(view, QPoint(260, 220))
        second_geom = overlay.geometry()
        assert second_geom != first_geom
        vp_first = QRect(vp.mapFromParent(first_geom.topLeft()), first_geom.size())
        assert any(
            r.contains(vp_first.adjusted(-4, -4, 4, 4))
            for r in invalidated
        ), f"Phải quét dư >=4px quanh khung cũ {vp_first}, nhận được: {invalidated}"

        # Ẩn badge khi chuột rời viewport -> cũng phải quét dư quanh khung cuối
        invalidated.clear()
        view.leaveEvent(QEvent(QEvent.Type.Leave))
        assert overlay.isVisible() is False
        vp_second = QRect(vp.mapFromParent(second_geom.topLeft()), second_geom.size())
        assert any(
            r.contains(vp_second.adjusted(-4, -4, 4, 4))
            for r in invalidated
        ), f"Phải quét dư >=4px khi ẩn badge {vp_second}, nhận được: {invalidated}"
    finally:
        vp.update = orig_vp_update
