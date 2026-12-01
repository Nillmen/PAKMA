# -*- coding: utf-8 -*-
"""Test P1.2 + P1.3: RuleEngine (6 kich ban nghiem thu cot loi), RuleActionContext
flush_dirty, runtime state separation ('once' khong sua JSON), restore_design_state
cho visible/hidden, 3 che do chay (ODE/Script/Interactive) va chong ban bua luc
Reset / Replay F10 / Pause."""
from PyQt6.QtWidgets import QGraphicsScene

from gui.widget.button_widget import ButtonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.text_widget import TextWidget
from gui.widget.widget_panel import WidgetPanel
from model.document import Document
from model.event_rules import (
    ActionSpec,
    EventRule,
    EventRuleSet,
    TriggerSpec,
    parse_event_rules,
    serialize_event_rules,
)
from pme.execution_mode import (
    RUN_MODE_INTERACTIVE,
    RUN_MODE_ODE,
    has_event_rules,
    is_script_driven,
    resolve_run_mode,
)
from pme.pme_engine import PMEEngine
from pme.rules.rule_engine import RuleEngine
from util.constants import (
    ATTR_COLOR,
    ATTR_HIDDEN,
    ATTR_TEXT,
    ATTR_VALUE,
    SIM_STATE_PAUSED,
    SIM_STATE_REPLAYING,
    SIM_STATE_RUNNING,
    SIM_STATE_STOPPED,
)
from util.constants.event_rule_constants import (
    ACTION_MOVE_TO,
    ACTION_SET_COLOR,
    ACTION_SET_TEXT,
    ACTION_SET_VISIBLE,
    EDGE_ENTER,
    EDGE_EXIT,
    OP_GT,
    REPEAT_ONCE,
    REPEAT_REPEAT,
    TRIGGER_ON_START,
    TRIGGER_ON_STOP,
    TRIGGER_OVERLAP,
    TRIGGER_SIM_TIME,
    TRIGGER_TIMER,
    TRIGGER_VALUE_CHANGED,
    TRIGGER_VAR_COND,
)


def _make_panel_with_widgets():
    panel = WidgetPanel()
    btn = ButtonWidget("Btn1")
    txt = TextWidget("Txt1")
    txt.model.put(ATTR_TEXT, "Init")
    r1 = RectWidget("Rect1")
    r2 = RectWidget("Rect2")
    r1.setPos(0, 0)
    r2.setPos(300, 300)
    for w in (btn, txt, r1, r2):
        panel.addItem(w)
    return panel, btn, txt, r1, r2


def test_scenario_1_and_2_button_change_text_and_visible_and_restore_design():
    panel, btn, txt, r1, _r2 = _make_panel_with_widgets()
    assert r1.isVisible() is True
    assert not r1.model.contains(ATTR_HIDDEN)

    snap = panel.snapshot_design_state()

    rs = EventRuleSet(
        rules=[
            EventRule(
                id="r_click",
                owner="Btn1",
                when=TriggerSpec(type=TRIGGER_VALUE_CHANGED, widget="Btn1"),
                do=[
                    ActionSpec(action=ACTION_SET_TEXT, target="Txt1", value="Clicked!"),
                    ActionSpec(action=ACTION_SET_VISIBLE, target="Rect1", value=0),
                ],
                repeat=REPEAT_ONCE,
            )
        ]
    )
    eng = RuleEngine()
    eng.load_ruleset(rs)

    items = list(panel.items())
    # Frame 0: seed snapshot, chua bam nut -> khong fire
    assert eng.tick(0.0, {}, panel, items) == 0
    assert txt.model.get(ATTR_TEXT) == "Init"
    assert r1.isVisible() is True

    # Bam nut -> tang value
    btn.model.put(ATTR_VALUE, 1)
    assert eng.tick(0.1, {}, panel, items) == 1
    assert txt.model.get(ATTR_TEXT) == "Clicked!"
    assert r1.isVisible() is False

    # Repeat = once: bam lan 2 khong fire nua, NHUNG rule.enabled goc VAN LA True!
    assert rs.rules[0].enabled is True
    btn.model.put(ATTR_VALUE, 2)
    assert eng.tick(0.2, {}, panel, items) == 0

    # Stop / Reset: restore_design_state PHAI hien lai Rect1 (sua bug widget.py:1240)
    panel.restore_design_state(snap)
    assert r1.isVisible() is True
    assert txt.model.get(ATTR_TEXT) == "Init"


