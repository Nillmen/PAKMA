# -*- coding: utf-8 -*-
"""Kiểm thử khắc phục toàn diện TouchpadWidget:
  - Đồng bộ màu nền/viền khởi tạo với Preview ở tab Display (kể cả chọn #3B82F6 và file .pap cũ)
  - Lưới tọa độ (0, 0) + ô lưới thích ứng sáng/tối + đọc get_bool an toàn với '0'/'false'
  - Tương tác bấm/kéo 2 thanh cuộn dọc/ngang & 4 nút mũi tên ở chế độ Run (bị chặn ở Design)
  - Kẹp giá trị an toàn trong val_to_pos() / set_value() / update_from_model()
  - Đồng bộ PMMeasure / Event Board / biến đích Target X, Y và tham chiếu <pad>.valuex/.valuey
"""
import pytest
from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter

from conftest import put_on_scene
from gui.dlg.farb_sheet import FarbSheet
from gui.pme_view_bridge import PMEViewBridge
from gui.util.color_codec import get_color
from gui.util.widget_snapshot import eval_widget_snapshot_value
from gui.widget.rect_widget import RectWidget
from gui.widget.touchpad_widget import TouchpadWidget
from pme.script.widget_wrapper import WidgetWrapper
from util.constants import (
    ATTR_BORDER,
    ATTR_BORDER_COLOR,
    ATTR_CLASS,
    ATTR_COLOR,
    ATTR_GRID,
    ATTR_TARGET_0,
    ATTR_TARGET_1,
    ATTR_VALUE_0,
    ATTR_VALUE_1,
    ATTR_XMAX,
    ATTR_XMIN,
    ATTR_YMAX,
    ATTR_YMIN,
    DEFAULT_FILL_COLOR,
    TOUCHPAD_COLOR_FRAME_BORDER,
    TOUCHPAD_COLOR_PAD_DEFAULT,
)


def _render_widget(widget):
    img = QImage(220, 220, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.white)
    p = QPainter(img)
    p.translate(110, 110)
    widget.paint(p, None, None)
    p.end()
    return img


class _FakeMouseEvent:
    def __init__(self, pos: QPointF, button=Qt.MouseButton.LeftButton):
        self._pos = QPointF(pos)
        self._button = button
        self.accepted = False

    def pos(self):
        return self._pos

    def button(self):
        return self._button

    def accept(self):
        self.accepted = True


def _make_mouse_event(pos: QPointF, button=Qt.MouseButton.LeftButton):
    return _FakeMouseEvent(pos, button)


def test_touchpad_display_preview_matches_initial_colors_and_saves_blue(qtbot):
    tp = TouchpadWidget("pad1")
    dlg = tp.create_property_dialog()
    qtbot.addWidget(dlg)
    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))

    # Màu preview phải khớp 100% với màu khởi tạo (#ECCFCF) và viền (#808080, 1px)
    assert farb.current_fill.name().lower() == TOUCHPAD_COLOR_PAD_DEFAULT.lower()
    assert farb.current_border.name().lower() == TOUCHPAD_COLOR_FRAME_BORDER.lower()
    assert farb.cb_border.isChecked() is True
    assert farb.spin_width.value() == 1

    # Chọn đúng màu DEFAULT_FILL_COLOR (#3B82F6) phải lưu thành công xuống model
    farb._set_fill_from_preset(DEFAULT_FILL_COLOR)
    dlg.save_properties()
    tp.update_from_model()
    assert get_color(tp.model, ATTR_COLOR).name().lower() == DEFAULT_FILL_COLOR.lower()
    assert tp.color.name().lower() == DEFAULT_FILL_COLOR.lower()


def test_touchpad_legacy_pap_without_color_still_previews_default_pink(qtbot):
    tp = TouchpadWidget("pad_legacy")
    tp.model.put(ATTR_CLASS, "TouchpadWidget")
    tp.model.remove(ATTR_COLOR)
    tp.model.remove(ATTR_BORDER_COLOR)
    tp.model.remove(ATTR_BORDER)

    dlg = tp.create_property_dialog()
    qtbot.addWidget(dlg)
    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    assert farb.current_fill.name().lower() == TOUCHPAD_COLOR_PAD_DEFAULT.lower()
    assert farb.current_border.name().lower() == TOUCHPAD_COLOR_FRAME_BORDER.lower()


