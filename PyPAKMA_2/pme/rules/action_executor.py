"""
Thuc thi danh sach hanh dong (`ActionSpec`) qua WidgetWrapper + RuleActionContext.

Diem mau chot: `WidgetWrapper.setColor/setFgColor/setBgColor/setAttr` chi ghi
model va goi `context.mark_widget_dirty(widget)`. `RuleActionContext` gom tap
widget dirty va goi `update_from_model()` dung 1 lan o cuoi moi tick tren GUI
thread -> bao dam doi mau / doi thuoc tinh hien thi ngay lap tuc.
"""
from __future__ import annotations

import math
from typing import Any, Callable, Dict, Iterable, Optional, Set

from model.event_rules import ActionSpec
from pme.script.widget_wrapper import WidgetWrapper, _java_rgb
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
    VALID_SIM_COMMANDS,
)
from util.math_util import eval_math_term


def _parse_bool_flag(val: Any) -> int:
    if isinstance(val, bool):
        return 1 if val else 0
    if isinstance(val, (int, float)):
        return 1 if val != 0 else 0
    s = str(val if val is not None else "").strip().lower()
    if s in ("", "0", "false", "no", "off", "hide"):
        return 0
    return 1


def _parse_number(val: Any, default: float = 0.0) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def _parse_value_arg(val: Any) -> Any:
    if isinstance(val, (int, float)):
        return val
    s = str(val if val is not None else "").strip()
    try:
        return float(s) if ("." in s or "e" in s.lower()) else int(s)
    except ValueError:
        return s


