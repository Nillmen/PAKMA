# -*- coding: utf-8 -*-
"""
Kiểm thử tự động cho gói nâng cấp 0.7.6 (TC7-27 -> TC7-50).

Bộ này NỐI TIẾP đánh số TC7 của bản 0.7.5 (TC7-01 -> TC7-26), vì các mã
TC8-xx chưa được phê duyệt nên đã chuyển về chuỗi TC7-xx.

Nội dung:
  TC7-27  Properties Dialog KHÔNG còn thông báo thành công thường trực
          ("✓ Valid name", "✓ Valid numerical value"...) khi vừa mở.
  TC7-28  Không còn nhãn giá trị tính toán "= 309" cạnh ô Input
          (SHOW_RESULT_LABELS = False; backend vẫn giữ _current_value).
  TC7-29  Lỗi chỉ hiện SAU khi rời ô (editingFinished), không hiện khi đang gõ.
  TC7-30  arm_validation_errors() bật báo lỗi cho mọi ô ngay khi bấm OK.
  TC7-31  Tab Geometry: gộp Location + Angle (Position / Size / Rotation),
          không còn tab "Location" và "Angle" riêng.
  TC7-32  Geometry: Vị trí tương đối (Δ) + góc xiên nằm trong mục Advanced
          thu gọn (mặc định ẩn) nhưng backend vẫn lưu được (không mất chức năng).
  TC7-33  Geometry: góc 45° lưu thành π/4 radian; term góc round-trip.
  TC7-34  (bỏ ở 0.7.18: lớp WinkelSheet chết đã xoá, Geometry dùng AngleControls)
  TC7-35  is_applicable(): tab Image bị ẩn khi widget không có capability
          supports_image; PropertyDialog.add_sheet bỏ hẳn tab đó.
  TC7-36  Sheet cơ sở mặc định áp dụng cho mọi component (không hồi quy).
  TC7-37  Event builder: sinh PASCL hợp lệ và biên dịch được bằng máy ảo.
  TC7-38  Event builder: luật round-trip qua thuộc tính `script` của model.
  TC7-39  Event builder: kịch bản viết tay mở ở chế độ Advanced và KHÔNG bị
          bảng luật ghi đè (chặn chuyển chế độ, lưu giữ nguyên mã).
  TC7-40  Event builder: Save Guard chặn luật thiếu tham số / thiếu đích.
  TC7-41  Event builder: tên widget không tham chiếu được trong PASCL bị chặn
          kèm thông báo rõ ràng.
  TC7-42  Event builder: hành động "PASCL tự do" không lưu đích thừa và mã
          sinh ra không bị lặp dấu ';'.
  TC7-43  Event builder: đổi hành động -> cột Target bật/tắt theo hành động.
  TC7-44  Tab Event script vẫn gắn vào Properties Dialog của component.
  TC7-45  PMScriptGenerator bọc thân xử lý thành <T>.onChange(...) + sub.
  TC7-46  PMScriptGenerator bỏ qua tên không tham chiếu được, không sinh lỗi.
  TC7-47  Bộ sinh kèm biến đồng hành <T>Value như JPAKMA (.pap cũ đọc được giá trị).
  TC7-48  Script Advanced đã là chương trình đầy đủ -> phát nguyên văn, không bọc lồng.
  TC7-49  Ô góc xiên (shear) có nhãn kiểm tra tại chỗ và tên hiển thị đúng.
  TC7-50  arm_validation_errors() validate lại để nhãn lỗi hiện ngay khi bấm OK.
"""
import math

import pytest
from PyQt6.QtWidgets import QLabel

from gui.dlg.image_dialog_sheet import ImageDialogSheet
from gui.dlg.on_change_script_sheet import (
    OnChangeScriptSheet, build_body, is_valid_widget_ref, parse_rules,
    rule_to_code, wrap_body,
)
from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.property_dialog import PropertyDialog
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import SHOW_RESULT_LABELS
from gui.input.status_feedback import (
    SHOW_SUCCESS_MESSAGES, arm_validation_errors, field_display_label,
    install_validation_feedback,
)
from gui.widget.image_widget import ImageWidget, MultiImageWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.pin_widget import PinWidget
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.rect_widget import RectWidget
from model.document import Document
from model.widget_model import WidgetModel
from pme.model_parameters import ModelParameters
from pme.pms_script_generator import PMScriptGenerator
from pme.script.pascl_interpreter import PASCLInterpreter
from pme.script_writer import ScriptWriter
from util.constants import (
    ATTR_ANGLE, ATTR_BASE_X, ATTR_ONCHANGE_SCRIPT, ATTR_POS_RELATIVE,
    ATTR_SHEAR_ANGLE, ATTR_TERM_ANGLE,
    TAB_ANGLE, TAB_EVENT_SCRIPT, TAB_GEOMETRY, TAB_IMAGE, TAB_LOCATION,
)
from util.i18n import tr

