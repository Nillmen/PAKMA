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

    # Cửa sổ phụ non-modal chuẩn (có đủ nút thu nhỏ/phóng to toàn màn hình, không dùng khung Tool)
    assert not board.isModal()
    assert board.windowFlags() & Qt.WindowType.Window
    assert board.windowFlags() & Qt.WindowType.WindowMaximizeButtonHint
    assert not (board.windowFlags() & Qt.WindowType.Tool == Qt.WindowType.Tool)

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


def _setup_bouncing_ball_board(qtbot):
    from gui.widget.circle_widget import CircleWidget
    from model.widget_model import WidgetModel

    doc = Document()
    wm_h = WidgetModel("h", "de.pakma.widgets.pm.CumulateWidget")
    wm_h.put("start", "10.0")
    doc.model.add_widget(wm_h)
    wm_v = WidgetModel("v", "de.pakma.widgets.pm.CumulateWidget")
    wm_v.put("start", "0.0")
    doc.model.add_widget(wm_v)
    wm_e = WidgetModel("e", "de.pakma.widgets.pm.ConstantWidget")
    wm_e.put("formula", "0.8")
    doc.model.add_widget(wm_e)

    panel = WidgetPanel()
    panel.document = doc
    g1 = RectWidget("graph1")
    c1 = CircleWidget("circle1")
    r1 = RectWidget("rect1")
    for w in (g1, c1, r1):
        panel.addItem(w)
    engine = PMEEngine(doc)
    board = EventBoardFrame(doc=doc, panel=panel, pme_engine=engine)
    qtbot.addWidget(board)
    return doc, panel, board


def test_event_board_dependent_combos_reset_on_type_switch(qtbot):
    """Đổi loại Trigger / If / Action phải tự cập nhật danh sách & giá trị con, không lưu rác loại cũ."""
    from util.constants.event_rule_constants import (
        ACTION_MOVE_BY,
        ACTION_MOVE_TO,
        ACTION_SET_TEXT,
        ACTION_SET_VAR,
        TRIGGER_OVERLAP,
        TRIGGER_VAR_COND,
    )

    _doc, _panel, board = _setup_bouncing_ball_board(qtbot)
    board.add_new_rule()
    ed = board.editor

    # 1. Đổi If: Widget -> Variable không được giữ lại tên widget ('circle1'/'graph1')
    ed.cb_if.setChecked(True)
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("widget"))
    ed.cmb_if_name.setCurrentText("circle1")
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("var"))
    assert ed._clean_var_name(ed.cmb_if_name) != "circle1"
    assert ed._clean_var_name(ed.cmb_if_name) in board._model_var_names()
    assert "  [" in ed.cmb_if_name.currentText()

    # Đổi ngược Variable -> Widget phải trả về widget hợp lệ, không giữ tên biến
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("widget"))
    assert ed.cmb_if_name.currentText() in ("circle1", "graph1", "rect1")

    # 2. Đổi Do: Set text ('circle1', 'Clicked!') -> Set model variable
    row = ed._action_rows[0]
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_TEXT))
    row.cmb_target.setCurrentText("circle1")
    row.edit_val.setText("Clicked!")
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_VAR))
    built_act = row.build_action()
    assert built_act.target in board._model_var_names()
    assert built_act.target != "circle1"
    assert row.edit_val.text() == "0"
    assert "  [" in row.cmb_target.currentText()

    # Đổi ngược Set model variable -> Set text: target quay về widget, value xóa sạch '0'
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_TEXT))
    assert row.cmb_target.currentText() in ("circle1", "graph1", "rect1")
    assert row.edit_val.text() == ""

    # Move by / Move to cập nhật prefix dx=/dy= vs x=/y=
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_MOVE_BY))
    assert row.spin_x.prefix() == "dx=" and row.spin_y.prefix() == "dy="
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_MOVE_TO))
    assert row.spin_x.prefix() == "x=" and row.spin_y.prefix() == "y="

    # 3. Đổi Trigger -> Overlap tự chọn cặp A != B
    ed.cmb_trigger.setCurrentIndex(ed.cmb_trigger.findData(TRIGGER_OVERLAP))
    assert ed.cmb_a.currentText() != ed.cmb_b.currentText()

    # 4. Đổi Trigger -> Model variable condition chọn biến thật
    ed.cmb_trigger.setCurrentIndex(ed.cmb_trigger.findData(TRIGGER_VAR_COND))
    assert ed._clean_var_name(ed.cmb_var) in board._model_var_names()

    # 5. Khi không có biến nào trong model, chuyển If -> Variable phải xóa trắng thay vì giữ widget
    ed.set_choices(["circle1", "rect1"], [])
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("widget"))
    ed.cmb_if_name.setCurrentText("circle1")
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("var"))
    assert ed.cmb_if_name.currentText() == ""


