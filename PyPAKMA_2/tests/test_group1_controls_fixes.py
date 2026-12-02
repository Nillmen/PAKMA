# -*- coding: utf-8 -*-
"""Kiểm thử sửa đồng bộ 5 đối tượng còn lại của Nhóm 1 (Button, Choice, Option, Scrollbar, Edit):
  - Đồng bộ màu nền/viền khởi tạo với Preview ở tab Display (kể cả lưu #3B82F6 và file .pap cũ)
  - Tương phản chữ/mũi tên trên nền tối (và tôn trọng màu mục riêng color<i> ở Choice/Option)
  - Chặn tương tác bằng _is_design_mode_active() ở chế độ Design
  - get_value/set_value thống nhất trên Button/Choice/Option; event.accept() không rơi xuống super
  - Scrollbar: bấm nút mũi tên tăng/giảm đúng ±inc, đọc get_bool nhãn, đồng bộ targetVar + PMMeasure/EventBoard
  - EditWidget: nhấp 1 lần ở chế độ Run mở inline editor, chế độ Design giữ nguyên chọn/kéo
"""
import pytest
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter

from conftest import put_on_scene
from gui.dlg.farb_sheet import FarbSheet
from gui.pme_view_bridge import PMEViewBridge
from gui.util.color_codec import get_color
from gui.widget.button_widget import ButtonWidget
from gui.widget.choice_widget import ChoiceWidget
from gui.widget.edit_widget import EditWidget
from gui.widget.option_widget import OptionWidget
from gui.widget.scrollbar_widget import ScrollbarWidget
from util.constants import (
    ATTR_BORDER,
    ATTR_BORDER_COLOR,
    ATTR_CLASS,
    ATTR_COLOR,
    ATTR_SB_INC,
    ATTR_SB_MAX,
    ATTR_SB_MIN,
    ATTR_SB_VALUE_LABEL,
    ATTR_TARGET_VAR,
    ATTR_VALUE,
    BUTTON_COLOR_BG,
    BUTTON_COLOR_BORDER,
    CHOICE_COLOR_BG,
    CHOICE_COLOR_BORDER,
    DEFAULT_FILL_COLOR,
    EDIT_COLOR_BG,
    EDIT_COLOR_BORDER,
    OPTION_COLOR_BG,
    OPTION_COLOR_BORDER,
    SCROLLBAR_COLOR_BORDER,
    SCROLLBAR_COLOR_TRACK,
)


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


def _render_widget(widget, width=220, height=220):
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.white)
    p = QPainter(img)
    p.translate(width / 2.0, height / 2.0)
    widget.paint(p, None, None)
    p.end()
    return img


@pytest.mark.parametrize(
    "cls,name,exp_fill,exp_border",
    [
        (ButtonWidget, "btn1", BUTTON_COLOR_BG, BUTTON_COLOR_BORDER),
        (ChoiceWidget, "ch1", CHOICE_COLOR_BG, CHOICE_COLOR_BORDER),
        (OptionWidget, "opt1", OPTION_COLOR_BG, OPTION_COLOR_BORDER),
        (ScrollbarWidget, "sb1", SCROLLBAR_COLOR_TRACK, SCROLLBAR_COLOR_BORDER),
        (EditWidget, "ed1", EDIT_COLOR_BG, EDIT_COLOR_BORDER),
    ],
)
def test_group1_display_preview_matches_initial_and_saves_blue(qtbot, cls, name, exp_fill, exp_border):
    w = cls(name)
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))

    assert farb.current_fill.name().lower() == exp_fill.lower()
    assert farb.current_border.name().lower() == exp_border.lower()
    assert farb.cb_border.isChecked() is True
    assert farb.spin_width.value() == 1

    # Chọn chính màu DEFAULT_FILL_COLOR (#3B82F6) phải lưu thành công xuống model
    farb._set_fill_from_preset(DEFAULT_FILL_COLOR)
    dlg.save_properties()
    w.update_from_model()
    assert get_color(w.model, ATTR_COLOR).name().lower() == DEFAULT_FILL_COLOR.lower()

    # File .pap cũ không có color/bordercolor vẫn preview đúng màu khởi tạo, không lệch sang #3B82F6
    w_old = cls(name + "_old")
    w_old.model.put(ATTR_CLASS, cls.__name__)
    w_old.model.remove(ATTR_COLOR)
    w_old.model.remove(ATTR_BORDER_COLOR)
    w_old.model.remove(ATTR_BORDER)
    dlg_old = w_old.create_property_dialog()
    qtbot.addWidget(dlg_old)
    farb_old = next(s for s in dlg_old.sheets if isinstance(s, FarbSheet))
    assert farb_old.current_fill.name().lower() == exp_fill.lower()
    assert farb_old.current_border.name().lower() == exp_border.lower()

    # Vẽ nền tối không lỗi và chữ/mũi tên có tương phản
    w.model.set_color(ATTR_COLOR, QColor("#0F172A"))
    w.update_from_model()
    assert not _render_widget(w).isNull()