def test_touchpad_grid_boolean_string_safety_and_render(qtbot):
    tp = TouchpadWidget("pad_grid")

    # File .pap lưu chuỗi "0" / "false" KHÔNG được coi là bật lưới
    tp.model.put(ATTR_GRID, "0")
    menu = tp.get_context_menu()
    act_grid = menu.actions()[-1]
    assert act_grid.isChecked() is False

    tp.model.put(ATTR_GRID, "false")
    menu2 = tp.get_context_menu()
    assert menu2.actions()[-1].isChecked() is False

    # Bật lưới: vẽ mượt trên nền sáng/tối và cả dải có gốc (0, 0) lẫn lệch khỏi (0, 0)
    tp.model.put(ATTR_GRID, True)
    img_light = _render_widget(tp)
    assert not img_light.isNull()

    tp.model.set_color(ATTR_COLOR, QColor("#111827"))
    tp.model.put(ATTR_XMIN, 2.0)
    tp.model.put(ATTR_XMAX, 10.0)
    tp.model.put(ATTR_YMIN, -4.0)
    tp.model.put(ATTR_YMAX, 6.0)
    tp.update_from_model()
    img_dark = _render_widget(tp)
    assert not img_dark.isNull()


def test_touchpad_scrollbars_interactive_in_run_and_blocked_in_design(qtbot):
    tp = TouchpadWidget("pad_sb")
    tp.model.put(ATTR_XMIN, -10.0)
    tp.model.put(ATTR_XMAX, 10.0)
    tp.model.put(ATTR_YMIN, -10.0)
    tp.model.put(ATTR_YMAX, 10.0)
    tp.set_value(0, 0.0)
    tp.set_value(1, 0.0)

    # Ở chế độ Design (theo scene), bấm vào pad không được đổi giá trị
    scene = put_on_scene(tp)
    scene.is_design_mode = True
    tp.is_design_mode = False  # giả lập widget mới chưa gọi set_design_mode(True)
    ev_pad = _make_mouse_event(tp.get_pad_rect().topLeft() + QPointF(5.0, 5.0))
    tp.mousePressEvent(ev_pad)
    assert tp.get_value(0) == pytest.approx(0.0)
    assert tp.get_value(1) == pytest.approx(0.0)

    # Chuyển sang chế độ Run: nút mũi tên lên/xuống chỉ đổi Y, giữ nguyên X
    scene.is_design_mode = False
    v_track = tp.get_v_scrollbar_rect()
    up_btn, down_btn, thumb_v, _bs, _uh, _th = tp._v_scrollbar_parts(v_track)
    tp.mousePressEvent(_make_mouse_event(up_btn.center()))
    assert tp.get_value(0) == pytest.approx(0.0)
    assert tp.get_value(1) == pytest.approx(1.0)  # 5% của dải 20

    tp.mousePressEvent(_make_mouse_event(down_btn.center()))
    assert tp.get_value(1) == pytest.approx(0.0)

    # Nút mũi tên phải/trái chỉ đổi X, giữ nguyên Y
    h_track = tp.get_h_scrollbar_rect()
    left_btn, right_btn, thumb_h, _bs2, _uw, _tw = tp._h_scrollbar_parts(h_track)
    tp.mousePressEvent(_make_mouse_event(right_btn.center()))
    assert tp.get_value(0) == pytest.approx(1.0)
    assert tp.get_value(1) == pytest.approx(0.0)

    tp.mousePressEvent(_make_mouse_event(left_btn.center()))
    assert tp.get_value(0) == pytest.approx(0.0)

    # Kéo thumb ngang tới mép phải => X đạt xmax (10), Y giữ nguyên (0)
    tp.mousePressEvent(_make_mouse_event(thumb_h.center()))
    tp.mouseMoveEvent(_make_mouse_event(QPointF(right_btn.left(), h_track.center().y())))
    tp.mouseReleaseEvent(_make_mouse_event(QPointF(right_btn.left(), h_track.center().y())))
    assert tp.get_value(0) == pytest.approx(10.0)
    assert tp.get_value(1) == pytest.approx(0.0)

    # Kéo thumb dọc tới mép trên => Y đạt ymax (10), X giữ nguyên (10)
    _, _, thumb_v2, _, _, _ = tp._v_scrollbar_parts(v_track)
    tp.mousePressEvent(_make_mouse_event(thumb_v2.center()))
    tp.mouseMoveEvent(_make_mouse_event(QPointF(v_track.center().x(), up_btn.bottom())))
    tp.mouseReleaseEvent(_make_mouse_event(QPointF(v_track.center().x(), up_btn.bottom())))
    assert tp.get_value(0) == pytest.approx(10.0)
    assert tp.get_value(1) == pytest.approx(10.0)


