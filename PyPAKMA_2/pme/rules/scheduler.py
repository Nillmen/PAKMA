"""
Bo lap lich thuan theo thoi gian mo phong `t` (giay) cho RuleEngine.
Khong dung wall-clock (time.time / QTimer) de bao dam tinh tat dinh (deterministic).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from model.event_rules import ActionSpec

_EPS = 1e-9


@dataclass
class PendingDelay:
    fire_at_t: float
    rule_id: str
    actions: List[ActionSpec]
    summary: str


class RuleScheduler:
    """Quan ly hang doi delay_s, cooldown_s va bo dem timer theo thoi gian `t`."""

    def __init__(self):
        self._pending: List[PendingDelay] = []
        self._last_fired_t: Dict[str, float] = {}
        self._timer_next_t: Dict[str, float] = {}

    def reset(self) -> None:
        self._pending.clear()
        self._last_fired_t.clear()
        self._timer_next_t.clear()

    def can_fire_cooldown(self, rule_id: str, t: float, cooldown_s: float) -> bool:
        if cooldown_s <= 0.0:
            return True
        last = self._last_fired_t.get(rule_id)
        if last is None:
            return True
        return (t - last) + _EPS >= cooldown_s

    def mark_fired(self, rule_id: str, t: float) -> None:
        self._last_fired_t[rule_id] = float(t)

    def schedule_delay(
        self,
        rule_id: str,
        fire_at_t: float,
        actions: List[ActionSpec],
        summary: str,
    ) -> None:
        self._pending.append(
            PendingDelay(
                fire_at_t=float(fire_at_t),
                rule_id=rule_id,
                actions=list(actions),
                summary=summary,
            )
        )

    def pop_due_delays(self, t: float) -> List[PendingDelay]:
        if not self._pending:
            return []
        due: List[PendingDelay] = []
        remaining: List[PendingDelay] = []
        for item in self._pending:
            if t + _EPS >= item.fire_at_t:
                due.append(item)
            else:
                remaining.append(item)
        self._pending = remaining
        return due

    def check_timer(self, rule_id: str, t: float, interval_s: float) -> bool:
        """Tra True moi khi thoi gian mo phong `t` cham moc chu ky `interval_s`."""
        step = max(0.001, float(interval_s))
        next_t = self._timer_next_t.get(rule_id)
        if next_t is None:
            self._timer_next_t[rule_id] = float(t) + step
            return False
        if t + _EPS >= next_t:
            # Tien moc ke tiep (tranh ban don neu dt > interval_s)
            while next_t <= t + _EPS:
                next_t += step
            self._timer_next_t[rule_id] = next_t
            return True
        return False