def test_event_board_owner_resolution_live_preview_and_if_formatting(qtbot):
    """Owner & Rule cập nhật live khi sửa, hiển thị cả điều kiện If, và tự tính lại Owner đúng sau Apply."""
    from gui.events.event_board_frame import format_rule_human
    from model.event_rules import ActionSpec, ConditionSpec, EventRule, TriggerSpec
    from util.constants.event_rule_constants import (
        ACTION_SET_COLOR,
        ACTION_SET_VAR,
        ACTION_SHOW_MESSAGE,
        TRIGGER_SIM_TIME,
        TRIGGER_VAR_COND,
    )

    doc, _panel, board = _setup_bouncing_ball_board(qtbot)

    # Tạo luật mặc định thuộc sở hữu graph1
    board.set_owner_filter("graph1")
    board.add_new_rule()
    board.set_owner_filter("")
    assert board.table.item(0, board.COL_OWNER).text() == "graph1"

    # Sửa luật trong editor thành luật biến mô hình (chưa bấm Apply)
    ed = board.editor
    ed.cmb_trigger.setCurrentIndex(ed.cmb_trigger.findData(TRIGGER_VAR_COND))
    ed.cmb_var.setCurrentIndex(ed.cmb_var.findData("h"))
    ed.cmb_op.setCurrentText("<=")
    ed.edit_threshold.setText("0")

    ed.cb_if.setChecked(True)
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("var"))
    ed.cmb_if_name.setCurrentIndex(ed.cmb_if_name.findData("v"))
    ed.cmb_if_op.setCurrentText("<")
    ed.edit_if_val.setText("-0.5")

    row0 = ed._action_rows[0]
    row0.cmb_action.setCurrentIndex(row0.cmb_action.findData(ACTION_SET_VAR))
    row0.cmb_target.setCurrentIndex(row0.cmb_target.findData("v"))
    row0.edit_val.setText("-e * v")

    # Live preview trên bảng phải đổi ngay Owner -> 'h' và Rule có cả điều kiện If
    assert board._editor_dirty is True
    assert board.table.item(0, board.COL_OWNER).text() == "h"
    live_rule_txt = board.table.item(0, board.COL_RULE).text()
    assert "h <= 0" in live_rule_txt
    assert "v < -0.5" in live_rule_txt
    assert "v=-e * v" in live_rule_txt

    # Bấm Apply -> lưu Owner='h', không còn dính trường widget ẩn 'graph1'
    board.apply_editor_to_selected_rule()
    saved = parse_event_rules(doc.settings.event_rules_json).rules
    assert len(saved) == 1
    assert saved[0].owner == "h"
    assert saved[0].when.widget == ""
    assert saved[0].when.var == "h"
    assert saved[0].condition is not None and saved[0].condition.name == "v"
    assert saved[0].do[0].target == "v"
    assert board.cmb_filter.findData("h") >= 0

    # Luật toàn cục (t > 5 -> Show message) không còn giữ Owner cũ 'h' -> '-'
    ed.cmb_trigger.setCurrentIndex(ed.cmb_trigger.findData(TRIGGER_SIM_TIME))
    row0 = ed._action_rows[0]
    row0.cmb_action.setCurrentIndex(row0.cmb_action.findData(ACTION_SHOW_MESSAGE))
    row0.edit_val.setText("Done")
    ed.cb_if.setChecked(False)
    assert board.table.item(0, board.COL_OWNER).text() == "-"
    board.apply_editor_to_selected_rule()
    assert parse_event_rules(doc.settings.event_rules_json).rules[0].owner == ""

    # Khi prev_owner VẪN còn được tham chiếu trong Do -> giữ nguyên prev_owner
    r_keep = EventRule(
        id="r_keep",
        owner="circle1",
        when=TriggerSpec(type=TRIGGER_VAR_COND, var="h", op="<=", value=0.0),
        do=[ActionSpec(action=ACTION_SET_COLOR, target="circle1", color=[255, 0, 0, 255])],
    )
    ed.load_rule(r_keep)
    assert ed.build_rule(owner="circle1").owner == "circle1"

    # Nạp luật không có If phải reset sạch ô If cũ (không giữ rác từ luật trước)
    r_with_if = EventRule(
        id="r_if",
        owner="h",
        when=TriggerSpec(type=TRIGGER_VAR_COND, var="h", op="<=", value=0.0),
        condition=ConditionSpec(kind="var", name="v", op="<", value=-1.0),
        do=[ActionSpec(action=ACTION_SET_VAR, target="v", value="0")],
    )
    assert "v < -1.0" in format_rule_human(r_with_if)
    ed.load_rule(r_with_if)
    assert ed.cb_if.isChecked() is True
    ed.load_rule(r_keep)
    assert ed.cb_if.isChecked() is False
    assert ed.edit_if_val.text() == "0"

    # Sửa luật 1 đang dở mà bấm + Add -> phải auto-apply thay vì làm mất công
    board.apply_editor_to_selected_rule()
    board.editor.cmb_var.setCurrentIndex(board.editor.cmb_var.findData("v"))
    board.editor.edit_threshold.setText("2.5")
    assert board._editor_dirty is True
    board.add_new_rule()
    all_rules = parse_event_rules(doc.settings.event_rules_json).rules
    assert len(all_rules) == 2
    assert all_rules[0].when.type == TRIGGER_VAR_COND and all_rules[0].when.var == "v"
    assert all_rules[0].when.value == 2.5