def _eval_var_value(raw_val: Any, state: Optional[Dict[str, float]] = None) -> Optional[float]:
    """Đánh giá số tĩnh hoặc biểu thức toán học an toàn cho ACTION_SET_VAR."""
    if isinstance(raw_val, bool):
        return 1.0 if raw_val else 0.0
    if isinstance(raw_val, (int, float)):
        return float(raw_val)
    text = str(raw_val if raw_val is not None else "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        pass
    res = eval_math_term(text, state or {})
    if isinstance(res, bool):
        return 1.0 if res else 0.0
    if isinstance(res, (int, float)) and not math.isnan(res) and not math.isinf(res):
        return float(res)
    return None


class RuleActionContext:
    """Ngu canh thuc thi truc tiep tren GUI thread cho WidgetWrapper (khong queued signal)."""

    def __init__(
        self,
        set_var: Optional[Callable[[str, float], None]] = None,
        sim_control: Optional[Callable[[str], None]] = None,
        show_message: Optional[Callable[[str, float], None]] = None,
        state: Optional[Dict[str, float]] = None,
    ):
        self._dirty: Set[Any] = set()
        self.set_var = set_var
        self.sim_control = sim_control
        self.show_message = show_message
        self.state: Optional[Dict[str, float]] = state

    def mark_widget_dirty(self, widget: Any) -> None:
        if widget is not None:
            self._dirty.add(widget)

    def flush_dirty(self, scene: Any = None) -> int:
        """Goi `update_from_model()` (hoac `update()`) cho moi widget vua bi sua."""
        if not self._dirty:
            return 0
        pending = list(self._dirty)
        self._dirty.clear()
        count = 0
        for widget in pending:
            try:
                if hasattr(widget, "update_from_model"):
                    widget.update_from_model()
                elif hasattr(widget, "update"):
                    widget.update()
                count += 1
            except RuntimeError:
                pass
        if count and scene is not None and hasattr(scene, "update"):
            try:
                scene.update()
            except Exception:
                pass
        return count


def build_item_map(items: Iterable[Any]) -> dict[str, Any]:
    """Lap bang tra nhanh ten_thuong -> widget tu danh sach item."""
    mapping: dict[str, Any] = {}
    for it in items or ():
        name = getattr(it, "name", None)
        if not name and hasattr(it, "model") and it.model is not None:
            name = getattr(it.model, "name", None)
        if name:
            mapping[str(name).strip().lower()] = it
    return mapping


def find_scene_widget(
    target_name: str,
    item_map: dict[str, Any],
    scene: Any = None,
) -> Optional[Any]:
    """Tra widget theo ten (khong phan biet hoa thuong), uu tien item_map roi scene_index."""
    key = (target_name or "").strip().lower()
    if not key:
        return None
    found = item_map.get(key)
    if found is not None:
        return found
    if scene is not None:
        try:
            from util import scene_index
            return scene_index.find_widget(scene, key)
        except Exception:
            return None
    return None


def _exec_set_text(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    wrapper.setText("" if act.value is None else str(act.value))


def _exec_set_value(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    wrapper.setValue(_parse_value_arg(act.value))


def _exec_set_visible(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    wrapper.setVisible(_parse_bool_flag(act.value))


def _exec_toggle_visible(wrapper: WidgetWrapper, _act: ActionSpec) -> None:
    w = getattr(wrapper, "_widget", None)
    if w is not None and hasattr(w, "isVisible") and callable(w.isVisible):
        currently_vis = bool(w.isVisible())
    else:
        currently_vis = bool(wrapper.isVisible())
    wrapper.setVisible(0 if currently_vis else 1)


def _exec_move_to(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    wrapper.moveCenterTo(_parse_number(act.x, 0.0), _parse_number(act.y, 0.0))


def _exec_move_by(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    cx = wrapper.getCenterX() + _parse_number(act.x, 0.0)
    cy = wrapper.getCenterY() + _parse_number(act.y, 0.0)
    wrapper.moveCenterTo(cx, cy)


def _exec_set_color(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    col = act.color if isinstance(act.color, (list, tuple)) and len(act.color) >= 3 else [255, 0, 0, 255]
    r = int(col[0])
    g = int(col[1])
    b = int(col[2])
    a = int(col[3]) if len(col) >= 4 else 255
    wrapper.setColor(r, g, b, a)


def _exec_toggle_color(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    c1 = act.color if isinstance(act.color, (list, tuple)) and len(act.color) >= 3 else [220, 38, 38, 255]
    c2 = act.color2 if isinstance(act.color2, (list, tuple)) and len(act.color2) >= 3 else [34, 197, 94, 255]
    a1 = int(c1[3]) if len(c1) >= 4 else 255
    a2 = int(c2[3]) if len(c2) >= 4 else 255
    rgb1 = ((int(c1[0]) & 0xFF) << 16) | ((int(c1[1]) & 0xFF) << 8) | (int(c1[2]) & 0xFF)
    cur_rgb = _java_rgb(wrapper.getColor()) & 0xFFFFFF
    if cur_rgb == rgb1:
        wrapper.setColor(int(c2[0]), int(c2[1]), int(c2[2]), a2)
    else:
        wrapper.setColor(int(c1[0]), int(c1[1]), int(c1[2]), a1)


def _exec_rotate_to(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    # Don vi tren UI la DO; WidgetWrapper.rotate() nhan RADIANS.
    deg = _parse_number(act.value, 0.0)
    wrapper.rotate(math.radians(deg))


def _exec_rotate_by(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    cur_rad = _parse_number(wrapper.getAttr("angle", 0.0), 0.0)
    delta_rad = math.radians(_parse_number(act.value, 0.0))
    wrapper.rotate(cur_rad + delta_rad)


def _exec_set_attr(wrapper: WidgetWrapper, act: ActionSpec) -> None:
    if act.attr:
        wrapper.setAttr(act.attr, _parse_value_arg(act.value))


ACTION_HANDLERS = {
    ACTION_SET_TEXT: _exec_set_text,
    ACTION_SET_VALUE: _exec_set_value,
    ACTION_SET_VISIBLE: _exec_set_visible,
    ACTION_TOGGLE_VISIBLE: _exec_toggle_visible,
    ACTION_MOVE_TO: _exec_move_to,
    ACTION_MOVE_BY: _exec_move_by,
    ACTION_SET_COLOR: _exec_set_color,
    ACTION_TOGGLE_COLOR: _exec_toggle_color,
    ACTION_ROTATE_TO: _exec_rotate_to,
    ACTION_ROTATE_BY: _exec_rotate_by,
    ACTION_SET_ATTR: _exec_set_attr,
}


def execute_actions(
    actions: Iterable[ActionSpec],
    scene: Any,
    item_map: dict[str, Any],
    context: Optional[RuleActionContext] = None,
) -> int:
    """Chay tuan tu danh sach hanh dong. Tra ve so hanh dong thuc thi thanh cong."""
    ctx = context if context is not None else RuleActionContext()
    executed = 0
    for act in actions:
        if act.action == ACTION_SET_VAR:
            var_name = (act.target or "").strip()
            if var_name and callable(ctx.set_var):
                val = _eval_var_value(act.value, ctx.state)
                if val is not None:
                    try:
                        ctx.set_var(var_name, val)
                        if isinstance(ctx.state, dict):
                            ctx.state[var_name] = val
                        executed += 1
                    except Exception:
                        pass
            continue

        if act.action == ACTION_SIM_CONTROL:
            cmd = str(act.value or "").strip().lower()
            if cmd in VALID_SIM_COMMANDS and callable(ctx.sim_control):
                try:
                    ctx.sim_control(cmd)
                    executed += 1
                except Exception:
                    pass
            continue

        if act.action == ACTION_SHOW_MESSAGE:
            msg = "" if act.value is None else str(act.value)
            dur = max(0.0, _parse_number(act.attr, 2.5))
            if msg and callable(ctx.show_message):
                try:
                    ctx.show_message(msg, dur)
                    executed += 1
                except Exception:
                    pass
            continue

        handler = ACTION_HANDLERS.get(act.action)
        if handler is None:
            continue
        widget = find_scene_widget(act.target, item_map, scene=scene)
        if widget is None:
            continue
        try:
            wrapper = WidgetWrapper(widget, scene, ctx)
            handler(wrapper, act)
            executed += 1
        except Exception:
            pass
    if context is None:
        ctx.flush_dirty(scene)
    return executed

