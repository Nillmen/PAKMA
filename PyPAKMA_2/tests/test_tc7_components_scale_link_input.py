# -*- coding: utf-8 -*-
"""
Kiểm thử tự động cho gói nâng cấp 0.7.5 (TC7-14 -> TC7-26).

Nội dung:
  TC7-14  Component "đồng hồ / thiết bị đo" co giãn ĐỒNG TỈ LỆ (keep_aspect_ratio),
          kéo góc không làm méo hình; kéo cạnh giữa vẫn tự do.
  TC7-15  Graph (và Đồ thị) GIỮ kết quả cuối sau khi chạy xong
          (sync_from_model(preserve_runtime_data=True) không xoá điểm đã vẽ).
  TC7-16  Chuột phải workspace -> "Add Component" -> "<Nhóm palette>" -> "<Component>"
          (build_component_menu + create_widget_at tại đúng vị trí chuột phải).
  TC7-16b Chuột phải NGAY TRÊN component phải mở menu của component (Properties,
          Copy&Paste, Z-Order) chứ không phải menu nền (regression 0.7.5).
  TC7-17  Chuột phải component -> liên kết component (link_to + menu con).
  TC7-18  Đủ 5 component còn thiếu so với PAKMA Borland Delphi 5.0
          (Line, Triangle, Clock, Resistor chain, Scale).
  TC7-19  Mọi component mới: khởi tạo + render offscreen không lỗi.
  TC7-20  ClockWidget: giờ cố định theo model, hiển thị kim giây tuỳ chọn.
  TC7-21  ScaleWidget: tham số thang đo (min/max/tick) đọc đúng từ model.
  TC7-22  ResistorChainWidget: số ô điện trở + bề rộng dây dẫn.
  TC7-23  Ô nhập số: gõ "0.52" và "0,52" đều KHÔNG bị mất dấu thập phân
          (validator regex thay QDoubleValidator theo locale).
  TC7-24  parse_number / normalize_number_text: không còn "0.52" -> 52.
  TC7-25  Input Assist: gõ đè lên số 0 mặc định -> xoá luôn số 0.
  TC7-26  Lớp phủ công thức kế thừa phông chữ ô nhập (không tự đổi font).
"""
from PyQt6.QtCore import QPointF, QTime
from PyQt6.QtGui import QColor, QFont, QImage, QPainter
from PyQt6.QtWidgets import QLineEdit, QMenu

from gui.command.create_connection_cmd import CreateConnectionCommand
from gui.dlg.input_assistance_dialog import InputAssistanceDialog
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import (
    NumberLineEdit, make_number_validator, normalize_number_text, parse_number
)
from gui.widget.gauges.abstract_gauge import AbstractGaugeWidget
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.scale_widget import ScaleWidget
from gui.widget.shapes import (
    ClockWidget, LineWidget, ResistorChainWidget, TriangleWidget
)
from gui.widget.widget import Widget
from gui.widget.widget_panel import (
    ANIMATION_WIDGET_GROUPS, ANIMATION_WIDGET_LABELS, ANIMATION_WIDGET_MAP, WidgetPanel
)
from model.widget_model import WidgetModel
from gui.widget.resize_handle import HandlePosition
from util.constants import (
    Icons,
    ATTR_CLOCK_HOUR, ATTR_CLOCK_MINUTE, ATTR_COUNT, ATTR_BREADTH,
    ATTR_SCALE_MIN, ATTR_SCALE_MAX, ATTR_SCALE_TICKS,
    RESISTOR_CHAIN_COUNT,
)
from util.formula_pretty import to_pretty_html
from util.i18n import tr

from conftest import put_on_scene


NEW_TOOL_IDS = [
    Icons.SHAPE_LINE,
    Icons.SHAPE_TRIANGLE,
    Icons.GAUGE_CLOCK,
    Icons.SHAPE_RESISTOR_CHAIN,
    Icons.GAUGE_SCALE,
]


def _render(widget, width=180, height=180) -> QImage:
    """Render widget offscreen ra QImage (không cần Scene thật)."""
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    try:
        widget.paint(painter, None)
    finally:
        painter.end()
    return img


# ---------------------------------------------------------------- TC7-14