from conftest import FakeOwner


# ---------------------------------------------------------------- helpers

def _rect_dialog(qtbot, model=None, name="rect1"):
    """Properties Dialog thật của RectWidget (đủ 4 tab như JPAKMA).

    Phải `show()` vì nhãn trạng thái ô nhập được cài trong `showEvent`
    (giống người dùng thật mở hộp thoại).
    """
    widget = RectWidget(name)
    dlg = widget.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(20)
    return widget, dlg


def _status_labels(dlg):
    """Các nhãn thông báo trạng thái ô nhập do status_feedback cài vào."""
    return [lbl for lbl in dlg.findChildren(QLabel)
            if lbl.objectName() == "formulaStatusLabel"]


def _sheet(dlg, cls):
    return next((s for s in dlg.sheets if isinstance(s, cls)), None)


# -------------------------------------------------- TC7-27 / 28 / 29 / 30

def test_tc7_27_no_success_message_on_open(qtbot):
    """Mở Properties: mọi nhãn trạng thái đều rỗng (không '✓ Valid ...')."""
    assert SHOW_SUCCESS_MESSAGES is False
    _widget, dlg = _rect_dialog(qtbot)
    labels = _status_labels(dlg)
    assert labels, "status_feedback phải cài nhãn cho các ô nhập"
    for lbl in labels:
        assert lbl.text() == ""
        assert not lbl.isVisible()
    # Không ô nào bị tô trạng thái "valid" (chỉ có neutral/invalid/warning).
    for field in dlg.findChildren(QLabel):
        assert field.property("formulaState") != "valid"


def test_tc7_28_result_labels_shown_and_backend_kept(qtbot):
    """0.9.1: nhãn kết quả và tính đúng sai hiển thị cạnh ô công thức."""
    from util.constants import POS_SOURCE_LOCATION
    assert SHOW_RESULT_LABELS is True
    widget, dlg = _rect_dialog(qtbot)
    sheet = _sheet(dlg, OrtSheet)
    sheet.set_pos_source(POS_SOURCE_LOCATION)
    assert sheet.edit_x._result_label is not None
    assert sheet.edit_y._result_label is not None
    sheet.edit_x.setText("309")
    sheet.edit_x._run_validation()
    assert sheet.res_x.text() == "= 309"
    assert sheet.res_x.isVisible()
    assert sheet.edit_x.is_valid() is True
    assert sheet.edit_x._current_value is not None


def test_tc7_29_error_only_after_leaving_the_field(qtbot):
    """Rời ô -> hiện đúng 1 thông báo lỗi; sửa đúng -> thông báo biến mất."""
    _widget, dlg = _rect_dialog(qtbot)
    name_edit = dlg.edit_name
    install_validation_feedback(dlg)

    name_edit.setText("")
    name_edit.editingFinished.emit()
    shown = [lbl.text() for lbl in _status_labels(dlg) if lbl.text()]
    assert len(shown) == 1
    assert "required" in shown[0].lower() or "\u26a0" in shown[0]

    name_edit.setText("hop_le_1")
    name_edit.editingFinished.emit()
    assert [lbl.text() for lbl in _status_labels(dlg) if lbl.text()] == []


def test_tc7_30_arm_on_ok_marks_every_field(qtbot):
    """OK -> mọi ô nhập ĐANG HOẠT ĐỘNG được bật báo lỗi (kể cả ô chưa từng được rời)."""
    _widget, dlg = _rect_dialog(qtbot)
    install_validation_feedback(dlg)
    labels = [lbl for lbl in _status_labels(dlg) if lbl._field.isEnabled()]
    assert labels and all(not getattr(lbl._field, "_errors_visible", False)
                          for lbl in labels)
    armed = arm_validation_errors(dlg)
    assert armed > 0
    assert all(getattr(lbl._field, "_errors_visible", False) for lbl in labels)


# ------------------------------------------------ TC7-31 / 32 / 33 / 34