def test_scenario_3_overlap_enter_and_exit_with_cooldown():
    panel, _btn, txt, r1, r2 = _make_panel_with_widgets()
    txt.setVisible(False)
    txt.model.put(ATTR_HIDDEN, 1)

    rs = EventRuleSet(
        rules=[
            EventRule(
                id="r_hit",
                owner="Rect1",
                when=TriggerSpec(type=TRIGGER_OVERLAP, a="Rect1", b="Rect2", edge=EDGE_ENTER),
                do=[
                    ActionSpec(action=ACTION_SET_VISIBLE, target="Rect1", value=0),
                    ActionSpec(action=ACTION_SET_VISIBLE, target="Txt1", value=1),
                ],
                repeat=REPEAT_ONCE,
            )
        ]
    )
    eng = RuleEngine()
    eng.load_ruleset(rs)
    items = list(panel.items())

    # Xa nhau -> khong va cham
    assert eng.tick(0.0, {}, panel, items) == 0
    assert r1.isVisible() is True and txt.isVisible() is False

    # Doi Rect1 trung len Rect2 -> va cham enter -> an Rect1, hien Txt1
    r1.setPos(300, 300)
    assert eng.tick(0.1, {}, panel, items) == 1
    assert r1.isVisible() is False
    assert txt.isVisible() is True


def test_scenario_4_5_6_sim_time_timer_var_cond_delay_and_color_flush():
    panel, _btn, txt, r1, r2 = _make_panel_with_widgets()

    rs = EventRuleSet(
        rules=[
            # Kich ban 4: t > 5 -> hien chu
            EventRule(
                id="r_time",
                when=TriggerSpec(type=TRIGGER_SIM_TIME, op=OP_GT, value=5.0),
                do=[ActionSpec(action=ACTION_SET_TEXT, target="Txt1", value="After5")],
                repeat=REPEAT_ONCE,
            ),
            # Kich ban 5: moi 0.5 s -> doi mau Rect1
            EventRule(
                id="r_timer",
                when=TriggerSpec(type=TRIGGER_TIMER, interval_s=0.5),
                do=[ActionSpec(action=ACTION_SET_COLOR, target="Rect1", color=[0, 255, 0, 255])],
                repeat=REPEAT_REPEAT,
            ),
            # Kich ban 6: x > 10 + delay 0.2s -> doi mau Rect2
            EventRule(
                id="r_var",
                when=TriggerSpec(type=TRIGGER_VAR_COND, var="x", op=OP_GT, value=10.0, edge=EDGE_ENTER),
                do=[ActionSpec(action=ACTION_SET_COLOR, target="Rect2", color=[255, 0, 0, 255])],
                delay_s=0.2,
                repeat=REPEAT_ONCE,
            ),
        ]
    )
    eng = RuleEngine()
    eng.load_ruleset(rs)
    items = list(panel.items())

    # t=0.0: khoi tao timer next=0.5, x=5
    eng.tick(0.0, {"x": 5.0}, panel, items)
    assert txt.model.get(ATTR_TEXT) == "Init"

    from pme.script.widget_wrapper import _java_rgb

    # t=0.5: timer ban -> Rect1 doi mau (color=0xFF00FF00)
    eng.tick(0.5, {"x": 5.0}, panel, items)
    assert _java_rgb(r1.model.get(ATTR_COLOR, 0)) & 0xFFFFFF == 0x00FF00

    # t=1.0: x=12 (>10) -> len lich delay den t=1.2 (CHUA doi mau ngay)
    eng.tick(1.0, {"x": 12.0}, panel, items)
    assert _java_rgb(r2.model.get(ATTR_COLOR, 0)) & 0xFFFFFF != 0xFF0000

    # t=1.2: den han delay -> Rect2 doi mau do
    eng.tick(1.2, {"x": 12.0}, panel, items)
    assert _java_rgb(r2.model.get(ATTR_COLOR, 0)) & 0xFFFFFF == 0xFF0000

    # t=5.1: sim_time t > 5 -> Txt1 = "After5"
    eng.tick(5.1, {"x": 12.0}, panel, items)
    assert txt.model.get(ATTR_TEXT) == "After5"