def test_tc7_14_gauge_and_clock_keep_aspect_ratio():
    """TC7-14a: Đồng hồ / thiết bị đo được đánh dấu co giãn ĐỒNG TỈ LỆ."""
    assert Widget.keep_aspect_ratio is False, "Hình thường vẫn co giãn tự do"

    gauge = AbstractGaugeWidget(name="gauge1")
    clock = ClockWidget(name="clock1")
    put_on_scene(gauge, clock)

    assert gauge.keep_aspect_ratio is True
    assert clock.keep_aspect_ratio is True


def test_tc7_14_corner_drag_preserves_aspect_and_edge_drag_is_free():
    """TC7-14b: Kéo GÓC giữ đúng tỉ lệ; kéo CẠNH giữa vẫn co giãn tự do."""
    clock = ClockWidget(name="clock1", parent=None, width=100.0, height=100.0)
    put_on_scene(clock)

    # --- Kéo góc dưới-phải ra 40 px theo X và 4 px theo Y ---
    start = QPointF(clock.scenePos())
    clock.start_resizing(HandlePosition.BOTTOM_RIGHT, start)
    clock.continue_resizing(HandlePosition.BOTTOM_RIGHT, start + QPointF(40.0, 4.0))

    r = clock.rect()
    assert abs(r.width() - r.height()) < 0.6, (
        f"Kéo góc phải giữ vuông: {r.width():.2f} x {r.height():.2f}")
    assert r.width() > 100.0, "Vẫn phải to lên theo hướng kéo"

    # --- Kéo cạnh phải: chỉ rộng ra, chiều cao giữ nguyên ---
    clock2 = ClockWidget(name="clock2", parent=None, width=100.0, height=100.0)
    put_on_scene(clock2)
    start2 = QPointF(clock2.scenePos())
    h0 = clock2.rect().height()
    clock2.start_resizing(HandlePosition.RIGHT, start2)
    clock2.continue_resizing(HandlePosition.RIGHT, start2 + QPointF(50.0, 0.0))
    r2 = clock2.rect()
    assert r2.width() > 100.0
    assert abs(r2.height() - h0) < 0.6, "Kéo cạnh giữa không bị khoá tỉ lệ"


# ---------------------------------------------------------------- TC7-15

def test_tc7_15_graph_keeps_runtime_points_on_resync():
    """TC7-15: Đồng bộ lại cấu hình từ model KHÔNG xoá dữ liệu điểm đã vẽ."""
    graph = GraphWidget(name="graph1")
    put_on_scene(graph)

    curve = graph.curves[0]
    curve.set_data([(0.0, 1.0), (1.0, 4.0), (2.0, 9.0)])
    assert len(graph.curves[0].points) == 3

    # Giống luồng "_on_simulation_finished -> restore_design_state"
    graph.sync_from_model(preserve_runtime_data=True)
    assert len(graph.curves[0].points) == 3, "Kết quả cuối phải còn sau khi chạy xong"
    assert list(graph.curves[0].points) == [(0.0, 1.0), (1.0, 4.0), (2.0, 9.0)]

    # Không bật cờ (mở lại tài liệu mới) -> nạp lại từ model, dữ liệu runtime bị bỏ
    graph.sync_from_model(preserve_runtime_data=False)
    assert len(graph.curves[0].points) == 0


# ---------------------------------------------------------------- TC7-16

def test_tc7_16_component_group_menu_lists_every_component():
    """TC7-16a: Menu chuột phải 3 cấp Add Component > Nhóm palette > Component."""
    panel = WidgetPanel(width=1000, height=800)
    menu = panel.build_component_menu(QPointF(120.0, 80.0))
    try:
        top = [a for a in menu.actions() if a.menu() is not None]
        assert len(top) == 1, "Cấp 1 duy nhất là 'Add Component'"
        assert top[0].text() == tr("menu.add_component", "Add Component")
        add_menu = top[0].menu()

        groups = [a for a in add_menu.actions() if a.menu() is not None]
        assert len(groups) == len(ANIMATION_WIDGET_GROUPS), \
            "Cấp 2 phải đúng các nhóm của sidebar"
        expected_titles = [tr(k, d) for k, d, _c, _ids in ANIMATION_WIDGET_GROUPS]
        assert [g.text() for g in groups] == expected_titles

        # Mỗi nhóm liệt kê đúng các component của nhóm đó trên palette
        total = 0
        for action, (_k, _d, _c, tool_ids) in zip(groups, ANIMATION_WIDGET_GROUPS):
            actions = action.menu().actions()
            assert len(actions) == len(tool_ids)
            assert all(a.text() for a in actions), "Mọi mục phải có nhãn hiển thị"
            total += len(actions)
        # Icons.SHAPE_TEXTVIEW (hợp nhất vào TextAreaWidget) và Icons.SHAPE_LABEL_RECT
        # (hợp nhất vào RectWidget ở 0.11.2) được ẩn khỏi palette để tinh giản.
        palette_ids = {tid for _, _, _, tids in ANIMATION_WIDGET_GROUPS for tid in tids}
        hidden_icons = (Icons.SHAPE_TEXTVIEW, Icons.SHAPE_LABEL_RECT)
        hidden_count = sum(1 for ic in hidden_icons if ic in ANIMATION_WIDGET_MAP and ic not in palette_ids)
        assert total == len(ANIMATION_WIDGET_MAP) - hidden_count, "Khớp toàn bộ component hiển thị trên palette"
        assert total >= 30, "Phải liệt kê toàn bộ component của palette"
    finally:
        menu.deleteLater()


