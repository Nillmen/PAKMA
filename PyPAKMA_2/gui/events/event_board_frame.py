"""
EventBoardFrame: Cua so Quan ly Su kien Khong code dang non-modal (Qt.WindowType.Tool),
bam sat kien truc WidgetControlFrame cua PyPAKMA_2.

- Khong chan thao tac canvas: vua nhin/chon doi tuong/lay toa do vua soan luat.
- Moi thay doi di qua CommandProcessor + ChangeEventRulesCommand (Ctrl+Z / Ctrl+Y).
- Lang nghe NotificationCenter("event_rules_changed") de dong bo tu dong khi Undo/Rename/Load.
"""
from __future__ import annotations

from typing import List, Optional

from PyQt6 import sip
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from gui.command.event_rules_cmd import ChangeEventRulesCommand
from gui.dlg.dialog_scroll_fit import install_stable_vscrollbar_gutter
from gui.events.behavior_presets import BEHAVIOR_PRESETS, create_preset_rule
from gui.events.event_log_widget import EventLogWidget
from gui.events.rule_editor_widget import RuleEditorWidget
from gui.input.status_feedback import (
    arm_validation_errors,
    collect_validation_errors,
    format_error_summary,
)
from gui.widget.widget import Widget
from model.event_rules import (
    EventRule,
    EventRuleSet,
    parse_event_rules,
    serialize_event_rules,
    validate_ruleset,
)
from model.notification_center import NotificationCenter
from util.constants import COLOR_STATUS_ERROR, COLOR_STATUS_WARN, COLOR_STATUS_OK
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
    NOTIF_EVENT_RULES_CHANGED,
    TRIGGER_ON_START,
    TRIGGER_ON_STOP,
    TRIGGER_OVERLAP,
    TRIGGER_SIM_TIME,
    TRIGGER_TIMER,
    TRIGGER_VALUE_CHANGED,
    TRIGGER_VALUE_COND,
    TRIGGER_VAR_COND,
)
from util.i18n import I18nManager, tr


def format_rule_human(rule: EventRule) -> str:
    """Cau mo ta tu nhien de doc cho cot Rule tren Event Board (da ngon ngu)."""
    if rule.name:
        return rule.name
    w = rule.when
    if w.type == TRIGGER_VALUE_CHANGED:
        when_s = tr("events.fmt_when_changed", "When {w} changes").format(w=w.widget or "?")
    elif w.type == TRIGGER_VALUE_COND:
        when_s = tr("events.fmt_when_cond", "When {w} {op} {v}").format(w=w.widget or "?", op=w.op, v=w.value)
    elif w.type == TRIGGER_OVERLAP:
        edge_lbl = tr(f"events.edge_{w.edge}", w.edge)
        when_s = tr("events.fmt_when_overlap", "When {a} ↔ {b} ({edge})").format(
            a=w.a or "?", b=w.b or "?", edge=edge_lbl
        )
    elif w.type == TRIGGER_VAR_COND:
        when_s = tr("events.fmt_when_cond", "When {w} {op} {v}").format(w=w.var or "?", op=w.op, v=w.value)
    elif w.type == TRIGGER_SIM_TIME:
        when_s = tr("events.fmt_when_time", "When t {op} {v}s").format(op=w.op, v=w.value)
    elif w.type == TRIGGER_TIMER:
        when_s = tr("events.fmt_when_timer", "Every {s}s").format(s=w.interval_s)
    elif w.type == TRIGGER_ON_START:
        when_s = tr("events.trig_on_start", "On simulation start")
    elif w.type == TRIGGER_ON_STOP:
        when_s = tr("events.trig_on_stop", "On simulation stop")
    else:
        when_s = w.type

    if rule.condition is not None and (rule.condition.name or "").strip():
        if_lbl = tr("events.lbl_if", "If:").rstrip(": ")
        when_s = f"{when_s} ({if_lbl} {rule.condition.name} {rule.condition.op} {rule.condition.value})"

    act_parts = []
    for a in rule.do:
        tgt = a.target or "?"
        if a.action == ACTION_SET_TEXT:
            act_parts.append(f'{tr("events.act_set_text", "Set text")} {tgt}="{a.value}"')
        elif a.action == ACTION_SET_VISIBLE:
            vis_lbl = tr("events.vis_hide", "Hide") if str(a.value).strip() in ("0", "False", "false") else tr("events.vis_show", "Show")
            act_parts.append(f"{vis_lbl} {tgt}")
        elif a.action == ACTION_TOGGLE_VISIBLE:
            act_parts.append(f'{tr("events.act_toggle_visible", "Toggle show/hide")} {tgt}')
        elif a.action == ACTION_TOGGLE_COLOR:
            act_parts.append(f'{tr("events.act_toggle_color", "Toggle color (A↔B)")} {tgt}')
        elif a.action == ACTION_SET_COLOR:
            act_parts.append(f'{tr("events.act_set_color", "Set color")} {tgt}')
        elif a.action == ACTION_MOVE_TO:
            act_parts.append(f'{tr("events.act_move_to", "Move to (x, y)")} {tgt} ({a.x}, {a.y})')
        elif a.action == ACTION_MOVE_BY:
            act_parts.append(f'{tr("events.act_move_by", "Move by (dx, dy)")} {tgt} ({a.x}, {a.y})')
        elif a.action == ACTION_SET_VALUE:
            act_parts.append(f'{tr("events.act_set_value", "Set value")} {tgt}={a.value}')
        elif a.action in (ACTION_ROTATE_TO, ACTION_ROTATE_BY):
            lbl = tr("events.act_rotate_to", "Rotate to (deg)") if a.action == ACTION_ROTATE_TO else tr("events.act_rotate_by", "Rotate by (deg)")
            act_parts.append(f"{lbl} {tgt} {a.value}°")
        elif a.action == ACTION_SET_ATTR:
            act_parts.append(f"{tgt}.{a.attr}={a.value}")
        elif a.action == ACTION_SET_VAR:
            act_parts.append(f'{tr("events.act_set_var", "Set model variable")} {tgt}={a.value}')
        elif a.action == ACTION_SIM_CONTROL:
            cmd = str(a.value or "pause").strip().lower()
            cmd_lbl = tr(f"events.sim_{cmd}", cmd.capitalize())
            act_parts.append(f'{tr("events.act_sim_control", "Simulation")}: {cmd_lbl}')
        elif a.action == ACTION_SHOW_MESSAGE:
            act_parts.append(f'{tr("events.act_show_message", "Show message")} "{a.value}"')
        else:
            act_parts.append(f"{a.action}({tgt})")

    return f"{when_s} → {', '.join(act_parts)}" if act_parts else when_s