def test_touchpad_clamping_keeps_dot_inside_pad():
    tp = TouchpadWidget("pad_clamp")
    tp.model.put(ATTR_XMIN, -1.0)
    tp.model.put(ATTR_XMAX, 1.0)
    tp.model.put(ATTR_YMIN, -1.0)
    tp.model.put(ATTR_YMAX, 1.0)

    tp.set_value(0, 999.0)
    tp.set_value(1, -999.0)
    assert tp.get_value(0) == pytest.approx(1.0)
    assert tp.get_value(1) == pytest.approx(-1.0)

    # Kể cả khi model bị ghi thẳng số vượt biên, val_to_pos(clamp=True) vẫn nằm trong pad_r
    pad_r = tp.get_pad_rect()
    pt = tp.val_to_pos(50.0, -50.0, clamp=True)
    assert pad_r.left() <= pt.x() <= pad_r.right()
    assert pad_r.top() <= pt.y() <= pad_r.bottom()


def test_touchpad_engine_dispatch_bridge_and_valuex_valuey_refs():
    tp = TouchpadWidget("pad1")
    tp.model.put(ATTR_XMIN, -10.0)
    tp.model.put(ATTR_XMAX, 10.0)
    tp.model.put(ATTR_YMIN, -10.0)
    tp.model.put(ATTR_YMAX, 10.0)
    tp.model.put(ATTR_VALUE_0, 3.5)
    tp.model.put(ATTR_VALUE_1, -4.25)
    tp.model.put(ATTR_TARGET_0, "vx_var")
    tp.model.put(ATTR_TARGET_1, "vy_var")

    rect = RectWidget("box1")
    scene = put_on_scene(tp, rect)

    # Tham chiếu công thức <pad1>.valuex / <pad1>.valuey + snapshot + WidgetWrapper
    assert eval_widget_snapshot_value(tp, "valuex") == pytest.approx(3.5)
    assert eval_widget_snapshot_value(tp, "valuey") == pytest.approx(-4.25)
    assert rect._eval_bound_term("<pad1>.valuex * 2", {}, is_x=True) == pytest.approx(7.0)
    assert rect._eval_bound_term("<pad1>.valuey * 2", {}, is_x=False) == pytest.approx(-8.5)

    wrapper = WidgetWrapper(tp, scene, context=None)
    assert wrapper.getValueX() == pytest.approx(3.5)
    assert wrapper.getValueY() == pytest.approx(-4.25)

    # PMEViewBridge snapshot chứa đủ pad1, pad1_x, pad1_y và biến đích vx_var/vy_var
    class _StubMainView:
        class _GV:
            def __init__(self, sc):
                self.canvas_scene = sc
                self.panel = sc

        def __init__(self, sc):
            self.graph_view = self._GV(sc)

    bridge = PMEViewBridge(_StubMainView(scene))
    vals = bridge.read_gui_control_values()
    assert vals["pad1"] == pytest.approx(3.5)
    assert vals["pad1_x"] == pytest.approx(3.5)
    assert vals["pad1_y"] == pytest.approx(-4.25)
    assert vals["vx_var"] == pytest.approx(3.5)
    assert vals["vy_var"] == pytest.approx(-4.25)

    targets = bridge.read_gui_target_values()
    assert targets == {"vx_var": pytest.approx(3.5), "vy_var": pytest.approx(-4.25)}

    # _dispatch_to_engine cập nhật đồng thời tên chính 'pad1', biến đích và thông báo Event Board
    class _FakeRuleEngine:
        def __init__(self):
            self.notified = []

        def notify_widget_changed(self, name):
            self.notified.append(name)

    class _FakeEngine:
        def __init__(self):
            self.gui_vals = {}
            self.vars = {}
            self.rule_engine = _FakeRuleEngine()

        def is_running(self):
            return True

        def set_gui_control_value(self, name, val):
            self.gui_vals[name] = val

        def update_variable(self, name, val):
            self.vars[name] = val
            self.gui_vals[name] = val
            self.rule_engine.notify_widget_changed(name)

    from pme.pme_engine import PMEEngine
    fake = _FakeEngine()
    old_inst = PMEEngine._instance
    PMEEngine._instance = fake
    try:
        tp._dispatch_to_engine(6.0, -2.0)
    finally:
        PMEEngine._instance = old_inst

    assert fake.gui_vals["pad1"] == pytest.approx(6.0)
    assert fake.gui_vals["pad1_x"] == pytest.approx(6.0)
    assert fake.gui_vals["pad1_y"] == pytest.approx(-2.0)
    assert fake.vars["vx_var"] == pytest.approx(6.0)
    assert fake.vars["vy_var"] == pytest.approx(-2.0)
    assert "pad1" in fake.rule_engine.notified


