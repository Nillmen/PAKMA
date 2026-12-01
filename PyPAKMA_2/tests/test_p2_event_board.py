# -*- coding: utf-8 -*-
"""Test P2: EventBoardFrame non-modal, Behavior presets (6 mau), RuleEditorWidget,
Undo/Redo qua CommandProcessor, EventLogWidget, va Canvas picker (Y-len 0.9.0)."""
from PyQt6.QtCore import QPointF, Qt

from gui.events.behavior_presets import BEHAVIOR_PRESETS, create_preset_rule
from gui.events.event_board_frame import EventBoardFrame
from gui.widget.button_widget import ButtonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.text_widget import TextWidget
from gui.widget.widget_panel import WidgetPanel
from model.document import Document
from model.event_rules import parse_event_rules
from pme.pme_engine import PMEEngine
from util.constants import ATTR_TEXT


def _setup_board(qtbot):
    doc = Document()
    panel = WidgetPanel()
    btn = ButtonWidget("Btn1")
    txt = TextWidget("Txt1")
    txt.model.put(ATTR_TEXT, "Before")
    r1 = RectWidget("Rect1")
    r2 = RectWidget("Rect2")
    for w in (btn, txt, r1, r2):
        panel.addItem(w)
    engine = PMEEngine(doc)
    board = EventBoardFrame(doc=doc, panel=panel, pme_engine=engine)
    qtbot.addWidget(board)
    return doc, panel, engine, board, btn, txt, r1, r2


def test_all_6_behavior_presets_create_valid_rules():
    assert len(BEHAVIOR_PRESETS) == 7
    for key, _i18n_k, _lbl in BEHAVIOR_PRESETS:
        rule = create_preset_rule(key, widget_names=["Btn1", "Rect1", "Txt1"], var_names=["x"])
        assert rule.id
        assert rule.do
        assert rule.enabled is True


def test_event_board_crud_undo_redo_and_test_button(qtbot):
    doc, panel, engine, board, _btn, txt, _r1, _r2 = _setup_board(qtbot)

    # Non-modal Tool window
    assert not board.isModal()
    assert board.windowFlags() & Qt.WindowType.Tool

    # Them 1 mau preset click_text -> di qua CommandProcessor (co the Undo/Redo)
    rule = board.add_preset_rule("click_text")
    assert len(parse_event_rules(doc.settings.event_rules_json).rules) == 1
    assert board.table.rowCount() == 1
    assert panel.command_processor.can_undo()

    # Sua noi dung trong editor -> Apply -> nut Test thuc thi ngay
    board.editor._action_rows[0].cmb_target.setCurrentText("Txt1")
    board.editor._action_rows[0].edit_val.setText("Hello No-code!")
    board.apply_editor_to_selected_rule()

    executed = board.test_selected_rule()
    assert executed == 1
    assert txt.model.get(ATTR_TEXT) == "Hello No-code!"
    assert len(board.event_log.entries()) >= 1

    # Undo 2 lan (edit + add) -> rong -> Redo -> quay lai
    assert panel.command_processor.undo() is True
    assert panel.command_processor.undo() is True
    assert doc.settings.event_rules_json == ""
    assert board.table.rowCount() == 0

    assert panel.command_processor.redo() is True
    assert board.table.rowCount() == 1

    # Xoa luat -> bang trong
    board.delete_selected_rule()
    assert board.table.rowCount() == 0
    assert rule.id


def test_event_board_owner_filter_and_compact_mode(qtbot):
    _doc, _panel, _engine, board, _btn, _txt, _r1, _r2 = _setup_board(qtbot)

    board.add_preset_rule("click_text")
    board.add_preset_rule("blink_color")
    assert board.table.rowCount() == 2

    board.set_owner_filter("NonExistentWidget")
    assert board.table.rowCount() == 0

    board.set_owner_filter("")
    assert board.table.rowCount() == 2

    board.btn_compact.setChecked(True)
    assert board.bottom_tabs.isHidden() is True
    board.btn_compact.setChecked(False)
    assert board.bottom_tabs.isHidden() is False


