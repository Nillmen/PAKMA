"""
Form soan thao 1 EventRule (When / If / Do / Timing) theo mo ta khai bao.
Ho tro chon mau truc quan va lay doi tuong / toa do (Y-len 0.9.0) tu canvas.
"""
from __future__ import annotations

import math
from typing import Callable, List, Optional

from PyQt6.QtCore import QEvent, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QStyle,
    QStyleOptionComboBox,
    QVBoxLayout,
    QWidget,
)

from gui.input.formula_line_edit import (
    FormulaLineEdit,
    SEVERITY_BLOCK,
    SEVERITY_OK,
    SEVERITY_WARN,
)
from gui.input.status_feedback import (
    _render_status,
    arm_field_errors,
    create_status_label,
    set_status_label_retain_slot,
)
from model.event_rules import ActionSpec, ConditionSpec, EventRule, TriggerSpec
from util.constants import ERR_NUMERIC_NOT_NUMBER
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
    EDGE_BOTH,
    EDGE_ENTER,
    EDGE_EXIT,
    REPEAT_ONCE,
    REPEAT_REPEAT,
    SIM_CMD_PAUSE,
    SIM_CMD_RESET,
    SIM_CMD_RESTART,
    SIM_CMD_STOP,
    TRIGGER_ON_START,
    TRIGGER_ON_STOP,
    TRIGGER_OVERLAP,
    TRIGGER_SIM_TIME,
    TRIGGER_TIMER,
    TRIGGER_VALUE_CHANGED,
    TRIGGER_VALUE_COND,
    TRIGGER_VAR_COND,
    VALID_OPERATORS,
)
from util.i18n import tr

TRIGGER_ITEMS = [
    (TRIGGER_VALUE_CHANGED, "events.trig_value_changed", "Value changed"),
    (TRIGGER_VALUE_COND, "events.trig_value_cond", "Widget value condition"),
    (TRIGGER_OVERLAP, "events.trig_overlap", "Overlap"),
    (TRIGGER_VAR_COND, "events.trig_var_cond", "Model variable condition"),
    (TRIGGER_SIM_TIME, "events.trig_sim_time", "Simulation time (t)"),
    (TRIGGER_TIMER, "events.trig_timer", "Repeating timer"),
    (TRIGGER_ON_START, "events.trig_on_start", "On simulation start"),
    (TRIGGER_ON_STOP, "events.trig_on_stop", "On simulation stop"),
]

ACTION_ITEMS = [
    (ACTION_SET_TEXT, "events.act_set_text", "Set text"),
    (ACTION_SET_VALUE, "events.act_set_value", "Set value"),
    (ACTION_SET_VISIBLE, "events.act_set_visible", "Show / hide"),
    (ACTION_TOGGLE_VISIBLE, "events.act_toggle_visible", "Toggle show/hide"),
    (ACTION_MOVE_TO, "events.act_move_to", "Move to (x, y)"),
    (ACTION_MOVE_BY, "events.act_move_by", "Move by (dx, dy)"),
    (ACTION_SET_COLOR, "events.act_set_color", "Set color"),
    (ACTION_TOGGLE_COLOR, "events.act_toggle_color", "Toggle color (A↔B)"),
    (ACTION_ROTATE_TO, "events.act_rotate_to", "Rotate to (deg)"),
    (ACTION_ROTATE_BY, "events.act_rotate_by", "Rotate by (deg)"),
    (ACTION_SET_ATTR, "events.act_set_attr", "Set attribute"),
    (ACTION_SET_VAR, "events.act_set_var", "Set model variable"),
    (ACTION_SIM_CONTROL, "events.act_sim_control", "Simulation control"),
    (ACTION_SHOW_MESSAGE, "events.act_show_message", "Show message"),
]

SIM_CMD_ITEMS = [
    (SIM_CMD_PAUSE, "events.sim_pause", "Pause"),
    (SIM_CMD_STOP, "events.sim_stop", "Stop"),
    (SIM_CMD_RESET, "events.sim_reset", "Reset"),
    (SIM_CMD_RESTART, "events.sim_restart", "Restart (reset & play)"),
]

_TEXT_ACTIONS = (ACTION_SET_TEXT, ACTION_SHOW_MESSAGE)
_NUMERIC_ACTIONS = (ACTION_SET_VALUE, ACTION_ROTATE_TO, ACTION_ROTATE_BY)
_EXPR_ACTIONS = (ACTION_SET_VAR,)
_PRESET_DEFAULT_TEXTS = ("Clicked!", "Target hit!")
_ORDER_OPS = (">", ">=", "<", "<=")


def _is_numeric_text(text: str) -> bool:
    s = (text or "").strip().replace(",", ".")
    if not s:
        return False
    try:
        return math.isfinite(float(s))
    except ValueError:
        return False


def _parse_number_or_raw(raw: str):
    text = (raw or "").strip()
    if not text:
        return text
    try:
        val = float(text.replace(",", "."))
        if math.isfinite(val):
            return val
    except ValueError:
        pass
    return text


def _lock_combo_width_to_items(combo: QComboBox, *, min_w: int = 0, extra_px: int = 46) -> None:
    """Co dinh be rong QComboBox theo muc dai nhat trong danh sach de khi doi lua chon
    cac o ben canh dung yen 100%, khong co gian ngang."""
    fm = combo.fontMetrics()
    max_text_w = max(
        (fm.horizontalAdvance(combo.itemText(i)) for i in range(combo.count())),
        default=0,
    )
    opt = QStyleOptionComboBox()
    combo.initStyleOption(opt)
    style_w = combo.style().sizeFromContents(
        QStyle.ContentsType.CT_ComboBox, opt, QSize(max_text_w, fm.height()), combo
    ).width()
    target_w = max(min_w, style_w + 14, max_text_w + extra_px)
    combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    combo.setFixedWidth(target_w)


def _wire_inline_status(field: FormulaLineEdit, label: QLabel) -> None:
    """Noi signal validation_changed + editingFinished cua o nhap voi nhan loi duoi hang."""
    label._field = field
    label.setVisible(False)
    field._show_ok_message = False
    field._errors_visible = False
    field._feedback_installed = True
    field.validation_changed.connect(
        lambda ok, msg, sev, _lbl=label: _render_status(_lbl, ok, msg, sev)
    )
    field.editingFinished.connect(lambda _f=field: arm_field_errors(_f))


class _RuleValueLineEdit(FormulaLineEdit):
    """O nhap gia tri / cong thuc cho Event Board, tu doi che do kiem tra theo ngu canh.

    Cac che do ``mode``:
      - ``"formula"``           : cong thuc mo hinh (@v + @f, KHONG @o, kiem tra AST).
      - ``"number"``            : so thuc huu han bat buoc.
      - ``"non_neg_number"``    : so thuc huu han >= 0 (vd moc thoi gian mo phong t).
      - ``"required_text"``     : bat buoc khac rong (vd Set value, ten thuoc tinh Set attr).
      - ``"warn_if_empty_text"``: canh bao vang neu trong, khong chan luu (Show message).
      - ``"text"`` / ``"disabled"``: van ban tu do hoac dang an -> luon hop le.
    """

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        *,
        mode: str = "text",
        empty_error_msg: str = "",
    ):
        self._value_mode: str = mode
        self._empty_error_msg: str = empty_error_msg
        super().__init__(
            parent,
            scope="model",
            allow_empty=False,
            object_ref_mode="none",
        )
        self._run_validation()

    def set_empty_error_message(self, msg: str) -> None:
        self._empty_error_msg = msg
        if self._value_mode == "required_text":
            self._run_validation()

    def set_value_mode(self, mode: str, *, reset_armed: bool = False) -> None:
        mode_changed = mode != self._value_mode
        if reset_armed or mode_changed:
            self._errors_visible = False
        if mode_changed:
            self._value_mode = mode
            if mode != "formula":
                if self._completer.isVisible():
                    self._completer.hide()
                self._pretty_overlay.hide()
        self._run_validation()
        self._update_pretty_overlay()

    def reset_armed(self) -> None:
        self._errors_visible = False
        self._run_validation()

    def _eval_non_formula(self, raw_text: str) -> tuple[bool, str, str]:
        text = (raw_text or "").strip()
        mode = self._value_mode
        if mode in ("text", "disabled"):
            return True, "", SEVERITY_OK
        if mode == "required_text":
            if not text:
                return False, self._empty_error_msg or tr("numeric.err_empty", "Value is required"), SEVERITY_BLOCK
            return True, "", SEVERITY_OK
        if mode == "warn_if_empty_text":
            if not text:
                return True, tr("events.warn_message_empty", "Message text is empty"), SEVERITY_WARN
            return True, "", SEVERITY_OK
        if mode in ("number", "non_neg_number"):
            if not text:
                return False, tr("numeric.err_empty", "Value is required"), SEVERITY_BLOCK
            try:
                val = float(text.replace(",", "."))
            except ValueError:
                return False, tr("numeric.err_not_number", ERR_NUMERIC_NOT_NUMBER), SEVERITY_BLOCK
            if not math.isfinite(val):
                return False, tr("numeric.err_not_number", ERR_NUMERIC_NOT_NUMBER), SEVERITY_BLOCK
            if mode == "non_neg_number" and val < 0.0:
                return False, tr("numeric.err_negative_not_allowed", "Negative value not allowed"), SEVERITY_BLOCK
            return True, "", SEVERITY_OK
        return True, "", SEVERITY_OK

    def is_valid(self) -> bool:
        if not self._validation_enabled or self._value_mode in ("text", "disabled"):
            return True
        if self._value_mode == "formula":
            return super().is_valid()
        ok, _msg, sev = self._eval_non_formula(self.text())
        return ok and sev != SEVERITY_BLOCK

    def _run_validation(self):
        if not self._validation_enabled or self._value_mode in ("text", "disabled"):
            self._evaluated_text = self.text().strip()
            self._is_valid = True
            self._last_error_message = ""
            self._last_warning_message = ""
            self._severity = SEVERITY_OK
            self._update_appearance("neutral", "")
            self.validation_changed.emit(True, "", SEVERITY_OK)
            self._clear_result_label()
            return
        if self._value_mode == "formula":
            super()._run_validation()
            return
        text = self.text().strip()
        self._evaluated_text = text
        ok, msg, sev = self._eval_non_formula(text)
        self._is_valid = ok
        self._severity = sev
        self._last_error_message = msg if sev == SEVERITY_BLOCK else ""
        self._last_warning_message = msg if sev == SEVERITY_WARN else ""
        armed = bool(getattr(self, "_errors_visible", False))
        if sev == SEVERITY_BLOCK:
            state = "neutral" if (not text and not armed) else "invalid"
        elif sev == SEVERITY_WARN:
            state = "warning" if (armed or bool(text)) else "neutral"
        else:
            state = "neutral"
        self._update_appearance(state, msg if state != "neutral" else "")
        self.validation_changed.emit(ok, msg if sev != SEVERITY_OK else "", sev)
        self._clear_result_label()

    def _check_and_trigger_completer(self):
        if self._value_mode != "formula":
            if self._completer.isVisible():
                self._completer.hide()
            return
        super()._check_and_trigger_completer()

    def _update_pretty_overlay(self):
        if self._value_mode != "formula":
            self._pretty_overlay.hide()
            return
        super()._update_pretty_overlay()


