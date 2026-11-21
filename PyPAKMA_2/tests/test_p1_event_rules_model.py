# -*- coding: utf-8 -*-
"""Test P1.1: Schema eventRules v1, round-trip XML __SETTINGS__, validate,
rename widget propagation va ChangeEventRulesCommand Undo/Redo."""
import tempfile
from pathlib import Path

from gui.command.command_processor import CommandProcessor
from gui.command.event_rules_cmd import ChangeEventRulesCommand
from model.document import Document
from model.document_reader import DocumentReader
from model.document_writer import DocumentWriter
from model.event_rules import (
    ActionSpec,
    ConditionSpec,
    EventRule,
    EventRuleSet,
    TriggerSpec,
    parse_event_rules,
    rewrite_ruleset_references,
    serialize_event_rules,
    validate_ruleset,
)
from model.notification_center import NotificationCenter
from util.constants.event_rule_constants import (
    ACTION_MOVE_TO,
    ACTION_SET_COLOR,
    ACTION_SET_TEXT,
    ACTION_SET_VISIBLE,
    ATTR_EVENT_RULES,
    EDGE_ENTER,
    NOTIF_EVENT_RULES_CHANGED,
    OP_GT,
    REPEAT_ONCE,
    TRIGGER_OVERLAP,
    TRIGGER_VALUE_CHANGED,
)


def _sample_ruleset() -> EventRuleSet:
    return EventRuleSet(
        rules=[
            EventRule(
                id="r1",
                owner="Rect1",
                when=TriggerSpec(type=TRIGGER_OVERLAP, a="Rect1", b="Rect2", edge=EDGE_ENTER),
                condition=ConditionSpec(kind="widget", name="Btn1", op=OP_GT, value=0),
                do=[
                    ActionSpec(action=ACTION_SET_VISIBLE, target="Rect1", value=0),
                    ActionSpec(action=ACTION_SET_TEXT, target="Txt1", value="Hit!"),
                    ActionSpec(action=ACTION_SET_COLOR, target="Rect2", color=[255, 0, 0, 255]),
                    ActionSpec(action=ACTION_MOVE_TO, target="Rect2", x=10.5, y=20.0),
                ],
                delay_s=0.25,
                repeat=REPEAT_ONCE,
                cooldown_s=0.5,
                enabled=True,
            )
        ]
    )


def test_schema_roundtrip_and_invalid_json_tolerance():
    rs = _sample_ruleset()
    raw = serialize_event_rules(rs)
    assert '"delay_s":0.25' in raw
    assert '"cooldown_s":0.5' in raw

    loaded = parse_event_rules(raw)
    assert loaded.version == 1
    assert len(loaded.rules) == 1
    r = loaded.rules[0]
    assert r.id == "r1"
    assert r.owner == "Rect1"
    assert r.when.type == TRIGGER_OVERLAP and r.when.a == "Rect1" and r.when.b == "Rect2"
    assert r.condition is not None and r.condition.name == "Btn1"
    assert len(r.do) == 4
    assert r.do[2].color == [255, 0, 0, 255]
    assert r.delay_s == 0.25 and r.cooldown_s == 0.5 and r.repeat == REPEAT_ONCE

    # JSON hong / rong khong bao gio crash
    assert parse_event_rules("").rules == []
    assert parse_event_rules("{bad json").rules == []
    assert serialize_event_rules(EventRuleSet()) == ""


def test_xml_roundtrip_in_settings():
    doc = Document()
    doc.settings.event_rules_json = serialize_event_rules(_sample_ruleset())

    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "rules_roundtrip.pap"
        assert DocumentWriter.write_to_file(doc, str(path)) is True
        loaded = DocumentReader.read_from_file(str(path))
        rs = parse_event_rules(loaded.settings.event_rules_json)
        assert len(rs.rules) == 1
        assert rs.rules[0].do[1].value == "Hit!"


def test_validate_ruleset_catches_missing_widget_and_bad_action():
    rs = _sample_ruleset()
    assert validate_ruleset(rs, widget_names=["Rect1", "Rect2", "Btn1", "Txt1"]) == []

    issues = validate_ruleset(rs, widget_names=["Rect1", "Btn1"])
    codes = {iss.code for iss in issues}
    assert "missing_widget" in codes


def test_document_rename_widget_rewrites_event_rules():
    doc = Document()
    doc.settings.event_rules_json = serialize_event_rules(_sample_ruleset())

    notified = []
    nc = NotificationCenter.default_center()
    cb = lambda name, data: notified.append((name, data))
    nc.add_observer(NOTIF_EVENT_RULES_CHANGED, cb)
    try:
        doc.rename_widget("Rect1", "Ball1")
        rs = parse_event_rules(doc.settings.event_rules_json)
        r = rs.rules[0]
        assert r.owner == "Ball1"
        assert r.when.a == "Ball1"
        assert r.do[0].target == "Ball1"
        assert len(notified) == 1
    finally:
        nc.remove_observer(NOTIF_EVENT_RULES_CHANGED, cb)


def test_change_event_rules_command_undo_redo_and_notifications():
    doc = Document()
    proc = CommandProcessor()

    old_json = doc.settings.event_rules_json
    new_json = serialize_event_rules(
        EventRuleSet(
            rules=[
                EventRule(
                    id="r_btn",
                    owner="Btn1",
                    when=TriggerSpec(type=TRIGGER_VALUE_CHANGED, widget="Btn1"),
                    do=[ActionSpec(action=ACTION_SET_TEXT, target="Txt1", value="OK")],
                )
            ]
        )
    )

    events = []
    nc = NotificationCenter.default_center()
    cb = lambda name, data: events.append((name, data))
    nc.add_observer(NOTIF_EVENT_RULES_CHANGED, cb)
    try:
        cmd = ChangeEventRulesCommand(doc, old_json, new_json)
        assert proc.execute(cmd) is True
        assert doc.settings.event_rules_json == new_json
        assert len(events) == 1

        assert proc.undo() is True
        assert doc.settings.event_rules_json == ""
        assert not doc.settings.contains(ATTR_EVENT_RULES)
        assert len(events) == 2

        assert proc.redo() is True
        assert doc.settings.event_rules_json == new_json
        assert len(events) == 3
    finally:
        nc.remove_observer(NOTIF_EVENT_RULES_CHANGED, cb)