def test_widget_panel_canvas_pick_point_y_up_and_widget():
    panel = WidgetPanel()
    r1 = RectWidget("Rect1")
    r1.setPos(100, -50)
    panel.addItem(r1)

    picked = []

    class _FakeMouseEvent:
        def __init__(self, pos: QPointF):
            self._pos = pos
            self._accepted = False

        def button(self):
            return Qt.MouseButton.LeftButton

        def scenePos(self):
            return self._pos

        def accept(self):
            self._accepted = True

    # 1. Pick point: scene y = -50 -> user y = +50 (quy uoc Y-len 0.9.0)
    panel.request_canvas_pick("point", lambda pt: picked.append(("pt", pt)))
    ev1 = _FakeMouseEvent(QPointF(120.0, -50.0))
    panel.mousePressEvent(ev1)
    assert ev1._accepted is True
    assert picked[-1] == ("pt", (120.0, 50.0))
    assert panel._pick_request is None

    # 2. Pick widget
    panel.request_canvas_pick("widget", lambda nm: picked.append(("w", nm)))
    ev2 = _FakeMouseEvent(QPointF(100.0, -50.0))
    panel.mousePressEvent(ev2)
    assert ev2._accepted is True
    assert picked[-1] == ("w", "Rect1")


def test_ux_dirty_auto_apply_live_test_reset_preview_and_duplicate(qtbot):
    doc, panel, _engine, board, _btn, txt, r1, _r2 = _setup_board(qtbot)

    # 1. Preset click_hide dung toggle_visible: doi target tu Rect1 sang Rect2 -> dirty
    board.add_preset_rule("click_hide")
    board.editor._action_rows[0].cmb_target.setCurrentText("Rect2")
    # Chua bam Apply -> nut Apply phai co dau '*' va _editor_dirty=True
    assert board._editor_dirty is True
    assert "*" in board.btn_apply.text()

    # Nut Test chay TRUC TIEP ban dang sua trong editor (Rect2, ke ca chua Apply) & hien Reset preview
    assert _r2.isVisible() is True
    assert board.test_selected_rule() == 1
    assert _r2.isVisible() is False
    assert board.btn_reset_preview.isHidden() is False

    # Bam Reset preview -> Rect2 quay ve trang thai thiet ke (hien lai)
    board.reset_preview()
    assert _r2.isVisible() is True
    assert board.btn_reset_preview.isHidden() is True

    # 2. Chuyen sang luat moi / Duplicate -> auto-apply ban sua dang do (khong mat cong!)
    board.editor._action_rows[0].cmb_target.setCurrentText("Txt1")
    assert board._editor_dirty is True
    cloned = board.duplicate_selected_rule()
    assert cloned is not None
    rules = parse_event_rules(doc.settings.event_rules_json).rules
    assert len(rules) == 2
    assert rules[0].do[0].target == "Txt1"
    assert rules[1].id != rules[0].id
    assert rules[1].do[0].target == "Txt1"


def test_ux_toggle_color_blinks_between_two_colors(qtbot):
    from pme.script.widget_wrapper import _java_rgb
    from util.constants import ATTR_COLOR

    _doc, panel, _engine, board, _btn, _txt, r1, _r2 = _setup_board(qtbot)
    board.add_preset_rule("blink_color")
    board.editor._action_rows[0].cmb_target.setCurrentText("Rect1")
    board.apply_editor_to_selected_rule()

    # Lan 1: chuyen sang mau A (do 0xDC2626)
    board.test_selected_rule()
    c1 = _java_rgb(r1.model.get(ATTR_COLOR, 0)) & 0xFFFFFF
    assert c1 == 0xDC2626

    # Lan 2: dao sang mau B (xanh la 0x22C55E)
    board.test_selected_rule()
    c2 = _java_rgb(r1.model.get(ATTR_COLOR, 0)) & 0xFFFFFF
    assert c2 == 0x22C55E

    # Lan 3: dao lai mau A
    board.test_selected_rule()
    c3 = _java_rgb(r1.model.get(ATTR_COLOR, 0)) & 0xFFFFFF
    assert c3 == 0xDC2626


