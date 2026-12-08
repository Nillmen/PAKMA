"""
Mo hinh du lieu thuan Python (0 phu thuoc Qt/pme/gui) cho He thong Su kien
Khong code (`__SETTINGS__.eventRules`, schema v1).

Cung cap:
- Dataclass co cau truc: TriggerSpec, ConditionSpec, ActionSpec, EventRule, EventRuleSet
- `parse_event_rules(raw)` / `serialize_event_rules(ruleset)` (chiu loi JSON an toan)
- `validate_ruleset(ruleset, widget_names, var_names)` (dung chung cho UI & RuleEngine)
- `rewrite_ruleset_references(ruleset, old_name, new_name)` (tu cap nhat khi doi ten widget)
"""
from __future__ import annotations

import json
import math
import uuid
from dataclasses import dataclass, field
from typing import Any, Iterable, List, Optional, Tuple

from util.math_util import validate_math_expression

from util.constants.event_rule_constants import (
    ACTION_MOVE_BY,
    ACTION_MOVE_TO,
    ACTION_ROTATE_BY,
    ACTION_ROTATE_TO,
    ACTION_SET_ATTR,
    ACTION_SET_COLOR,
    ACTION_SET_TEXT,
    ACTION_SET_VALUE,
    ACTION_SET_VAR,
    ACTION_SET_VISIBLE,
    ACTION_SHOW_MESSAGE,
    ACTION_SIM_CONTROL,
    ACTION_TOGGLE_COLOR,
    ACTION_TOGGLE_VISIBLE,
    EDGE_ENTER,
    EVENT_RULES_SCHEMA_VERSION,
    NON_WIDGET_ACTIONS,
    OP_GT,
    REPEAT_ONCE,
    REPEAT_REPEAT,
    SIM_CMD_PAUSE,
    TRIGGER_ON_START,
    TRIGGER_ON_STOP,
    TRIGGER_OVERLAP,
    TRIGGER_SIM_TIME,
    TRIGGER_TIMER,
    TRIGGER_VALUE_CHANGED,
    TRIGGER_VALUE_COND,
    TRIGGER_VAR_COND,
    VALID_ACTIONS,
    VALID_EDGES,
    VALID_OPERATORS,
    VALID_REPEATS,
    VALID_SIM_COMMANDS,
    VALID_TRIGGERS,
)


def _norm_op(op: Any) -> str:
    s = str(op or OP_GT).strip()
    if s == "=":
        return "=="
    if s in ("<>", "≠"):
        return "!="
    return s if s in VALID_OPERATORS else OP_GT


def _norm_edge(edge: Any) -> str:
    s = str(edge or EDGE_ENTER).strip().lower()
    return s if s in VALID_EDGES else EDGE_ENTER


def _norm_float(val: Any, default: float = 0.0, minimum: Optional[float] = None) -> float:
    try:
        num = float(val)
    except (TypeError, ValueError):
        num = default
    if minimum is not None and num < minimum:
        num = minimum
    return num