def test_touchpad_invert_y_auto_for_jpakma_and_dialog_sheet(qtbot):
    """Tệp JPAKMA cũ tự bật invertY (Y-xuống); tệp PyPAKMA 2 giữ Y-lên; checkbox chỉ ghi khi đổi."""
    from pathlib import Path
    from conftest import FakeOwner
    from gui.dlg.touchpad_dialog_sheet import TouchpadDialogSheet
    from gui.graph_view import GraphView
    from model.document import Document
    from model.document_reader import DocumentReader
    from util.constants import ATTR_INVERT_Y, ATTR_YMIN, ATTR_YMAX, ATTR_XMIN, ATTR_XMAX

    # 1. File mới của PyPAKMA 2 -> Y-lên (invertY = False)
    doc_new = Document()
    tp = TouchpadWidget("pad_new")
    tp.model.put(ATTR_XMIN, 0.0)
    tp.model.put(ATTR_XMAX, 1.0)
    tp.model.put(ATTR_YMIN, 0.0)
    tp.model.put(ATTR_YMAX, 1.0)
    scene = put_on_scene(tp)
    scene.document = doc_new
    scene.is_design_mode = False
    assert tp.is_y_inverted() is False
    pad_r = tp.get_pad_rect()
    assert tp.pos_to_val(QPointF(pad_r.center().x(), pad_r.top()))[1] == pytest.approx(1.0)

    # 2. File JPAKMA gốc -> tự hiểu Y-xuống (invertY = True), không cần ghi khóa vào model
    doc_legacy = Document()
    doc_legacy.creator = "JPAKMA 1.34.2"
    scene.document = doc_legacy
    assert tp.is_y_inverted() is True
    assert not tp.model.contains(ATTR_INVERT_Y)
    # Mép trên = 0.0 (ymin), mép dưới = 1.0 (ymax)
    assert tp.pos_to_val(QPointF(pad_r.center().x(), pad_r.top()))[1] == pytest.approx(0.0)
    assert tp.pos_to_val(QPointF(pad_r.center().x(), pad_r.bottom()))[1] == pytest.approx(1.0)
    assert tp.val_to_pos(0.5, 0.0).y() == pytest.approx(pad_r.top())
    # Nút mũi tên lên giảm Y, nút mũi tên xuống tăng Y khi invertY=True
    tp.set_value(1, 0.5)
    v_track = tp.get_v_scrollbar_rect()
    up_btn, down_btn, thumb_v, _bs, _uh, _th = tp._v_scrollbar_parts(v_track)
    tp.mousePressEvent(_make_mouse_event(up_btn.center()))
    assert tp.get_value(1) == pytest.approx(0.45)
    tp.mousePressEvent(_make_mouse_event(down_btn.center()))
    assert tp.get_value(1) == pytest.approx(0.5)

    # 3. TouchpadDialogSheet: mở & lưu không đổi -> không ghi bẩn invertY vào file JPAKMA cũ
    owner = FakeOwner(widget=tp)
    qtbot.addWidget(owner)
    sheet = TouchpadDialogSheet(owner)
    qtbot.addWidget(sheet)
    sheet.load_properties(tp.model)
    assert sheet.chk_invert_y.isChecked() is True
    sheet.save_properties(tp.model)
    assert not tp.model.contains(ATTR_INVERT_Y)

    # Bỏ tích -> ghi tường minh 0 để ghi đè mặc định JPAKMA
    sheet.chk_invert_y.setChecked(False)
    sheet.save_properties(tp.model)
    assert tp.model.contains(ATTR_INVERT_Y)
    assert tp.is_y_inverted() is False

    # 4. Kiểm chứng trực tiếp trên demo-pap/kanone.pap
    kanone = Path(__file__).resolve().parents[2] / "demo-pap" / "kanone.pap"
    if kanone.exists():
        doc_k = DocumentReader.read_from_file(str(kanone))
        gv = GraphView()
        qtbot.addWidget(gv)
        gv.set_document(doc_k)
        tp_k = next(it for it in gv.canvas_scene.items() if isinstance(it, TouchpadWidget))
        assert tp_k.is_y_inverted() is True
        pr = tp_k.get_pad_rect()
        # Chấm lưu sẵn value1 ~= 0.19 phải nằm ở nửa trên của pad
        assert tp_k.val_to_pos(tp_k.get_value(0), tp_k.get_value(1)).y() < pr.center().y()
        # Kéo lên mép trên -> value1 = 0 -> vy = 70 - 0 = 70 (ngẩng cao)
        _, v1_top = tp_k.pos_to_val(QPointF(pr.right(), pr.top()))
        assert 70.0 - v1_top * 70.0 == pytest.approx(70.0)