def test_tc7_31_geometry_tab_merges_location_and_angle(qtbot):
    """Rect: tab đầu là Geometry, không còn Location/Angle riêng."""
    _widget, dlg = _rect_dialog(qtbot)
    titles = [dlg.tab_widget.tabText(i) for i in range(dlg.tab_widget.count())]
    assert TAB_GEOMETRY in titles
    assert TAB_LOCATION not in titles
    assert TAB_ANGLE not in titles
    sheet = _sheet(dlg, OrtSheet)
    assert sheet.get_title() == TAB_GEOMETRY
    # Ba nhóm của tab Geometry + neo 3x3 + góc xoay.
    assert sheet.angles is not None
    assert len(sheet._anchor_buttons) == 9
    for attr in ("edit_x", "edit_y", "edit_w", "edit_h"):
        assert hasattr(sheet, attr)


def test_tc7_32_advanced_section_hidden_but_backend_alive(qtbot):
    """Δ + góc xiên bị ẩn sau mục Advanced nhưng vẫn lưu được."""
    from util.constants import POS_SOURCE_LOCATION
    widget, dlg = _rect_dialog(qtbot)
    sheet = _sheet(dlg, OrtSheet)
    sheet.set_pos_source(POS_SOURCE_LOCATION)
    assert sheet._adv_panel.isHidden()
    assert sheet._rel_row.parent() is sheet._adv_panel
    assert sheet.angles.shear_row.parent() is sheet._adv_panel

    sheet.reveal_advanced()
    assert not sheet._adv_panel.isHidden()

    sheet.chk_delta.setChecked(True)
    sheet.angles.edit_shear.setText("12")
    sheet.save_properties(widget.model)
    assert widget.model.get(ATTR_SHEAR_ANGLE) == 12
    # Chế độ Δ (nằm trong Advanced) vẫn ghi được xuống backend.
    assert widget.model.get_int(ATTR_POS_RELATIVE, 0) == 1
    assert widget.model.get(ATTR_BASE_X) is not None


def test_tc7_33_rotation_saved_in_radians(qtbot):
    """45° -> π/4; công thức góc round-trip qua ATTR_TERM_ANGLE."""
    widget, dlg = _rect_dialog(qtbot)
    sheet = _sheet(dlg, OrtSheet)
    sheet.angles.edit_angle.setText("45")
    sheet.save_properties(widget.model)
    assert abs(widget.model.get(ATTR_ANGLE) - math.pi / 4) < 1e-9

    widget.model.put(ATTR_TERM_ANGLE, "theta(t)")
    sheet.load_properties(widget.model)
    assert sheet.angles.edit_angle.text() == "theta(t)"


def test_tc7_35_image_tab_hidden_without_capability(qtbot):
    """Widget không có supports_image -> tab Image không được thêm."""

    class _NoImageWidget:
        """Vật giả tối thiểu: không khai báo capability ảnh."""

    owner = FakeOwner(WidgetModel("tamgiac1"), widget=_NoImageWidget())
    qtbot.addWidget(owner)
    sheet = ImageDialogSheet(owner)
    assert sheet.is_applicable() is False

    dlg = PropertyDialog(WidgetModel("tamgiac1"))
    qtbot.addWidget(dlg)
    dlg.add_sheet(sheet)
    assert dlg.sheets == []

    # Rect / Oval / Pin / Graph đã tách chức năng ảnh sang ImageWidget -> không có tab Image.
    for cls, name in (
        (RectWidget, "rect1"),
        (OvalWidget, "oval1"),
        (PinWidget, "pin1"),
        (GraphWidget, "graph1"),
    ):
        w = cls(name)
        d = w.create_property_dialog()
        qtbot.addWidget(d)
        titles = [d.tab_widget.tabText(i) for i in range(d.tab_widget.count())]
        assert TAB_IMAGE not in titles, f"{cls.__name__} không nên mang tab Image: {titles}"

    # ImageWidget và MultiImageWidget vẫn khai báo supports_image -> tab Image giữ ở đầu.
    for cls, name in ((ImageWidget, "img1"), (MultiImageWidget, "mimg1")):
        w = cls(name)
        d = w.create_property_dialog()
        qtbot.addWidget(d)
        titles = [d.tab_widget.tabText(i) for i in range(d.tab_widget.count())]
        assert TAB_IMAGE in titles, f"{cls.__name__} phải có tab Image: {titles}"


def test_tc7_36_base_sheet_is_applicable_by_default(qtbot):
    """Sheet cơ sở mặc định áp dụng cho mọi component (không hồi quy)."""
    sheet = PropertyDialogSheet(title="X")
    qtbot.addWidget(sheet)
    assert sheet.is_applicable() is True