def test_event_board_combos_and_timing_bar_not_clipped(qtbot):
    """Kiểm tra thực tế sau áp dụng dialog.qss: ô toán tử, loại If và thanh Repeat/Delay/Enabled không bị cắt khuất."""
    from PyQt6.QtWidgets import QStyle, QStyleOptionComboBox
    from util.constants.event_rule_constants import TRIGGER_VAR_COND
    from util.resource_manager import load_all_stylesheets

    _doc, _panel, board = _setup_bouncing_ball_board(qtbot)
    board.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    board.setStyleSheet(load_all_stylesheets())
    board.add_new_rule()
    ed = board.editor
    ed.cmb_trigger.setCurrentIndex(ed.cmb_trigger.findData(TRIGGER_VAR_COND))
    ed.cb_if.setChecked(True)
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("var"))
    board.show()
    qtbot.wait(30)

    for cmb, sample_text in (
        (ed.cmb_op, "<="),
        (ed.cmb_if_op, "<="),
        (ed.cmb_if_kind, ed.cmb_if_kind.currentText()),
        (ed.cmb_edge, ed.cmb_edge.currentText()),
    ):
        opt = QStyleOptionComboBox()
        cmb.initStyleOption(opt)
        edit_rect = cmb.style().subControlRect(
            QStyle.ComplexControl.CC_ComboBox, opt, QStyle.SubControl.SC_ComboBoxEditField, cmb
        )
        need_px = cmb.fontMetrics().horizontalAdvance(sample_text)
        assert edit_rect.width() >= need_px, (
            f"{cmb.objectName() or sample_text}: edit_rect={edit_rect.width()}px < text={need_px}px"
        )

    # Thanh Repeat / Delay / Cooldown / Enabled phải nằm gọn trong viewport scroll (không bị đẩy khuất dưới)
    scroll_vp = ed.parentWidget()
    assert scroll_vp is not None
    cb_bottom = ed.cb_enabled.mapTo(scroll_vp, ed.cb_enabled.rect().bottomLeft()).y()
    assert cb_bottom <= scroll_vp.height(), (
        f"Timing row clipped below viewport: bottom={cb_bottom} > viewport_h={scroll_vp.height()}"
    )