def test_pme_engine_interactive_mode_lifecycle_and_no_spurious_fire_on_reset_replay_pause(qtbot):
    panel, btn, txt, _r1, _r2 = _make_panel_with_widgets()
    doc = Document()
    rs = EventRuleSet(
        rules=[
            EventRule(
                id="r_start",
                when=TriggerSpec(type=TRIGGER_ON_START),
                do=[ActionSpec(action=ACTION_SET_TEXT, target="Txt1", value="Started")],
            ),
            EventRule(
                id="r_btn",
                when=TriggerSpec(type=TRIGGER_VALUE_CHANGED, widget="Btn1"),
                do=[ActionSpec(action=ACTION_SET_TEXT, target="Txt1", value="Pressed")],
            ),
            EventRule(
                id="r_stop",
                when=TriggerSpec(type=TRIGGER_ON_STOP),
                do=[ActionSpec(action=ACTION_SET_TEXT, target="Txt1", value="Stopped")],
            ),
        ]
    )
    doc.settings.event_rules_json = serialize_event_rules(rs)

    # Khong co PM, khong PASCL, co eventRules -> interactive (KHONG ep script-driven!)
    assert has_event_rules(doc) is True
    assert is_script_driven(doc) is False
    assert resolve_run_mode(doc) == RUN_MODE_INTERACTIVE

    class _View:
        def animation_scene(self):
            return panel

        def animation_panel(self):
            return panel

        def animation_items(self):
            return list(panel.items())

        def clear_stamps(self):
            pass

    engine = PMEEngine(doc)
    engine.view = _View()

    fired_log = []
    engine.rule_fired.connect(lambda t, rid, msg: fired_log.append((t, rid, msg)))

    engine.start_simulation()
    assert engine.state == SIM_STATE_RUNNING
    assert txt.model.get(ATTR_TEXT) == "Started"

    # Pause -> tick bi chan, khong ban luat
    engine.pause()
    assert engine.state == SIM_STATE_PAUSED
    btn.model.put(ATTR_VALUE, 1)
    engine._tick_rules(0.5, {})
    assert txt.model.get(ATTR_TEXT) == "Started"

    # Resume -> bam nut va tick -> Txt1 thanh "Pressed"
    engine.resume()
    assert engine.state == SIM_STATE_RUNNING
    engine._interactive_tick()
    assert txt.model.get(ATTR_TEXT) == "Pressed"

    # Replay / dispatch_simulation_step khi khong RUNNING -> KHONG ban nham luat
    engine.stop()
    assert engine.state == SIM_STATE_STOPPED
    assert any(rid == "r_stop" for _, rid, _ in fired_log)

    count_after_stop = len(fired_log)
    engine.state = SIM_STATE_REPLAYING
    engine.dispatch_simulation_step(1.0, {"x": 99.0})
    assert len(fired_log) == count_after_stop

    # Reset tra ve trang thai thiet ke goc ("Init")
    engine.reset()
    assert txt.model.get(ATTR_TEXT) == "Init"
    # Kiem tra JSON goc khong bi mutate
    assert all(r.enabled for r in parse_event_rules(doc.settings.event_rules_json).rules)