def test_ux_on_change_sheet_shows_event_board_count_badge(qtbot):
    from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
    from gui.dlg.property_dialog import PropertyDialog
    from model.event_rules import EventRuleSet, serialize_event_rules

    doc = Document()
    r1 = create_preset_rule("click_text", widget_names=["btn1", "txt1"], owner="btn1")
    r2 = create_preset_rule("click_hide", widget_names=["btn1", "rect1"], owner="btn1")
    doc.settings.event_rules_json = serialize_event_rules(EventRuleSet(rules=[r1, r2]))

    btn = ButtonWidget("btn1")
    btn.model.doc = doc
    btn.model.put("script", "beep();")  # Legacy script -> tab Event script hiện ra
    dlg = PropertyDialog(btn.model, widget=btn)
    sheet = OnChangeScriptSheet(owner=dlg)
    dlg.add_sheet(sheet)
    qtbot.addWidget(dlg)

    assert "(2)" in sheet.btn_open_board.text()


def test_event_board_ui_new_actions_round_trip_and_preset(qtbot):
    """RuleEditorWidget + EventBoardFrame hỗ trợ round-trip đủ 3 hành động mới + preset hit_notify_restart."""
    from model.event_rules import (
        ActionSpec, EventRule, EventRuleSet, TriggerSpec,
        parse_event_rules, serialize_event_rules, validate_ruleset,
    )
    from util.constants.event_rule_constants import (
        ACTION_SET_VAR, ACTION_SHOW_MESSAGE, ACTION_SIM_CONTROL,
        SIM_CMD_RESTART, TRIGGER_OVERLAP,
    )

    panel = WidgetPanel()
    ball = RectWidget("ball")
    target = RectWidget("target")
    panel.addItem(ball)
    panel.addItem(target)

    doc = Document()
    board = EventBoardFrame(doc=doc, panel=panel)
    qtbot.addWidget(board)

    # 1. Tạo luật từ preset "hit_notify_restart"
    preset = create_preset_rule("hit_notify_restart", widget_names=["ball", "target"], owner="ball")
    assert any(a.action == ACTION_SHOW_MESSAGE for a in preset.do)
    assert any(a.action == ACTION_SIM_CONTROL and a.value == SIM_CMD_RESTART for a in preset.do)

    # 2. Nạp luật chứa cả 3 hành động mới vào RuleEditorWidget -> build lại khớp 100%
    rule = EventRule(
        id="r_cannon",
        owner="ball",
        when=TriggerSpec(type=TRIGGER_OVERLAP, a="ball", b="target"),
        do=[
            ActionSpec(action=ACTION_SET_VAR, target="firing", value="0"),
            ActionSpec(action=ACTION_SHOW_MESSAGE, value="Chính xác!", attr="3"),
            ActionSpec(action=ACTION_SIM_CONTROL, value=SIM_CMD_RESTART),
        ],
    )
    board.editor.set_choices(["ball", "target"], ["firing", "vx"])
    board.editor.load_rule(rule)
    built = board.editor.build_rule()
    assert len(built.do) == 3
    assert built.do[0].action == ACTION_SET_VAR and built.do[0].target == "firing" and built.do[0].value == "0"
    assert built.do[1].action == ACTION_SHOW_MESSAGE and built.do[1].value == "Chính xác!" and built.do[1].attr == "3"
    assert built.do[2].action == ACTION_SIM_CONTROL and built.do[2].value == SIM_CMD_RESTART

    # 3. Validate không báo thiếu widget cho 3 hành động non-widget
    issues = validate_ruleset(EventRuleSet(rules=[built]), widget_names=["ball", "target"], var_names=["firing", "vx"])
    assert issues == []

    # 4. JSON round-trip sạch sẽ
    raw = serialize_event_rules(EventRuleSet(rules=[built]))
    reparsed = parse_event_rules(raw)
    assert len(reparsed.rules) == 1
    assert [a.action for a in reparsed.rules[0].do] == [ACTION_SET_VAR, ACTION_SHOW_MESSAGE, ACTION_SIM_CONTROL]