@dataclass
class TriggerSpec:
    """Dieu kien kich hoat 'when' cua mot luat."""
    type: str = TRIGGER_VALUE_CHANGED
    widget: str = ""
    a: str = ""
    b: str = ""
    var: str = ""
    op: str = OP_GT
    value: Any = 0.0
    edge: str = EDGE_ENTER
    interval_s: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        t = self.type
        if t == TRIGGER_VALUE_CHANGED:
            return {"type": t, "widget": self.widget}
        if t == TRIGGER_VALUE_COND:
            return {
                "type": t,
                "widget": self.widget,
                "op": _norm_op(self.op),
                "value": self.value,
                "edge": _norm_edge(self.edge),
            }
        if t == TRIGGER_OVERLAP:
            return {
                "type": t,
                "a": self.a,
                "b": self.b,
                "edge": _norm_edge(self.edge),
            }
        if t == TRIGGER_VAR_COND:
            return {
                "type": t,
                "var": self.var,
                "op": _norm_op(self.op),
                "value": self.value,
                "edge": _norm_edge(self.edge),
            }
        if t == TRIGGER_SIM_TIME:
            return {
                "type": t,
                "op": _norm_op(self.op),
                "value": _norm_float(self.value, 0.0),
            }
        if t == TRIGGER_TIMER:
            return {
                "type": t,
                "interval_s": _norm_float(self.interval_s, 1.0, minimum=0.001),
            }
        return {"type": t}

    @classmethod
    def from_dict(cls, data: Any) -> "TriggerSpec":
        if not isinstance(data, dict):
            return cls()
        t = str(data.get("type", TRIGGER_VALUE_CHANGED) or TRIGGER_VALUE_CHANGED).strip().lower()
        return cls(
            type=t,
            widget=str(data.get("widget", "") or "").strip(),
            a=str(data.get("a", "") or "").strip(),
            b=str(data.get("b", "") or "").strip(),
            var=str(data.get("var", "") or "").strip(),
            op=_norm_op(data.get("op", OP_GT)),
            value=data.get("value", 0.0),
            edge=_norm_edge(data.get("edge", EDGE_ENTER)),
            interval_s=_norm_float(data.get("interval_s", data.get("interval", 1.0)), 1.0, minimum=0.001),
        )


@dataclass
class ConditionSpec:
    """Dieu kien bo sung 'if' (tuy chon): kiem tra gia tri widget hoac bien mo hinh."""
    kind: str = "widget"  # "widget" | "var"
    name: str = ""
    op: str = OP_GT
    value: Any = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": "var" if self.kind == "var" else "widget",
            "name": self.name,
            "op": _norm_op(self.op),
            "value": self.value,
        }

    @classmethod
    def from_dict(cls, data: Any) -> Optional["ConditionSpec"]:
        if not isinstance(data, dict):
            return None
        name = str(data.get("name", data.get("widget", data.get("var", ""))) or "").strip()
        if not name:
            return None
        kind = str(data.get("kind", "var" if "var" in data and "widget" not in data else "widget")).strip().lower()
        return cls(
            kind="var" if kind == "var" else "widget",
            name=name,
            op=_norm_op(data.get("op", OP_GT)),
            value=data.get("value", 0.0),
        )


@dataclass
class ActionSpec:
    """Mot hanh dong trong danh sach 'do'."""
    action: str = ACTION_SET_TEXT
    target: str = ""
    value: Any = ""
    x: Optional[float] = None
    y: Optional[float] = None
    color: Optional[List[int]] = None   # [r, g, b, a]
    color2: Optional[List[int]] = None  # [r, g, b, a] cho toggle_color
    attr: str = ""

    @staticmethod
    def _clean_rgba(raw: Any, default: List[int]) -> List[int]:
        if isinstance(raw, (list, tuple)) and len(raw) >= 3:
            try:
                c = [max(0, min(255, int(v))) for v in raw[:4]]
                if len(c) == 3:
                    c.append(255)
                return c
            except (TypeError, ValueError):
                pass
        return list(default)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"action": self.action, "target": self.target}
        if self.action == ACTION_TOGGLE_VISIBLE:
            return d
        if self.action in (ACTION_MOVE_TO, ACTION_MOVE_BY):
            d["x"] = _norm_float(self.x, 0.0)
            d["y"] = _norm_float(self.y, 0.0)
        elif self.action == ACTION_SET_COLOR:
            d["color"] = self._clean_rgba(self.color, [255, 0, 0, 255])
        elif self.action == ACTION_TOGGLE_COLOR:
            d["color"] = self._clean_rgba(self.color, [220, 38, 38, 255])
            d["color2"] = self._clean_rgba(self.color2, [34, 197, 94, 255])
        elif self.action == ACTION_SET_ATTR:
            d["attr"] = self.attr
            d["value"] = self.value
        elif self.action == ACTION_SIM_CONTROL:
            cmd = str(self.value or SIM_CMD_PAUSE).strip().lower()
            d["target"] = ""
            d["value"] = cmd if cmd in VALID_SIM_COMMANDS else SIM_CMD_PAUSE
        elif self.action == ACTION_SHOW_MESSAGE:
            d["target"] = ""
            d["value"] = "" if self.value is None else str(self.value)
            dur = str(self.attr or "").strip()
            d["attr"] = dur if dur else "2.5"
        else:
            d["value"] = self.value
        return d

    @classmethod
    def from_dict(cls, data: Any) -> "ActionSpec":
        if not isinstance(data, dict):
            return cls()
        act = str(data.get("action", ACTION_SET_TEXT) or ACTION_SET_TEXT).strip().lower()
        target = str(data.get("target", "") or "").strip()
        color = None
        raw_col = data.get("color")
        if isinstance(raw_col, (list, tuple)) and len(raw_col) >= 3:
            color = cls._clean_rgba(raw_col, [255, 0, 0, 255])
        elif act in (ACTION_SET_COLOR, ACTION_TOGGLE_COLOR) and isinstance(data.get("value"), (list, tuple)) and len(data["value"]) >= 3:
            color = cls._clean_rgba(data["value"], [255, 0, 0, 255])
        color2 = None
        raw_col2 = data.get("color2")
        if isinstance(raw_col2, (list, tuple)) and len(raw_col2) >= 3:
            color2 = cls._clean_rgba(raw_col2, [34, 197, 94, 255])
        return cls(
            action=act,
            target=target,
            value=data.get("value", ""),
            x=_norm_float(data.get("x"), 0.0) if data.get("x") is not None else None,
            y=_norm_float(data.get("y"), 0.0) if data.get("y") is not None else None,
            color=color,
            color2=color2,
            attr=str(data.get("attr", "") or "").strip(),
        )