def test_event_board_live_validation_and_save_guard(qtbot, monkeypatch):
    """Kiểm tra Live Validation (OK/WARN/BLOCK), ẩn @o, Save Guard khi Apply/Test, và auto-apply không chặn."""
    from PyQt6.QtWidgets import QMessageBox
    from gui.input.formula_line_edit import SEVERITY_BLOCK, SEVERITY_OK, SEVERITY_WARN
    from util.constants.event_rule_constants import (
        ACTION_ROTATE_TO,
        ACTION_SET_ATTR,
        ACTION_SET_TEXT,
        ACTION_SET_VALUE,
        ACTION_SET_VAR,
        ACTION_SHOW_MESSAGE,
        TRIGGER_SIM_TIME,
        TRIGGER_VAR_COND,
    )

    doc, _panel, board = _setup_bouncing_ball_board(qtbot)
    warn_calls = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **kw: warn_calls.append(a))

    board.add_new_rule()
    ed = board.editor
    ed.cmb_trigger.setCurrentIndex(ed.cmb_trigger.findData(TRIGGER_VAR_COND))
    ed.cmb_var.setCurrentIndex(ed.cmb_var.findData("h"))
    ed.cmb_op.setCurrentText("<=")

    # 1. Ô công thức Event Board dùng profile không @o (object_ref_mode == "none")
    assert ed.edit_threshold.effective_object_ref_mode() == "none"
    assert ed.edit_if_val.effective_object_ref_mode() == "none"
    row = ed._action_rows[0]
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_VAR))
    assert row.edit_val.effective_object_ref_mode() == "none"

    # Kiểm tra popup '@' chỉ có @v và @f, không có @o
    row.edit_val.setText("@")
    row.edit_val.setCursorPosition(1)
    row.edit_val._check_and_trigger_completer()
    popup_items = [it[0] for it in row.edit_val._completer.all_items]
    assert "@v" in popup_items and "@f" in popup_items and "@o" not in popup_items
    row.edit_val._completer.hide()

    # 2. Set model variable: hợp lệ (-e * v, v^2) -> OK, nhãn lỗi ẩn
    ed.edit_threshold.setText("0")
    row.edit_val.setText("-e * v")
    row.edit_val._run_validation()
    assert row.edit_val.is_valid() is True
    assert row.edit_val.severity() == SEVERITY_OK
    assert row._lbl_val_status.isVisible() is False

    row.edit_val.setText("v^2")
    row.edit_val._run_validation()
    assert row.edit_val.is_valid() is True
    assert row.edit_val.severity() == SEVERITY_OK

    # 3. Biến lạ (-ee * v) -> WARN (vàng), vẫn cho Apply, Status = Warn
    row.edit_val.setText("-ee * v")
    row.edit_val.editingFinished.emit()
    assert row.edit_val.is_valid() is True
    assert row.edit_val.severity() == SEVERITY_WARN
    assert "⚠" in row._lbl_val_status.text()
    board.apply_editor_to_selected_rule()
    assert len(warn_calls) == 0
    assert board.table.item(0, board.COL_STATUS).text() == "Warn"

    # 4. Cú pháp sai (-e *) hoặc tham chiếu vật thể (circle1.centerx) -> BLOCK, Apply bị Save Guard chặn
    saved_before = doc.settings.event_rules_json
    row = ed._action_rows[0]
    row.edit_val.setText("-e *")
    row.edit_val.editingFinished.emit()
    assert row.edit_val.is_valid() is False
    assert row.edit_val.severity() == SEVERITY_BLOCK
    assert "⚠" in row._lbl_val_status.text()
    board.apply_editor_to_selected_rule()
    assert len(warn_calls) == 1
    assert doc.settings.event_rules_json == saved_before
    assert board.lbl_status.property("statusState") == "error"
    # Test cũng bị chặn khi action lỗi
    assert board.test_selected_rule() == 0

    # Tham chiếu thuộc tính đối tượng bị chặn ở Event Board
    for bad_ref in ("<circle1>.centerx", "circle1.centerx"):
        row.edit_val.setText(bad_ref)
        row.edit_val._run_validation()
        assert row.edit_val.is_valid() is False, bad_ref

    # 5. Auto-apply (đổi dòng / flush_pending_edits) KHÔNG bật popup modal, giữ Status = Error trên bảng
    row.edit_val.setText("-e *")
    prev_warn_count = len(warn_calls)
    board.flush_pending_edits()
    assert len(warn_calls) == prev_warn_count
    assert board.table.item(0, board.COL_STATUS).text() == "Error"
    assert board.table.item(0, board.COL_STATUS).toolTip() != ""

    # 6. When (TRIGGER_VAR_COND) & If (Variable) chấp nhận công thức và chặn lỗi cú pháp
    row = ed._action_rows[0]
    row.edit_val.setText("-e * v")
    ed.edit_threshold.setText("-e * v")
    ed.edit_threshold._run_validation()
    assert ed.edit_threshold.is_valid() is True
    assert ed.edit_threshold.severity() == SEVERITY_OK

    ed.cb_if.setChecked(True)
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("var"))
    ed.edit_if_val.setText("1 + (")
    ed.edit_if_val._run_validation()
    assert ed.edit_if_val.is_valid() is False
    board.apply_editor_to_selected_rule()
    assert len(warn_calls) == prev_warn_count + 1
    ed.edit_if_val.setText("-1.2")
    ed.edit_if_val._run_validation()
    assert ed.edit_if_val.is_valid() is True

    # 7. Simulation time: chặn âm và chữ, nhận >= 0
    ed.cb_if.setChecked(False)
    ed.cmb_trigger.setCurrentIndex(ed.cmb_trigger.findData(TRIGGER_SIM_TIME))
    ed.edit_threshold.setText("-1")
    ed.edit_threshold._run_validation()
    assert ed.edit_threshold.is_valid() is False
    ed.edit_threshold.setText("abc")
    ed.edit_threshold._run_validation()
    assert ed.edit_threshold.is_valid() is False
    ed.edit_threshold.setText("2.5")
    ed.edit_threshold._run_validation()
    assert ed.edit_threshold.is_valid() is True

    # 8. Các loại hành động khác: Rotate, Set value, Set attr, Show message, Set text
    row = ed._action_rows[0]
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_ROTATE_TO))
    row.edit_val.setText("abc")
    row.edit_val._run_validation()
    assert row.edit_val.is_valid() is False
    row.edit_val.setText("45,5")
    row.edit_val._run_validation()
    assert row.edit_val.is_valid() is True

    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_VALUE))
    row.edit_val.setText("")
    row.edit_val._run_validation()
    assert row.edit_val.is_valid() is False
    row.edit_val.setText("0")
    row.edit_val._run_validation()
    assert row.edit_val.is_valid() is True

    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_ATTR))
    row.edit_attr.setText("")
    row.edit_attr._run_validation()
    assert row.edit_attr.is_valid() is False
    row.edit_attr.setText("alpha")
    row.edit_attr._run_validation()
    assert row.edit_attr.is_valid() is True

    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SHOW_MESSAGE))
    row.edit_val.setText("")
    row.edit_val._run_validation()
    assert row.edit_val.is_valid() is True  # WARN, không chặn Apply
    assert row.edit_val.severity() == SEVERITY_WARN

    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_TEXT))
    row.edit_val.setText("Clicked! (test")
    row.edit_val._run_validation()
    assert row.edit_val.is_valid() is True
    assert row.edit_val.severity() == SEVERITY_OK