def resolve_rule_owner(
    when: TriggerSpec,
    actions: List[ActionSpec],
    prev_owner: str = "",
    cond: Optional[ConditionSpec] = None,
) -> str:
    """Suy ra chu the (Owner) chinh xac tu noi dung hien hanh cua luat.

    - Thu thap cac doi tuong / bien dang thuc su duoc tham chieu trong When, Do, If.
    - Giu lai `prev_owner` neu doi tuong do van con duoc tham chieu trong luat
      (vd: mo Event Board theo bo loc 1 widget cu the).
    - Neu `prev_owner` khong con lien quan (vd: luat tao tu `graph1` nhung da sua
      thanh `When h <= 0 -> Set model variable v = ...`), tu cap nhat sang chu the
      chinh moi (`h`, `v`, ...), hoac `""` neu luat toan cuc (chi co t/Pause/Message).
    """
    active: List[str] = []
    seen: set[str] = set()

    def _add(name: str) -> None:
        s = (name or "").strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            active.append(s)

    t = when.type
    if t in (TRIGGER_VALUE_CHANGED, TRIGGER_VALUE_COND):
        _add(when.widget)
    elif t == TRIGGER_OVERLAP:
        _add(when.a)
        _add(when.b)
    elif t == TRIGGER_VAR_COND:
        _add(when.var)

    for act in actions:
        if act.action not in (ACTION_SIM_CONTROL, ACTION_SHOW_MESSAGE):
            _add(act.target)

    if cond is not None:
        _add(cond.name)

    prev = (prev_owner or "").strip()
    if prev:
        prev_low = prev.lower()
        for cand in active:
            if cand.lower() == prev_low:
                return cand
    return active[0] if active else ""