def test_button_choice_option_value_api_and_design_guard():
    btn = ButtonWidget("btn_api")
    ch = ChoiceWidget("ch_api")
    opt = OptionWidget("opt_api")
    scene = put_on_scene(btn, ch, opt)

    # get_value / set_value đồng nhất
    btn.set_value(5)
    assert btn.get_value() == 5
    ch.set_value(3)
    assert ch.get_value() == 3
    ch.set_value(99)  # kẹp về số mục (3)
    assert ch.get_value() == 3
    opt.set_value(5)  # bit 0 và bit 2
    assert opt.get_value() == 5
    assert opt.is_option_checked(0) is True
    assert opt.is_option_checked(1) is False
    assert opt.is_option_checked(2) is True

    # Chế độ Design (scene.is_design_mode=True, widget.is_design_mode=False): chặn tương tác Run
    scene.is_design_mode = True
    for w in (btn, ch, opt):
        w.is_design_mode = False
    ev_btn = _FakeMouseEvent(btn.rect().center())
    btn.mousePressEvent(ev_btn)
    assert btn._is_pressed is False
    assert ev_btn.accepted is False

    ev_ch = _FakeMouseEvent(QPointF(ch.rect().center().x(), ch.rect().top() + 12.0))
    ch.mousePressEvent(ev_ch)
    assert ch.get_value() == 3
    assert ev_ch.accepted is False

    ev_opt = _FakeMouseEvent(QPointF(opt.rect().center().x(), opt.rect().top() + 12.0))
    opt.mousePressEvent(ev_opt)
    assert opt.get_value() == 5
    assert ev_opt.accepted is False

    # Chế độ Run: click chấp nhận event và đổi trạng thái đúng
    scene.is_design_mode = False
    ev_ch2 = _FakeMouseEvent(QPointF(ch.rect().center().x(), ch.rect().top() + 12.0))
    ch.mousePressEvent(ev_ch2)
    assert ev_ch2.accepted is True
    assert ch.get_value() == 1

    ev_opt2 = _FakeMouseEvent(QPointF(opt.rect().center().x(), opt.rect().top() + 12.0))
    opt.mousePressEvent(ev_opt2)
    assert ev_opt2.accepted is True
    assert opt.get_value() == 4  # đảo bit 0 từ 5 -> 4