# ------------------------------------------- TC7-37 -> TC7-43 (Event tab)

def _builder_sheet(qtbot):
    sheet = OnChangeScriptSheet(owner=None)
    qtbot.addWidget(sheet)
    return sheet


RULES = [
    {"trigger": "Knopf1", "event": "change", "action": "set_text",
     "target": "Anzeige1", "params": "Feuer!"},
    {"trigger": "Knopf1", "event": "change", "action": "move_to",
     "target": "Kugel1", "params": "100, 250"},
    {"trigger": "Timer1", "event": "change", "action": "set_color",
     "target": "Kugel1", "params": "255, 0, 0, 255"},
]


def test_tc7_37_generated_body_compiles(qtbot):
    """Thân xử lý builder sinh ra biên dịch được bằng chính máy ảo PASCL."""
    body = build_body(RULES)
    assert body.startswith("// EVENT-RULES:")
    assert '<Anzeige1>.setText("Feuer!");' in body
    assert "<Kugel1>.moveTo(100, 250);" in body
    assert "<Kugel1>.setColor(255, 0, 0, 255);" in body
    # wrap_body mô phỏng đúng việc PMScriptGenerator bọc thân xử lý thành
    # `<Tên>.onChange( ev_Tên() )` + `sub ... begin ... end`.
    full = wrap_body(body, "Knopf1")
    assert "<Knopf1>.onChange( ev_Knopf1() )" in full
    assert "sub ev_Knopf1()" in full
    interp = PASCLInterpreter()
    assert interp.compile(full) is True, interp.compile_errors


def test_tc7_38_rules_round_trip_through_model(qtbot):
    """Lưu vào thuộc tính `script` rồi mở lại: bảng luật dựng lại y nguyên."""
    sheet = _builder_sheet(qtbot)
    sheet.load_properties(WidgetModel("Kugel1"))
    assert sheet.table.rowCount() == 0
    assert sheet.is_advanced() is False

    model = WidgetModel("Kugel1")
    sheet._fill_rules(RULES)
    sheet.save_properties(model)
    stored = model.get_string(ATTR_ONCHANGE_SCRIPT)
    assert stored.startswith("// EVENT-RULES:")

    again = _builder_sheet(qtbot)
    again.load_properties(model)
    assert again.is_advanced() is False
    assert again.table.rowCount() == len(RULES)
    assert again._collect_rules() == RULES
    assert parse_rules(stored) == RULES


def test_tc7_39_hand_written_script_is_never_overwritten(qtbot):
    """Kịch bản viết tay: mở Advanced, chặn chuyển builder, lưu giữ nguyên mã."""
    manual = ("<K1>.onChange( onFire )\n"
              "sub onFire() begin <Oval1>.setVisible(0); end\n")
    model = WidgetModel("K1")
    model.put(ATTR_ONCHANGE_SCRIPT, manual)

    sheet = _builder_sheet(qtbot)
    sheet.load_properties(model)
    assert sheet.is_advanced() is True
    assert parse_rules(manual) is None

    sheet.rb_builder.setChecked(True)          # người dùng đòi chuyển sang bảng
    assert sheet.is_advanced() is True         # bị chặn
    assert sheet.lbl_status.text()             # có giải thích

    out = WidgetModel("K1")
    sheet.save_properties(out)
    assert out.get_string(ATTR_ONCHANGE_SCRIPT) == manual.strip()


def test_tc7_40_save_guard_rejects_bad_rules(qtbot):
    """Save Guard: thiếu tham số -> chặn OK kèm thông báo rõ ràng."""
    sheet = _builder_sheet(qtbot)
    sheet.load_properties(WidgetModel("K1"))

    sheet._append_row({"trigger": "K1", "action": "move_to",
                      "target": "K2", "params": "1"})
    ok, widget, msg = sheet.validate_all_inputs()
    assert ok is False and widget is sheet.table and "2" in msg

    # Đích trống không xảy ra được từ bảng (mặc định = widget kích hoạt),
    # nên chỉ cần kiểm tra luật hợp lệ đi qua Save Guard.
    sheet._fill_rules(RULES)
    assert sheet.validate_all_inputs() == (True, None, "")