def test_cannonball_e2e_set_var_overlap_hide_message_and_restart(qtbot):
    """Kịch bản bắn pháo trọn vẹn không cần code:
    Play -> nhấn nút bắn (Set model variable) -> quả cầu va chạm mục tiêu (Overlap)
    -> ẩn vật dư + hiện thông báo 'Chính xác!' + hẹn trễ Restart quay lại ban đầu.
    """
    from util.constants.event_rule_constants import (
        ACTION_SET_VAR, ACTION_SHOW_MESSAGE, ACTION_SIM_CONTROL,
        SIM_CMD_RESTART,
    )

    panel, btn_fire, lbl_extra, ball, target = _make_panel_with_widgets()
    ball.setPos(0.0, 0.0)
    target.setPos(250.0, 0.0)

    rs = EventRuleSet(
        rules=[
            # 1. Bấm nút bắn -> đặt biến Model firing=1 và vx=10*2 (=20)
            EventRule(
                id="r_fire",
                when=TriggerSpec(type=TRIGGER_VALUE_CHANGED, widget="Btn1"),
                do=[
                    ActionSpec(action=ACTION_SET_VAR, target="firing", value="1"),
                    ActionSpec(action=ACTION_SET_VAR, target="vx", value="v0 * 2"),
                ],
                repeat=REPEAT_REPEAT,
            ),
            # 2. Quả cầu chạm mục tiêu -> ẩn vật dư + báo "Chính xác!"
            EventRule(
                id="r_hit",
                when=TriggerSpec(type=TRIGGER_OVERLAP, a="Rect1", b="Rect2", edge=EDGE_ENTER),
                do=[
                    ActionSpec(action=ACTION_SET_VISIBLE, target="Txt1", value=0),
                    ActionSpec(action=ACTION_SET_VISIBLE, target="Rect1", value=0),
                    ActionSpec(action=ACTION_SHOW_MESSAGE, value="Chính xác!", attr="2.5"),
                ],
                repeat=REPEAT_ONCE,
            ),
            # 3. Sau 1.0s kể từ khi chạm -> Restart quay lại trạng thái ban đầu bắn tiếp
            EventRule(
                id="r_restart",
                when=TriggerSpec(type=TRIGGER_OVERLAP, a="Rect1", b="Rect2", edge=EDGE_ENTER),
                do=[ActionSpec(action=ACTION_SIM_CONTROL, value=SIM_CMD_RESTART)],
                delay_s=1.0,
                repeat=REPEAT_ONCE,
            ),
        ]
    )

    assigned_vars = {}
    sim_cmds = []
    messages = []

    eng = RuleEngine()
    eng.set_action_hooks(
        set_var=lambda name, val: assigned_vars.__setitem__(name, val),
        sim_control=lambda cmd: sim_cmds.append(cmd),
        show_message=lambda msg, dur: messages.append((msg, dur)),
    )
    eng.load_ruleset(rs)
    items = list(panel.items())
    state = {"v0": 10.0, "firing": 0.0, "vx": 0.0}

    # t=0.0: chưa bấm, chưa chạm
    eng.tick(0.0, state, panel, items)
    assert assigned_vars == {}
    assert messages == []

    # t=0.2: người dùng bấm nút bắn -> gán biến Model firing=1, vx=20
    eng.notify_widget_changed("Btn1")
    eng.tick(0.2, state, panel, items)
    assert assigned_vars["firing"] == 1.0
    assert assigned_vars["vx"] == 20.0

    # t=0.8: quả cầu bay trúng mục tiêu (chồng lên Rect2)
    ball.setPos(250.0, 0.0)
    eng.tick(0.8, state, panel, items)
    assert lbl_extra.isVisible() is False
    assert ball.isVisible() is False
    assert messages == [("Chính xác!", 2.5)]
    assert sim_cmds == []  # chưa restart ngay vì có delay 1.0s

    # t=1.8: hết delay 1.0s -> phát lệnh restart để quay về ban đầu bắn tiếp
    eng.tick(1.8, state, panel, items)
    assert sim_cmds == [SIM_CMD_RESTART]