@dataclass
class EventRule:
    """Mot luat su kien hoan chinh trong schema v1."""
    id: str = field(default_factory=lambda: f"r_{uuid.uuid4().hex[:8]}")
    name: str = ""
    owner: str = ""
    when: TriggerSpec = field(default_factory=TriggerSpec)
    condition: Optional[ConditionSpec] = None
    do: List[ActionSpec] = field(default_factory=list)
    delay_s: float = 0.0
    repeat: str = REPEAT_REPEAT
    cooldown_s: float = 0.0
    enabled: bool = True

    def to_dict(self) -> dict[str, Any]:
        rep = self.repeat if self.repeat in VALID_REPEATS else REPEAT_REPEAT
        out: dict[str, Any] = {
            "id": self.id,
            "owner": self.owner,
            "when": self.when.to_dict(),
            "if": self.condition.to_dict() if self.condition is not None else None,
            "do": [a.to_dict() for a in self.do],
            "delay_s": _norm_float(self.delay_s, 0.0, minimum=0.0),
            "repeat": rep,
            "cooldown_s": _norm_float(self.cooldown_s, 0.0, minimum=0.0),
            "enabled": bool(self.enabled),
        }
        if self.name:
            out["name"] = self.name
        return out

    @classmethod
    def from_dict(cls, data: Any) -> "EventRule":
        if not isinstance(data, dict):
            return cls()
        rid = str(data.get("id", "") or "").strip() or f"r_{uuid.uuid4().hex[:8]}"
        rep = str(data.get("repeat", REPEAT_REPEAT) or REPEAT_REPEAT).strip().lower()
        if rep not in VALID_REPEATS:
            rep = REPEAT_REPEAT
        raw_do = data.get("do")
        actions = [ActionSpec.from_dict(a) for a in raw_do] if isinstance(raw_do, list) else []
        # Ho tro nguoc neu nhap tu ban nhap cu dung "delay" / "cooldown"
        delay_val = data.get("delay_s", data.get("delay", 0.0))
        cooldown_val = data.get("cooldown_s", data.get("cooldown", 0.0))
        return cls(
            id=rid,
            name=str(data.get("name", "") or "").strip(),
            owner=str(data.get("owner", "") or "").strip(),
            when=TriggerSpec.from_dict(data.get("when")),
            condition=ConditionSpec.from_dict(data.get("if")),
            do=actions,
            delay_s=_norm_float(delay_val, 0.0, minimum=0.0),
            repeat=rep,
            cooldown_s=_norm_float(cooldown_val, 0.0, minimum=0.0),
            enabled=bool(data.get("enabled", True)),
        )

    def referenced_widgets(self) -> List[str]:
        """Tap ten widget ma luat nay tham chieu (giu thu tu, bo trung)."""
        names: List[str] = []

        def _add(n: str):
            s = (n or "").strip()
            if s and s not in names:
                names.append(s)

        if self.when.type in (TRIGGER_VALUE_CHANGED, TRIGGER_VALUE_COND):
            _add(self.when.widget)
        elif self.when.type == TRIGGER_OVERLAP:
            _add(self.when.a)
            _add(self.when.b)
        if self.condition and self.condition.kind == "widget":
            _add(self.condition.name)
        for act in self.do:
            if act.action not in NON_WIDGET_ACTIONS:
                _add(act.target)
        return names