def test_tc7_41_unreferenceable_widget_name_is_reported(qtbot):
    """Tên widget có dấu cách không dùng được trong <Name> -> báo rõ.

    Nguồn kích hoạt luôn là chính đối tượng đang sửa, nên tên của nó phải
    kiểm tra trước khi sinh mã `<Tên>.onChange(...)`.
    """
    assert is_valid_widget_ref("Knopf_1") is True
    assert is_valid_widget_ref("Knopf 1") is False
    assert is_valid_widget_ref("1Knopf") is False

    owner = FakeOwner(WidgetModel("Knopf 1"))
    qtbot.addWidget(owner)
    sheet = OnChangeScriptSheet(owner=owner)
    qtbot.addWidget(sheet)
    sheet.load_properties(WidgetModel("Knopf 1"))
    sheet._fill_rules([{"trigger": "Knopf 1", "action": "set_value",
                        "target": "Kugel1", "params": "1"}])
    ok, _widget, msg = sheet.validate_all_inputs()
    assert ok is False
    assert "Knopf 1" in msg


def test_tc7_42_custom_action_keeps_code_clean(qtbot):
    """PASCL tự do: không lưu đích thừa, không sinh ';;'."""
    rule = {"trigger": "K1", "event": "change", "action": "custom",
            "target": "", "params": "<Kugel1>.setVisible(0)"}
    assert rule_to_code(rule) == "<Kugel1>.setVisible(0)"

    sheet = _builder_sheet(qtbot)
    sheet.load_properties(WidgetModel("K1"))
    sheet._fill_rules([rule])
    model = WidgetModel("K1")
    sheet.save_properties(model)
    stored = model.get_string(ATTR_ONCHANGE_SCRIPT)
    assert ";;" not in stored
    assert "<Kugel1>.setVisible(0);" in stored
    assert parse_rules(stored)[0]["target"] == ""
    assert PASCLInterpreter().compile(wrap_body(stored, "K1")) is True


def test_tc7_43_action_toggles_target_column(qtbot):
    """Hành động không cần đích -> ô Target bị khoá (tránh chọn nhầm)."""
    sheet = _builder_sheet(qtbot)
    sheet.load_properties(WidgetModel("K1"))
    sheet._append_row({"trigger": "K1", "action": "set_text",
                       "target": "K2", "params": "x"})
    target = sheet.table.cellWidget(0, sheet.COL_TARGET)
    assert target.isEnabled()

    action = sheet.table.cellWidget(0, sheet.COL_ACTION)
    custom_idx = action.findData("custom")
    assert custom_idx >= 0
    action.setCurrentIndex(custom_idx)
    assert target.isEnabled() is False
    assert sheet._collect_rules()[0]["target"] == ""


# ------------------------------------------------- TC7-44 -> TC7-46 (PMScript)

def test_tc7_44_event_sheet_attached_to_button_dialog(qtbot):
    """Event script ẩn trên đối tượng mới và tự hiện ở chế độ Legacy khi có sẵn script cũ."""
    from gui.widget.button_widget import ButtonWidget

    fresh = ButtonWidget(name="Knopf1")
    dlg_fresh = fresh.create_property_dialog(parent=None)
    qtbot.addWidget(dlg_fresh)
    titles_fresh = [dlg_fresh.tab_widget.tabText(i) for i in range(dlg_fresh.tab_widget.count())]
    assert TAB_EVENT_SCRIPT not in titles_fresh

    legacy = ButtonWidget(name="Knopf1")
    legacy.model.put(ATTR_ONCHANGE_SCRIPT, "beep();")
    dlg = legacy.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    titles = [dlg.tab_widget.tabText(i) for i in range(dlg.tab_widget.count())]
    assert TAB_EVENT_SCRIPT in titles
    assert isinstance(_sheet(dlg, OnChangeScriptSheet), OnChangeScriptSheet)


def test_tc7_45_generator_wraps_builder_body(qtbot):
    """Bộ sinh mã biến thân xử lý thành `<T>.onChange(...)` + sub.

    Đây là mắt xích khiến kịch bản Event builder THỰC SỰ chạy: thuộc tính
    `script` chỉ lưu thân xử lý, `PMScriptGenerator` mới là nơi bọc nó.
    Header siêu dữ liệu `// EVENT-RULES:` không được lọt vào mã chạy.
    """
    doc = Document()
    doc.animation_elements.append({
        "name": "Knopf1", "__NAME__": "Knopf1", "script": build_body(RULES)})
    writer = ScriptWriter()
    PMScriptGenerator(doc)._print_animation_subroutines(
        writer, ModelParameters(doc.settings))
    out = writer.to_string()
    assert "<Knopf1>.onChange( onChange_Knopf1() );" in out
    assert "sub onChange_Knopf1()" in out
    assert "<Kugel1>.moveTo(100, 250);" in out
    assert "EVENT-RULES" not in out