def test_event_rule_engine_evaluates_formula_thresholds_and_power():
    """RuleEngine chấm ngưỡng công thức cho When (var_cond), If (var) và toán tử lũy thừa '^' trong Do."""
    from model.event_rules import ActionSpec, ConditionSpec, EventRule, EventRuleSet, TriggerSpec
    from pme.rules.rule_engine import RuleEngine
    from util.constants.event_rule_constants import ACTION_SET_VAR, EDGE_ENTER, TRIGGER_VAR_COND

    assigned = {}

    def _set_var(name, val):
        assigned[name] = val

    rule = EventRule(
        id="r_bounce_formula",
        owner="h",
        when=TriggerSpec(type=TRIGGER_VAR_COND, var="h", op="<=", value="h_floor + 0.1", edge=EDGE_ENTER),
        condition=ConditionSpec(kind="var", name="v", op="<", value="-v_stop"),
        do=[
            ActionSpec(action=ACTION_SET_VAR, target="v", value="-e * v"),
            ActionSpec(action=ACTION_SET_VAR, target="energy", value="0.5 * v^2 + t"),
        ],
    )
    eng = RuleEngine()
    eng.set_action_hooks(set_var=_set_var)
    eng.load_ruleset(EventRuleSet(rules=[rule]))

    # Bước 1: h = 5.0 > h_floor + 0.1 -> chưa kích hoạt
    assert eng.tick(0.5, {"h": 5.0, "h_floor": 0.0, "v": -4.0, "v_stop": 1.2, "e": 0.8}, None, []) == 0
    assert assigned == {}

    # Bước 2: h = 0.05 <= 0.1 nhưng |v| = 0.5 < v_stop = 1.2 (v = -0.5 không nhỏ hơn -1.2) -> If sai, không chạy
    assert eng.tick(1.0, {"h": 0.05, "h_floor": 0.0, "v": -0.5, "v_stop": 1.2, "e": 0.8}, None, []) == 0
    assert assigned == {}

    # Reset trạng thái cạnh rồi thử v = -5.0 < -v_stop = -1.2 -> kích hoạt và tính đúng cả '^' lẫn biến 't'
    # Lưu ý: Action #1 cập nhật v = -0.8 * (-5.0) = 4.0 vào state trước khi Action #2 tính 0.5 * v^2 + t = 9.5
    eng.reset_runtime()
    assert eng.tick(1.5, {"h": 0.05, "h_floor": 0.0, "v": -5.0, "v_stop": 1.2, "e": 0.8}, None, []) == 1
    assert abs(assigned["v"] - 4.0) < 1e-9
    assert abs(assigned["energy"] - (0.5 * 16.0 + 1.5)) < 1e-9