@dataclass
class EventRuleSet:
    """Tap hop toan bo luat su kien cua mot du an."""
    version: int = EVENT_RULES_SCHEMA_VERSION
    rules: List[EventRule] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": int(self.version or EVENT_RULES_SCHEMA_VERSION),
            "rules": [r.to_dict() for r in self.rules],
        }

    @classmethod
    def from_dict(cls, data: Any) -> "EventRuleSet":
        if not isinstance(data, dict):
            return cls()
        ver = int(data.get("version", EVENT_RULES_SCHEMA_VERSION) or EVENT_RULES_SCHEMA_VERSION)
        raw_rules = data.get("rules")
        rules = [EventRule.from_dict(r) for r in raw_rules] if isinstance(raw_rules, list) else []
        return cls(version=ver, rules=rules)


@dataclass
class RuleIssue:
    """Canh bao / loi kiem tra tinh hop le cua mot luat."""
    rule_id: str
    severity: str  # "error" | "warning"
    code: str
    message: str


def parse_event_rules(raw: Any) -> EventRuleSet:
    """Parse JSON string (hoac dict) thanh EventRuleSet. Tra tap rong neu rong/loi."""
    if raw is None:
        return EventRuleSet()
    if isinstance(raw, EventRuleSet):
        return raw
    if isinstance(raw, dict):
        return EventRuleSet.from_dict(raw)
    text = str(raw).strip()
    if not text:
        return EventRuleSet()
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return EventRuleSet()
    return EventRuleSet.from_dict(data)


def serialize_event_rules(ruleset: EventRuleSet) -> str:
    """Tuan tu hoa EventRuleSet thanh chuoi JSON gon (rong neu khong co luat)."""
    if ruleset is None or not ruleset.rules:
        return ""
    return json.dumps(ruleset.to_dict(), ensure_ascii=False, separators=(",", ":"))


def _parse_finite_float(val: Any) -> Optional[float]:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        f = float(val)
        return f if math.isfinite(f) else None
    text = str(val).strip().replace(",", ".")
    if not text:
        return None
    try:
        f = float(text)
        return f if math.isfinite(f) else None
    except ValueError:
        return None


_ORDER_OPS = (">", ">=", "<", "<=")


