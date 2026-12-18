"""
RuleEngine: Dong co cham luat su kien khong code doc lap voi PASCL.

Tach biet tuyet doi:
- Definition (`self._ruleset`): bat bien trong suot phien chay (KHONG mutate `enabled`).
- RuntimeState (`_prev_values`, `_prev_truth`, `_fired_once_ids`, `_dirty_widgets`,
  `RuleScheduler`): xoa sach moi lan `reset_runtime()` (Start / Stop / Reset).
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Iterable, List, Optional, Set, Tuple

from model.event_rules import EventRule, EventRuleSet, parse_event_rules
from pme.rules.action_executor import (
    RuleActionContext,
    build_item_map,
    execute_actions,
    find_scene_widget,
)
from pme.rules.scheduler import RuleScheduler
from pme.rules.triggers import (
    check_edge,
    check_overlap,
    compare_values,
    evaluate_condition,
    lookup_state_var,
    read_widget_scalar,
    read_widget_value_tuple,
    resolve_rhs_value,
)
from util.constants.event_rule_constants import (
    ACTION_SET_VAR,
    ACTION_SHOW_MESSAGE,
    ACTION_SIM_CONTROL,
    ATTR_EVENT_RULES,
    EDGE_ENTER,
    REPEAT_ONCE,
    TRIGGER_ON_START,
    TRIGGER_ON_STOP,
    TRIGGER_OVERLAP,
    TRIGGER_SIM_TIME,
    TRIGGER_TIMER,
    TRIGGER_VALUE_CHANGED,
    TRIGGER_VALUE_COND,
    TRIGGER_VAR_COND,
)


def _format_action_short(act) -> str:
    if act.action == ACTION_SET_VAR:
        return f"set_var({act.target}={act.value})"
    if act.action == ACTION_SIM_CONTROL:
        return f"sim({act.value})"
    if act.action == ACTION_SHOW_MESSAGE:
        msg = str(act.value or "")
        if len(msg) > 28:
            msg = msg[:25] + "..."
        return f'msg("{msg}")'
    return f"{act.action}({act.target})"


def _format_rule_summary(rule: EventRule) -> str:
    if rule.name:
        return rule.name
    w = rule.when
    if w.type == TRIGGER_VALUE_CHANGED:
        src = f"{w.widget} changed"
    elif w.type == TRIGGER_VALUE_COND:
        src = f"{w.widget} {w.op} {w.value}"
    elif w.type == TRIGGER_OVERLAP:
        src = f"overlap({w.a}, {w.b}, {w.edge})"
    elif w.type == TRIGGER_VAR_COND:
        src = f"{w.var} {w.op} {w.value}"
    elif w.type == TRIGGER_SIM_TIME:
        src = f"t {w.op} {w.value}"
    elif w.type == TRIGGER_TIMER:
        src = f"every {w.interval_s}s"
    else:
        src = w.type
    acts = ", ".join(_format_action_short(a) for a in rule.do)
    return f"{src} -> {acts}" if acts else src


class RuleEngine:
    """Bo cham luat native chay duoc o ca 3 che do: ODE, Script-driven, Interactive."""

    def __init__(self):
        self._ruleset: EventRuleSet = EventRuleSet()
        self._listeners: List[Callable[[float, str, str], None]] = []

        # Runtime state (khong ghi nguoc xuong JSON)
        self._scheduler = RuleScheduler()
        self._fired_once_ids: Set[str] = set()
        self._prev_values: Dict[str, Tuple[Any, Any, Any]] = {}
        self._prev_truth: Dict[str, bool] = {}
        self._dirty_changed_widgets: Set[str] = set()
        self._snapshots_seeded: bool = False

        # Hook thực thi cho hành động ngoài widget (set_var, sim_control, show_message)
        self._hook_set_var: Optional[Callable[[str, float], None]] = None
        self._hook_sim_control: Optional[Callable[[str], None]] = None
        self._hook_show_message: Optional[Callable[[str, float], None]] = None

    def set_action_hooks(
        self,
        set_var: Optional[Callable[[str, float], None]] = None,
        sim_control: Optional[Callable[[str], None]] = None,
        show_message: Optional[Callable[[str, float], None]] = None,
    ) -> None:
        """Gắn callback của PMEEngine cho các hành động Model / vòng đời / thông báo."""
        self._hook_set_var = set_var
        self._hook_sim_control = sim_control
        self._hook_show_message = show_message

    def _make_context(self, state: Optional[Dict[str, float]] = None) -> RuleActionContext:
        return RuleActionContext(
            set_var=self._hook_set_var,
            sim_control=self._hook_sim_control,
            show_message=self._hook_show_message,
            state=state,
        )

    # ------------------------------------------------------------------
    # Nap luat & quan ly listener
    # ------------------------------------------------------------------
    def load_ruleset(self, ruleset: Optional[EventRuleSet]) -> None:
        self._ruleset = ruleset if ruleset is not None else EventRuleSet()
        self.reset_runtime()

    def load_from_doc(self, doc: Any) -> int:
        """Nap tap luat tu `doc.settings.eventRules`. Tra ve so luat hop le."""
        raw = ""
        settings = getattr(doc, "settings", None) if doc is not None else None
        if settings is not None:
            if hasattr(settings, "event_rules_json"):
                raw = settings.event_rules_json
            elif hasattr(settings, "get"):
                raw = str(settings.get(ATTR_EVENT_RULES, "") or "")
        self.load_ruleset(parse_event_rules(raw))
        return len(self._ruleset.rules)

    @property
    def rules(self) -> List[EventRule]:
        return list(self._ruleset.rules)

    def has_enabled_rules(self) -> bool:
        return any(r.enabled for r in self._ruleset.rules)

    def has_enabled_step_rules(self) -> bool:
        """True nếu có ít nhất 1 luật đang bật cần chấm ở từng bước (khác on_start/on_stop)."""
        return any(
            r.enabled and r.when.type not in (TRIGGER_ON_START, TRIGGER_ON_STOP)
            for r in self._ruleset.rules
        )

    def add_listener(self, cb: Callable[[float, str, str], None]) -> None:
        if cb not in self._listeners:
            self._listeners.append(cb)

    def remove_listener(self, cb: Callable[[float, str, str], None]) -> None:
        if cb in self._listeners:
            self._listeners.remove(cb)

    def _emit_fired(self, t: float, rule_id: str, summary: str) -> None:
        for cb in list(self._listeners):
            try:
                cb(float(t), rule_id, summary)
            except Exception:
                pass

    # ------------------------------------------------------------------
    # Vong doi runtime
    # ------------------------------------------------------------------
    def reset_runtime(self) -> None:
        self._scheduler.reset()
        self._fired_once_ids.clear()
        self._prev_values.clear()
        self._prev_truth.clear()
        self._dirty_changed_widgets.clear()
        self._snapshots_seeded = False

    def notify_widget_changed(self, widget_name: str) -> None:
        """Danh dau widget vua doi gia tri (chong truot click nhanh giua 2 buoc)."""
        key = (widget_name or "").strip().lower()
        if key:
            self._dirty_changed_widgets.add(key)

    def _seed_initial_snapshots(self, item_map: Dict[str, Any], scene: Any) -> None:
        for rule in self._ruleset.rules:
            if rule.when.type == TRIGGER_VALUE_CHANGED and rule.when.widget:
                key = rule.when.widget.strip().lower()
                if key not in self._prev_values:
                    widget = find_scene_widget(key, item_map, scene=scene)
                    if widget is not None:
                        self._prev_values[key] = read_widget_value_tuple(widget)
        self._snapshots_seeded = True

    def fire_lifecycle(
        self,
        trigger_type: str,
        t: float,
        state: Optional[Dict[str, float]],
        scene: Any,
        items: Iterable[Any],
    ) -> int:
        """Chay cac luat `on_start` hoac `on_stop`."""
        if trigger_type not in (TRIGGER_ON_START, TRIGGER_ON_STOP):
            return 0
        if not self._ruleset.rules:
            return 0
        item_map = build_item_map(items)
        if trigger_type == TRIGGER_ON_START and not self._snapshots_seeded:
            self._seed_initial_snapshots(item_map, scene)
        eval_state = (
            state
            if (state is not None and "t" in state)
            else {**(state or {}), "t": float(t)}
        )
        ctx = self._make_context(eval_state)
        fired_count = 0
        for rule in self._ruleset.rules:
            if not rule.enabled or rule.when.type != trigger_type:
                continue
            if rule.id in self._fired_once_ids:
                continue
            if not evaluate_condition(rule.condition, eval_state, item_map):
                continue
            summary = _format_rule_summary(rule)
            if rule.delay_s > 0.0 and trigger_type == TRIGGER_ON_START:
                self._scheduler.schedule_delay(rule.id, t + rule.delay_s, rule.do, summary)
            else:
                execute_actions(rule.do, scene, item_map, context=ctx)
                self._emit_fired(t, rule.id, summary)
            if rule.repeat == REPEAT_ONCE:
                self._fired_once_ids.add(rule.id)
            self._scheduler.mark_fired(rule.id, t)
            fired_count += 1
        ctx.flush_dirty(scene)
        return fired_count

    def tick(
        self,
        t: float,
        state: Optional[Dict[str, float]],
        scene: Any,
        items: Iterable[Any],
        dt: float = 0.0,
    ) -> int:
        """Cham toan bo luat cho 1 buoc mo phong. Tra ve so luat/action-batch da ban."""
        if not self._ruleset.rules:
            return 0

        item_map = build_item_map(items)
        if not self._snapshots_seeded:
            self._seed_initial_snapshots(item_map, scene)

        eval_state: Dict[str, float] = dict(state) if state else {}
        eval_state.setdefault("t", float(t))
        if dt > 0.0:
            eval_state.setdefault("dt", float(dt))
        ctx = self._make_context(eval_state)
        fired_count = 0

        # 1. Thuc thi cac hanh dong delay da den han theo t
        for due in self._scheduler.pop_due_delays(t):
            execute_actions(due.actions, scene, item_map, context=ctx)
            self._emit_fired(t, due.rule_id, f"[delayed] {due.summary}")
            fired_count += 1

        # 2. Danh gia tung luat dang bat
        changed_widgets_this_tick: Dict[str, bool] = {}

        def _is_widget_changed(widget_name: str) -> bool:
            key = (widget_name or "").strip().lower()
            if not key:
                return False
            if key in changed_widgets_this_tick:
                return changed_widgets_this_tick[key]
            widget = find_scene_widget(key, item_map, scene=scene)
            if widget is None:
                changed_widgets_this_tick[key] = False
                return False
            curr = read_widget_value_tuple(widget)
            prev = self._prev_values.get(key)
            self._prev_values[key] = curr
            dirty = key in self._dirty_changed_widgets
            changed = dirty or (prev is not None and curr != prev)
            changed_widgets_this_tick[key] = changed
            return changed

        # 2a. Đánh giá điều kiện kích hoạt của TẤT CẢ luật trên cùng snapshot khung hình
        #     trước khi chạy hành động, để luật trước (vd: ẩn quả cầu khi va chạm)
        #     không làm mất trigger Overlap của luật sau (vd: hẹn trễ Restart) ở cùng tick.
        matched_rules = []
        for rule in self._ruleset.rules:
            if not rule.enabled or rule.id in self._fired_once_ids:
                continue
            w = rule.when
            if w.type in (TRIGGER_ON_START, TRIGGER_ON_STOP):
                continue

            triggered = False
            if w.type == TRIGGER_VALUE_CHANGED:
                triggered = _is_widget_changed(w.widget)
            elif w.type == TRIGGER_VALUE_COND:
                widget = find_scene_widget(w.widget, item_map, scene=scene)
                if widget is not None:
                    curr_truth = compare_values(read_widget_scalar(widget), w.op, w.value)
                    prev_truth = self._prev_truth.get(rule.id)
                    self._prev_truth[rule.id] = curr_truth
                    triggered = check_edge(prev_truth, curr_truth, w.edge)
            elif w.type == TRIGGER_OVERLAP:
                wa = find_scene_widget(w.a, item_map, scene=scene)
                wb = find_scene_widget(w.b, item_map, scene=scene)
                if wa is not None and wb is not None:
                    curr_ov = check_overlap(wa, wb)
                    prev_ov = self._prev_truth.get(rule.id)
                    self._prev_truth[rule.id] = curr_ov
                    triggered = check_edge(prev_ov, curr_ov, w.edge)
            elif w.type == TRIGGER_VAR_COND:
                val = lookup_state_var(eval_state, w.var)
                if val is not None:
                    rhs = resolve_rhs_value(w.value, eval_state)
                    curr_truth = compare_values(val, w.op, rhs)
                    prev_truth = self._prev_truth.get(rule.id)
                    self._prev_truth[rule.id] = curr_truth
                    triggered = check_edge(prev_truth, curr_truth, w.edge)
            elif w.type == TRIGGER_SIM_TIME:
                curr_truth = compare_values(t, w.op, w.value)
                prev_truth = self._prev_truth.get(rule.id)
                self._prev_truth[rule.id] = curr_truth
                triggered = check_edge(prev_truth, curr_truth, EDGE_ENTER)
            elif w.type == TRIGGER_TIMER:
                triggered = self._scheduler.check_timer(rule.id, t, w.interval_s)

            if not triggered:
                continue
            if not evaluate_condition(rule.condition, eval_state, item_map):
                continue
            if not self._scheduler.can_fire_cooldown(rule.id, t, rule.cooldown_s):
                continue
            matched_rules.append(rule)

        # 2b. Thực thi hoặc hẹn trễ hành động của các luật đã khớp
        for rule in matched_rules:
            summary = _format_rule_summary(rule)
            self._scheduler.mark_fired(rule.id, t)
            if rule.repeat == REPEAT_ONCE:
                self._fired_once_ids.add(rule.id)

            if rule.delay_s > 0.0:
                self._scheduler.schedule_delay(rule.id, t + rule.delay_s, rule.do, summary)
            else:
                execute_actions(rule.do, scene, item_map, context=ctx)
                self._emit_fired(t, rule.id, summary)
                fired_count += 1

        self._dirty_changed_widgets.clear()
        ctx.flush_dirty(scene)
        return fired_count

    def test_rule_actions(self, rule: EventRule, scene: Any, items: Iterable[Any]) -> int:
        """Chay thu danh sach `do` cua 1 luat ngay lap tuc (nut 'Thu' tren Event Board)."""
        item_map = build_item_map(items)
        ctx = self._make_context()
        count = execute_actions(rule.do, scene, item_map, context=ctx)
        ctx.flush_dirty(scene)
        if count:
            self._emit_fired(0.0, rule.id, f"[test] {_format_rule_summary(rule)}")
        return count