def test_tc7_16_component_created_at_right_click_position():
    """TC7-16b: Chọn component trong menu -> Widget xuất hiện tại vị trí chuột phải."""
    panel = WidgetPanel(width=1000, height=800)
    pos = QPointF(240.0, -160.0)

    widget = panel.create_widget_at(Icons.GAUGE_CLOCK, pos)
    assert widget is not None
    assert isinstance(widget, ClockWidget)
    assert widget in panel.items(), "Widget phải được thêm vào workspace"
    assert widget.scenePos() == pos, "Tạo đúng tại vị trí con trỏ chuột phải"


class _FakeContextMenuEvent:
    """Thế thân cho QGraphicsSceneContextMenuEvent (PyQt6 không dựng được trực tiếp)."""

    def __init__(self, scene_pos):
        self._scene_pos = scene_pos
        self._accepted = False

    def scenePos(self):
        return self._scene_pos

    def screenPos(self):
        return QPointF(self._scene_pos)

    def accept(self):
        self._accepted = True

    def isAccepted(self):
        return self._accepted


def test_tc7_16b_right_click_on_component_keeps_its_own_menu(monkeypatch):
    """TC7-16b: Chuột phải LÊN component phải mở menu của nó, không phải menu nền.

    Regression 0.7.5: WidgetPanel.contextMenuEvent dựng menu "Add Component" cho
    mọi vị trí, còn Qt chỉ chuyển sự kiện xuống item khi scene đã ghi nhận con trỏ
    trên item -> Properties/Copy&Paste/Z-Order của đối tượng biến mất.
    """
    panel = WidgetPanel(width=1000, height=800)
    panel.component_menu_enabled = True      # nhu Tab Animation trong app that
    rect = panel.create_widget_at("rect.gif", QPointF(120.0, 80.0))
    assert rect is not None

    background_calls = []
    object_calls = []

    class _NoPopupMenu(QMenu):
        def exec(self, *args, **kwargs):
            return 0

    def fake_build(scene_pos=None):
        background_calls.append(scene_pos)
        menu = _NoPopupMenu()
        menu.addAction("Add Component")   # khong rong thi moi duoc dung nhu that
        return menu

    monkeypatch.setattr(panel, "build_component_menu", fake_build)
    monkeypatch.setattr(
        Widget, "contextMenuEvent",
        lambda self, event: (object_calls.append(self), event.accept()))

    # 1. Nắm ngay trên rect -> menu của rect được dùng, menu nền KHÔNG chạy
    event = _FakeContextMenuEvent(QPointF(120.0, 80.0))
    panel.contextMenuEvent(event)
    assert object_calls == [rect], "Phải giao sự kiện cho chính đối tượng dưới con trỏ"
    assert background_calls == [], "Đã có menu của đối tượng thì menu nền phải im"
    assert event.isAccepted()

    # 2. Nền trống -> menu "Add Component" vẫn hoạt động bình thường
    object_calls.clear()
    event_bg = _FakeContextMenuEvent(QPointF(900.0, 700.0))
    panel.contextMenuEvent(event_bg)
    assert len(background_calls) == 1, "Nền trống phải hiện menu Add Component"
    assert object_calls == []

    # 3. Chính hàm chọn item: có đối tượng -> trả item, không -> None
    assert panel.item_with_own_menu(QPointF(120.0, 80.0)) is rect
    assert panel.item_with_own_menu(QPointF(900.0, 700.0)) is None


# ---------------------------------------------------------------- TC7-17