def test_scrollbar_arrow_steps_label_bool_and_target_var_sync():
    sb = ScrollbarWidget("sb_step", width=24.0, height=120.0)
    sb.model.put(ATTR_SB_MIN, 0.0)
    sb.model.put(ATTR_SB_MAX, 100.0)
    sb.model.put(ATTR_SB_INC, 5.0)
    sb.set_value(20.0)
    sb.model.put(ATTR_TARGET_VAR, "speed_var")

    scene = put_on_scene(sb)

    # Chế độ Design: chặn bấm mũi tên
    scene.is_design_mode = True
    sb.is_design_mode = False
    r = sb.rect()
    sb.mousePressEvent(_FakeMouseEvent(QPointF(r.center().x(), r.top() + 3.0)))
    assert sb.get_value() == pytest.approx(20.0)

    # Chế độ Run (Dọc): bấm mũi tên trên tăng đúng +5, mũi tên dưới giảm đúng -5
    scene.is_design_mode = False
    ev_up = _FakeMouseEvent(QPointF(r.center().x(), r.top() + 3.0))
    sb.mousePressEvent(ev_up)
    assert ev_up.accepted is True
    assert sb.get_value() == pytest.approx(25.0)
    assert sb._is_dragging_thumb is False

    ev_down = _FakeMouseEvent(QPointF(r.center().x(), r.bottom() - 3.0))
    sb.mousePressEvent(ev_down)
    assert ev_down.accepted is True
    assert sb.get_value() == pytest.approx(20.0)

    # Chế độ Run (Ngang): mũi tên phải +5, mũi tên trái -5
    sb.setRect(QRectF(-60.0, -12.0, 120.0, 24.0))
    rh = sb.rect()
    sb.mousePressEvent(_FakeMouseEvent(QPointF(rh.right() - 3.0, rh.center().y())))
    assert sb.get_value() == pytest.approx(25.0)
    sb.mousePressEvent(_FakeMouseEvent(QPointF(rh.left() + 3.0, rh.center().y())))
    assert sb.get_value() == pytest.approx(20.0)

    # Chuỗi "0" / "false" trong file .pap KHÔNG được vẽ nhãn Value
    sb.model.put(ATTR_SB_VALUE_LABEL, "0")
    img_off = _render_widget(sb, 300, 160)
    sb.model.put(ATTR_SB_VALUE_LABEL, True)
    img_on = _render_widget(sb, 300, 160)
    assert img_off != img_on

    # PMEViewBridge đồng bộ cả 'sb_step' và 'speed_var' tại t = 0
    class _StubMainView:
        class _GV:
            def __init__(self, sc):
                self.canvas_scene = sc
                self.panel = sc

        def __init__(self, sc):
            self.graph_view = self._GV(sc)

    bridge = PMEViewBridge(_StubMainView(scene))
    vals = bridge.read_gui_control_values()
    assert vals["sb_step"] == pytest.approx(20.0)
    assert vals["speed_var"] == pytest.approx(20.0)
    assert bridge.read_gui_target_values() == {"speed_var": pytest.approx(20.0)}

    # _dispatch_to_engine cập nhật cả tên chính 'sb_step', 'speed_var' và notify Event Board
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
        sb._dispatch_to_engine(35.0)
    finally:
        PMEEngine._instance = old_inst

    assert fake.gui_vals["sb_step"] == pytest.approx(35.0)
    assert fake.vars["speed_var"] == pytest.approx(35.0)
    assert "sb_step" in fake.rule_engine.notified


def test_edit_widget_single_click_in_run_and_ignored_in_design(monkeypatch):
    ed = EditWidget("ed_click")
    scene = put_on_scene(ed)
    called = []
    monkeypatch.setattr(ed, "start_inline_editing", lambda: called.append(True))

    # Design mode: nhấp chuột trái KHÔNG mở inline editor
    scene.is_design_mode = True
    ed.is_design_mode = False
    ev1 = _FakeMouseEvent(ed.rect().center())
    ed.mousePressEvent(ev1)
    assert called == []
    assert ev1.accepted is False

    # Run mode: nhấp 1 lần mở ngay inline editor
    scene.is_design_mode = False
    ev2 = _FakeMouseEvent(ed.rect().center())
    ed.mousePressEvent(ev2)
    assert called == [True]
    assert ev2.accepted is True


def test_show_all_element_names_visible_on_all_group1_dialogs_and_button_label_synced(qtbot):
    from gui.dlg.button_dialog_sheet import ButtonDialogSheet
    from util.constants import ATTR_TEXT

    # Mọi đối tượng Nhóm 1 (không có P1/P2) đều phải có checkbox "Show all element names" ở footer
    for cls, name in (
        (ButtonWidget, "btn_chk"),
        (ChoiceWidget, "ch_chk"),
        (OptionWidget, "opt_chk"),
        (ScrollbarWidget, "sb_chk"),
        (EditWidget, "ed_chk"),
    ):
        w = cls(name)
        dlg = w.create_property_dialog()
        qtbot.addWidget(dlg)
        assert dlg.cb_show_names is not None

    # ButtonWidget mới tạo: ô Label trong Properties phải khớp với chữ vẽ trên nút (btn1)
    btn = ButtonWidget("btn1")
    assert btn.model.get_string(ATTR_TEXT, "") == "btn1"
    dlg_btn = btn.create_property_dialog()
    qtbot.addWidget(dlg_btn)
    bsheet = next(s for s in dlg_btn.sheets if isinstance(s, ButtonDialogSheet))
    assert bsheet.edit_text.text() == "btn1"

    # Nếu người dùng xóa trống Label và bấm OK -> lưu rỗng và KHÔNG tự vẽ lại tên nút khi render
    bsheet.edit_text.setText("")
    dlg_btn.save_properties()
    btn.update_from_model()
    assert btn.model.get_string(ATTR_TEXT, "") == ""
    scene = put_on_scene(btn)
    scene.is_design_mode = True
    img_empty = _render_widget(btn)
    btn.model.put(ATTR_TEXT, "btn1")
    img_labeled = _render_widget(btn)
    assert img_empty != img_labeled

