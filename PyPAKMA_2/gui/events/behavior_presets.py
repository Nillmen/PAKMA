"""
6 mau hanh vi co san (Behavior Palette) - du lieu thuan tra ve EventRule v1.
Khong chua logic engine rieng; chay hoan toan tren RuleEngine.
"""
from __future__ import annotations

from typing import List, Optional, Tuple

from model.event_rules import ActionSpec, EventRule, TriggerSpec
from util.constants.event_rule_constants import (
    ACTION_SET_COLOR,
    ACTION_SET_TEXT,
    ACTION_SET_VISIBLE,
    ACTION_SHOW_MESSAGE,
    ACTION_SIM_CONTROL,
    ACTION_TOGGLE_COLOR,
    ACTION_TOGGLE_VISIBLE,
    EDGE_ENTER,
    OP_GT,
    REPEAT_ONCE,
    REPEAT_REPEAT,
    SIM_CMD_RESTART,
    TRIGGER_OVERLAP,
    TRIGGER_SIM_TIME,
    TRIGGER_TIMER,
    TRIGGER_VALUE_CHANGED,
    TRIGGER_VAR_COND,
)

# (preset_key, i18n_key, default_label)
BEHAVIOR_PRESETS: List[Tuple[str, str, str]] = [
    ("click_text", "events.preset_click_text", "Button click -> change text"),
    ("click_hide", "events.preset_click_hide", "Button click -> toggle show/hide"),
    ("overlap_swap", "events.preset_overlap_swap", "Overlap A-B -> hide A, show B"),
    ("hit_notify_restart", "events.preset_hit_notify_restart", "Hit target (Overlap) -> hide, notify & restart"),
    ("time_show", "events.preset_time_show", "After t > 5s -> show text"),
    ("blink_color", "events.preset_blink_color", "Every 0.5s -> blink color"),
    ("var_color", "events.preset_var_color", "When variable x > 10 -> change color"),
]


def _pick(names: List[str], idx: int, fallback: str) -> str:
    if names and 0 <= idx < len(names):
        return names[idx]
    return names[0] if names else fallback


def create_preset_rule(
    preset_key: str,
    widget_names: Optional[List[str]] = None,
    var_names: Optional[List[str]] = None,
    owner: str = "",
) -> EventRule:
    """Sinh mot EventRule v1 hop le tu mau co san, dien san ten widget neu co."""
    names = [n for n in (widget_names or []) if n]
    vars_ = [v for v in (var_names or []) if v]
    w0 = owner or _pick(names, 0, "Widget1")
    w1 = _pick([n for n in names if n != w0], 0, _pick(names, 1, "Widget2"))
    w2 = _pick([n for n in names if n not in (w0, w1)], 0, w1)
    v0 = vars_[0] if vars_ else "x"

    if preset_key == "click_text":
        return EventRule(
            name="",
            owner=w0,
            when=TriggerSpec(type=TRIGGER_VALUE_CHANGED, widget=w0),
            do=[ActionSpec(action=ACTION_SET_TEXT, target=w1, value="Clicked!")],
            repeat=REPEAT_REPEAT,
        )
    if preset_key == "click_hide":
        return EventRule(
            name="",
            owner=w0,
            when=TriggerSpec(type=TRIGGER_VALUE_CHANGED, widget=w0),
            do=[ActionSpec(action=ACTION_TOGGLE_VISIBLE, target=w1)],
            repeat=REPEAT_REPEAT,
        )
    if preset_key == "overlap_swap":
        return EventRule(
            name="",
            owner=w0,
            when=TriggerSpec(type=TRIGGER_OVERLAP, a=w0, b=w1, edge=EDGE_ENTER),
            do=[
                ActionSpec(action=ACTION_SET_VISIBLE, target=w0, value=0),
                ActionSpec(action=ACTION_SET_VISIBLE, target=w2, value=1),
            ],
            repeat=REPEAT_ONCE,
            cooldown_s=0.3,
        )
    if preset_key == "hit_notify_restart":
        return EventRule(
            name="",
            owner=w0,
            when=TriggerSpec(type=TRIGGER_OVERLAP, a=w0, b=w1, edge=EDGE_ENTER),
            do=[
                ActionSpec(action=ACTION_SET_VISIBLE, target=w0, value=0),
                ActionSpec(action=ACTION_SHOW_MESSAGE, value="Target hit!", attr="2.5"),
                ActionSpec(action=ACTION_SIM_CONTROL, value=SIM_CMD_RESTART),
            ],
            repeat=REPEAT_ONCE,
            cooldown_s=0.3,
        )
    if preset_key == "time_show":
        return EventRule(
            name="",
            owner=w0,
            when=TriggerSpec(type=TRIGGER_SIM_TIME, op=OP_GT, value=5.0),
            do=[ActionSpec(action=ACTION_SET_VISIBLE, target=w0, value=1)],
            repeat=REPEAT_ONCE,
        )
    if preset_key == "blink_color":
        return EventRule(
            name="",
            owner=w0,
            when=TriggerSpec(type=TRIGGER_TIMER, interval_s=0.5),
            do=[
                ActionSpec(
                    action=ACTION_TOGGLE_COLOR,
                    target=w0,
                    color=[220, 38, 38, 255],
                    color2=[34, 197, 94, 255],
                )
            ],
            repeat=REPEAT_REPEAT,
        )
    # var_color (default)
    return EventRule(
        name="",
        owner=w0,
        when=TriggerSpec(type=TRIGGER_VAR_COND, var=v0, op=OP_GT, value=10.0, edge=EDGE_ENTER),
        do=[ActionSpec(action=ACTION_SET_COLOR, target=w0, color=[22, 163, 74, 255])],
        repeat=REPEAT_ONCE,
    )