def test_tc7_17_link_components_from_context_menu():
    """TC7-17: Chuột phải component -> menu con liệt kê component khác -> tạo dây nối."""
    panel = WidgetPanel(width=1000, height=800)
    a = panel.create_widget_at(Icons.SHAPE_TRIANGLE, QPointF(-200.0, 0.0))
    b = panel.create_widget_at(Icons.SHAPE_TRIANGLE, QPointF(0.0, 0.0))
    assert a is not None and b is not None

    menu = QMenu()
    try:
        assert a._append_link_submenu(menu) is True
        subs = [act.menu() for act in menu.actions() if act.menu() is not None]
        assert subs, "Phải có menu con 'Link to component'"
        items = [act for act in subs[0].actions() if act.text()]
        assert len(items) == 1, "Chỉ liệt kê 1 component khác (không tự nối chính nó)"
    finally:
        menu.deleteLater()

    assert a.link_to(b) is True
    assert a._is_linked_to(b) is True
    assert b._is_linked_to(a) is True

    # Không tạo trùng / tự nối
    assert a.link_to(b) is False, "Cặp đã nối thì không tạo thêm dây"
    assert a.link_to(a) is False, "Không cho tự nối"


# ---------------------------------------------------------------- TC7-18

def test_tc7_18_missing_delphi_components_registered():
    """TC7-18: 5 component bổ sung có mặt trong palette, menu và nhãn i18n."""
    for tool_id in NEW_TOOL_IDS:
        assert tool_id in ANIMATION_WIDGET_MAP, f"{tool_id} thiếu trong ANIMATION_WIDGET_MAP"
        assert tool_id in ANIMATION_WIDGET_LABELS, f"{tool_id} thiếu nhãn hiển thị"

    assert ANIMATION_WIDGET_MAP[Icons.SHAPE_LINE] is LineWidget
    assert ANIMATION_WIDGET_MAP[Icons.SHAPE_TRIANGLE] is TriangleWidget
    assert ANIMATION_WIDGET_MAP[Icons.GAUGE_CLOCK] is ClockWidget
    assert ANIMATION_WIDGET_MAP[Icons.SHAPE_RESISTOR_CHAIN] is ResistorChainWidget
    assert ANIMATION_WIDGET_MAP[Icons.GAUGE_SCALE] is ScaleWidget

    # Khoá nhãn phải là key i18n (tr() giải) - không phải chuỗi rỗng
    for tool_id in NEW_TOOL_IDS:
        key, default = ANIMATION_WIDGET_LABELS[tool_id]
        assert key.startswith("ui.tool_"), key
        assert default


# ---------------------------------------------------------------- TC7-19

def test_tc7_19_new_components_instantiate_and_render():
    """TC7-19: Mọi component mới khởi tạo + render offscreen không lỗi."""
    panel = WidgetPanel(width=1000, height=800)
    for tool_id in NEW_TOOL_IDS:
        widget = panel.create_widget_at(tool_id, QPointF(0.0, 0.0))
        assert widget is not None, f"Không tạo được {tool_id}"
        assert widget.name, "Widget phải có tên (prefix + số thứ tự)"
        img = _render(widget)
        assert not img.isNull()
        # Có ít nhất 1 pixel khác nền trắng -> thật sự được vẽ
        colored = any(
            img.pixelColor(x, y) != QColor(255, 255, 255)
            for x in range(0, img.width(), 6)
            for y in range(0, img.height(), 6)
        )
        assert colored, f"{widget.__class__.__name__} không vẽ gì lên canvas"


# ---------------------------------------------------------------- TC7-20

def test_tc7_20_clock_fixed_time_and_seconds_flag():
    """TC7-20: ClockWidget hiển thị giờ cố định từ model; bật/tắt kim giây."""
    clock = ClockWidget(name="uhr1")
    put_on_scene(clock)

    clock.model.put(ATTR_CLOCK_HOUR, 9)
    clock.model.put(ATTR_CLOCK_MINUTE, 30)
    clock._load_from_model()

    shown = clock.current_time()
    assert (shown.hour(), shown.minute()) == (9, 30), "Phải đọc đúng giờ từ model"

    # Mặc định KHÔNG cố định -> lấy giờ hệ thống qua now_provider
    clock.model.remove(ATTR_CLOCK_HOUR)
    clock.model.remove(ATTR_CLOCK_MINUTE)
    clock._load_from_model()
    clock.now_provider = lambda: QTime(14, 5, 7)
    assert clock.current_time() == QTime(14, 5, 7)

    clock.set_show_seconds(False)
    assert clock.show_seconds is False
    clock.set_show_seconds(True)
    assert clock.show_seconds is True