def validate_ruleset(
    ruleset: EventRuleSet,
    widget_names: Optional[Iterable[str]] = None,
    var_names: Optional[Iterable[str]] = None,
) -> List[RuleIssue]:
    """Kiem tra tinh hop le cua toan bo tap luat (dung chung cho UI & Runtime)."""
    issues: List[RuleIssue] = []
    known_widgets = {str(w).strip().lower() for w in widget_names if str(w).strip()} if widget_names is not None else None
    known_vars = {str(v).strip().lower() for v in var_names if str(v).strip()} if var_names is not None else None
    seen_ids = set()

    for rule in ruleset.rules:
        if rule.id in seen_ids:
            issues.append(RuleIssue(rule.id, "warning", "duplicate_id", f"Duplicate rule id '{rule.id}'."))
        seen_ids.add(rule.id)

        t = rule.when.type
        if t not in VALID_TRIGGERS:
            issues.append(RuleIssue(rule.id, "error", "invalid_trigger", f"Unsupported trigger '{t}'."))
        elif t in (TRIGGER_VALUE_CHANGED, TRIGGER_VALUE_COND):
            if not rule.when.widget:
                issues.append(RuleIssue(rule.id, "error", "missing_source", "Trigger widget is required."))
            elif known_widgets is not None and rule.when.widget.lower() not in known_widgets:
                issues.append(RuleIssue(rule.id, "error", "missing_widget", f"Widget '{rule.when.widget}' not found."))
            if t == TRIGGER_VALUE_COND and rule.when.op in _ORDER_OPS:
                if _parse_finite_float(rule.when.value) is None:
                    issues.append(RuleIssue(rule.id, "error", "invalid_number", "Trigger threshold must be a finite number."))
        elif t == TRIGGER_OVERLAP:
            if not rule.when.a or not rule.when.b:
                issues.append(RuleIssue(rule.id, "error", "missing_overlap_pair", "Both widgets A and B are required for overlap."))
            elif rule.when.a.lower() == rule.when.b.lower():
                issues.append(RuleIssue(rule.id, "warning", "same_overlap_widget", "Overlap compares a widget with itself."))
            if known_widgets is not None:
                for nm in (rule.when.a, rule.when.b):
                    if nm and nm.lower() not in known_widgets:
                        issues.append(RuleIssue(rule.id, "error", "missing_widget", f"Widget '{nm}' not found."))
        elif t == TRIGGER_VAR_COND:
            if not rule.when.var:
                issues.append(RuleIssue(rule.id, "error", "missing_var", "Model variable name is required."))
            elif known_vars is not None and rule.when.var.lower() not in known_vars:
                issues.append(RuleIssue(rule.id, "warning", "unknown_var", f"Variable '{rule.when.var}' not found in model."))
            raw_when_val = "" if rule.when.value is None else str(rule.when.value)
            sev, code, detail = validate_math_expression(raw_when_val, known_vars=known_vars)
            if sev == "block":
                issues.append(RuleIssue(rule.id, "error", code, f"When condition: {detail}"))
            elif sev == "warn":
                issues.append(RuleIssue(rule.id, "warning", code, f"When condition: {detail}"))
        elif t == TRIGGER_SIM_TIME:
            t_val = _parse_finite_float(rule.when.value)
            if t_val is None or t_val < 0.0:
                issues.append(RuleIssue(rule.id, "error", "invalid_number", "Simulation time threshold must be a number >= 0."))
        elif t == TRIGGER_TIMER:
            if rule.when.interval_s <= 0:
                issues.append(RuleIssue(rule.id, "error", "invalid_interval", "Timer interval_s must be > 0."))

        if rule.condition is not None:
            if rule.condition.kind == "widget":
                if known_widgets is not None and rule.condition.name.lower() not in known_widgets:
                    issues.append(RuleIssue(rule.id, "error", "missing_widget", f"Condition widget '{rule.condition.name}' not found."))
                if rule.condition.op in _ORDER_OPS and _parse_finite_float(rule.condition.value) is None:
                    issues.append(RuleIssue(rule.id, "error", "invalid_number", "Condition value must be a finite number."))
            elif rule.condition.kind == "var":
                if known_vars is not None and rule.condition.name.lower() not in known_vars:
                    issues.append(RuleIssue(rule.id, "warning", "unknown_var", f"Condition variable '{rule.condition.name}' not found."))
                raw_cond_val = "" if rule.condition.value is None else str(rule.condition.value)
                sev, code, detail = validate_math_expression(raw_cond_val, known_vars=known_vars)
                if sev == "block":
                    issues.append(RuleIssue(rule.id, "error", code, f"If condition: {detail}"))
                elif sev == "warn":
                    issues.append(RuleIssue(rule.id, "warning", code, f"If condition: {detail}"))

        if not rule.do:
            issues.append(RuleIssue(rule.id, "warning", "no_actions", "Rule has no actions."))

        for idx, act in enumerate(rule.do, start=1):
            if act.action not in VALID_ACTIONS:
                issues.append(RuleIssue(rule.id, "error", "invalid_action", f"Action #{idx}: unsupported action '{act.action}'."))
                continue
            if act.action == ACTION_SET_VAR:
                if not act.target:
                    issues.append(RuleIssue(rule.id, "error", "missing_var", f"Action #{idx}: model variable name is required."))
                elif known_vars is not None and act.target.lower() not in known_vars:
                    issues.append(RuleIssue(rule.id, "warning", "unknown_var", f"Action #{idx}: variable '{act.target}' not found in model."))
                raw_act_val = "" if act.value is None else str(act.value)
                sev, code, detail = validate_math_expression(raw_act_val, known_vars=known_vars)
                if sev == "block":
                    issues.append(RuleIssue(rule.id, "error", code, f"Action #{idx}: {detail}"))
                elif sev == "warn":
                    issues.append(RuleIssue(rule.id, "warning", code, f"Action #{idx}: {detail}"))
                continue
            if act.action == ACTION_SIM_CONTROL:
                cmd = str(act.value or "").strip().lower()
                if cmd not in VALID_SIM_COMMANDS:
                    issues.append(RuleIssue(rule.id, "error", "invalid_sim_cmd", f"Action #{idx}: unsupported simulation command '{act.value}'."))
                continue
            if act.action == ACTION_SHOW_MESSAGE:
                msg_raw = "" if act.value is None else str(act.value)
                if not msg_raw.strip():
                    issues.append(RuleIssue(rule.id, "warning", "empty_message", f"Action #{idx}: message text is empty."))
                continue
            if not act.target:
                issues.append(RuleIssue(rule.id, "error", "missing_target", f"Action #{idx}: target widget is required."))
            elif known_widgets is not None and act.target.lower() not in known_widgets:
                issues.append(RuleIssue(rule.id, "error", "missing_widget", f"Action #{idx}: widget '{act.target}' not found."))
            if act.action in (ACTION_ROTATE_TO, ACTION_ROTATE_BY):
                if _parse_finite_float(act.value) is None:
                    issues.append(RuleIssue(rule.id, "error", "invalid_number", f"Action #{idx}: angle must be a finite number."))
            elif act.action == ACTION_SET_VALUE:
                val_raw = "" if act.value is None else str(act.value)
                if not val_raw.strip():
                    issues.append(RuleIssue(rule.id, "error", "empty_value", f"Action #{idx}: value is required."))
            if act.action == ACTION_SET_ATTR and not act.attr:
                issues.append(RuleIssue(rule.id, "error", "missing_attr", f"Action #{idx}: attribute name is required."))

    return issues