class _ActionRowWidget(QWidget):
    """Mot hang hanh dong trong danh sach 'Do'."""

    def __init__(
        self,
        widget_names: List[str],
        on_remove: Callable[["_ActionRowWidget"], None],
        request_pick: Optional[Callable[[str, Callable], None]] = None,
        on_changed: Optional[Callable[[], None]] = None,
        var_names: Optional[List[str]] = None,
        var_entries: Optional[List[tuple[str, str]]] = None,
        parent=None,
    ):
        super().__init__(parent)
        self._widget_names = list(widget_names)
        self._var_names = list(var_names or [])
        self._var_entries: List[tuple[str, str]] = (
            list(var_entries) if var_entries is not None else [(v, v) for v in self._var_names]
        )
        self._target_mode = "widget"
        self._prev_action = ACTION_SET_TEXT
        self._loading_action = False
        self._request_pick = request_pick
        self._on_changed = on_changed
        self._color = [220, 38, 38, 255]
        self._color2 = [34, 197, 94, 255]

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 2, 0, 2)
        outer.setSpacing(2)

        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        outer.addLayout(row)

        self.cmb_action = QComboBox(self)
        for key, i18n_k, default_lbl in ACTION_ITEMS:
            self.cmb_action.addItem(tr(i18n_k, default_lbl), key)
        _lock_combo_width_to_items(self.cmb_action, min_w=150)
        self.cmb_action.currentIndexChanged.connect(self._on_action_index_changed)
        row.addWidget(self.cmb_action)

        self.cmb_target = QComboBox(self)
        self.cmb_target.setEditable(True)
        self.cmb_target.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.cmb_target.setFixedWidth(180)
        self._populate_combo(self.cmb_target, self._widget_names, preserve_unknown=False)
        self.cmb_target.currentIndexChanged.connect(lambda _i: self._reset_combo_cursor(self.cmb_target))
        self.cmb_target.currentTextChanged.connect(lambda _t: self._notify_changed())
        row.addWidget(self.cmb_target)

        self.btn_pick_tgt = QPushButton(tr("events.btn_pick", "Pick"), self)
        self.btn_pick_tgt.setToolTip(tr("events.tip_pick_target", "Pick target widget on canvas"))
        self.btn_pick_tgt.setMinimumWidth(48)
        self.btn_pick_tgt.clicked.connect(self._on_pick_target)
        self.btn_pick_tgt.setVisible(callable(self._request_pick))
        row.addWidget(self.btn_pick_tgt)

        # Tham so dong theo loai hanh dong
        self.edit_val = _RuleValueLineEdit(self, mode="text")
        self.edit_val.setMinimumWidth(120)
        self.edit_val.setPlaceholderText(tr("events.ph_value", "value"))
        self.edit_val.set_allowed_variables(self._var_names, model_variables=self._var_names)
        self.edit_val.textChanged.connect(lambda _t: self._notify_changed())
        row.addWidget(self.edit_val, 1)

        self.cmb_visible = QComboBox(self)
        self.cmb_visible.addItem(tr("events.vis_show", "Show"), 1)
        self.cmb_visible.addItem(tr("events.vis_hide", "Hide"), 0)
        _lock_combo_width_to_items(self.cmb_visible, min_w=84)
        self.cmb_visible.currentIndexChanged.connect(lambda _i: self._notify_changed())
        row.addWidget(self.cmb_visible)

        self.cmb_sim_cmd = QComboBox(self)
        for cmd_key, i18n_k, default_lbl in SIM_CMD_ITEMS:
            self.cmb_sim_cmd.addItem(tr(i18n_k, default_lbl), cmd_key)
        _lock_combo_width_to_items(self.cmb_sim_cmd, min_w=135)
        self.cmb_sim_cmd.currentIndexChanged.connect(lambda _i: self._notify_changed())
        row.addWidget(self.cmb_sim_cmd)

        self.spin_msg_dur = QDoubleSpinBox(self)
        self.spin_msg_dur.setRange(0.0, 60.0)
        self.spin_msg_dur.setDecimals(1)
        self.spin_msg_dur.setSingleStep(0.5)
        self.spin_msg_dur.setValue(2.5)
        self.spin_msg_dur.setSuffix(" s")
        self.spin_msg_dur.setToolTip(
            tr("events.tip_msg_duration", "Auto-hide duration in seconds (0 = stay until closed)"))
        self.spin_msg_dur.valueChanged.connect(lambda _v: self._notify_changed())
        row.addWidget(self.spin_msg_dur)

        self.edit_attr = _RuleValueLineEdit(
            self,
            mode="disabled",
            empty_error_msg=tr("events.err_attr_empty", "Attribute name is required"),
        )
        self.edit_attr.setPlaceholderText(tr("events.ph_attr", "attr"))
        self.edit_attr.setMaximumWidth(80)
        self.edit_attr.textChanged.connect(lambda _t: self._notify_changed())
        row.addWidget(self.edit_attr)

        self.spin_x = QDoubleSpinBox(self)
        self.spin_x.setRange(-100000.0, 100000.0)
        self.spin_x.setDecimals(2)
        self.spin_x.setPrefix("x=")
        self.spin_x.valueChanged.connect(lambda _v: self._notify_changed())
        self.spin_y = QDoubleSpinBox(self)
        self.spin_y.setRange(-100000.0, 100000.0)
        self.spin_y.setDecimals(2)
        self.spin_y.setPrefix("y=")
        self.spin_y.valueChanged.connect(lambda _v: self._notify_changed())
        self.btn_pick_pt = QPushButton(tr("events.btn_pick_pt", "Pick"), self)
        self.btn_pick_pt.setMinimumWidth(48)
        self.btn_pick_pt.clicked.connect(self._on_pick_point)
        row.addWidget(self.spin_x)
        row.addWidget(self.spin_y)
        row.addWidget(self.btn_pick_pt)

        self.btn_color = QPushButton("", self)
        self.btn_color.setFixedWidth(48)
        self.btn_color.clicked.connect(lambda: self._on_choose_color(1))
        self.lbl_color_sep = QLabel("↔", self)
        self.btn_color2 = QPushButton("", self)
        self.btn_color2.setFixedWidth(48)
        self.btn_color2.clicked.connect(lambda: self._on_choose_color(2))
        self._refresh_color_btns()
        row.addWidget(self.btn_color)
        row.addWidget(self.lbl_color_sep)
        row.addWidget(self.btn_color2)

        # Spacer keo nut 'x' sat mep phai khi khong co edit_val gian ngang (vd toggle_color/toggle_visible/set_visible)
        self._tail_spacer = QWidget(self)
        self._tail_spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        row.addWidget(self._tail_spacer, 1)

        self.btn_del = QPushButton("×", self)
        self.btn_del.setFixedSize(26, 26)
        self.btn_del.clicked.connect(lambda: on_remove(self))
        row.addWidget(self.btn_del)

        self._lbl_val_status = create_status_label(self, retain_slot=False)
        self._lbl_attr_status = self._lbl_val_status
        outer.addWidget(self._lbl_val_status)
        _wire_inline_status(self.edit_val, self._lbl_val_status)
        self.edit_attr._show_ok_message = False
        self.edit_attr._errors_visible = False
        self.edit_attr._feedback_installed = True
        self.edit_attr.validation_changed.connect(self._on_attr_validation_changed)
        self.edit_attr.editingFinished.connect(lambda _f=self.edit_attr: arm_field_errors(_f))

        self._sync_param_visibility()

    def _on_attr_validation_changed(self, ok: bool, msg: str, sev: str) -> None:
        if self.cmb_action.currentData() == ACTION_SET_ATTR:
            self._lbl_val_status._field = self.edit_attr
            _render_status(self._lbl_val_status, ok, msg, sev)

    def _notify_changed(self) -> None:
        if not self._loading_action and callable(self._on_changed):
            self._on_changed()

    def _on_action_index_changed(self) -> None:
        if self._loading_action:
            return
        prev = self._prev_action
        curr = self.cmb_action.currentData() or ACTION_SET_TEXT
        self._prev_action = curr
        if prev != curr:
            self.edit_val.blockSignals(True)
            try:
                cur_txt = self.edit_val.text()
                if curr in _NUMERIC_ACTIONS:
                    if prev not in _NUMERIC_ACTIONS and not _is_numeric_text(cur_txt):
                        self.edit_val.setText("0")
                elif curr in _EXPR_ACTIONS:
                    if prev not in (_NUMERIC_ACTIONS + _EXPR_ACTIONS) and not _is_numeric_text(cur_txt):
                        self.edit_val.setText("0")
                elif curr in _TEXT_ACTIONS:
                    if prev not in _TEXT_ACTIONS:
                        self.edit_val.setText("")
                elif curr == ACTION_SET_ATTR:
                    if prev in _TEXT_ACTIONS and cur_txt.strip() in _PRESET_DEFAULT_TEXTS:
                        self.edit_val.setText("")
            finally:
                self.edit_val.blockSignals(False)
        self._sync_param_visibility(interactive=True)
        self._notify_changed()

    def _on_pick_target(self) -> None:
        if callable(self._request_pick):
            def _apply(name):
                if name:
                    self._populate_combo(self.cmb_target, self._widget_names, name)
                    self._notify_changed()
            self._request_pick("widget", _apply)

    @staticmethod
    def _reset_combo_cursor(combo: QComboBox) -> None:
        le = combo.lineEdit()
        if le is not None:
            le.setCursorPosition(0)

    @staticmethod
    def _populate_combo(
        combo: QComboBox,
        names: List[str],
        current: Optional[str] = None,
        preserve_unknown: bool = True,
    ) -> None:
        cur = combo.currentText().strip() if current is None else (current or "").strip()
        combo.clear()
        combo.addItems(names)
        if cur:
            idx = combo.findText(cur)
            if idx >= 0:
                combo.setCurrentIndex(idx)
                _ActionRowWidget._reset_combo_cursor(combo)
                return
            low = cur.lower()
            for i, nm in enumerate(names):
                if nm.lower() == low:
                    combo.setCurrentIndex(i)
                    _ActionRowWidget._reset_combo_cursor(combo)
                    return
            if preserve_unknown:
                combo.setEditText(cur)
                _ActionRowWidget._reset_combo_cursor(combo)
                return
        if names:
            combo.setCurrentIndex(0)
        else:
            combo.setEditText("")
        _ActionRowWidget._reset_combo_cursor(combo)

    def set_widget_names(self, names: List[str]) -> None:
        self._widget_names = list(names)
        if self._target_mode == "widget":
            self.cmb_target.blockSignals(True)
            try:
                self._populate_combo(self.cmb_target, self._widget_names)
            finally:
                self.cmb_target.blockSignals(False)

    def set_var_names(self, names: List[str]) -> None:
        self._var_names = list(names)
        self._var_entries = [(v, v) for v in self._var_names]
        self.edit_val.set_allowed_variables(self._var_names, model_variables=self._var_names)
        if self._target_mode == "var":
            self.cmb_target.blockSignals(True)
            try:
                RuleEditorWidget._populate_var_combo(self.cmb_target, self._var_entries)
            finally:
                self.cmb_target.blockSignals(False)

    def set_var_entries(self, entries: List[tuple[str, str]]) -> None:
        self._var_entries = list(entries)
        self._var_names = [n for n, _lbl in self._var_entries]
        self.edit_val.set_allowed_variables(self._var_names, model_variables=self._var_names)
        if self._target_mode == "var":
            self.cmb_target.blockSignals(True)
            try:
                RuleEditorWidget._populate_var_combo(self.cmb_target, self._var_entries)
            finally:
                self.cmb_target.blockSignals(False)

    def _refresh_color_btns(self) -> None:
        r, g, b, a = self._color
        self.btn_color.setStyleSheet(
            f"background-color: rgba({r},{g},{b},{a}); border: 1px solid #64748B; border-radius: 3px;"
        )
        r2, g2, b2, a2 = self._color2
        self.btn_color2.setStyleSheet(
            f"background-color: rgba({r2},{g2},{b2},{a2}); border: 1px solid #64748B; border-radius: 3px;"
        )

    def _on_choose_color(self, which: int = 1) -> None:
        cur = self._color if which == 1 else self._color2
        chosen = QColorDialog.getColor(
            QColor(*cur), self, tr("events.pick_color", "Select color"),
            QColorDialog.ColorDialogOption.ShowAlphaChannel
            | QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if chosen.isValid():
            val = [chosen.red(), chosen.green(), chosen.blue(), chosen.alpha()]
            if which == 1:
                self._color = val
            else:
                self._color2 = val
            self._refresh_color_btns()
            self._notify_changed()

    def _on_pick_point(self) -> None:
        if callable(self._request_pick):
            from PyQt6.QtCore import QPointF
            from util.coord_convention import y_user_to_scene
            init_pt = QPointF(float(self.spin_x.value()), float(y_user_to_scene(self.spin_y.value())))
            try:
                self._request_pick("point", self._apply_picked_point, initial_scene_pos=init_pt)
            except TypeError:
                self._request_pick("point", self._apply_picked_point)

    def _apply_picked_point(self, pt) -> None:
        if pt is not None and len(pt) == 2:
            self.spin_x.setValue(float(pt[0]))
            self.spin_y.setValue(float(pt[1]))
            self._notify_changed()

    def _sync_param_visibility(self, interactive: bool = False) -> None:
        act = self.cmb_action.currentData()
        is_vis = act == ACTION_SET_VISIBLE
        is_move = act in (ACTION_MOVE_TO, ACTION_MOVE_BY)
        is_color = act in (ACTION_SET_COLOR, ACTION_TOGGLE_COLOR)
        is_toggle_color = act == ACTION_TOGGLE_COLOR
        is_attr = act == ACTION_SET_ATTR
        is_set_var = act == ACTION_SET_VAR
        is_sim_ctrl = act == ACTION_SIM_CONTROL
        is_show_msg = act == ACTION_SHOW_MESSAGE
        is_scalar = act in (
            ACTION_SET_TEXT, ACTION_SET_VALUE, ACTION_ROTATE_TO, ACTION_ROTATE_BY,
            ACTION_SET_ATTR, ACTION_SET_VAR, ACTION_SHOW_MESSAGE,
        )

        # Chuyen danh sach lua chon giua ten Widget va ten Bien Model khi doi loai hanh dong
        desired_mode = "var" if is_set_var else "widget"
        mode_changed = desired_mode != self._target_mode
        needs_repop = mode_changed or (
            interactive
            and not (is_sim_ctrl or is_show_msg)
            and not self.cmb_target.currentText().strip()
        )
        if needs_repop:
            self._target_mode = desired_mode
            self.cmb_target.blockSignals(True)
            try:
                if desired_mode == "var":
                    RuleEditorWidget._populate_var_combo(
                        self.cmb_target,
                        self._var_entries,
                        current="" if interactive else None,
                        preserve_unknown=not interactive,
                    )
                else:
                    self._populate_combo(
                        self.cmb_target,
                        self._widget_names,
                        current="" if interactive else None,
                        preserve_unknown=not interactive,
                    )
            finally:
                self.cmb_target.blockSignals(False)

        self.cmb_target.setVisible(not (is_sim_ctrl or is_show_msg))
        self.btn_pick_tgt.setVisible(
            not (is_set_var or is_sim_ctrl or is_show_msg) and callable(self._request_pick)
        )
        self.cmb_visible.setVisible(is_vis)
        self.cmb_sim_cmd.setVisible(is_sim_ctrl)
        self.spin_msg_dur.setVisible(is_show_msg)
        self.spin_x.setVisible(is_move)
        self.spin_y.setVisible(is_move)
        if is_move:
            self.spin_x.setPrefix("dx=" if act == ACTION_MOVE_BY else "x=")
            self.spin_y.setPrefix("dy=" if act == ACTION_MOVE_BY else "y=")
        self.btn_pick_pt.setVisible(is_move and callable(self._request_pick))
        self.btn_color.setVisible(is_color)
        self.lbl_color_sep.setVisible(is_toggle_color)
        self.btn_color2.setVisible(is_toggle_color)
        self.edit_attr.setVisible(is_attr)
        self.edit_val.setVisible(is_scalar)
        if is_show_msg:
            self.edit_val.setPlaceholderText(tr("events.ph_message", "Notification text..."))
        elif is_set_var:
            self.edit_val.setPlaceholderText(tr("events.ph_var_value", "0, 1, v0*cos(phi)..."))
        else:
            self.edit_val.setPlaceholderText(tr("events.ph_value", "value"))
        self._tail_spacer.setVisible(not is_scalar)

        reset_arm = interactive or self._loading_action
        if is_set_var:
            self.edit_val._field_label_text = tr("events.field_do_var_expr", "Do — Variable formula")
            self.edit_val.set_value_mode("formula", reset_armed=reset_arm)
        elif act in (ACTION_ROTATE_TO, ACTION_ROTATE_BY):
            self.edit_val._field_label_text = tr("events.field_do_angle", "Do — Angle (deg)")
            self.edit_val.set_value_mode("number", reset_armed=reset_arm)
        elif act == ACTION_SET_VALUE:
            self.edit_val._field_label_text = tr("events.field_do_value", "Do — Value")
            self.edit_val.set_value_mode("required_text", reset_armed=reset_arm)
        elif is_show_msg:
            self.edit_val._field_label_text = tr("events.field_do_message", "Do — Message")
            self.edit_val.set_value_mode("warn_if_empty_text", reset_armed=reset_arm)
        elif is_scalar:
            self.edit_val._field_label_text = tr("events.field_do_value", "Do — Value")
            self.edit_val.set_value_mode("text", reset_armed=reset_arm)
        else:
            self.edit_val.set_value_mode("disabled", reset_armed=reset_arm)

        if is_attr:
            self._lbl_val_status._field = self.edit_attr
            set_status_label_retain_slot(self._lbl_val_status, True)
            self.edit_attr._field_label_text = tr("events.field_do_attr", "Do — Attribute name")
            self.edit_attr.set_value_mode("required_text", reset_armed=reset_arm)
        else:
            self._lbl_val_status._field = self.edit_val
            val_validates = act in (
                ACTION_SET_VAR, ACTION_ROTATE_TO, ACTION_ROTATE_BY,
                ACTION_SET_VALUE, ACTION_SHOW_MESSAGE,
            )
            set_status_label_retain_slot(self._lbl_val_status, val_validates)
            self.edit_attr.set_value_mode("disabled", reset_armed=reset_arm)

    def retranslate_ui(self) -> None:
        """Cập nhật toàn bộ nhãn / combo / tooltip / placeholder của hàng hành động khi đổi ngôn ngữ."""
        prev_loading = self._loading_action
        self._loading_action = True
        try:
            self.cmb_action.blockSignals(True)
            try:
                for i, (_key, i18n_k, default_lbl) in enumerate(ACTION_ITEMS):
                    if i < self.cmb_action.count():
                        self.cmb_action.setItemText(i, tr(i18n_k, default_lbl))
            finally:
                self.cmb_action.blockSignals(False)
            _lock_combo_width_to_items(self.cmb_action, min_w=150)

            self.btn_pick_tgt.setText(tr("events.btn_pick", "Pick"))
            self.btn_pick_tgt.setToolTip(tr("events.tip_pick_target", "Pick target widget on canvas"))

            self.cmb_visible.blockSignals(True)
            try:
                if self.cmb_visible.count() >= 2:
                    self.cmb_visible.setItemText(0, tr("events.vis_show", "Show"))
                    self.cmb_visible.setItemText(1, tr("events.vis_hide", "Hide"))
            finally:
                self.cmb_visible.blockSignals(False)
            _lock_combo_width_to_items(self.cmb_visible, min_w=84)

            self.cmb_sim_cmd.blockSignals(True)
            try:
                for i, (_cmd_key, i18n_k, default_lbl) in enumerate(SIM_CMD_ITEMS):
                    if i < self.cmb_sim_cmd.count():
                        self.cmb_sim_cmd.setItemText(i, tr(i18n_k, default_lbl))
            finally:
                self.cmb_sim_cmd.blockSignals(False)
            _lock_combo_width_to_items(self.cmb_sim_cmd, min_w=135)

            self.spin_msg_dur.setToolTip(
                tr("events.tip_msg_duration", "Auto-hide duration in seconds (0 = stay until closed)")
            )
            self.edit_attr.setPlaceholderText(tr("events.ph_attr", "attr"))
            self.edit_attr.set_empty_error_message(
                tr("events.err_attr_empty", "Attribute name is required")
            )
            self.btn_pick_pt.setText(tr("events.btn_pick_pt", "Pick"))

            act = self.cmb_action.currentData()
            if act == ACTION_SHOW_MESSAGE:
                self.edit_val.setPlaceholderText(tr("events.ph_message", "Notification text..."))
                self.edit_val._field_label_text = tr("events.field_do_message", "Do — Message")
            elif act == ACTION_SET_VAR:
                self.edit_val.setPlaceholderText(tr("events.ph_var_value", "0, 1, v0*cos(phi)..."))
                self.edit_val._field_label_text = tr("events.field_do_var_expr", "Do — Variable formula")
            elif act in (ACTION_ROTATE_TO, ACTION_ROTATE_BY):
                self.edit_val.setPlaceholderText(tr("events.ph_value", "value"))
                self.edit_val._field_label_text = tr("events.field_do_angle", "Do — Angle (deg)")
            else:
                self.edit_val.setPlaceholderText(tr("events.ph_value", "value"))
                self.edit_val._field_label_text = tr("events.field_do_value", "Do — Value")
            self.edit_attr._field_label_text = tr("events.field_do_attr", "Do — Attribute name")
            self.edit_val._run_validation()
            self.edit_attr._run_validation()
        finally:
            self._loading_action = prev_loading

    def load_action(self, spec: ActionSpec) -> None:
        self._loading_action = True
        try:
            idx = self.cmb_action.findData(spec.action)
            self.cmb_action.setCurrentIndex(max(0, idx))
            self._prev_action = self.cmb_action.currentData() or spec.action
            if spec.action == ACTION_SET_VAR:
                self._target_mode = "var"
                RuleEditorWidget._populate_var_combo(
                    self.cmb_target,
                    self._var_entries,
                    spec.target,
                    preserve_unknown=True,
                )
                self.edit_val.setText("" if spec.value is None else str(spec.value))
            elif spec.action == ACTION_SIM_CONTROL:
                self._target_mode = "widget"
                self._populate_combo(self.cmb_target, self._widget_names, "", preserve_unknown=False)
                cmd = str(spec.value or SIM_CMD_PAUSE).strip().lower()
                c_idx = self.cmb_sim_cmd.findData(cmd)
                self.cmb_sim_cmd.setCurrentIndex(max(0, c_idx))
                self.edit_val.setText("")
            elif spec.action == ACTION_SHOW_MESSAGE:
                self._target_mode = "widget"
                self._populate_combo(self.cmb_target, self._widget_names, "", preserve_unknown=False)
                self.edit_val.setText("" if spec.value is None else str(spec.value))
                try:
                    dur = float(spec.attr) if str(spec.attr or "").strip() else 2.5
                except (TypeError, ValueError):
                    dur = 2.5
                self.spin_msg_dur.setValue(max(0.0, min(60.0, dur)))
            else:
                self._target_mode = "widget"
                self._populate_combo(
                    self.cmb_target,
                    self._widget_names,
                    spec.target,
                    preserve_unknown=bool(spec.target),
                )
                if spec.action == ACTION_SET_VISIBLE:
                    vis = 0 if str(spec.value).strip().lower() in ("0", "false", "no") else 1
                    self.cmb_visible.setCurrentIndex(0 if vis else 1)
                elif spec.action in (ACTION_MOVE_TO, ACTION_MOVE_BY):
                    self.spin_x.setValue(float(spec.x or 0.0))
                    self.spin_y.setValue(float(spec.y or 0.0))
                elif spec.action in (ACTION_SET_COLOR, ACTION_TOGGLE_COLOR):
                    if spec.color and len(spec.color) >= 3:
                        c = list(spec.color[:4])
                        if len(c) == 3:
                            c.append(255)
                        self._color = c
                    if spec.color2 and len(spec.color2) >= 3:
                        c2 = list(spec.color2[:4])
                        if len(c2) == 3:
                            c2.append(255)
                        self._color2 = c2
                    self._refresh_color_btns()
                elif spec.action == ACTION_SET_ATTR:
                    self.edit_attr.setText(spec.attr)
                    self.edit_val.setText("" if spec.value is None else str(spec.value))
                else:
                    self.edit_val.setText("" if spec.value is None else str(spec.value))
            self._sync_param_visibility(interactive=False)
        finally:
            self._loading_action = False

    def build_action(self) -> ActionSpec:
        act = self.cmb_action.currentData() or ACTION_SET_TEXT
        target = (
            RuleEditorWidget._clean_var_name(self.cmb_target)
            if act == ACTION_SET_VAR
            else self.cmb_target.currentText().strip()
        )
        if act == ACTION_SET_VAR:
            return ActionSpec(action=act, target=target, value=self.edit_val.text().strip())
        if act == ACTION_SIM_CONTROL:
            return ActionSpec(action=act, target="", value=self.cmb_sim_cmd.currentData() or SIM_CMD_PAUSE)
        if act == ACTION_SHOW_MESSAGE:
            return ActionSpec(
                action=act,
                target="",
                value=self.edit_val.text(),
                attr=f"{self.spin_msg_dur.value():g}",
            )
        if act == ACTION_TOGGLE_VISIBLE:
            return ActionSpec(action=act, target=target)
        if act == ACTION_SET_VISIBLE:
            return ActionSpec(action=act, target=target, value=int(self.cmb_visible.currentData()))
        if act in (ACTION_MOVE_TO, ACTION_MOVE_BY):
            return ActionSpec(action=act, target=target, x=self.spin_x.value(), y=self.spin_y.value())
        if act == ACTION_SET_COLOR:
            return ActionSpec(action=act, target=target, color=list(self._color))
        if act == ACTION_TOGGLE_COLOR:
            return ActionSpec(action=act, target=target, color=list(self._color), color2=list(self._color2))
        if act == ACTION_SET_ATTR:
            return ActionSpec(action=act, target=target, attr=self.edit_attr.text().strip(), value=self.edit_val.text())
        return ActionSpec(action=act, target=target, value=self.edit_val.text())


class RuleEditorWidget(QWidget):
    """Trinh soan 1 luat EventRule (When / If / Do / Timing)."""

    modified = pyqtSignal()

    def __init__(
        self,
        request_pick: Optional[Callable[[str, Callable], None]] = None,
        parent=None,
    ):
        super().__init__(parent)
        self._request_pick = request_pick
        self._widget_names: List[str] = []
        self._var_names: List[str] = []
        self._var_entries: List[tuple[str, str]] = []
        self._current_rule_id: str = ""
        self._action_rows: List[_ActionRowWidget] = []
        self._loading: bool = False

        self.setObjectName("ruleEditorWidget")

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 4, 10, 4)
        root.setSpacing(4)

        # --- Thong tin chung + When ---
        self.grp_when = QGroupBox(tr("events.grp_when", "When"), self)
        grp_when = self.grp_when
        form_w = QFormLayout(grp_when)
        form_w.setContentsMargins(10, 6, 10, 6)
        form_w.setHorizontalSpacing(10)
        form_w.setVerticalSpacing(4)
        form_w.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        form_w.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        self.cmb_trigger = QComboBox(grp_when)
        self.cmb_trigger.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        for key, i18n_k, default_lbl in TRIGGER_ITEMS:
            self.cmb_trigger.addItem(tr(i18n_k, default_lbl), key)
        self.cmb_trigger.currentIndexChanged.connect(self._sync_trigger_fields)
        form_w.addRow(tr("events.lbl_trigger", "Trigger:"), self.cmb_trigger)

        # Widget nguon (value_changed / value_cond) - margin 0 de thang hang tuyet doi voi Trigger
        self._row_src_w = QWidget(grp_when)
        row_src = QHBoxLayout(self._row_src_w)
        row_src.setContentsMargins(0, 0, 0, 0)
        row_src.setSpacing(6)
        self.cmb_widget = QComboBox(self._row_src_w)
        self.cmb_widget.setEditable(True)
        self.btn_pick_src = QPushButton(tr("events.btn_pick", "Pick"), self._row_src_w)
        self.btn_pick_src.setMinimumWidth(52)
        self.btn_pick_src.clicked.connect(lambda: self._pick_widget_into(self.cmb_widget))
        row_src.addWidget(self.cmb_widget, 1)
        row_src.addWidget(self.btn_pick_src)
        form_w.addRow(tr("events.lbl_source", "Widget:"), self._row_src_w)

        # Cap A - B (overlap) kem nut Pick nhanh cho ca 2 doi tuong
        self._row_ov_w = QWidget(grp_when)
        row_ov = QHBoxLayout(self._row_ov_w)
        row_ov.setContentsMargins(0, 0, 0, 0)
        row_ov.setSpacing(6)
        self.cmb_a = QComboBox(self._row_ov_w)
        self.cmb_a.setEditable(True)
        self.btn_pick_a = QPushButton(tr("events.btn_pick", "Pick"), self._row_ov_w)
        self.btn_pick_a.setToolTip(tr("events.tip_pick_target", "Pick target widget on canvas"))
        self.btn_pick_a.setMinimumWidth(48)
        self.btn_pick_a.clicked.connect(lambda: self._pick_widget_into(self.cmb_a))
        self.cmb_b = QComboBox(self._row_ov_w)
        self.cmb_b.setEditable(True)
        self.btn_pick_b = QPushButton(tr("events.btn_pick", "Pick"), self._row_ov_w)
        self.btn_pick_b.setToolTip(tr("events.tip_pick_target", "Pick target widget on canvas"))
        self.btn_pick_b.setMinimumWidth(48)
        self.btn_pick_b.clicked.connect(lambda: self._pick_widget_into(self.cmb_b))
        row_ov.addWidget(self.cmb_a, 1)
        row_ov.addWidget(self.btn_pick_a)
        row_ov.addWidget(QLabel("↔", self._row_ov_w))
        row_ov.addWidget(self.cmb_b, 1)
        row_ov.addWidget(self.btn_pick_b)
        form_w.addRow(tr("events.lbl_pair", "Objects A / B:"), self._row_ov_w)

        # Bien mo hinh (var_cond)
        self.cmb_var = QComboBox(grp_when)
        self.cmb_var.setEditable(True)
        self.cmb_var.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        form_w.addRow(tr("events.lbl_var", "Variable:"), self.cmb_var)

        # Toan tu + gia tri nguong + suon edge (boc QVBoxLayout de chen nhan loi 0px khi hop le)
        self._row_cmp_w = QWidget(grp_when)
        v_cmp = QVBoxLayout(self._row_cmp_w)
        v_cmp.setContentsMargins(0, 0, 0, 0)
        v_cmp.setSpacing(2)
        row_cmp = QHBoxLayout()
        row_cmp.setContentsMargins(0, 0, 0, 0)
        row_cmp.setSpacing(6)
        self.cmb_op = QComboBox(self._row_cmp_w)
        self.cmb_op.addItems(list(VALID_OPERATORS))
        _lock_combo_width_to_items(self.cmb_op, min_w=68)
        self.cmb_op.currentIndexChanged.connect(lambda _i: self._sync_threshold_validation_mode())
        self.edit_threshold = _RuleValueLineEdit(self._row_cmp_w, mode="disabled")
        self.edit_threshold.setText("0")
        self.edit_threshold._field_label_text = tr("events.field_when_cond", "When — Condition")
        self.cmb_edge = QComboBox(self._row_cmp_w)
        self.cmb_edge.addItem(tr("events.edge_enter", "Enter"), EDGE_ENTER)
        self.cmb_edge.addItem(tr("events.edge_exit", "Exit"), EDGE_EXIT)
        self.cmb_edge.addItem(tr("events.edge_both", "Both"), EDGE_BOTH)
        _lock_combo_width_to_items(self.cmb_edge, min_w=86)
        self._cmp_tail_spacer = QWidget(self._row_cmp_w)
        self._cmp_tail_spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        row_cmp.addWidget(self.cmb_op)
        row_cmp.addWidget(self.edit_threshold, 1)
        row_cmp.addWidget(self.cmb_edge)
        row_cmp.addWidget(self._cmp_tail_spacer, 1)
        v_cmp.addLayout(row_cmp)
        self._lbl_threshold_status = create_status_label(self._row_cmp_w, retain_slot=False)
        v_cmp.addWidget(self._lbl_threshold_status)
        _wire_inline_status(self.edit_threshold, self._lbl_threshold_status)
        form_w.addRow(tr("events.lbl_cond", "Condition:"), self._row_cmp_w)

        # Chu ky timer (s)
        self.spin_interval = QDoubleSpinBox(grp_when)
        self.spin_interval.setRange(0.01, 3600.0)
        self.spin_interval.setDecimals(2)
        self.spin_interval.setSingleStep(0.1)
        self.spin_interval.setValue(0.5)
        self.spin_interval.setSuffix(" s")
        form_w.addRow(tr("events.lbl_interval", "Interval:"), self.spin_interval)

        self._form_when = form_w
        root.addWidget(grp_when)

        # --- If (optional condition) ---
        if_frame = QFrame(self)
        if_frame.setFrameShape(QFrame.Shape.NoFrame)
        v_if = QVBoxLayout(if_frame)
        v_if.setContentsMargins(2, 2, 2, 2)
        v_if.setSpacing(2)
        row_if = QHBoxLayout()
        row_if.setContentsMargins(0, 0, 0, 0)
        row_if.setSpacing(6)
        self.cb_if = QCheckBox(tr("events.lbl_if", "If:"), if_frame)
        self.cb_if.toggled.connect(self._sync_if_enabled)
        self.cmb_if_kind = QComboBox(if_frame)
        self.cmb_if_kind.addItem(tr("events.if_widget", "Widget"), "widget")
        self.cmb_if_kind.addItem(tr("events.if_var", "Variable"), "var")
        _lock_combo_width_to_items(self.cmb_if_kind, min_w=104)
        self.cmb_if_kind.currentIndexChanged.connect(self._on_if_kind_changed)
        self.cmb_if_name = QComboBox(if_frame)
        self.cmb_if_name.setEditable(True)
        self.cmb_if_op = QComboBox(if_frame)
        self.cmb_if_op.addItems(list(VALID_OPERATORS))
        _lock_combo_width_to_items(self.cmb_if_op, min_w=68)
        self.cmb_if_op.currentIndexChanged.connect(lambda _i: self._sync_if_validation_mode())
        self.edit_if_val = _RuleValueLineEdit(if_frame, mode="disabled")
        self.edit_if_val.setText("0")
        self.edit_if_val._field_label_text = tr("events.field_if_val", "If — Value")
        row_if.addWidget(self.cb_if)
        row_if.addWidget(self.cmb_if_kind)
        row_if.addWidget(self.cmb_if_name, 2)
        row_if.addWidget(self.cmb_if_op)
        row_if.addWidget(self.edit_if_val, 1)
        v_if.addLayout(row_if)
        self._lbl_if_status = create_status_label(if_frame, retain_slot=False)
        v_if.addWidget(self._lbl_if_status)
        _wire_inline_status(self.edit_if_val, self._lbl_if_status)
        root.addWidget(if_frame)

        # --- Do (actions) ---
        self.grp_do = QGroupBox(tr("events.grp_do", "Do"), self)
        grp_do = self.grp_do
        v_do = QVBoxLayout(grp_do)
        v_do.setContentsMargins(10, 6, 10, 8)
        v_do.setSpacing(6)
        self._actions_box = QVBoxLayout()
        self._actions_box.setContentsMargins(0, 0, 0, 0)
        self._actions_box.setSpacing(4)
        v_do.addLayout(self._actions_box)

        add_act_row = QHBoxLayout()
        add_act_row.setContentsMargins(0, 2, 0, 0)
        self.btn_add_act = QPushButton(tr("events.btn_add_action", "+ Add action"), grp_do)
        self.btn_add_act.clicked.connect(lambda: self.add_action_row())
        add_act_row.addWidget(self.btn_add_act)
        add_act_row.addStretch()
        v_do.addLayout(add_act_row)
        root.addWidget(grp_do)

        # --- Timing & Meta ---
        meta_frame = QFrame(self)
        meta_frame.setFrameShape(QFrame.Shape.NoFrame)
        row_meta = QHBoxLayout(meta_frame)
        row_meta.setContentsMargins(2, 2, 2, 2)
        row_meta.setSpacing(8)
        self.cmb_repeat = QComboBox(meta_frame)
        self.cmb_repeat.addItem(tr("events.rep_repeat", "Repeat"), REPEAT_REPEAT)
        self.cmb_repeat.addItem(tr("events.rep_once", "Once"), REPEAT_ONCE)
        _lock_combo_width_to_items(self.cmb_repeat, min_w=98)

        self.spin_delay = QDoubleSpinBox(meta_frame)
        self.spin_delay.setRange(0.0, 3600.0)
        self.spin_delay.setDecimals(2)
        self.spin_delay.setPrefix(tr("events.lbl_delay", "Delay: "))
        self.spin_delay.setSuffix(" s")
        self.spin_delay.setMinimumWidth(124)

        self.spin_cooldown = QDoubleSpinBox(meta_frame)
        self.spin_cooldown.setRange(0.0, 3600.0)
        self.spin_cooldown.setDecimals(2)
        self.spin_cooldown.setPrefix(tr("events.lbl_cooldown", "Cooldown: "))
        self.spin_cooldown.setSuffix(" s")
        self.spin_cooldown.setMinimumWidth(142)

        self.cb_enabled = QCheckBox(tr("events.lbl_enabled", "Enabled"), meta_frame)
        self.cb_enabled.setChecked(True)

        row_meta.addWidget(self.cmb_repeat)
        row_meta.addWidget(self.spin_delay)
        row_meta.addWidget(self.spin_cooldown)
        row_meta.addStretch()
        row_meta.addWidget(self.cb_enabled)
        root.addWidget(meta_frame)
        root.addStretch(1)

        self._sync_trigger_fields()
        self._sync_if_enabled(False)
        self._connect_dirty_signals()

    def _relock_fixed_combo_widths(self) -> None:
        _lock_combo_width_to_items(self.cmb_op, min_w=68)
        _lock_combo_width_to_items(self.cmb_edge, min_w=86)
        _lock_combo_width_to_items(self.cmb_if_kind, min_w=104)
        _lock_combo_width_to_items(self.cmb_if_op, min_w=68)
        _lock_combo_width_to_items(self.cmb_repeat, min_w=98)
        for row in self._action_rows:
            _lock_combo_width_to_items(row.cmb_action, min_w=150)
            _lock_combo_width_to_items(row.cmb_visible, min_w=84)
            _lock_combo_width_to_items(row.cmb_sim_cmd, min_w=135)

    def retranslate_ui(self) -> None:
        """Dịch lại toàn bộ nhãn, nhóm, combo, nút và hàng hành động khi hot-switch ngôn ngữ."""
        prev_loading = self._loading
        self._loading = True
        try:
            self.grp_when.setTitle(tr("events.grp_when", "When"))
            form_labels = (
                (self.cmb_trigger, "events.lbl_trigger", "Trigger:"),
                (self._row_src_w, "events.lbl_source", "Widget:"),
                (self._row_ov_w, "events.lbl_pair", "Objects A / B:"),
                (self.cmb_var, "events.lbl_var", "Variable:"),
                (self._row_cmp_w, "events.lbl_cond", "Condition:"),
                (self.spin_interval, "events.lbl_interval", "Interval:"),
            )
            for field, key, default_lbl in form_labels:
                lbl = self._form_when.labelForField(field)
                if isinstance(lbl, QLabel):
                    lbl.setText(tr(key, default_lbl))

            self.cmb_trigger.blockSignals(True)
            try:
                for i, (_key, i18n_k, default_lbl) in enumerate(TRIGGER_ITEMS):
                    if i < self.cmb_trigger.count():
                        self.cmb_trigger.setItemText(i, tr(i18n_k, default_lbl))
            finally:
                self.cmb_trigger.blockSignals(False)

            pick_txt = tr("events.btn_pick", "Pick")
            pick_tip = tr("events.tip_pick_target", "Pick target widget on canvas")
            self.btn_pick_src.setText(pick_txt)
            self.btn_pick_a.setText(pick_txt)
            self.btn_pick_a.setToolTip(pick_tip)
            self.btn_pick_b.setText(pick_txt)
            self.btn_pick_b.setToolTip(pick_tip)

            self.cmb_edge.blockSignals(True)
            try:
                edge_items = (
                    ("events.edge_enter", "Enter"),
                    ("events.edge_exit", "Exit"),
                    ("events.edge_both", "Both"),
                )
                for i, (key, default_lbl) in enumerate(edge_items):
                    if i < self.cmb_edge.count():
                        self.cmb_edge.setItemText(i, tr(key, default_lbl))
            finally:
                self.cmb_edge.blockSignals(False)

            self.edit_threshold._field_label_text = tr("events.field_when_cond", "When — Condition")
            self._sync_threshold_validation_mode(reset_armed=False)

            self.cb_if.setText(tr("events.lbl_if", "If:"))
            self.cmb_if_kind.blockSignals(True)
            try:
                if self.cmb_if_kind.count() >= 2:
                    self.cmb_if_kind.setItemText(0, tr("events.if_widget", "Widget"))
                    self.cmb_if_kind.setItemText(1, tr("events.if_var", "Variable"))
            finally:
                self.cmb_if_kind.blockSignals(False)

            self.edit_if_val._field_label_text = tr("events.field_if_val", "If — Value")
            self._sync_if_validation_mode(reset_armed=False)

            self.grp_do.setTitle(tr("events.grp_do", "Do"))
            self.btn_add_act.setText(tr("events.btn_add_action", "+ Add action"))
            for row in self._action_rows:
                row.retranslate_ui()

            self.cmb_repeat.blockSignals(True)
            try:
                if self.cmb_repeat.count() >= 2:
                    self.cmb_repeat.setItemText(0, tr("events.rep_repeat", "Repeat"))
                    self.cmb_repeat.setItemText(1, tr("events.rep_once", "Once"))
            finally:
                self.cmb_repeat.blockSignals(False)

            self.spin_delay.setPrefix(tr("events.lbl_delay", "Delay: "))
            self.spin_cooldown.setPrefix(tr("events.lbl_cooldown", "Cooldown: "))
            self.cb_enabled.setText(tr("events.lbl_enabled", "Enabled"))
            self._relock_fixed_combo_widths()
        finally:
            self._loading = prev_loading

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            self._relock_fixed_combo_widths()

    def _emit_modified(self, *_args) -> None:
        if not self._loading:
            self.modified.emit()

    def _connect_dirty_signals(self) -> None:
        for cmb in (
            self.cmb_trigger, self.cmb_op, self.cmb_edge,
            self.cmb_if_kind, self.cmb_if_op, self.cmb_repeat,
        ):
            cmb.currentIndexChanged.connect(self._emit_modified)
        for cmb in (self.cmb_widget, self.cmb_a, self.cmb_b, self.cmb_var, self.cmb_if_name):
            cmb.currentIndexChanged.connect(lambda _i, c=cmb: _ActionRowWidget._reset_combo_cursor(c))
            cmb.currentTextChanged.connect(self._emit_modified)
        for ed in (self.edit_threshold, self.edit_if_val):
            ed.textChanged.connect(self._emit_modified)
        for sp in (self.spin_interval, self.spin_delay, self.spin_cooldown):
            sp.valueChanged.connect(self._emit_modified)
        for cb in (self.cb_if, self.cb_enabled):
            cb.toggled.connect(self._emit_modified)

    @staticmethod
    def _clean_var_name(combo: QComboBox) -> str:
        """Lay ten bien sach tu combo (uu tien itemData neu chon tu danh sach mo ta)."""
        text = combo.currentText().strip()
        idx = combo.currentIndex()
        if idx >= 0 and combo.itemText(idx) == text:
            data = combo.itemData(idx)
            if isinstance(data, str) and data.strip():
                return data.strip()
        # Neu user go/sua chuoi dang "x  [Cumulate = 0]" -> tach phan truoc "  ["
        if "  [" in text:
            return text.split("  [", 1)[0].strip()
        return text

    @staticmethod
    def _populate_var_combo(
        combo: QComboBox,
        entries: List[tuple[str, str]],
        current: Optional[str] = None,
        preserve_unknown: bool = True,
    ) -> None:
        cur = RuleEditorWidget._clean_var_name(combo) if current is None else (current or "").strip()
        combo.clear()
        for name, label in entries:
            combo.addItem(label, name)
        if cur:
            idx = combo.findData(cur)
            if idx >= 0:
                combo.setCurrentIndex(idx)
                _ActionRowWidget._reset_combo_cursor(combo)
                return
            low = cur.lower()
            for i, (name, _lbl) in enumerate(entries):
                if name.lower() == low:
                    combo.setCurrentIndex(i)
                    _ActionRowWidget._reset_combo_cursor(combo)
                    return
            if preserve_unknown:
                combo.setEditText(cur)
                _ActionRowWidget._reset_combo_cursor(combo)
                return
        if entries:
            combo.setCurrentIndex(0)
        else:
            combo.setEditText("")
        _ActionRowWidget._reset_combo_cursor(combo)

    def _sync_threshold_validation_mode(self, *, reset_armed: bool = False) -> None:
        t = self.cmb_trigger.currentData()
        op = self.cmb_op.currentText() or ">"
        if t == TRIGGER_VAR_COND:
            set_status_label_retain_slot(self._lbl_threshold_status, True)
            self.edit_threshold.setPlaceholderText(tr("events.ph_var_value", "0, 1, v0*cos(phi)..."))
            self.edit_threshold.set_value_mode("formula", reset_armed=reset_armed)
        elif t == TRIGGER_SIM_TIME:
            set_status_label_retain_slot(self._lbl_threshold_status, True)
            self.edit_threshold.setPlaceholderText("0.0")
            self.edit_threshold.set_value_mode("non_neg_number", reset_armed=reset_armed)
        elif t == TRIGGER_VALUE_COND:
            if op in _ORDER_OPS:
                set_status_label_retain_slot(self._lbl_threshold_status, True)
                self.edit_threshold.setPlaceholderText("0")
                self.edit_threshold.set_value_mode("number", reset_armed=reset_armed)
            else:
                set_status_label_retain_slot(self._lbl_threshold_status, False)
                self.edit_threshold.setPlaceholderText(tr("events.ph_value", "value"))
                self.edit_threshold.set_value_mode("text", reset_armed=reset_armed)
        else:
            set_status_label_retain_slot(self._lbl_threshold_status, False)
            self.edit_threshold.set_value_mode("disabled", reset_armed=reset_armed)

    def _sync_if_validation_mode(self, *, reset_armed: bool = False) -> None:
        if not self.cb_if.isChecked():
            set_status_label_retain_slot(self._lbl_if_status, False)
            self.edit_if_val.set_value_mode("disabled", reset_armed=reset_armed)
            return
        kind = self.cmb_if_kind.currentData() or "widget"
        op = self.cmb_if_op.currentText() or ">"
        if kind == "var":
            set_status_label_retain_slot(self._lbl_if_status, True)
            self.edit_if_val.setPlaceholderText(tr("events.ph_var_value", "0, 1, v0*cos(phi)..."))
            self.edit_if_val.set_value_mode("formula", reset_armed=reset_armed)
        elif op in _ORDER_OPS:
            set_status_label_retain_slot(self._lbl_if_status, True)
            self.edit_if_val.setPlaceholderText("0")
            self.edit_if_val.set_value_mode("number", reset_armed=reset_armed)
        else:
            set_status_label_retain_slot(self._lbl_if_status, False)
            self.edit_if_val.setPlaceholderText(tr("events.ph_value", "value"))
            self.edit_if_val.set_value_mode("text", reset_armed=reset_armed)

    def _on_if_kind_changed(self) -> None:
        prev = self._loading
        self._loading = True
        try:
            if self.cmb_if_kind.currentData() == "var":
                self._populate_var_combo(
                    self.cmb_if_name,
                    self._var_entries,
                    current=None,
                    preserve_unknown=False,
                )
            else:
                _ActionRowWidget._populate_combo(
                    self.cmb_if_name,
                    self._widget_names,
                    current=None,
                    preserve_unknown=False,
                )
        finally:
            self._loading = prev
        self._sync_if_validation_mode(reset_armed=True)

    def set_choices(
        self,
        widget_names: List[str],
        var_names: List[str],
        var_entries: Optional[List[tuple[str, str]]] = None,
    ) -> None:
        prev_loading = self._loading
        self._loading = True
        try:
            self._widget_names = list(widget_names)
            self._var_names = list(var_names)
            self._var_entries = (
                list(var_entries) if var_entries is not None else [(v, v) for v in self._var_names]
            )
            self.edit_threshold.set_allowed_variables(self._var_names, model_variables=self._var_names)
            self.edit_if_val.set_allowed_variables(self._var_names, model_variables=self._var_names)
            for cmb in (self.cmb_widget, self.cmb_a, self.cmb_b):
                _ActionRowWidget._populate_combo(cmb, self._widget_names)
            self._populate_var_combo(self.cmb_var, self._var_entries)
            if self.cmb_if_kind.currentData() == "var":
                self._populate_var_combo(self.cmb_if_name, self._var_entries)
            else:
                _ActionRowWidget._populate_combo(self.cmb_if_name, self._widget_names)
            for row in self._action_rows:
                row.set_widget_names(self._widget_names)
                row.set_var_entries(self._var_entries)
        finally:
            self._loading = prev_loading

    def _pick_widget_into(self, combo: QComboBox) -> None:
        if callable(self._request_pick):
            def _apply(name):
                if name:
                    _ActionRowWidget._populate_combo(combo, self._widget_names, name)
            self._request_pick("widget", _apply)

    def _set_form_row_visible(self, widget: QWidget, visible: bool) -> None:
        widget.setVisible(visible)
        lbl = self._form_when.labelForField(widget)
        if lbl is not None:
            lbl.setVisible(visible)

    def _sync_trigger_fields(self) -> None:
        t = self.cmb_trigger.currentData()
        self._set_form_row_visible(self._row_src_w, t in (TRIGGER_VALUE_CHANGED, TRIGGER_VALUE_COND))
        self._set_form_row_visible(self._row_ov_w, t == TRIGGER_OVERLAP)
        self._set_form_row_visible(self.cmb_var, t == TRIGGER_VAR_COND)
        needs_cmp = t in (TRIGGER_VALUE_COND, TRIGGER_VAR_COND, TRIGGER_SIM_TIME, TRIGGER_OVERLAP)
        self._set_form_row_visible(self._row_cmp_w, needs_cmp)
        self.cmb_op.setVisible(t in (TRIGGER_VALUE_COND, TRIGGER_VAR_COND, TRIGGER_SIM_TIME))
        self.edit_threshold.setVisible(t in (TRIGGER_VALUE_COND, TRIGGER_VAR_COND, TRIGGER_SIM_TIME))
        self.cmb_edge.setVisible(t in (TRIGGER_VALUE_COND, TRIGGER_VAR_COND, TRIGGER_OVERLAP))
        self._cmp_tail_spacer.setVisible(t == TRIGGER_OVERLAP)
        self._set_form_row_visible(self.spin_interval, t == TRIGGER_TIMER)
        can_pick = callable(self._request_pick)
        self.btn_pick_src.setVisible(can_pick)
        self.btn_pick_a.setVisible(can_pick)
        self.btn_pick_b.setVisible(can_pick)

        # Khi nguoi dung doi loai Trigger truc tiep: dong bo du lieu con hop le tranh du thua loai cu
        if not self._loading:
            prev_loading = self._loading
            self._loading = True
            try:
                if t in (TRIGGER_VALUE_CHANGED, TRIGGER_VALUE_COND):
                    cur_w = self.cmb_widget.currentText().strip()
                    if not cur_w or (self._widget_names and cur_w.lower() not in {w.lower() for w in self._widget_names}):
                        _ActionRowWidget._populate_combo(self.cmb_widget, self._widget_names, "", preserve_unknown=False)
                elif t == TRIGGER_OVERLAP:
                    cur_a = self.cmb_a.currentText().strip()
                    w_low = {w.lower() for w in self._widget_names}
                    if not cur_a or (self._widget_names and cur_a.lower() not in w_low):
                        _ActionRowWidget._populate_combo(self.cmb_a, self._widget_names, "", preserve_unknown=False)
                        cur_a = self.cmb_a.currentText().strip()
                    cur_b = self.cmb_b.currentText().strip()
                    if (
                        not cur_b
                        or (self._widget_names and cur_b.lower() not in w_low)
                        or (cur_a and cur_b.lower() == cur_a.lower())
                    ):
                        alt = next((w for w in self._widget_names if w.lower() != cur_a.lower()), "")
                        _ActionRowWidget._populate_combo(self.cmb_b, self._widget_names, alt, preserve_unknown=False)
                elif t == TRIGGER_VAR_COND:
                    cur_v = self._clean_var_name(self.cmb_var)
                    v_low = {v.lower() for v in self._var_names}
                    if not cur_v or (self._var_names and cur_v.lower() not in v_low):
                        self._populate_var_combo(self.cmb_var, self._var_entries, "", preserve_unknown=False)

                if t in (TRIGGER_VAR_COND, TRIGGER_SIM_TIME):
                    if not _is_numeric_text(self.edit_threshold.text()):
                        self.edit_threshold.setText("0")

                # Neu hang 'If' chua bat, dong bo san loai If cho khop ngu canh Trigger moi
                if not self.cb_if.isChecked():
                    want_kind = "var" if (t == TRIGGER_VAR_COND and self._var_entries) else "widget"
                    if self.cmb_if_kind.currentData() != want_kind:
                        k_idx = self.cmb_if_kind.findData(want_kind)
                        if k_idx >= 0:
                            self.cmb_if_kind.setCurrentIndex(k_idx)
                    if want_kind == "var":
                        self._populate_var_combo(self.cmb_if_name, self._var_entries, "", preserve_unknown=False)
                    else:
                        _ActionRowWidget._populate_combo(self.cmb_if_name, self._widget_names, "", preserve_unknown=False)
            finally:
                self._loading = prev_loading
        self._sync_threshold_validation_mode(reset_armed=not self._loading)

    def _sync_if_enabled(self, checked: bool) -> None:
        for w in (self.cmb_if_kind, self.cmb_if_name, self.cmb_if_op, self.edit_if_val):
            w.setEnabled(bool(checked))
        if checked and not self._loading:
            prev_loading = self._loading
            self._loading = True
            try:
                if self.cmb_if_kind.currentData() == "var":
                    cur = self._clean_var_name(self.cmb_if_name)
                    if not cur or (self._var_names and cur.lower() not in {v.lower() for v in self._var_names}):
                        self._populate_var_combo(self.cmb_if_name, self._var_entries, "", preserve_unknown=False)
                else:
                    cur = self.cmb_if_name.currentText().strip()
                    if not cur or (self._widget_names and cur.lower() not in {w.lower() for w in self._widget_names}):
                        _ActionRowWidget._populate_combo(self.cmb_if_name, self._widget_names, "", preserve_unknown=False)
            finally:
                self._loading = prev_loading
        self._sync_if_validation_mode(reset_armed=True)

    def add_action_row(self, spec: Optional[ActionSpec] = None) -> _ActionRowWidget:
        row = _ActionRowWidget(
            self._widget_names,
            on_remove=self._remove_action_row,
            request_pick=self._request_pick,
            on_changed=self._emit_modified,
            var_names=self._var_names,
            var_entries=self._var_entries,
            parent=self,
        )
        if spec is not None:
            row.load_action(spec)
        self._action_rows.append(row)
        self._actions_box.addWidget(row)
        self._emit_modified()
        return row

    def _remove_action_row(self, row: _ActionRowWidget) -> None:
        if row in self._action_rows:
            self._action_rows.remove(row)
            self._actions_box.removeWidget(row)
            row.setParent(None)
            row.deleteLater()
            self._emit_modified()

    def clear_actions(self) -> None:
        prev = self._loading
        self._loading = True
        try:
            for row in list(self._action_rows):
                self._remove_action_row(row)
        finally:
            self._loading = prev

    def load_rule(self, rule: EventRule) -> None:
        self._loading = True
        try:
            self._current_rule_id = rule.id
            idx = self.cmb_trigger.findData(rule.when.type)
            self.cmb_trigger.setCurrentIndex(max(0, idx))

            _ActionRowWidget._populate_combo(
                self.cmb_widget, self._widget_names, rule.when.widget, preserve_unknown=bool(rule.when.widget)
            )
            _ActionRowWidget._populate_combo(
                self.cmb_a, self._widget_names, rule.when.a, preserve_unknown=bool(rule.when.a)
            )
            default_b = rule.when.b
            if not default_b and len(self._widget_names) >= 2:
                cur_a = self.cmb_a.currentText().strip().lower()
                default_b = next((w for w in self._widget_names if w.lower() != cur_a), "")
            _ActionRowWidget._populate_combo(
                self.cmb_b, self._widget_names, default_b, preserve_unknown=bool(rule.when.b)
            )
            self._populate_var_combo(
                self.cmb_var, self._var_entries, rule.when.var, preserve_unknown=bool(rule.when.var)
            )

            op_idx = self.cmb_op.findText(rule.when.op)
            self.cmb_op.setCurrentIndex(max(0, op_idx))
            self.edit_threshold.setText(str(rule.when.value))
            edge_idx = self.cmb_edge.findData(rule.when.edge)
            self.cmb_edge.setCurrentIndex(max(0, edge_idx))
            self.spin_interval.setValue(max(0.01, float(rule.when.interval_s or 0.5)))

            if rule.condition is not None:
                self.cb_if.setChecked(True)
                k_idx = self.cmb_if_kind.findData(rule.condition.kind)
                self.cmb_if_kind.setCurrentIndex(max(0, k_idx))
                if rule.condition.kind == "var":
                    self._populate_var_combo(
                        self.cmb_if_name,
                        self._var_entries,
                        rule.condition.name,
                        preserve_unknown=True,
                    )
                else:
                    _ActionRowWidget._populate_combo(
                        self.cmb_if_name,
                        self._widget_names,
                        rule.condition.name,
                        preserve_unknown=True,
                    )
                io_idx = self.cmb_if_op.findText(rule.condition.op)
                self.cmb_if_op.setCurrentIndex(max(0, io_idx))
                self.edit_if_val.setText(str(rule.condition.value))
            else:
                self.cb_if.setChecked(False)
                default_if_kind = "var" if (rule.when.type == TRIGGER_VAR_COND and self._var_entries) else "widget"
                k_idx = self.cmb_if_kind.findData(default_if_kind)
                self.cmb_if_kind.setCurrentIndex(max(0, k_idx))
                if default_if_kind == "var":
                    self._populate_var_combo(self.cmb_if_name, self._var_entries, "", preserve_unknown=False)
                else:
                    _ActionRowWidget._populate_combo(self.cmb_if_name, self._widget_names, "", preserve_unknown=False)
                io_idx = self.cmb_if_op.findText(">")
                self.cmb_if_op.setCurrentIndex(max(0, io_idx))
                self.edit_if_val.setText("0")

            self.clear_actions()
            for act in rule.do:
                self.add_action_row(act)
            if not self._action_rows:
                self.add_action_row()

            r_idx = self.cmb_repeat.findData(rule.repeat)
            self.cmb_repeat.setCurrentIndex(max(0, r_idx))
            self.spin_delay.setValue(max(0.0, float(rule.delay_s)))
            self.spin_cooldown.setValue(max(0.0, float(rule.cooldown_s)))
            self.cb_enabled.setChecked(bool(rule.enabled))
            self._sync_if_enabled(self.cb_if.isChecked())
            self._sync_trigger_fields()
            self.edit_threshold.reset_armed()
            self.edit_if_val.reset_armed()
        finally:
            self._loading = False

    def build_rule(self, owner: str = "") -> EventRule:
        t = self.cmb_trigger.currentData() or TRIGGER_VALUE_CHANGED
        num_val = _parse_number_or_raw(self.edit_threshold.text())

        when = TriggerSpec(
            type=t,
            widget=self.cmb_widget.currentText().strip() if t in (TRIGGER_VALUE_CHANGED, TRIGGER_VALUE_COND) else "",
            a=self.cmb_a.currentText().strip() if t == TRIGGER_OVERLAP else "",
            b=self.cmb_b.currentText().strip() if t == TRIGGER_OVERLAP else "",
            var=self._clean_var_name(self.cmb_var) if t == TRIGGER_VAR_COND else "",
            op=(self.cmb_op.currentText() or ">") if t in (TRIGGER_VALUE_COND, TRIGGER_VAR_COND, TRIGGER_SIM_TIME) else ">",
            value=num_val if t in (TRIGGER_VALUE_COND, TRIGGER_VAR_COND, TRIGGER_SIM_TIME) else 0.0,
            edge=(self.cmb_edge.currentData() or EDGE_ENTER) if t in (TRIGGER_VALUE_COND, TRIGGER_VAR_COND, TRIGGER_OVERLAP) else EDGE_ENTER,
            interval_s=self.spin_interval.value() if t == TRIGGER_TIMER else 1.0,
        )
        cond = None
        if self.cb_if.isChecked():
            if_kind = self.cmb_if_kind.currentData() or "widget"
            cond_name = (
                self._clean_var_name(self.cmb_if_name)
                if if_kind == "var"
                else self.cmb_if_name.currentText().strip()
            )
            if cond_name:
                if_val = _parse_number_or_raw(self.edit_if_val.text())
                cond = ConditionSpec(
                    kind=if_kind,
                    name=cond_name,
                    op=self.cmb_if_op.currentText() or ">",
                    value=if_val,
                )

        actions = [row.build_action() for row in self._action_rows]
        resolved_owner = resolve_rule_owner(when, actions, prev_owner=owner, cond=cond)
        kwargs = {}
        if self._current_rule_id:
            kwargs["id"] = self._current_rule_id
        return EventRule(
            owner=resolved_owner,
            when=when,
            condition=cond,
            do=actions,
            delay_s=self.spin_delay.value(),
            repeat=self.cmb_repeat.currentData() or REPEAT_REPEAT,
            cooldown_s=self.spin_cooldown.value(),
            enabled=self.cb_enabled.isChecked(),
            **kwargs,
        )

