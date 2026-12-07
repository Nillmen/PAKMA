"""
Ánh xạ từ OnChangeScriptSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab Kịch bản Sự kiện (Event script).

0.7.6 chia làm HAI chế độ:
  - Event builder (mặc định, cho người dùng bình thường): bảng luật
    "When <widget> value changes -> Do ..." (đổi chữ, đổi giá trị, ẩn/hiện,
    dời tới toạ độ, đổi màu, hoặc chèn mã PASCL tự do). Builder sinh mã PASCL
    đúng cú pháp máy ảo (`<Widget>.onChange( sub )` + `sub ... begin ... end`).
  - Advanced (PASCL): sửa thẳng mã, dành cho người phát triển / file cũ.

Luật được lưu NGAY TRONG mã sinh ra ở dòng đầu:
    // EVENT-RULES: {"version": 1, "rules": [...]}
nhờ vậy chỉ dùng thuộc tính `script` sẵn có (round-trip .pap không cần thêm
khoá mới), mà mở lại file vẫn dựng lại được bảng luật.
"""
import json
import re
from typing import List, Optional

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QAbstractItemView, QComboBox, QDialog, QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QPlainTextEdit, QPushButton, QRadioButton, QButtonGroup, QTableWidget,
    QVBoxLayout, QWidget,
)

from gui.dlg.dialog_scroll_fit import fit_table_cell_widget_columns
from gui.dlg.extensions_editor_widget import install_readonly_script_redirect
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.pascl_highlighter import PasclHighlighter
from model.widget_model import WidgetModel
from util.constants import ATTR_ONCHANGE_SCRIPT, EVENT_RULES_HEADER, TAB_EVENT_SCRIPT
from util.i18n import tr

# Dòng đầu mã sinh ra: JSON luật (một dòng duy nhất, dễ bóc tách).
RULES_HEADER = EVENT_RULES_HEADER

# Loại sự kiện. Hiện máy ảo chỉ dispatch được thay đổi của value/value0/value1
# (xem ASTEvaluator._register_model_handler) -> builder bám đúng năng lực đó.
EVENT_KINDS = [
    ("change", "Value changed", "Giá trị thay đổi"),
]

# Hành động: (khoá, nhãn en, nhãn vi, cần target?, số tham số, gợi ý tham số)
ACTION_KINDS = [
    ("set_text", "Set text", "Đặt chữ", True, 1, "e.g. Feuer"),
    ("set_value", "Set value", "Đặt giá trị", True, 1, "e.g. 0"),
    ("set_visible", "Show / hide", "Ẩn / hiện", True, 1, "1 = show, 0 = hide"),
    ("move_to", "Move to", "Dời tới", True, 2, "x, y"),
    ("set_color", "Set color", "Đổi màu", True, 4, "r, g, b, a"),
    ("custom", "Custom PASCL", "PASCL tự do", False, 0, "e.g. beep();"),
]
_ACTION_BY_KEY = {a[0]: a for a in ACTION_KINDS}


def _sub_name(widget_name: str) -> str:
    """Tên thủ tục hợp lệ cho PASCL (<Widget 1> -> ev_Widget_1)."""
    safe = re.sub(r"[^0-9A-Za-z_]", "_", (widget_name or "widget").strip())
    if not safe or safe[0].isdigit():
        safe = "w_" + safe
    return "ev_" + safe


def _escape_text(text: str) -> str:
    """Chuỗi literal PASCL: bỏ nháy kép (lexer không hỗ trợ escape)."""
    return str(text).replace('"', "'")