def rewrite_ruleset_references(
    ruleset: EventRuleSet,
    old_name: str,
    new_name: str,
) -> Tuple[EventRuleSet, bool]:
    """Doi moi tham chieu widget `old_name` -> `new_name` (khong phan biet hoa thuong).
    Tra ve (ruleset_moi, changed)."""
    if not old_name or not new_name or old_name == new_name or not ruleset.rules:
        return ruleset, False

    low_old = old_name.strip().lower()
    changed = False
    new_rules: List[EventRule] = []

    def _sub(val: str) -> str:
        nonlocal changed
        if val and val.strip().lower() == low_old:
            changed = True
            return new_name
        return val

    for r in ruleset.rules:
        d = r.to_dict()
        nr = EventRule.from_dict(d)
        nr.owner = _sub(nr.owner)
        nr.when.widget = _sub(nr.when.widget)
        nr.when.a = _sub(nr.when.a)
        nr.when.b = _sub(nr.when.b)
        if nr.condition is not None and nr.condition.kind == "widget":
            nr.condition.name = _sub(nr.condition.name)
        for act in nr.do:
            if act.action not in NON_WIDGET_ACTIONS:
                act.target = _sub(act.target)
        new_rules.append(nr)

    return EventRuleSet(version=ruleset.version, rules=new_rules), changed