def test_tc7_46_generator_skips_unscriptable_name(qtbot):
    """Tên có dấu cách không sinh được `<Tên>.onChange(...)` -> bỏ qua, không lỗi."""
    doc = Document()
    doc.animation_elements.append({
        "name": "Knopf 1", "__NAME__": "Knopf 1", "script": "beep();"})
    writer = ScriptWriter()
    PMScriptGenerator(doc)._print_animation_subroutines(
        writer, ModelParameters(doc.settings))
    out = writer.to_string()
    assert "onChange" not in out


def test_tc7_47_generator_emits_value_companion_variable(qtbot):
    """JPAKMA luôn kèm `<Tên>Value`; thiếu nó thì .pap cũ đọc biến ra 0 im lặng."""
    doc = Document()
    doc.animation_elements.append({
        "name": "Knopf1", "__NAME__": "Knopf1",
        "script": '<Anzeige1>.setText(format("0.0", Knopf1Value));'})
    writer = ScriptWriter()
    PMScriptGenerator(doc)._print_animation_subroutines(
        writer, ModelParameters(doc.settings))
    out = writer.to_string()
    # Gán 2 lần: trong setupAnimation (giá trị đầu) và ở đầu handler (giá trị mới).
    assert out.count("Knopf1Value := <Knopf1>.getValue();") == 2
    assert out.index("Knopf1Value := <Knopf1>.getValue();") < out.index(
        "<Knopf1>.onChange( onChange_Knopf1() );")
    assert PASCLInterpreter().compile(out) is True


def test_tc7_48_full_program_script_is_passed_through(qtbot):
    """Script Advanced đã là chương trình đầy đủ -> phát nguyên văn, không bọc lại.

    Bọc lại sẽ thành `sub` lồng trong `sub` và **toàn bộ** kịch bản không
    biên dịch được (mọi widget khác đứng yên).
    """
    manual = ("<K1>.onChange( onFire )\n"
              "sub onFire() begin <O1>.setVisible(0); end\n")
    doc = Document()
    doc.animation_elements.append({"name": "K1", "__NAME__": "K1",
                                   "script": manual})
    writer = ScriptWriter()
    PMScriptGenerator(doc)._print_animation_subroutines(
        writer, ModelParameters(doc.settings))
    out = writer.to_string()
    assert "sub onChange_K1()" not in out
    assert "<K1>.onChange( onFire )" in out
    assert "sub onFire()" in out
    itp = PASCLInterpreter()
    assert itp.compile(out) is True, itp.compile_errors


def test_tc7_49_shear_field_gets_inline_feedback(qtbot):
    """Ô góc xiên phải có nhãn kiểm tra tại chỗ (trước đây bị bỏ qua vì layout)."""
    _w, dlg = _rect_dialog(qtbot)
    sheet = _sheet(dlg, OrtSheet)
    shear = sheet.angles.edit_shear
    assert getattr(shear, "_feedback_installed", False) is True
    assert any(lbl._field is shear for lbl in _status_labels(dlg))
    # Hộp Save Guard gọi tên người dùng nhìn thấy, không phải tên lớp Python.
    assert field_display_label(shear) == tr("dialog.lbl_angle_shear")

    shear.setText("shear(")
    shear.editingFinished.emit()          # người dùng rời ô
    qtbot.wait(10)
    lbl = next(l for l in _status_labels(dlg) if l._field is shear)
    assert lbl.text(), "rời ô với công thức sai phải hiện lỗi ngay dưới ô"


def test_tc7_50_arm_validation_errors_renders_message(qtbot):
    """Bấm OK: nhãn lỗi hiện ngay, không phải đợi người dùng sửa ô."""
    from util.constants import POS_SOURCE_LOCATION
    _w, dlg = _rect_dialog(qtbot)
    sheet = _sheet(dlg, OrtSheet)
    sheet.set_pos_source(POS_SOURCE_LOCATION)
    field = sheet.edit_x
    lbl = next(l for l in _status_labels(dlg) if l._field is field)

    field.setText("sin(")
    field._run_validation()
    assert lbl.text() == ""          # chưa arm: chưa hiện lỗi

    arm_validation_errors(dlg)
    assert lbl.text(), "sau khi arm phải render lại thông báo lỗi"


if __name__ == "__main__":  # pragma: no cover
    pytest.main([__file__, "-q"])