def test_event_board_hot_switch_language_retranslates_editor_log_and_preserves_dirty(qtbot):
    """Đổi ngôn ngữ trực tiếp khi Event Board đang mở phải dịch đồng bộ cả RuleEditor, ActionRow và EventLog."""
    from util.i18n import I18nManager, tr

    mgr = I18nManager.get_instance()
    prev_lang = mgr.get_language()
    try:
        mgr.set_language("en")
        doc = Document()
        panel = WidgetPanel()
        board = EventBoardFrame(doc, panel=panel)
        board.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        qtbot.addWidget(board)
        board.add_preset_rule("hit_notify_restart")

        # Kiểm tra đang sửa dở (dirty) rồi đổi ngôn ngữ EN -> VI -> DE -> EN
        msg_row = board.editor._action_rows[1]
        msg_row.edit_val.setText("Draft unsaved text")
        assert board._editor_dirty is True

        for lang in ("vi", "de", "en"):
            mgr.set_language(lang)
            ed = board.editor
            assert board.windowTitle() == tr("events.board_title", "Event Board")
            assert ed.grp_when.title() == tr("events.grp_when", "When")
            assert ed.grp_do.title() == tr("events.grp_do", "Do")
            assert ed.btn_add_act.text() == tr("events.btn_add_action", "+ Add action")
            assert ed.cb_if.text() == tr("events.lbl_if", "If:")
            assert ed.cb_enabled.text() == tr("events.lbl_enabled", "Enabled")
            assert ed.btn_pick_a.text() == tr("events.btn_pick", "Pick")
            assert ed.cmb_trigger.currentText() == tr("events.trig_overlap", "Overlap")
            assert ed.cmb_edge.currentText() == tr("events.edge_enter", "Enter")
            assert ed.cmb_if_kind.itemText(0) == tr("events.if_widget", "Widget")
            assert ed.cmb_if_kind.itemText(1) == tr("events.if_var", "Variable")
            assert ed.cmb_repeat.currentText() == tr("events.rep_once", "Once")
            assert ed.spin_delay.prefix() == tr("events.lbl_delay", "Delay: ")
            assert ed.spin_cooldown.prefix() == tr("events.lbl_cooldown", "Cooldown: ")
            assert ed._form_when.labelForField(ed.cmb_trigger).text() == tr("events.lbl_trigger", "Trigger:")
            assert ed._form_when.labelForField(ed._row_ov_w).text() == tr("events.lbl_pair", "Objects A / B:")
            assert ed._form_when.labelForField(ed._row_cmp_w).text() == tr("events.lbl_cond", "Condition:")

            # Action rows cũng dịch đồng bộ và không mất bản sửa đang dở
            assert ed._action_rows[0].cmb_action.currentText() == tr("events.act_set_visible", "Show / hide")
            assert ed._action_rows[0].cmb_visible.currentText() == tr("events.vis_hide", "Hide")
            assert ed._action_rows[1].edit_val.text() == "Draft unsaved text"
            assert ed._action_rows[2].cmb_sim_cmd.currentText() == tr("events.sim_restart", "Restart (reset & play)")
            assert board._editor_dirty is True

            # Tab Event Log cũng dịch đồng bộ
            assert board.event_log.btn_clear.text() == tr("events.btn_clear_log", "Clear")
            assert board.event_log.lbl_count.text() == tr("events.log_empty", "0 events")
    finally:
        mgr.set_language(prev_lang)