# ---------------------------------------------------------------- TC7-21

def test_tc7_21_scale_widget_reads_scale_params():
    """TC7-21: ScaleWidget đọc min/max/số vạch từ model (mặc định 0..10, 10 vạch)."""
    scale = ScaleWidget(name="skala1")
    put_on_scene(scale)

    vmin, vmax, ticks, vertical, value = scale.scale_params()
    assert (vmin, vmax) == (0.0, 10.0)
    assert ticks == 10
    assert vertical is False
    assert value in (None, 0.0), "Chưa đo gì thì kim chỉ đứng ở 0"

    # Gán giá trị đo -> kim chỉ chạy theo đúng giá trị trong model
    scale.model.put("value", 4.5)
    assert scale.scale_params()[4] == 4.5

    scale.model.put(ATTR_SCALE_MIN, -20.0)
    scale.model.put(ATTR_SCALE_MAX, 20.0)
    scale.model.put(ATTR_SCALE_TICKS, 8)
    vmin, vmax, ticks, _vertical, _value = scale.scale_params()
    assert (vmin, vmax, ticks) == (-20.0, 20.0, 8)


# ---------------------------------------------------------------- TC7-22

def test_tc7_22_resistor_chain_segment_count():
    """TC7-22: Số ô điện trở mặc định 4, đọc từ model và bị chặn trong 1..20."""
    chain = ResistorChainWidget(name="rchain1")
    put_on_scene(chain)
    if not chain.model.contains(ATTR_COUNT):
        chain.model.put(ATTR_COUNT, RESISTOR_CHAIN_COUNT)
    assert chain.segment_count() == RESISTOR_CHAIN_COUNT

    chain.model.put(ATTR_COUNT, 7)
    assert chain.segment_count() == 7
    boxes = chain._boxes()
    assert isinstance(boxes, tuple) and len(boxes) == 3, "(_boxes, p_tu, p_den)"
    assert len(boxes[0]) == 7, "Vẽ đúng 7 ô điện trở"

    chain.model.put(ATTR_COUNT, 999)
    assert chain.segment_count() <= 20, "Số ô phải bị chặn trên"

    chain.model.put(ATTR_BREADTH, 40.0)
    assert chain.chain_breadth() == 40.0


# ---------------------------------------------------------------- TC7-23

def test_tc7_23_number_edit_keeps_decimal_point(qtbot):
    """TC7-23: Gõ "0.52" / "0,52" thì dấu thập phân KHÔNG bị nuốt (bug normalize)."""
    edit = NumberLineEdit(None, "", kind="float")
    qtbot.addWidget(edit)
    validator = edit.validator()
    assert validator is not None

    for typed in ("0.52", "0,52", "-12.75"):
        state, text, _pos = validator.validate(typed, len(typed))
        assert state.name == "Acceptable", f"{typed!r} bị validator từ chối"
        assert text == typed

    edit.setText("0.52")
    assert edit.text() == "0.52", "Giá trị gõ phải giữ nguyên dấu chấm"
    assert edit.value() == 0.52
    assert edit.value() != 52.0, "Không được hiểu 0.52 thành 52"

    edit.setText("0,52")
    assert edit.value() == 0.52, "Dấu phẩy thập phân cũng phải đọc đúng"

    # Ô số nguyên vẫn chặn dấu thập phân
    int_edit = NumberLineEdit(None, "", kind="int")
    qtbot.addWidget(int_edit)
    state, _t, _p = int_edit.validator().validate("4.5", 3)
    assert state.name == "Invalid", "Ô int không nhận số lẻ"

    # Validator dùng chung cho các ô số ngoài NumberLineEdit
    assert make_number_validator(None, "float").validate("0.5", 3)[0].name == "Acceptable"


# ---------------------------------------------------------------- TC7-24

def test_tc7_24_parse_and_normalize_helpers():
    """TC7-24: parse_number/normalize_number_text xử lý cả '.' và ','."""
    assert parse_number("0.52") == 0.52
    assert parse_number("0,52") == 0.52
    assert parse_number("  -3.5 ") == -3.5
    assert parse_number("", None) is None
    assert parse_number("abc", 7.0) == 7.0

    # Lưu xuống model/engine phải là dấu chấm (engine đọc bằng float())
    assert normalize_number_text("0,52") == "0.52"
    assert normalize_number_text("0.52") == "0.52"
    assert normalize_number_text("", "0.01") == "0.01"
    assert normalize_number_text("abc", "10.0") == "10.0"
    assert normalize_number_text(" 2,5 ", "1.0") == "2.5"