class EventBoardFrame(QWidget):
    """Bang Su Kien Khong Code non-modal (Tool window)."""

    COL_ENABLED, COL_OWNER, COL_RULE, COL_STATUS = range(4)

    def __init__(self, doc, panel=None, pme_engine=None, parent=None):
        super().__init__(parent)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_EXPANDABLE
        configure_dialog_window(self, mode=WINDOW_MODE_EXPANDABLE, modal=False)
        self.doc = doc
        self.panel = panel
        self.pme_engine = pme_engine
        self._ruleset: EventRuleSet = EventRuleSet()
        self._visible_rule_indices: List[int] = []
        self._syncing = False
        self._owner_filter: str = ""  # "" = All, "__SELECTED__" = Selected, or widget name
        self._editor_dirty: bool = False
        self._loaded_rule_index: int = -1
        self._preview_snapshot = None

        self.setObjectName("eventBoardFrame")
        self.setWindowTitle(tr("events.board_title", "Event Board"))
        self.resize(820, 690)
        self.setMinimumSize(680, 500)

        self._init_ui()
        I18nManager.get_instance().register_retranslate_target(self)

        # Lang nghe NotificationCenter (Undo/Redo/Rename)
        self._notif_cb = self._on_rules_notification
        NotificationCenter.default_center().add_observer(NOTIF_EVENT_RULES_CHANGED, self._notif_cb)

        self._connect_panel(panel)
        if self.pme_engine is not None and hasattr(self.pme_engine, "rule_fired"):
            self.pme_engine.rule_fired.connect(self._on_rule_fired)

        self.reload_from_document()

    def _init_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # --- Thanh huong dan tai cho ngan gon + nut mo Tai lieu Event Board ---
        self.guide_banner = QFrame(self)
        self.guide_banner.setObjectName("eventBoardGuideBanner")
        guide_lay = QHBoxLayout(self.guide_banner)
        guide_lay.setContentsMargins(8, 4, 8, 4)
        guide_lay.setSpacing(8)
        self.lbl_guide = QLabel(
            tr(
                "events.guide_hint",
                "Create automatic reactions on Canvas: When [event] → (If [condition]) → Do [action]. Pick 'Behaviors' for ready-made templates or '+ Add', then use 'Test' to preview live on Canvas.",
            ),
            self.guide_banner,
        )
        self.lbl_guide.setWordWrap(True)
        guide_lay.addWidget(self.lbl_guide, 1)

        self.btn_help = QPushButton(tr("events.btn_help", "? Guide"), self.guide_banner)
        self.btn_help.setObjectName("guideHelpBtn")
        self.btn_help.setToolTip(tr("events.tip_help", "Open the Event Board guide in Documentation"))
        self.btn_help.clicked.connect(self._open_help_topic)
        guide_lay.addWidget(self.btn_help, 0)
        root.addWidget(self.guide_banner)

        # --- Hang loc & nut thao tac ---
        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 0)
        bar.setSpacing(6)
        self.lbl_filter = QLabel(tr("events.lbl_filter", "Filter:"), self)
        bar.addWidget(self.lbl_filter)
        self.cmb_filter = QComboBox(self)
        self.cmb_filter.setMinimumWidth(120)
        self.cmb_filter.setToolTip(tr("events.tip_filter", "Filter rules by all objects, currently selected object on Canvas, or a specific object"))
        self.cmb_filter.currentIndexChanged.connect(self._on_filter_changed)
        bar.addWidget(self.cmb_filter, 1)

        self.btn_add = QPushButton(tr("events.btn_add", "+ Add"), self)
        self.btn_add.setToolTip(tr("events.tip_add", "Create a new empty event rule"))
        self.btn_add.clicked.connect(self.add_new_rule)
        bar.addWidget(self.btn_add)

        # Khong ghi ky tu '▾' trong text vi setMenu() da tu ve mui ten dropdown cua Qt
        self.btn_presets = QPushButton(tr("events.btn_presets", "Behaviors"), self)
        self.btn_presets.setObjectName("eventPresetsBtn")
        self.btn_presets.setToolTip(tr("events.tip_presets", "Insert a ready-made interactive behavior template (click, collide, hit target, etc.)"))
        self.preset_menu = QMenu(self)
        self._preset_actions = []
        for key, i18n_k, default_lbl in BEHAVIOR_PRESETS:
            act = self.preset_menu.addAction(tr(i18n_k, default_lbl))
            act.triggered.connect(lambda _checked=False, k=key: self.add_preset_rule(k))
            self._preset_actions.append((act, i18n_k, default_lbl))
        self.btn_presets.setMenu(self.preset_menu)
        bar.addWidget(self.btn_presets)

        self.btn_duplicate = QPushButton(tr("events.btn_duplicate", "Duplicate"), self)
        self.btn_duplicate.setToolTip(tr("events.tip_duplicate", "Duplicate the selected rule"))
        self.btn_duplicate.clicked.connect(self.duplicate_selected_rule)
        bar.addWidget(self.btn_duplicate)

        self.btn_test = QPushButton(tr("events.btn_test", "Test"), self)
        self.btn_test.setToolTip(tr("events.tip_test", "Run this rule's actions right now on the Canvas to preview the effect safely"))
        self.btn_test.clicked.connect(self.test_selected_rule)
        bar.addWidget(self.btn_test)

        self.btn_reset_preview = QPushButton(tr("events.btn_reset_preview", "Reset preview"), self)
        self.btn_reset_preview.setToolTip(tr("events.tip_reset_preview", "Restore Canvas objects back to their design state before Test"))
        self.btn_reset_preview.clicked.connect(self.reset_preview)
        self.btn_reset_preview.setVisible(False)
        bar.addWidget(self.btn_reset_preview)

        self.btn_delete = QPushButton(tr("events.btn_delete", "Delete"), self)
        self.btn_delete.setToolTip(tr("events.tip_delete", "Delete the selected rule (can be undone with Ctrl+Z)"))
        self.btn_delete.clicked.connect(self.delete_selected_rule)
        bar.addWidget(self.btn_delete)

        self.btn_compact = QPushButton(tr("events.btn_compact", "Compact"), self)
        self.btn_compact.setToolTip(tr("events.tip_compact", "Collapse the lower editor to keep more space for viewing the Canvas"))
        self.btn_compact.setCheckable(True)
        self.btn_compact.toggled.connect(self._on_compact_toggled)
        bar.addWidget(self.btn_compact)

        root.addLayout(bar)

        # --- Splitter: Bang luat o tren, Trinh soan / Event Log o duoi ---
        self.splitter = QSplitter(Qt.Orientation.Vertical, self)
        self.splitter.setChildrenCollapsible(False)

        self.table = QTableWidget(0, 4, self)
        self.table.setHorizontalHeaderLabels([
            tr("events.col_on", "On"),
            tr("events.col_owner", "Owner"),
            tr("events.col_rule", "Rule"),
            tr("events.col_status", "Status"),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(28)
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(110)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        hdr = self.table.horizontalHeader()
        hdr.setMinimumSectionSize(38)
        hdr.setSectionResizeMode(self.COL_ENABLED, QHeaderView.ResizeMode.Fixed)
        hdr.setSectionResizeMode(self.COL_OWNER, QHeaderView.ResizeMode.Interactive)
        hdr.setSectionResizeMode(self.COL_RULE, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(self.COL_STATUS, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(self.COL_ENABLED, 40)
        self.table.setColumnWidth(self.COL_OWNER, 96)
        self.table.setColumnWidth(self.COL_STATUS, 68)
        self.table.itemSelectionChanged.connect(self._on_table_selection_changed)
        self.table.itemChanged.connect(self._on_table_item_changed)
        self.splitter.addWidget(self.table)

        # Tab duoi: Editor & Event Log
        self.bottom_tabs = QTabWidget(self)

        editor_container = QWidget(self)
        v_ed = QVBoxLayout(editor_container)
        v_ed.setContentsMargins(0, 0, 0, 0)
        v_ed.setSpacing(0)

        self.editor = RuleEditorWidget(request_pick=self._request_canvas_pick, parent=editor_container)
        self.editor.modified.connect(self._on_editor_modified)
        scroll = QScrollArea(editor_container)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(self.editor)
        install_stable_vscrollbar_gutter(scroll)
        v_ed.addWidget(scroll, 1)

        footer = QFrame(editor_container)
        footer.setFrameShape(QFrame.Shape.NoFrame)
        apply_row = QHBoxLayout(footer)
        apply_row.setContentsMargins(10, 6, 10, 8)
        apply_row.setSpacing(8)
        self.lbl_status = QLabel("", footer)
        self.lbl_status.setObjectName("eventScriptStatus")
        self.lbl_status.setProperty("statusState", "neutral")
        self.btn_apply = QPushButton(tr("events.btn_apply", "Apply changes"), footer)
        self.btn_apply.setObjectName("eventApplyBtn")
        self.btn_apply.setToolTip(tr("events.tip_apply", "Save the rule changes into the project"))
        self.btn_apply.clicked.connect(self.apply_editor_to_selected_rule)
        self._sync_apply_btn_width()
        apply_row.addWidget(self.lbl_status, 1)
        apply_row.addWidget(self.btn_apply)
        v_ed.addWidget(footer)

        self.event_log = EventLogWidget(self)

        self.bottom_tabs.addTab(editor_container, tr("events.tab_editor", "Rule editor"))
        self.bottom_tabs.addTab(self.event_log, tr("events.tab_log", "Event log"))
        self.splitter.addWidget(self.bottom_tabs)
        self.splitter.setSizes([125, 500])

        root.addWidget(self.splitter, 1)

    # ------------------------------------------------------------------
    # Quan ly vong doi an toan (giong WidgetControlFrame)
    # ------------------------------------------------------------------
    def _ui_alive(self) -> bool:
        if sip.isdeleted(self) or sip.isdeleted(self.table):
            return False
        if self.panel is not None and sip.isdeleted(self.panel):
            self.panel = None
        return True

    def _connect_panel(self, panel) -> None:
        self.panel = panel
        if self.panel is None:
            return
        self.panel.destroyed.connect(self._on_panel_destroyed)
        self.panel.selectionChanged.connect(self._on_scene_selection_changed)
        for sig_name in ("widget_added", "widget_removed", "widget_created"):
            sig = getattr(self.panel, sig_name, None)
            if sig is not None:
                sig.connect(lambda *_a: self.refresh_scene_choices())

    def _on_panel_destroyed(self, _qobj=None) -> None:
        self.panel = None

    def set_document(self, doc, panel=None) -> None:
        self.doc = doc
        if panel is not None and panel is not self.panel:
            self._connect_panel(panel)
        self.reload_from_document()

    def set_owner_filter(self, owner: str = "") -> None:
        self._owner_filter = owner or ""
        self._rebuild_filter_combo()
        self.refresh_table()

    def flush_pending_edits(self) -> None:
        """Luu ban sua dang do va tra preview (goi truoc khi Save hoac Run F9)."""
        if not self._ui_alive():
            return
        if self._editor_dirty:
            self._auto_apply_pending_edit()
        if self._preview_snapshot is not None:
            self.reset_preview()

    def closeEvent(self, event):
        self.flush_pending_edits()
        if self.panel is not None and not sip.isdeleted(self.panel):
            cancel = getattr(self.panel, "cancel_canvas_pick", None)
            if callable(cancel):
                cancel(notify=False)
        self.setWindowOpacity(1.0)
        super().closeEvent(event)

    def _on_rules_notification(self, _name, data) -> None:
        if not self._ui_alive():
            return
        if data is None or data is self.doc:
            self.reload_from_document()

    def _on_rule_fired(self, t: float, rule_id: str, summary: str) -> None:
        if self._ui_alive():
            self.event_log.append_event(t, rule_id, summary)

    def _on_compact_toggled(self, compact: bool) -> None:
        self.bottom_tabs.setVisible(not compact)

    # ------------------------------------------------------------------
    # Doc danh sach widget / bien va canvas picker
    # ------------------------------------------------------------------
    def _scene_widget_names(self) -> List[str]:
        names: List[str] = []
        if self.panel is not None and not sip.isdeleted(self.panel):
            for it in self.panel.items():
                if isinstance(it, Widget):
                    n = (getattr(it, "name", "") or "").strip()
                    if n and n not in names:
                        names.append(n)
        if not names and self.doc is not None:
            for elem in getattr(self.doc, "animation_elements", []) or []:
                n = str(elem.get("name", "") or "").strip() if hasattr(elem, "get") else ""
                if n and n not in names:
                    names.append(n)
        return sorted(names, key=str.lower)

    def _model_var_entries(self) -> List[tuple[str, str]]:
        """Tra ve danh sach (ten_bien, nhan_mo_ta) kem loai khoi & gia tri khoi tao."""
        entries: List[tuple[str, str]] = []
        seen: set[str] = set()
        model = getattr(self.doc, "model", None) if self.doc is not None else None
        widgets = getattr(model, "widgets", None) if model is not None else None
        if isinstance(widgets, dict):
            for k, wm in widgets.items():
                disp = str(getattr(wm, "display_name", None) or getattr(wm, "name", None) or k).strip()
                if not disp or disp.lower() in seen:
                    continue
                seen.add(disp.lower())
                cname = str(
                    (wm.get("__CLASS__", "") if hasattr(wm, "get") else "")
                    or (wm.get("className", "") if hasattr(wm, "get") else "")
                    or getattr(wm, "widget_type", "")
                    or ""
                )
                kind = ""
                if "Cumulate" in cname:
                    start = str(wm.get("start", wm.get("init_val", wm.get("value", ""))) if hasattr(wm, "get") else "").strip()
                    if len(start) > 24:
                        start = start[:23] + "…"
                    kind = f"Cumulate = {start}" if start else "Cumulate"
                elif "Constant" in cname:
                    val = str(wm.get("formula", wm.get("val", wm.get("value", ""))) if hasattr(wm, "get") else "").strip()
                    if len(val) > 24:
                        val = val[:23] + "…"
                    kind = f"Constant = {val}" if val else "Constant"
                elif "Variation" in cname:
                    kind = "Rate"
                elif "Function" in cname:
                    kind = "Function"
                elif "Measure" in cname:
                    kind = "Measure"
                elif "Steer" in cname:
                    kind = "Steer"
                label = f"{disp}  [{kind}]" if kind else disp
                entries.append((disp, label))
                if ("Cumulate" in cname or "Variation" in cname):
                    dname = f"d{disp}"
                    if dname.lower() not in seen:
                        seen.add(dname.lower())
                        entries.append((dname, f"{dname}  [Rate]"))
        return sorted(entries, key=lambda pair: pair[0].lower())

    def _model_var_names(self) -> List[str]:
        return [name for name, _lbl in self._model_var_entries()]

    def _selected_canvas_widget_name(self) -> str:
        if self.panel is not None and not sip.isdeleted(self.panel):
            for it in self.panel.selectedItems():
                if isinstance(it, Widget) and getattr(it, "name", ""):
                    return str(it.name)
        return ""

    def _request_canvas_pick(self, mode: str, callback, **pick_kwargs) -> None:
        if self.panel is None or sip.isdeleted(self.panel):
            return
        picker = getattr(self.panel, "request_canvas_pick", None)
        if callable(picker):
            self.lbl_status.setText(
                tr("events.pick_hint_pt", "Click canvas to pick coordinates (Right-click / Esc to cancel)...")
                if mode == "point"
                else tr("events.pick_hint_widget", "Click a widget on canvas (Right-click / Esc to cancel)...")
            )
            # Lam mo tam Event Board de nhin ro toan bo canvas khi pick
            self.setWindowOpacity(0.28)

            def _done(result):
                if self._ui_alive():
                    self.setWindowOpacity(1.0)
                    self.raise_()
                    self.lbl_status.setText("")
                if result is not None:
                    callback(result)

            if mode == "point":
                kw = dict(pick_kwargs)
                kw.setdefault("confirm", True)
                kw.setdefault("label", tr("events.pick_point_label", "Point"))
                try:
                    picker(mode, _done, **kw)
                    return
                except TypeError:
                    pass
            picker(mode, _done)

    # ------------------------------------------------------------------
    # Nap / Luu qua CommandProcessor (Undo/Redo)
    # ------------------------------------------------------------------
    def reload_from_document(self) -> None:
        if not self._ui_alive():
            return
        raw = ""
        if self.doc is not None and getattr(self.doc, "settings", None) is not None:
            raw = self.doc.settings.event_rules_json
        self._ruleset = parse_event_rules(raw)
        self.refresh_scene_choices()
        self.refresh_table()

    def refresh_scene_choices(self) -> None:
        if not self._ui_alive():
            return
        w_names = self._scene_widget_names()
        v_entries = self._model_var_entries()
        self.editor.set_choices(w_names, [n for n, _l in v_entries], var_entries=v_entries)
        self._rebuild_filter_combo(w_names)

    def _rebuild_filter_combo(self, w_names: Optional[List[str]] = None) -> None:
        names = list(w_names if w_names is not None else self._scene_widget_names())
        seen_low = {n.lower() for n in names}
        extra_owners: List[str] = []
        for r in self._ruleset.rules:
            ow = (r.owner or "").strip()
            if ow and ow.lower() not in seen_low:
                seen_low.add(ow.lower())
                extra_owners.append(ow)
        prev = self._owner_filter
        self._syncing = True
        try:
            self.cmb_filter.clear()
            self.cmb_filter.addItem(tr("events.filter_all", "All rules"), "")
            self.cmb_filter.addItem(tr("events.filter_selected", "Selected widget"), "__SELECTED__")
            for n in names + sorted(extra_owners, key=str.lower):
                self.cmb_filter.addItem(n, n)
            idx = self.cmb_filter.findData(prev)
            self.cmb_filter.setCurrentIndex(idx if idx >= 0 else 0)
        finally:
            self._syncing = False

    def _on_filter_changed(self, _idx: int) -> None:
        if self._syncing:
            return
        self._owner_filter = self.cmb_filter.currentData() or ""
        self.refresh_table()

    def _on_scene_selection_changed(self) -> None:
        if self._ui_alive() and self._owner_filter == "__SELECTED__":
            self.refresh_table()

    def _commit_ruleset(self, new_ruleset: EventRuleSet, desc: str = "") -> None:
        if self.doc is None or getattr(self.doc, "settings", None) is None:
            return
        old_json = self.doc.settings.event_rules_json
        new_json = serialize_event_rules(new_ruleset)
        if old_json == new_json:
            return
        cmd = ChangeEventRulesCommand(self.doc, old_json, new_json, description=desc)
        proc = getattr(self.panel, "command_processor", None) if (self.panel and not sip.isdeleted(self.panel)) else None
        if proc is not None:
            proc.execute(cmd)
        else:
            cmd.execute(None)

    # ------------------------------------------------------------------
    # Hien thi bang luat & thao tac CRUD
    # ------------------------------------------------------------------
    def _matches_filter(self, rule: EventRule) -> bool:
        flt = self._owner_filter
        if not flt:
            return True
        target = self._selected_canvas_widget_name() if flt == "__SELECTED__" else flt
        if not target:
            return True
        low = target.lower()
        if rule.owner.lower() == low:
            return True
        if any(n.lower() == low for n in rule.referenced_widgets()):
            return True
        if rule.when.type == TRIGGER_VAR_COND and rule.when.var.lower() == low:
            return True
        if rule.condition is not None and rule.condition.name.lower() == low:
            return True
        return any(a.target.lower() == low for a in rule.do if a.target)

    def _populate_table_row(self, row: int, rule: EventRule, rule_issues: list) -> None:
        """Cap nhat 4 cot (On / Owner / Rule / Status) cua 1 hang bang tu EventRule."""
        it_on = self.table.item(row, self.COL_ENABLED)
        if it_on is None:
            it_on = QTableWidgetItem()
            it_on.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            self.table.setItem(row, self.COL_ENABLED, it_on)
        it_on.setCheckState(Qt.CheckState.Checked if rule.enabled else Qt.CheckState.Unchecked)

        it_owner = self.table.item(row, self.COL_OWNER)
        if it_owner is None:
            it_owner = QTableWidgetItem()
            it_owner.setFlags(it_owner.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, self.COL_OWNER, it_owner)
        it_owner.setText(rule.owner or "-")

        it_rule = self.table.item(row, self.COL_RULE)
        if it_rule is None:
            it_rule = QTableWidgetItem()
            it_rule.setFlags(it_rule.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, self.COL_RULE, it_rule)
        it_rule.setText(format_rule_human(rule))

        if any(i.severity == "error" for i in rule_issues):
            st_txt = tr("events.status_err", "Error")
            st_col = QColor(COLOR_STATUS_ERROR)
        elif rule_issues:
            st_txt = tr("events.status_warn", "Warn")
            st_col = QColor(COLOR_STATUS_WARN)
        else:
            st_txt = tr("events.status_ok", "OK")
            st_col = QColor(COLOR_STATUS_OK)
        it_st = self.table.item(row, self.COL_STATUS)
        if it_st is None:
            it_st = QTableWidgetItem()
            it_st.setFlags(it_st.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, self.COL_STATUS, it_st)
        it_st.setText(st_txt)
        it_st.setForeground(st_col)
        it_st.setToolTip("\n".join(i.message for i in rule_issues) if rule_issues else "")

    def refresh_table(self, select_rule_id: str = "") -> None:
        if not self._ui_alive():
            return
        prev_id = select_rule_id or self._selected_rule_id()
        w_names = self._scene_widget_names()
        v_names = self._model_var_names()
        issues_by_id = {}
        for iss in validate_ruleset(self._ruleset, widget_names=w_names if w_names else None, var_names=v_names if v_names else None):
            issues_by_id.setdefault(iss.rule_id, []).append(iss)

        self._syncing = True
        try:
            self.table.setRowCount(0)
            self._visible_rule_indices = []
            select_row = -1
            for idx, rule in enumerate(self._ruleset.rules):
                if not self._matches_filter(rule):
                    continue
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._visible_rule_indices.append(idx)
                self._populate_table_row(row, rule, issues_by_id.get(rule.id, []))

                if rule.id == prev_id:
                    select_row = row

            if select_row < 0 and self.table.rowCount() > 0:
                select_row = 0
            if select_row >= 0:
                self.table.selectRow(select_row)
            self._load_selected_into_editor()
        finally:
            self._syncing = False

    def _selected_rule_index(self) -> int:
        row = self.table.currentRow()
        if 0 <= row < len(self._visible_rule_indices):
            return self._visible_rule_indices[row]
        return -1

    def _selected_rule_id(self) -> str:
        idx = self._selected_rule_index()
        if 0 <= idx < len(self._ruleset.rules):
            return self._ruleset.rules[idx].id
        return ""

    def _sync_apply_btn_width(self) -> None:
        """Giu be rong nut Apply on dinh khi them/xoa dau '*' trang thai chua luu."""
        base = tr("events.btn_apply", "Apply changes")
        need = self.btn_apply.fontMetrics().horizontalAdvance(f"{base} *") + 32
        self.btn_apply.setMinimumWidth(max(110, need))

    def _set_editor_dirty(self, dirty: bool) -> None:
        self._editor_dirty = bool(dirty)
        base = tr("events.btn_apply", "Apply changes")
        self.btn_apply.setText(f"{base} *" if self._editor_dirty else base)
        if self._editor_dirty:
            self.lbl_status.setText(tr("events.unsaved", "Unsaved changes"))
            self.lbl_status.setProperty("statusState", "warn")
        else:
            self.lbl_status.setProperty("statusState", "neutral")
        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)

    def _on_editor_modified(self) -> None:
        if self._syncing or not (0 <= self._loaded_rule_index < len(self._ruleset.rules)):
            return
        self._set_editor_dirty(True)
        # Xem truoc truc tiep Owner / Rule / Status tren bang khi dang soan (chua mutate _ruleset)
        idx = self._loaded_rule_index
        try:
            row = self._visible_rule_indices.index(idx)
        except ValueError:
            return
        draft = self.editor.build_rule(owner=self._ruleset.rules[idx].owner)
        w_names = self._scene_widget_names()
        v_names = self._model_var_names()
        issues = validate_ruleset(
            EventRuleSet(rules=[draft]),
            widget_names=w_names if w_names else None,
            var_names=v_names if v_names else None,
        )
        self._syncing = True
        try:
            self._populate_table_row(row, draft, issues)
        finally:
            self._syncing = False

    def _auto_apply_pending_edit(self) -> None:
        """Tu dong luu ban sua dang do khi chuyen dong hoac dong cua so (tranh mat cong)."""
        idx = self._loaded_rule_index
        if not self._editor_dirty or not (0 <= idx < len(self._ruleset.rules)):
            self._set_editor_dirty(False)
            return
        updated = self.editor.build_rule(owner=self._ruleset.rules[idx].owner)
        new_rs = EventRuleSet.from_dict(self._ruleset.to_dict())
        new_rs.rules[idx] = updated
        self._set_editor_dirty(False)
        self._commit_ruleset(new_rs, tr("events.cmd_edit", "Edit event rule"))

    def _on_table_selection_changed(self) -> None:
        if self._syncing:
            return
        new_idx = self._selected_rule_index()
        if self._editor_dirty and self._loaded_rule_index >= 0 and self._loaded_rule_index != new_idx:
            target_id = self._ruleset.rules[new_idx].id if (0 <= new_idx < len(self._ruleset.rules)) else ""
            self._auto_apply_pending_edit()
            if target_id:
                self.refresh_table(select_rule_id=target_id)
                return
        self._load_selected_into_editor()

    def _open_help_topic(self) -> None:
        from gui.dlg.help_viewer import DocumentViewerDialog
        DocumentViewerDialog.open_documentation(self, initial_topic="event_board")

    def _rule_targets_summary(self, rule: EventRule) -> str:
        targets = []
        for a in rule.do:
            t = (a.target or "").strip()
            if t and t not in targets:
                targets.append(t)
        return ", ".join(targets) if targets else tr("events.owner_global", "Global")

    def _load_selected_into_editor(self) -> None:
        idx = self._selected_rule_index()
        has_sel = 0 <= idx < len(self._ruleset.rules)
        self._loaded_rule_index = idx if has_sel else -1
        self._set_editor_dirty(False)
        self.editor.setEnabled(has_sel)
        self.btn_apply.setEnabled(has_sel)
        self.btn_duplicate.setEnabled(has_sel)
        self.btn_test.setEnabled(has_sel)
        self.btn_delete.setEnabled(has_sel)
        if has_sel:
            rule = self._ruleset.rules[idx]
            self.editor.load_rule(rule)
            owner = (rule.owner or "").strip() or tr("events.owner_global", "Global")
            targets = self._rule_targets_summary(rule)
            self.lbl_status.setProperty("statusState", "neutral")
            self.lbl_status.style().unpolish(self.lbl_status)
            self.lbl_status.style().polish(self.lbl_status)
            self.lbl_status.setText(
                tr(
                    "events.status_rule_context",
                    "Linked on Canvas: {owner} → affects {targets}",
                ).format(owner=owner, targets=targets)
            )
        else:
            self.lbl_status.setText(
                tr("events.hint_empty", "Click '+ Add' or 'Behaviors' to create a rule.")
            )

    def _on_table_item_changed(self, item: QTableWidgetItem) -> None:
        if self._syncing or item.column() != self.COL_ENABLED:
            return
        row = item.row()
        if not (0 <= row < len(self._visible_rule_indices)):
            return
        idx = self._visible_rule_indices[row]
        checked = item.checkState() == Qt.CheckState.Checked
        if self._editor_dirty:
            if idx == self._loaded_rule_index:
                # Giu nguyen cac thay doi dang soan trong editor kem trang thai On moi
                self.editor.cb_enabled.blockSignals(True)
                try:
                    self.editor.cb_enabled.setChecked(checked)
                finally:
                    self.editor.cb_enabled.blockSignals(False)
                self._auto_apply_pending_edit()
                return
            self._auto_apply_pending_edit()
            if not (0 <= idx < len(self._ruleset.rules)):
                return
        new_rs = EventRuleSet.from_dict(self._ruleset.to_dict())
        new_rs.rules[idx].enabled = checked
        self._commit_ruleset(new_rs, tr("events.cmd_toggle", "Toggle event rule"))

    def add_new_rule(self) -> EventRule:
        if self._editor_dirty:
            self._auto_apply_pending_edit()
        owner = self._selected_canvas_widget_name() or (self._owner_filter if self._owner_filter not in ("", "__SELECTED__") else "")
        rule = create_preset_rule("click_text", self._scene_widget_names(), self._model_var_names(), owner=owner)
        new_rs = EventRuleSet.from_dict(self._ruleset.to_dict())
        new_rs.rules.append(rule)
        self._commit_ruleset(new_rs, tr("events.cmd_add", "Add event rule"))
        self.refresh_table(select_rule_id=rule.id)
        return rule

    def add_preset_rule(self, preset_key: str) -> EventRule:
        if self._editor_dirty:
            self._auto_apply_pending_edit()
        owner = self._selected_canvas_widget_name() or (self._owner_filter if self._owner_filter not in ("", "__SELECTED__") else "")
        rule = create_preset_rule(preset_key, self._scene_widget_names(), self._model_var_names(), owner=owner)
        new_rs = EventRuleSet.from_dict(self._ruleset.to_dict())
        new_rs.rules.append(rule)
        self._commit_ruleset(new_rs, tr("events.cmd_add_preset", "Add behavior preset"))
        self.refresh_table(select_rule_id=rule.id)
        return rule

    def apply_editor_to_selected_rule(self) -> None:
        idx = self._selected_rule_index()
        if not (0 <= idx < len(self._ruleset.rules)):
            return
        arm_validation_errors(self.editor)
        errors = collect_validation_errors(self.editor)
        if errors:
            self.lbl_status.setProperty("statusState", "error")
            self.lbl_status.style().unpolish(self.lbl_status)
            self.lbl_status.style().polish(self.lbl_status)
            self.lbl_status.setText(
                tr("events.err_fix_before_apply", "Fix invalid fields before applying.")
            )
            QMessageBox.warning(
                self,
                tr("dialog.save_guard_title", "Invalid input"),
                format_error_summary(errors),
            )
            errors[0][0].setFocus()
            return
        updated = self.editor.build_rule(owner=self._ruleset.rules[idx].owner)
        new_rs = EventRuleSet.from_dict(self._ruleset.to_dict())
        new_rs.rules[idx] = updated
        self._set_editor_dirty(False)
        self._commit_ruleset(new_rs, tr("events.cmd_edit", "Edit event rule"))
        self.refresh_table(select_rule_id=updated.id)
        self.lbl_status.setProperty("statusState", "ok")
        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)
        self.lbl_status.setText(tr("events.saved", "Saved"))

    def duplicate_selected_rule(self) -> Optional[EventRule]:
        """Nhan ban nhanh luat dang chon voi id moi."""
        if self._editor_dirty:
            self._auto_apply_pending_edit()
        idx = self._selected_rule_index()
        if not (0 <= idx < len(self._ruleset.rules)):
            return None
        d = self._ruleset.rules[idx].to_dict()
        d.pop("id", None)
        cloned = EventRule.from_dict(d)
        new_rs = EventRuleSet.from_dict(self._ruleset.to_dict())
        new_rs.rules.insert(idx + 1, cloned)
        self._commit_ruleset(new_rs, tr("events.cmd_duplicate", "Duplicate event rule"))
        self.refresh_table(select_rule_id=cloned.id)
        return cloned

    def delete_selected_rule(self) -> None:
        idx = self._selected_rule_index()
        if not (0 <= idx < len(self._ruleset.rules)):
            return
        self._set_editor_dirty(False)
        new_rs = EventRuleSet.from_dict(self._ruleset.to_dict())
        new_rs.rules.pop(idx)
        self._commit_ruleset(new_rs, tr("events.cmd_delete", "Delete event rule"))

    def test_selected_rule(self) -> int:
        """Chay thu truc tiep ban dang sua trong editor, co snapshot de Reset preview an toan."""
        idx = self._selected_rule_index()
        if not (0 <= idx < len(self._ruleset.rules)):
            return 0
        if self.panel is None or sip.isdeleted(self.panel):
            return 0
        action_errors = []
        for row in self.editor._action_rows:
            action_errors.extend(collect_validation_errors(row))
        if action_errors:
            for row in self.editor._action_rows:
                arm_validation_errors(row)
            self.lbl_status.setProperty("statusState", "error")
            self.lbl_status.style().unpolish(self.lbl_status)
            self.lbl_status.style().polish(self.lbl_status)
            self.lbl_status.setText(
                tr("events.err_fix_before_test", "Fix invalid action values before testing.")
            )
            action_errors[0][0].setFocus()
            return 0
        # Chup trang thai thiet ke truoc lan thu dau tien de khong lam hong canvas
        if self._preview_snapshot is None and hasattr(self.panel, "snapshot_design_state"):
            self._preview_snapshot = self.panel.snapshot_design_state()
            self.btn_reset_preview.setVisible(True)
        # Chay chinh ban dang soan trong editor (ke ca chua bam Apply)
        rule = self.editor.build_rule(owner=self._ruleset.rules[idx].owner)
        items = list(self.panel.items())
        if self.pme_engine is not None and hasattr(self.pme_engine, "rule_engine"):
            count = self.pme_engine.rule_engine.test_rule_actions(rule, self.panel, items)
        else:
            from pme.rules.rule_engine import RuleEngine
            count = RuleEngine().test_rule_actions(rule, self.panel, items)
        targets = self._rule_targets_summary(rule)
        self.lbl_status.setProperty("statusState", "ok")
        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)
        self.lbl_status.setText(
            tr(
                "events.status_preview_applied",
                "Preview applied on Canvas ({targets}) — click 'Reset preview' to restore design state.",
            ).format(targets=targets)
        )
        return count

    def reset_preview(self) -> None:
        """Khoi phuc canvas ve trang thai thiet ke truoc khi bam nut Test."""
        snap = self._preview_snapshot
        self._preview_snapshot = None
        if self._ui_alive():
            self.btn_reset_preview.setVisible(False)
        if snap is not None and self.panel is not None and not sip.isdeleted(self.panel):
            restore = getattr(self.panel, "restore_design_state", None)
            if callable(restore):
                restore(snap)
        if self._ui_alive():
            self.lbl_status.setProperty("statusState", "neutral")
            self.lbl_status.style().unpolish(self.lbl_status)
            self.lbl_status.style().polish(self.lbl_status)
            self.lbl_status.setText(
                tr("events.status_preview_reset", "Canvas restored to design state.")
            )

    def retranslate_ui(self) -> None:
        if not self._ui_alive():
            return
        self.setWindowTitle(tr("events.board_title", "Event Board"))
        self.lbl_guide.setText(
            tr(
                "events.guide_hint",
                "Create automatic reactions on Canvas: When [event] → (If [condition]) → Do [action]. Pick 'Behaviors' for ready-made templates or '+ Add', then use 'Test' to preview live on Canvas.",
            )
        )
        self.btn_help.setText(tr("events.btn_help", "? Guide"))
        self.btn_help.setToolTip(tr("events.tip_help", "Open the Event Board guide in Documentation"))
        self.lbl_filter.setText(tr("events.lbl_filter", "Filter:"))
        self.cmb_filter.setToolTip(tr("events.tip_filter", "Filter rules by all objects, currently selected object on Canvas, or a specific object"))
        self.btn_add.setText(tr("events.btn_add", "+ Add"))
        self.btn_add.setToolTip(tr("events.tip_add", "Create a new empty event rule"))
        self.btn_presets.setText(tr("events.btn_presets", "Behaviors"))
        self.btn_presets.setToolTip(tr("events.tip_presets", "Insert a ready-made interactive behavior template (click, collide, hit target, etc.)"))
        for act, i18n_k, default_lbl in getattr(self, "_preset_actions", []):
            act.setText(tr(i18n_k, default_lbl))
        self.btn_duplicate.setText(tr("events.btn_duplicate", "Duplicate"))
        self.btn_duplicate.setToolTip(tr("events.tip_duplicate", "Duplicate the selected rule"))
        self.btn_test.setText(tr("events.btn_test", "Test"))
        self.btn_test.setToolTip(tr("events.tip_test", "Run this rule's actions right now on the Canvas to preview the effect safely"))
        self.btn_reset_preview.setText(tr("events.btn_reset_preview", "Reset preview"))
        self.btn_reset_preview.setToolTip(tr("events.tip_reset_preview", "Restore Canvas objects back to their design state before Test"))
        self.btn_delete.setText(tr("events.btn_delete", "Delete"))
        self.btn_delete.setToolTip(tr("events.tip_delete", "Delete the selected rule (can be undone with Ctrl+Z)"))
        self.btn_compact.setText(tr("events.btn_compact", "Compact"))
        self.btn_compact.setToolTip(tr("events.tip_compact", "Collapse the lower editor to keep more space for viewing the Canvas"))
        self.btn_apply.setToolTip(tr("events.tip_apply", "Save the rule changes into the project"))
        self.bottom_tabs.setTabText(0, tr("events.tab_editor", "Rule editor"))
        self.bottom_tabs.setTabText(1, tr("events.tab_log", "Event log"))
        self._sync_apply_btn_width()
        self._set_editor_dirty(self._editor_dirty)
        self._rebuild_filter_combo()
        self.table.setHorizontalHeaderLabels([
            tr("events.col_on", "On"),
            tr("events.col_owner", "Owner"),
            tr("events.col_rule", "Rule"),
            tr("events.col_status", "Status"),
        ])
        self.editor.retranslate_ui()
        self.event_log.retranslate_ui()
        if self._editor_dirty and 0 <= self._loaded_rule_index < len(self._ruleset.rules):
            # Giữ nguyên bản sửa đang dở trong editor, chỉ dịch lại các hàng trong bảng
            w_names = self._scene_widget_names()
            v_names = self._model_var_names()
            issues_by_id = {}
            for iss in validate_ruleset(
                self._ruleset,
                widget_names=w_names if w_names else None,
                var_names=v_names if v_names else None,
            ):
                issues_by_id.setdefault(iss.rule_id, []).append(iss)
            self._syncing = True
            try:
                for row, idx in enumerate(self._visible_rule_indices):
                    if idx == self._loaded_rule_index:
                        draft = self.editor.build_rule(owner=self._ruleset.rules[idx].owner)
                        d_issues = validate_ruleset(
                            EventRuleSet(rules=[draft]),
                            widget_names=w_names if w_names else None,
                            var_names=v_names if v_names else None,
                        )
                        self._populate_table_row(row, draft, d_issues)
                    elif 0 <= idx < len(self._ruleset.rules):
                        rule = self._ruleset.rules[idx]
                        self._populate_table_row(row, rule, issues_by_id.get(rule.id, []))
            finally:
                self._syncing = False
        else:
            self.refresh_table()