def is_valid_widget_ref(name: str) -> bool:
    """Tên widget có tham chiếu được bằng cú pháp `<Name>` không.

    pascl_scanner chỉ nhận `^<[A-Za-z_][A-Za-z0-9_]*>` nên tên có dấu cách,
    gạch nối... (vd "Knopf 1") sinh ra mã không biên dịch được.
    """
    return bool(re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", (name or "").strip()))


def _split_params(text: str, count: int) -> Optional[List[str]]:
    """Tách 'x, y' -> ['x','y']; None nếu không đủ `count` phần tử."""
    parts = [p.strip() for p in str(text).split(",")]
    if count == 0:
        return []
    if len(parts) < count or any(not p for p in parts[:count]):
        return None
    return parts[:count]


def rule_to_code(rule: dict) -> str:
    """Sinh một câu lệnh PASCL từ một luật (dòng bảng)."""
    kind = rule.get("action", "set_text")
    spec = _ACTION_BY_KEY.get(kind)
    target = (rule.get("target") or "").strip()
    params = (rule.get("params") or "").strip()
    if spec is None:
        return ""
    if kind == "custom":
        return params
    if not target:
        return ""
    tgt = f"<{target}>"
    if kind == "set_text":
        return f'{tgt}.setText("{_escape_text(params)}")'
    if kind == "set_value":
        return f"{tgt}.setValue({params or '0'})"
    if kind == "set_visible":
        return f"{tgt}.setVisible({params or '1'})"
    if kind == "move_to":
        parts = _split_params(params, 2)
        return "" if parts is None else f"{tgt}.moveTo({parts[0]}, {parts[1]})"
    if kind == "set_color":
        parts = _split_params(params, 4)
        return "" if parts is None else f"{tgt}.setColor({', '.join(parts)})"
    return ""


def build_body(rules: List[dict]) -> str:
    """Sinh THÂN xử lý PASCL từ danh sách luật (một câu lệnh mỗi dòng).

    Giống `onChangeScript` của JPAKMA: nội dung lưu vào thuộc tính `script`
    chỉ là các câu lệnh; `PMScriptGenerator` tự bọc thành
    `<Tên>.onChange( onChange_Tên() )` + `sub onChange_Tên() begin ... end`.
    """
    lines: List[str] = []
    for rule in rules:
        code = rule_to_code(rule).rstrip().rstrip(";")
        if code:
            lines.append(f"{code};")
    if not lines:
        return ""
    header = RULES_HEADER + " " + json.dumps(
        {"version": 1, "rules": [r for r in rules if rule_to_code(r)]},
        ensure_ascii=False, separators=(",", ":"))
    lines.insert(0, header)
    return "\n".join(lines) + "\n"


def wrap_body(body: str, widget_name: str = "widget1") -> str:
    """Bọc thân xử lý thành đoạn PASCL đầy đủ để KIỂM TRA CÚ PHÁP."""
    name = (widget_name or "widget1").strip()
    if not is_valid_widget_ref(name):
        name = "widget1"
    sub = _sub_name(name)
    inner = "\n".join(f"  {ln.strip()}" for ln in (body or "").splitlines()
                      if ln.strip() and not ln.startswith(RULES_HEADER))
    return (f"<{name}>.onChange( {sub}() )\n"
            f"sub {sub}()\nbegin\n{inner}\nend\n")



def parse_rules(script: str) -> Optional[List[dict]]:
    """Bóc JSON luật từ dòng đầu. None nếu script không do builder sinh."""
    for line in (script or "").splitlines():
        if line.startswith(RULES_HEADER):
            try:
                data = json.loads(line[len(RULES_HEADER):].strip())
            except (ValueError, TypeError):
                return None
            rules = data.get("rules") if isinstance(data, dict) else None
            return rules if isinstance(rules, list) else None
    return None


class OnChangeScriptSheet(PropertyDialogSheet):
    """Tab Event script (Legacy PASCL cho file .pap cũ; đối tượng mới dùng Event Board)."""

    COL_WIDGET, COL_EVENT, COL_ACTION, COL_TARGET, COL_PARAMS = range(5)

    def is_applicable(self) -> bool:
        """Ẩn mặc định trên đối tượng mới; chỉ tự hiện khi mở file cũ đã có sẵn `script`."""
        owner = self.owner
        if owner is None:
            return True
        widget = getattr(owner, "widget", None)
        model = getattr(owner, "model", None)
        if widget is None or model is None:
            return True
        raw = model.get_string(ATTR_ONCHANGE_SCRIPT, "") or model.get_string("onChangeScript", "")
        return bool((raw or "").strip())

    def __init__(self, owner=None, title: str = TAB_EVENT_SCRIPT, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        self._legacy_readonly = False
        self._cleared_legacy = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # --- Banner cảnh báo Legacy (chỉ hiện khi đối tượng chứa kịch bản PASCL cũ) ---
        self.legacy_banner = QFrame(self)
        self.legacy_banner.setObjectName("LegacyScriptBanner")
        hl_leg = QHBoxLayout(self.legacy_banner)
        hl_leg.setContentsMargins(8, 6, 8, 6)
        hl_leg.setSpacing(8)
        self.lbl_legacy_warn = QLabel(
            tr(
                "dialog.event_legacy_warning",
                "Legacy PASCL script (view-only). Use Event Board for new rules, or enable 'Show Script tab' in Settings to edit PASCL.",
            ),
            self.legacy_banner,
        )
        self.lbl_legacy_warn.setWordWrap(True)
        self.btn_clear_legacy = QPushButton(
            tr("dialog.event_clear_legacy", "Clear legacy script"), self.legacy_banner
        )
        self.btn_clear_legacy.clicked.connect(self._on_clear_legacy_script)
        hl_leg.addWidget(self.lbl_legacy_warn, 1)
        hl_leg.addWidget(self.btn_clear_legacy, 0)
        self.legacy_banner.setVisible(False)
        layout.addWidget(self.legacy_banner)

        # --- Chọn chế độ: Builder (mặc định) / Advanced (ẩn trên mã Legacy chỉ đọc) ---
        self.mode_row = QWidget(self)
        h_mode = QHBoxLayout(self.mode_row)
        h_mode.setContentsMargins(0, 0, 0, 0)
        h_mode.setSpacing(16)
        self.mode_group = QButtonGroup(self)
        self.rb_builder = QRadioButton(
            tr("dialog.event_mode_builder", "Event builder"), self.mode_row)
        self.rb_builder.setChecked(True)
        self.rb_advanced = QRadioButton(
            tr("dialog.event_mode_advanced", "Advanced (PASCL)"), self.mode_row)
        self.mode_group.addButton(self.rb_builder, 0)
        self.mode_group.addButton(self.rb_advanced, 1)
        h_mode.addWidget(self.rb_builder)
        h_mode.addWidget(self.rb_advanced)
        h_mode.addStretch()
        layout.addWidget(self.mode_row)

        # --- Trang Builder ---
        self.page_builder = QWidget(self)
        v_b = QVBoxLayout(self.page_builder)
        v_b.setContentsMargins(0, 0, 0, 0)
        v_b.setSpacing(6)

        lbl_hint = QLabel(tr(
            "dialog.event_builder_hint",
            "Each row is a rule: when a widget's value changes, run the action "
            "on the target widget."), self.page_builder)
        lbl_hint.setWordWrap(True)
        v_b.addWidget(lbl_hint)

        self.table = QTableWidget(0, 5, self.page_builder)
        self.table.setHorizontalHeaderLabels([
            tr("dialog.event_col_when", "When"),
            tr("dialog.event_col_event", "Event"),
            tr("dialog.event_col_do", "Do"),
            tr("dialog.event_col_target", "Target"),
            tr("dialog.event_col_params", "Value / parameters"),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(True)
        self.table.setMinimumHeight(110)
        self.table.setMaximumHeight(220)
        self._fit_table_columns()
        v_b.addWidget(self.table, 1)

        btns = QWidget(self.page_builder)
        h_btn = QHBoxLayout(btns)
        h_btn.setContentsMargins(0, 0, 0, 0)
        h_btn.setSpacing(6)
        self.btn_add_rule = QPushButton(
            tr("dialog.event_add_rule", "+ Add rule"), btns)
        self.btn_remove_rule = QPushButton(
            tr("dialog.event_remove_rule", "- Remove rule"), btns)
        self.btn_check = QPushButton(
            tr("dialog.event_check_syntax", "Check syntax"), btns)
        self.btn_add_rule.clicked.connect(self._on_add_rule)
        self.btn_remove_rule.clicked.connect(self._on_remove_rule)
        self.btn_check.clicked.connect(self._on_check_syntax)
        h_btn.addWidget(self.btn_add_rule)
        h_btn.addWidget(self.btn_remove_rule)
        h_btn.addStretch()
        h_btn.addWidget(self.btn_check)
        v_b.addWidget(btns)
        layout.addWidget(self.page_builder, 1)

        # --- Trang Advanced / Xem chi doc PASCL ---
        self.page_advanced = QWidget(self)
        v_a = QVBoxLayout(self.page_advanced)
        v_a.setContentsMargins(0, 0, 0, 0)
        v_a.setSpacing(6)
        self.lbl_adv_hint = QLabel(tr(
            "dialog.event_advanced_hint",
            "Full PASCL. The interpreter runs <Widget>.onChange( sub ) handlers "
            "and sub ... begin ... end blocks."), self.page_advanced)
        self.lbl_adv_hint.setWordWrap(True)
        v_a.addWidget(self.lbl_adv_hint)

        self.edit_script = QPlainTextEdit(self.page_advanced)
        self.edit_script.setFont(QFont("Consolas", 10))
        self.edit_script.setMinimumHeight(130)
        self.edit_script.setMaximumHeight(210)
        self.edit_script.setPlaceholderText(
            tr('dialog.event_advanced_placeholder',
               "<Kugel1>.setVisible(0);\n<Anzeige1>.setText(\"Feuer\");"))
        self._highlighter = PasclHighlighter(self.edit_script.document())
        self._redirect_filter = install_readonly_script_redirect(
            self.edit_script, self, read_only=False
        )
        v_a.addWidget(self.edit_script, 1)

        self.adv_btns = QWidget(self.page_advanced)
        h_adv = QHBoxLayout(self.adv_btns)
        h_adv.setContentsMargins(0, 0, 0, 0)
        self.btn_check_adv = QPushButton(
            tr("dialog.event_check_syntax", "Check syntax"), self.adv_btns)
        self.btn_check_adv.clicked.connect(self._on_check_syntax)
        h_adv.addStretch()
        h_adv.addWidget(self.btn_check_adv)
        v_a.addWidget(self.adv_btns)
        layout.addWidget(self.page_advanced, 1)
        self.page_advanced.setVisible(False)

        # --- Thanh dung chung ben duoi: luon thay nut Event Board (ke ca khi xem ma Legacy) ---
        self.shared_bar = QWidget(self)
        h_shared = QHBoxLayout(self.shared_bar)
        h_shared.setContentsMargins(0, 0, 0, 0)
        h_shared.setSpacing(6)
        h_shared.addStretch()
        self.btn_open_board = QPushButton(
            tr("events.btn_open_board", "Event Board..."), self.shared_bar)
        self.btn_open_board.setToolTip(
            tr("events.tip_open_board", "Open Event Board")
        )
        self.btn_open_board.clicked.connect(self._on_open_event_board)
        h_shared.addWidget(self.btn_open_board)
        layout.addWidget(self.shared_bar)

        self.lbl_status = QLabel("", self)
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setVisible(False)
        layout.addWidget(self.lbl_status)

        self.rb_advanced.toggled.connect(self._on_mode_changed)

        # Input Assistant cho che do cho phep chinh sua (tat khi o che do Legacy chi doc)
        self.register_input_target(self.edit_script)

    def has_input_assistance(self) -> bool:
        """Tat nut Input assistance khi dang xem ma Legacy chi doc."""
        if self._legacy_readonly:
            return False
        return super().has_input_assistance()

    # ------------------------------------------------------------------
    # Chế độ
    # ------------------------------------------------------------------
    def is_advanced(self) -> bool:
        return self.rb_advanced.isChecked()

    def set_advanced(self, advanced: bool):
        self.rb_advanced.setChecked(bool(advanced))

    def _on_mode_changed(self, advanced: bool):
        if not advanced:
            text = self.edit_script.toPlainText()
            if text.strip() and parse_rules(text) is None:
                # Mã viết tay không có header luật: bảng sẽ ghi đè mất mã,
                # nên giữ nguyên chế độ Advanced và báo cho người dùng.
                self.rb_advanced.setChecked(True)      # slot chạy lại với True
                self._show_status(tr(
                    "dialog.event_builder_unavailable",
                    "This script was written by hand, so it cannot be edited as "
                    "a table. Clear it first to use the Event builder."), ok=False)
                return
        self.page_builder.setVisible(not advanced)
        self.page_advanced.setVisible(advanced)
        self.lbl_status.setText("")
        self.lbl_status.setVisible(False)
        if advanced:
            # Mang thân xử lý đang có trong builder sang ô soạn thảo để sửa tiếp.
            generated = build_body(self._collect_rules())
            current = self.edit_script.toPlainText()
            # Chỉ ghi đè khi ô trống hoặc đang chứa mã do builder sinh ra.
            if generated and (not current.strip() or parse_rules(current) is not None):
                self.edit_script.setPlainText(generated)
        else:
            # Quay lại builder: nạp lại bảng từ header JSON nếu còn.
            rules = parse_rules(self.edit_script.toPlainText())
            if rules is not None:
                self._fill_rules(rules)

    # ------------------------------------------------------------------
    # Bảng luật
    # ------------------------------------------------------------------
    def _widget_names(self) -> List[str]:
        """Tên widget có thể chọn làm ĐÍCH: chính widget này trước, rồi vật khác."""
        names: List[str] = []
        own = self._own_name()
        if own:
            names.append(own)
        try:
            for name, _cls in self.get_scene_object_list():
                if name and name not in names:
                    names.append(name)
        except Exception:
            pass
        if not names:
            model = getattr(self.get_owner(), "model", None) if self.get_owner() else None
            fallback = (getattr(model, "name", "") or "").strip()
            if fallback:
                names.append(fallback)
        return names

    def _own_name(self) -> str:
        """Tên đối tượng đang sửa — cũng chính là nguồn kích hoạt sự kiện."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        name = (getattr(widget, "name", "") or "").strip()
        if name:
            return name
        model = getattr(owner, "model", None) if owner else None
        return (getattr(model, "name", "") or "").strip()

    def _make_widget_combo(self, current: str = "") -> QComboBox:
        combo = QComboBox(self.table)
        names = self._widget_names()
        if current and current not in names:
            names.insert(0, current)
        combo.addItems(names)
        if current:
            idx = combo.findText(current)
            if idx >= 0:
                combo.setCurrentIndex(idx)
        return combo

    def _make_trigger_combo(self, current: str = "") -> QComboBox:
        """Cột "When": sự kiện luôn bắt nguồn từ CHÍNH đối tượng đang sửa."""
        combo = QComboBox(self.table)
        own = self._own_name() or current
        if own:
            combo.addItem(own)
        combo.setEnabled(False)
        return combo

    def _make_action_combo(self, current: str = "") -> QComboBox:
        combo = QComboBox(self.table)
        for key, en, vi, _needs_target, _n, _hint in ACTION_KINDS:
            label = tr(f"dialog.event_action_{key}", en)
            combo.addItem(label, key)
        idx = combo.findData(current or "set_text")
        combo.setCurrentIndex(max(0, idx))
        return combo

    def _on_add_rule(self, *_):
        self._append_row({}, select=True)

    def _append_row(self, rule: dict, select: bool = False):
        row = self.table.rowCount()
        self.table.insertRow(row)
        names = self._widget_names()
        default_widget = names[0] if names else ""

        self.table.setCellWidget(
            row, self.COL_WIDGET,
            self._make_trigger_combo(rule.get("trigger") or self._own_name()))
        event_combo = QComboBox(self.table)
        for key, en, vi in EVENT_KINDS:
            event_combo.addItem(tr(f"dialog.event_kind_{key}", en), key)
        self.table.setCellWidget(row, self.COL_EVENT, event_combo)

        action_combo = self._make_action_combo(rule.get("action", "set_text"))
        action_combo.currentIndexChanged.connect(
            lambda _i, c=action_combo: self._on_action_changed(self._row_of_combo(c)))
        self.table.setCellWidget(row, self.COL_ACTION, action_combo)

        self.table.setCellWidget(
            row, self.COL_TARGET,
            self._make_widget_combo(rule.get("target") or default_widget))

        edit = QLineEdit(self.table)
        edit.setText(rule.get("params", "") or "")
        self.table.setCellWidget(row, self.COL_PARAMS, edit)

        self._on_action_changed(row)
        self._fit_table_columns()
        if select:
            self.table.selectRow(row)
            edit.setFocus()

    def _fit_table_columns(self):
        """Do lai cot theo kich thuoc that cua combo ben trong (tranh ep chi con mui ten)."""
        total = fit_table_cell_widget_columns(
            self.table,
            min_widths={
                self.COL_WIDGET: 68,
                self.COL_EVENT: 108,
                self.COL_ACTION: 104,
                self.COL_TARGET: 84,
                self.COL_PARAMS: 140,
            },
            max_col_width=160,
            stretch_last_min=140,
        )
        # Giu min-width vua du de DialogWidthAutoFitMixin tu noi ngang sach se
        self.table.setMinimumWidth(min(total + 16, 580))

    def _row_of_combo(self, combo: QComboBox) -> int:
        """Tìm dòng hiện tại của combo (dòng đổi khi xoá luật phía trên)."""
        for row in range(self.table.rowCount()):
            if self.table.cellWidget(row, self.COL_ACTION) is combo:
                return row
        return -1

    def _on_action_changed(self, row: int):
        """Đổi hành động -> cập nhật gợi ý + bật/tắt cột Target."""
        if row < 0:
            return
        combo = self.table.cellWidget(row, self.COL_ACTION)
        if combo is None:
            return
        spec = _ACTION_BY_KEY.get(combo.currentData())
        if spec is None:
            return
        _key, _en, _vi, needs_target, _n, hint = spec
        target = self.table.cellWidget(row, self.COL_TARGET)
        if target is not None:
            target.setEnabled(bool(needs_target))
        edit = self.table.cellWidget(row, self.COL_PARAMS)
        if edit is not None:
            edit.setPlaceholderText(hint)

    def _find_main_view(self):
        """Tim MainView cha gan nhat (de mo Event Board hoac dong bo xoa script cu)."""
        w = self.get_owner()
        while w is not None:
            if hasattr(w, "on_legacy_script_cleared") and callable(w.on_legacy_script_cleared):
                return w
            if hasattr(w, "open_event_board") and callable(w.open_event_board):
                return w
            if hasattr(w, "graph_view") and hasattr(w.graph_view, "open_event_board"):
                return w
            w = w.parentWidget() if hasattr(w, "parentWidget") else None
        return None

    def _on_open_event_board(self, *_):
        """Mo EventBoardFrame non-modal loc san theo doi tuong hien tai.

        Neu PropertyDialog dang mo o che do modal, luu & dong PropertyDialog truoc
        de EventBoardFrame khong bi khoa thao tac chuot/ban phim tren Windows.
        """
        own = self._own_name()
        target_fn = None
        w = self.get_owner()
        while w is not None:
            if hasattr(w, "open_event_board") and callable(w.open_event_board):
                target_fn = w.open_event_board
                break
            if hasattr(w, "graph_view") and hasattr(w.graph_view, "open_event_board"):
                target_fn = w.graph_view.open_event_board
                break
            w = w.parentWidget() if hasattr(w, "parentWidget") else None
        if target_fn is None:
            return

        owner = self.get_owner()
        if isinstance(owner, QDialog) and owner.isModal() and owner.isVisible():
            if hasattr(owner, "_on_ok") and callable(owner._on_ok):
                owner._on_ok()
            elif hasattr(owner, "save_and_accept") and callable(owner.save_and_accept):
                owner.save_and_accept()
            else:
                owner.accept()
            # Chi mo Event Board neu hop thoai da dong thanh cong (vuot qua Save Guard)
            if not owner.isVisible():
                QTimer.singleShot(0, lambda fn=target_fn, f=own: fn(owner_filter=f))
            return

        target_fn(owner_filter=own)

    def _on_remove_rule(self, *_):
        row = self.table.currentRow()
        if row < 0 and self.table.rowCount():
            row = self.table.rowCount() - 1
        if row >= 0:
            self.table.removeRow(row)

    def _collect_rules(self) -> List[dict]:
        rules: List[dict] = []
        for row in range(self.table.rowCount()):
            trigger_w = self.table.cellWidget(row, self.COL_WIDGET)
            event_w = self.table.cellWidget(row, self.COL_EVENT)
            action_w = self.table.cellWidget(row, self.COL_ACTION)
            target_w = self.table.cellWidget(row, self.COL_TARGET)
            params_w = self.table.cellWidget(row, self.COL_PARAMS)
            action = action_w.currentData() if action_w else "set_text"
            spec = _ACTION_BY_KEY.get(action)
            # Hành động không cần đích (PASCL tự do) -> không lưu đích thừa.
            needs_target = bool(spec and spec[3])
            rules.append({
                "trigger": (trigger_w.currentText().strip() if trigger_w
                            else self._own_name()),
                "event": event_w.currentData() if event_w else "change",
                "action": action,
                "target": (target_w.currentText().strip()
                           if target_w and needs_target else ""),
                "params": params_w.text().strip() if params_w else "",
            })
        return rules

    def _fill_rules(self, rules: List[dict]):
        self.table.setRowCount(0)
        for rule in rules:
            if isinstance(rule, dict):
                self._append_row(rule)

    # ------------------------------------------------------------------
    # Kiểm tra cú pháp
    # ------------------------------------------------------------------
    def _on_check_syntax(self, *_):
        body = (self.edit_script.toPlainText() if self.is_advanced()
                else build_body(self._collect_rules()))
        if not body.strip():
            self._show_status(tr("dialog.event_syntax_empty",
                                 "Nothing to check yet."), ok=False)
            return
        self._show_status(self.check_pascl(wrap_body(body, self._own_name())),
                          ok=None)

    @staticmethod
    def check_pascl(source: str) -> str:
        """Kiểm tra cú pháp PASCL; trả về thông báo cho người dùng."""
        try:
            from pme.script.pascl_interpreter import PASCLInterpreter
        except Exception as exc:                      # máy ảo không sẵn sàng
            return tr("dialog.event_syntax_skipped",
                      "Could not load the PASCL engine: {err}", err=str(exc))
        interp = PASCLInterpreter()
        ok = interp.compile(source)
        if ok:
            return tr("dialog.event_syntax_ok", "Syntax OK")
        detail = "; ".join(interp.compile_errors[:3]) or tr(
            "dialog.event_syntax_unknown", "unknown error")
        return tr("dialog.event_syntax_error", "Error: {err}", err=detail)

    def _show_status(self, text: str, ok: Optional[bool] = None):
        self.lbl_status.setObjectName("eventScriptStatus")
        self.lbl_status.setText(text)
        self.lbl_status.setVisible(bool((text or "").strip()))
        state = "ok" if ok else ("error" if ok is False else "neutral")
        self.lbl_status.setProperty("statusState", state)
        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)

    def _on_clear_legacy_script(self):
        """Xóa sạch kịch bản PASCL cũ để chuyển hẳn sang Event Board (lưu khi bấm OK)."""
        self.table.setRowCount(0)
        self.edit_script.setPlainText("")
        self._cleared_legacy = True
        self.legacy_banner.setVisible(False)
        self._show_status(
            tr("dialog.event_legacy_cleared", "Legacy script cleared. Click OK to save."),
            ok=True,
        )

    # ------------------------------------------------------------------
    # Nạp / lưu
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        script_val = model.get_string(ATTR_ONCHANGE_SCRIPT, "") or model.get_string("onChangeScript", "")
        rules = parse_rules(script_val)
        is_legacy_pascl = (rules is None and bool((script_val or "").strip()))
        self._legacy_readonly = is_legacy_pascl
        self._cleared_legacy = False

        self.legacy_banner.setVisible(bool((script_val or "").strip()))
        self.edit_script.setPlainText(script_val)
        self.edit_script.setReadOnly(is_legacy_pascl)
        self.edit_script.setTabChangesFocus(is_legacy_pascl)
        self.mode_row.setVisible(not is_legacy_pascl)
        self.lbl_adv_hint.setVisible(not is_legacy_pascl)
        self.adv_btns.setVisible(not is_legacy_pascl)

        if is_legacy_pascl:
            # Kịch bản viết tay (file .pap cũ) -> mở thẳng trình xem PASCL chỉ đọc.
            self.table.setRowCount(0)
            self.set_advanced(True)
            self.page_builder.setVisible(False)
            self.page_advanced.setVisible(True)
        else:
            self._fill_rules(rules or [])
            self.set_advanced(False)
            self.page_builder.setVisible(True)
            self.page_advanced.setVisible(False)
        self._refresh_event_board_badge(model)
        self.lbl_status.setText("")
        self.lbl_status.setVisible(False)

    def _refresh_event_board_badge(self, model: WidgetModel):
        """Hien so luong luat No-code dang gan voi doi tuong nay tren nut Event Board."""
        doc = getattr(model, "doc", None)
        settings = getattr(doc, "settings", None) if doc is not None else None
        raw = getattr(settings, "event_rules_json", "") if settings is not None else ""
        own = (self._own_name() or getattr(model, "name", "") or "").strip().lower()
        count = 0
        if raw and own:
            from model.event_rules import parse_event_rules
            for r in parse_event_rules(raw).rules:
                if r.owner.lower() == own or any(n.lower() == own for n in r.referenced_widgets()):
                    count += 1
        base = tr("events.btn_open_board", "Event Board...")
        if count > 0:
            label = base[:-3] if base.endswith("...") else base
            self.btn_open_board.setText(f"{label} ({count})...")
        else:
            self.btn_open_board.setText(base)

    def save_properties(self, model: WidgetModel):
        if self.is_advanced():
            s = self.edit_script.toPlainText().strip()
        else:
            s = build_body(self._collect_rules()).strip()
        if s:
            model.put(ATTR_ONCHANGE_SCRIPT, s)
            if ATTR_ONCHANGE_SCRIPT != "onChangeScript":
                model.remove("onChangeScript")
        else:
            model.remove(ATTR_ONCHANGE_SCRIPT)
            model.remove("onChangeScript")
            if self._cleared_legacy:
                self._cleared_legacy = False
                mv = self._find_main_view()
                if mv is not None and hasattr(mv, "on_legacy_script_cleared"):
                    QTimer.singleShot(0, mv.on_legacy_script_cleared)

    def validate_all_inputs(self):
        """Save Guard: mỗi luật phải đủ tham số cho hành động đã chọn."""
        ok, wid, msg = super().validate_all_inputs()
        if not ok:
            return ok, wid, msg
        if self.is_advanced():
            return True, None, ""
        rules = self._collect_rules()
        if not rules:
            return True, None, ""
        # Bộ sinh mã bọc thân xử lý bằng `<Tên>.onChange(...)`; tên có ký tự
        # PASCL không nhận (dấu cách, gạch nối...) sẽ sinh mã không chạy được.
        own = self._own_name()
        if own and not is_valid_widget_ref(own):
            return False, self.table, tr(
                "dialog.event_err_bad_name",
                "Rule {row}: the {what} name \"{name}\" cannot be used in a "
                "script. Rename it with letters, digits and _ only.",
                row=1, what="trigger", name=own)
        for idx, rule in enumerate(rules, start=1):
            spec = _ACTION_BY_KEY.get(rule["action"])
            if spec is None:
                continue
            _key, _en, _vi, needs_target, count, _hint = spec
            if rule["target"] and not is_valid_widget_ref(rule["target"]):
                return False, self.table, tr(
                    "dialog.event_err_bad_name",
                    "Rule {row}: the {what} name \"{name}\" cannot be used in a "
                    "script. Rename it with letters, digits and _ only.",
                    row=idx, what="target", name=rule["target"])
            if needs_target and not rule["target"]:
                return False, self.table, tr(
                    "dialog.event_err_no_target",
                    "Rule {row}: choose a target widget.", row=idx)
            if count and _split_params(rule["params"], count) is None:
                return False, self.table, tr(
                    "dialog.event_err_params",
                    "Rule {row}: needs {count} value(s), separated by commas.",
                    row=idx, count=count)
        return True, None, ""