# ---------------------------------------------------------------- TC7-25

def test_tc7_25_input_assistance_clears_default_zero(qtbot):
    """TC7-25: Input Assist xoá số 0 mặc định khi bắt đầu nhập giá trị."""
    dlg = InputAssistanceDialog()
    qtbot.addWidget(dlg)

    assert dlg._should_clear_default_zero("0", "5") is True
    assert dlg._should_clear_default_zero("0", "x") is True
    assert dlg._should_clear_default_zero("0.0", "1") is True
    assert dlg._should_clear_default_zero("0,0", "1") is True

    # Dấu thập phân KHÔNG xoá 0: người dùng muốn gõ "0.5", không phải ".5"
    assert dlg._should_clear_default_zero("0", ".") is False
    assert dlg._should_clear_default_zero("0", ",") is False

    # Không xoá khi ô đã có giá trị thật / dấu phép tính
    assert dlg._should_clear_default_zero("1", "2") is False
    assert dlg._should_clear_default_zero("0", "+") is False
    assert dlg._should_clear_default_zero("0", "-") is False
    assert dlg._should_clear_default_zero("", "5") is False


def test_tc7_25_insert_text_replaces_zero_but_appends_to_value(qtbot):
    """TC7-25: insert_text thay cả ô "0" thay vì chèn vào sau thành "05"."""
    dlg = InputAssistanceDialog()
    qtbot.addWidget(dlg)
    target = QLineEdit()
    qtbot.addWidget(target)
    dlg.target_line_edit = target
    target.setText("0")
    target.setCursorPosition(1)

    dlg.insert_text("5")
    assert target.text() == "5", "Số 0 mặc định phải bị thay thế"

    target.setText("5")
    target.setCursorPosition(1)
    dlg.insert_text("2")
    assert target.text() == "52", "Ô đã có số thật thì chèn bình thường"


# ---------------------------------------------------------------- TC7-26

def test_tc7_26_pretty_html_inherits_editor_font():
    """TC7-26: Lớp phủ công thức dùng đúng phông ô nhập (không tự đổi phông)."""
    html = to_pretty_html("x^2", "Segoe UI", 12.5, "pt")
    assert "Segoe UI" in html
    assert "12.5pt" in html
    assert "font-size:11pt" not in html, "Không được ép cứng cỡ chữ 11pt"

    # Không truyền font -> giữ mặc định cũ (Cambria Math 11pt) cho tương thích
    default_html = to_pretty_html("x^2")
    assert "Cambria Math" in default_html
    assert "11pt" in default_html


def test_tc7_26_formula_overlay_uses_widget_font(qtbot):
    """TC7-26: FormulaLineEdit dùng QFont hiện tại của ô cho lớp phủ ký hiệu."""
    edit = FormulaLineEdit(None, scope="animation")
    qtbot.addWidget(edit)
    edit.setFont(QFont("Consolas", 16))
    edit.setText("v^2+1/2")
    edit.show()
    edit._update_pretty_overlay()

    overlay = edit._pretty_overlay
    text = overlay.text()
    family = edit.font().family()
    assert f"font-family:{family}" in text, (
        "Lớp phủ phải đặt họ phông của ô nhập lên ĐẦU danh sách fallback")
    assert f"{edit.font().pointSizeF()}pt" in text
    assert overlay.font().family() == family


# ---------------------------------------------------------------- TC7-17 (bonus)

def test_tc7_17_link_command_registers_connection_both_ways():
    """TC7-17: Dây nối được đăng ký ở cả 2 phía để menu con ẩn cặp đã nối."""
    panel = WidgetPanel(width=1000, height=800)
    a = panel.create_widget_at(Icons.SHAPE_LINE, QPointF(0.0, 0.0))
    b = panel.create_widget_at(Icons.GAUGE_SCALE, QPointF(120.0, 0.0))

    cmd = CreateConnectionCommand(panel, a, b)
    cmd.do_it()

    assert a.connected_arrows, "Nguồn phải giữ tham chiếu dây nối"
    assert b.connected_arrows, "Đích phải giữ tham chiếu dây nối"
    assert a._is_linked_to(b) is True
    assert a.link_to(b) is False
