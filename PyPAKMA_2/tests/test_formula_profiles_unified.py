# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy thống nhất 3 profile FormulaLineEdit, chuẩn hóa '^' -> '**' và đồng nhất các hộp thoại."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gui.input.formula_line_edit import FormulaLineEdit  # noqa: E402
from gui.widget.widget_panel import WidgetPanel  # noqa: E402
from util.math_util import (  # noqa: E402
    eval_math_term,
    normalize_power_operator,
    validate_math_expression,
)


def test_power_operator_normalization_and_eval():
    assert normalize_power_operator("v^2 + (a + b)^3") == "v**2 + (a + b)**3"
    assert normalize_power_operator("'keep^inside' + 2^3") == "'keep^inside' + 2**3"
    assert eval_math_term("v^2", {"v": 3.0}) == 9.0
    assert eval_math_term("0.5 * m * v^2", {"m": 2.0, "v": -4.0}) == 16.0
    assert eval_math_term("'a^b'") == "a^b"


def test_validate_math_expression_levels():
    assert validate_math_expression("-e * v", known_vars=["e", "v"])[0] == "ok"
    assert validate_math_expression("v^2 + sin(t)", known_vars=["v"])[0] == "ok"
    assert validate_math_expression("", known_vars=["v"])[:2] == ("block", "empty_formula")
    assert validate_math_expression("(v + 1", known_vars=["v"])[:2] == ("block", "paren_mismatch")
    assert validate_math_expression("-e *", known_vars=["e"])[0] == "block"
    assert validate_math_expression("ball.centerx", known_vars=["ball"])[0] == "block"
    assert validate_math_expression("-ee * v", known_vars=["e", "v"])[:2] == ("warn", "unknown_var")
    assert validate_math_expression("foo(v)", known_vars=["v"])[:2] == ("warn", "unknown_func")


def test_adopt_and_steer_dialogs_use_model_scope_allow_empty(qtbot):
    from gui.dlg.pm_adopt_dialog import PMAdoptDialog
    from gui.dlg.pm_steer_dialog import PMSteerDialog
    from gui.widget.pm_adopt_widget import PMAdoptWidget
    from gui.widget.pm_steer_widget import PMSteerWidget

    w_adopt = PMAdoptWidget("a1")
    dlg_a = PMAdoptDialog(w_adopt)
    qtbot.addWidget(dlg_a)
    assert dlg_a.edit_condition.scope == "model"
    assert dlg_a.edit_condition._effective_allow_empty() is True
    assert dlg_a.edit_condition.effective_object_ref_mode() == "static"
    # Chế độ trigger tắt kiểm tra ô điều kiện
    dlg_a.rb_trigger.setChecked(True)
    dlg_a.edit_condition.setText("-e *")
    assert dlg_a.edit_condition.is_valid() is True
    # Chế độ condition bật lại kiểm tra, cho phép rỗng nhưng chặn cú pháp sai
    dlg_a.rb_condition.setChecked(True)
    assert dlg_a.edit_condition.is_valid() is False
    dlg_a.edit_condition.setText("")
    assert dlg_a.edit_condition.is_valid() is True

    w_steer = PMSteerWidget("s1")
    dlg_s = PMSteerDialog(w_steer)
    qtbot.addWidget(dlg_s)
    assert dlg_s.edit_relais.scope == "model"
    assert dlg_s.edit_relais._effective_allow_empty() is True
    assert dlg_s.edit_relais.effective_object_ref_mode() == "static"
    dlg_s.rb_bit.setChecked(True)
    dlg_s.edit_relais.setText("1 + (")
    assert dlg_s.edit_relais.is_valid() is True
    dlg_s.rb_relay.setChecked(True)
    assert dlg_s.edit_relais.is_valid() is False
    dlg_s.edit_relais.setText("")
    assert dlg_s.edit_relais.is_valid() is True


def test_plotter3d_and_graph_curve_object_ref_modes(qtbot):
    from gui.dlg.graphen_properties import GraphenProperties
    from gui.dlg.plotter3d_sheet import Plotter3DSheet
    from gui.dlg.property_dialog import PropertyDialog
    from gui.widget.rect_widget import RectWidget
    from model.widget_model import WidgetModel

    panel = WidgetPanel()
    r1 = RectWidget("rect1")
    r1.setPos(100.0, 50.0)
    panel.addItem(r1)

    # 1. Plotter3D: object_ref_mode == "none", ẩn @o, chặn <rect1>.centerx
    m3d = WidgetModel("p3d", "Plotter3D")
    dlg3d = PropertyDialog(m3d)
    dlg3d.scene = panel
    sheet3d = Plotter3DSheet(owner=dlg3d)
    dlg3d.add_sheet(sheet3d)
    qtbot.addWidget(dlg3d)
    assert sheet3d.edit_zformula.effective_object_ref_mode() == "none"
    sheet3d.edit_zformula.setText("@")
    sheet3d.edit_zformula.setCursorPosition(1)
    sheet3d.edit_zformula._check_and_trigger_completer()
    assert "@o" not in [it[0] for it in sheet3d.edit_zformula._completer.all_items]
    sheet3d.edit_zformula._completer.hide()
    sheet3d.edit_zformula.setText("<rect1>.centerx")
    assert sheet3d.edit_zformula.is_valid() is False
    sheet3d.edit_zformula.setText("sin(x) * cos(y)")
    assert sheet3d.edit_zformula.is_valid() is True

    # 2. GraphCurve (GraphenProperties): object_ref_mode == "static", chọn @o chèn số tĩnh
    from gui.widget.graphwidget.graph_curve import GraphCurve

    curve = GraphCurve(name="curve1")
    sheetg = GraphenProperties(curve=curve, scale_names=["scale1"], scene=panel)
    qtbot.addWidget(sheetg)
    assert sheetg.txt_term_x.effective_object_ref_mode() == "static"
    assert sheetg.txt_term_y.effective_object_ref_mode() == "static"
    sheetg.txt_term_x.set_scene(panel)
    sheetg.txt_term_x.setText("<rect1>.")
    sheetg.txt_term_x.setCursorPosition(len("<rect1>."))
    sheetg.txt_term_x._on_completer_selected("centerx", False)
    # Phải chèn số tĩnh (không còn '<rect1>')
    assert "<rect1>" not in sheetg.txt_term_x.text()
    float(sheetg.txt_term_x.text())
    # Công thức cũ kiểu PASCL <rect1>.getCenterX() vẫn qua validate
    sheetg.txt_term_x.setText("<rect1>.getCenterX()")
    assert sheetg.txt_term_x.is_valid() is True


def test_anim_geo_completer_distinguishes_live_and_self_static(qtbot):
    from gui.widget.rect_widget import RectWidget

    panel = WidgetPanel()
    r1 = RectWidget("ball")
    r2 = RectWidget("wall")
    r1.setPos(40.0, 20.0)
    r2.setPos(200.0, 80.0)
    panel.addItem(r1)
    panel.addItem(r2)

    edit = FormulaLineEdit(scope="animation")
    qtbot.addWidget(edit)
    edit.set_scene(panel)
    edit.set_excluded_widget(r1)
    edit.set_formula_context(widget=r1)

    # Popup @o hiển thị rõ nhãn 'live link' cho vật khác và 'fixed value' cho chính mình
    edit.setText("@o")
    edit.setCursorPosition(2)
    edit._check_and_trigger_completer()
    desc_by_name = {it[2]: it[3] for it in edit._completer.all_items}
    assert "<wall>" in desc_by_name and "<ball>" in desc_by_name
    assert "live" in desc_by_name["<wall>"].lower()
    assert "fixed" in desc_by_name["<ball>"].lower() or "this object" in desc_by_name["<ball>"].lower()
    edit._completer.hide()

    # Popup <ball>. (chính mình) hiển thị sẵn preview "= <số> (static value)" trước khi click
    edit.setText("<ball>.")
    edit.setCursorPosition(len("<ball>."))
    edit._check_and_trigger_completer()
    cx_desc = next(it[3] for it in edit._completer.all_items if it[2] == "centerx")
    assert "=" in cx_desc and "static" in cx_desc.lower()
    edit._completer.hide()

    # Popup <wall>. (vật khác) hiển thị 'live link' và chèn tham chiếu sống
    edit.setText("<wall>.")
    edit.setCursorPosition(len("<wall>."))
    edit._check_and_trigger_completer()
    wall_cx_desc = next(it[3] for it in edit._completer.all_items if it[2] == "centerx")
    assert "live" in wall_cx_desc.lower()
    edit._on_completer_selected("centerx", False)
    assert edit.text() == "<wall>.centerx"


def test_pin_chain_and_multivector_sheets_normalize_self_refs(qtbot):
    from gui.dlg.chain_vector_prop_sheet import ChainVectorPropSheet
    from gui.dlg.multi_vector_prop_sheet import MultiVectorPropSheet
    from gui.dlg.pin_dialog_sheet import PinDialogSheet
    from gui.dlg.property_dialog import PropertyDialog
    from gui.widget.chain_vector_widget import ChainVectorWidget
    from gui.widget.multi_vector_widget import MultiVectorWidget
    from gui.widget.pin_widget import PinWidget
    from util.constants import ATTR_TERM_X, PREFIX_LENGTH

    panel = WidgetPanel()

    pin = PinWidget("pin1")
    panel.addItem(pin)
    dlg_pin = PropertyDialog(pin.model, widget=pin)
    sheet_pin = PinDialogSheet(owner=dlg_pin)
    dlg_pin.add_sheet(sheet_pin)
    qtbot.addWidget(dlg_pin)
    sheet_pin.edit_x.setText("<pin1>.centerx + 5")
    sheet_pin.save_properties(pin.model)
    assert "<pin1>" not in str(pin.model.get(ATTR_TERM_X, ""))
    assert "<pin1>" not in sheet_pin.edit_x.text()

    cv = ChainVectorWidget("cv1")
    panel.addItem(cv)
    dlg_cv = PropertyDialog(cv.model, widget=cv)
    sheet_cv = ChainVectorPropSheet(owner=dlg_cv)
    dlg_cv.add_sheet(sheet_cv)
    qtbot.addWidget(dlg_cv)
    sheet_cv.tf_length.setText("<cv1>.centerx + 5")
    sheet_cv.save_properties(cv.model)
    assert "<cv1>" not in str(cv.model.get(f"term_{PREFIX_LENGTH}", ""))
    assert "<cv1>" not in sheet_cv.tf_length.text()

    mv = MultiVectorWidget("mv1")
    panel.addItem(mv)
    dlg_mv = PropertyDialog(mv.model, widget=mv)
    sheet_mv = MultiVectorPropSheet(owner=dlg_mv)
    dlg_mv.add_sheet(sheet_mv)
    qtbot.addWidget(dlg_mv)
    sheet_mv.tf_length.setText("<mv1>.centerx + 5")
    sheet_mv.save_properties(mv.model)
    assert "<mv1>" not in str(mv.model.get(f"term_{PREFIX_LENGTH}", ""))
    assert "<mv1>" not in sheet_mv.tf_length.text()


def test_property_dialog_unified_result_label_and_zero_horizontal_shift(qtbot):
    """Nhãn kết quả bên phải chỉ hiện '= —' (không lặp '⚠ Syntax error'), và chiều rộng ô/dialog không nhảy ngang."""
    from PyQt6.QtCore import Qt
    from gui.dlg.ort_sheet import OrtSheet
    from gui.widget.rect_widget import RectWidget
    from util.constants import POS_SOURCE_LOCATION
    from util.resource_manager import load_all_stylesheets

    panel = WidgetPanel()
    r = RectWidget("rect1")
    r.setPos(120.0, 80.0)
    panel.addItem(r)

    dlg = r.create_property_dialog()
    dlg.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg.setStyleSheet(load_all_stylesheets())
    qtbot.addWidget(dlg)

    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    dlg.show()
    qtbot.wait(60)

    def _rect_in_dlg(w):
        p = w.mapTo(dlg, w.rect().topLeft())
        return (p.x(), p.y(), w.width(), w.height())

    from PyQt6.QtWidgets import QLabel
    lbl_x = next(
        lbl for lbl in dlg.findChildren(QLabel)
        if lbl.objectName() == "formulaStatusLabel" and getattr(lbl, "_field", None) is ort.edit_x
    )
    assert lbl_x.testAttribute(Qt.WidgetAttribute.WA_WState_Polished)
    lbl_h_0 = lbl_x.height()
    lbl_weight_0 = lbl_x.font().weight()
    xy_wrap = ort.edit_x.parentWidget()
    assert xy_wrap.height() >= xy_wrap.sizeHint().height()

    w_dlg_0 = dlg.width()
    h_dlg_0 = dlg.height()
    g_x_0 = _rect_in_dlg(ort.edit_x)
    g_y_0 = _rect_in_dlg(ort.edit_y)
    g_res_0 = _rect_in_dlg(ort.res_x)
    g_anchor_0 = _rect_in_dlg(ort._anchor_box)
    g_w_0 = _rect_in_dlg(ort.edit_w)
    g_h_0 = _rect_in_dlg(ort.edit_h)

    # Nhập cú pháp lỗi rồi rời ô -> nhãn bên phải hiện '= —' (không lặp '⚠'),
    # và MỌI ô (X, Y, kết quả, Anchor, Width, Height) đứng yên tuyệt đối 0px cả ngang lẫn dọc
    ort.edit_x.setText("430 + ")
    ort.edit_x.editingFinished.emit()
    qtbot.wait(30)

    assert ort.res_x.text() == "= \u2014"
    assert "\u26a0" not in ort.res_x.text()
    assert lbl_x.height() == lbl_h_0
    assert lbl_x.font().weight() == lbl_weight_0
    assert _rect_in_dlg(ort.edit_x) == g_x_0
    assert _rect_in_dlg(ort.edit_y) == g_y_0
    assert _rect_in_dlg(ort.res_x) == g_res_0
    assert _rect_in_dlg(ort._anchor_box) == g_anchor_0
    assert _rect_in_dlg(ort.edit_w) == g_w_0
    assert _rect_in_dlg(ort.edit_h) == g_h_0
    assert (dlg.width(), dlg.height()) == (w_dlg_0, h_dlg_0)

    # Đổi sang tab Display rồi quay lại -> dialog không tự thu hẹp nhảy qua lại
    for i in range(dlg.tab_widget.count()):
        dlg.tab_widget.setCurrentIndex(i)
        qtbot.wait(20)
        assert dlg.width() >= w_dlg_0


def test_event_board_combos_keep_stable_positions_on_change(qtbot):
    """Đổi loại If / hành động / mục tiêu trên Event Board không làm dịch chuyển ngang các ô bên cạnh."""
    from PyQt6.QtCore import Qt
    from gui.events.event_board_frame import EventBoardFrame
    from gui.widget.circle_widget import CircleWidget
    from gui.widget.rect_widget import RectWidget
    from model.document import Document
    from model.widget_model import WidgetModel
    from util.constants.event_rule_constants import (
        ACTION_ROTATE_TO,
        ACTION_SET_TEXT,
        ACTION_SET_VAR,
    )
    from util.resource_manager import load_all_stylesheets

    doc = Document()
    for name, cls, key, val in (
        ("h", "de.pakma.widgets.pm.CumulateWidget", "start", "10.0"),
        ("v", "de.pakma.widgets.pm.CumulateWidget", "start", "0.0"),
        ("e", "de.pakma.widgets.pm.ConstantWidget", "formula", "0.8"),
    ):
        wm = WidgetModel(name, cls)
        wm.put(key, val)
        doc.model.add_widget(wm)

    panel = WidgetPanel()
    panel.document = doc
    panel.addItem(CircleWidget("ball"))
    panel.addItem(RectWidget("floor"))

    board = EventBoardFrame(doc=doc, panel=panel)
    board.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    board.setStyleSheet(load_all_stylesheets())
    qtbot.addWidget(board)
    board.add_new_rule()
    board.show()
    qtbot.wait(30)

    ed = board.editor
    ed.cb_if.setChecked(True)
    qtbot.wait(20)

    # 1. Đổi If Widget <-> Variable: vị trí cmb_if_name, cmb_if_op, edit_if_val đứng yên
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("widget"))
    qtbot.wait(10)
    x_name_0, x_op_0, x_val_0 = ed.cmb_if_name.x(), ed.cmb_if_op.x(), ed.edit_if_val.x()
    ed.cmb_if_kind.setCurrentIndex(ed.cmb_if_kind.findData("var"))
    qtbot.wait(10)
    assert (ed.cmb_if_name.x(), ed.cmb_if_op.x(), ed.edit_if_val.x()) == (x_name_0, x_op_0, x_val_0)

    # 2. Đổi loại hành động & chọn biến khác nhau trong Do: cmb_target đứng yên
    row = ed._action_rows[0]
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_TEXT))
    qtbot.wait(10)
    x_tgt_0 = row.cmb_target.x()
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_SET_VAR))
    qtbot.wait(10)
    assert row.cmb_target.x() == x_tgt_0
    x_expr_0 = row.edit_val.x()
    row.cmb_target.setCurrentIndex(row.cmb_target.findData("h"))
    qtbot.wait(10)
    assert row.edit_val.x() == x_expr_0
    row.cmb_target.setCurrentIndex(row.cmb_target.findData("e"))
    qtbot.wait(10)
    assert row.edit_val.x() == x_expr_0
    row.cmb_action.setCurrentIndex(row.cmb_action.findData(ACTION_ROTATE_TO))
    qtbot.wait(10)
    assert row.cmb_target.x() == x_tgt_0


def test_dialogs_do_not_jump_or_shift_on_tabs_toggles_and_scrollbars(qtbot):
    """Kiểm tra chống dịch chuyển cửa sổ & nút trên các hộp thoại phổ biến (Clock, ProjectOptions, Text, MouseMeasure, Polygon)."""
    from PyQt6.QtCore import Qt
    from gui.dlg.ort_sheet import OrtSheet
    from gui.dlg.project_options_dialog import ProjectOptionsDialog
    from gui.dlg.text_sheet import TextSheet
    from gui.widget.clock_widget import ClockWidget
    from gui.widget.mouse_measure_widget import MouseMeasureWidget
    from gui.widget.polygon_widget import PolygonWidget
    from gui.widget.rect_widget import RectWidget
    from gui.widget.text_widget import TextWidget
    from model.document import Document
    from util.resource_manager import load_all_stylesheets

    css = load_all_stylesheets()
    doc = Document()
    panel = WidgetPanel()
    panel.document = doc
    panel.addItem(RectWidget("very_long_widget_name_on_canvas_1"))

    # 1. ClockWidget: chuyển tab Geometry + bấm Advanced không đẩy cửa sổ hay dịch -10px vì scrollbar
    cw = ClockWidget("clock1")
    panel.addItem(cw)
    dlg_c = cw.create_property_dialog()
    dlg_c.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg_c.setStyleSheet(css)
    qtbot.addWidget(dlg_c)
    dlg_c.show()
    qtbot.wait(40)
    p0, s0 = dlg_c.pos(), dlg_c.size()
    ort_c = next(s for s in dlg_c.sheets if isinstance(s, OrtSheet))
    dlg_c.tab_widget.setCurrentIndex(dlg_c.sheets.index(ort_c))
    qtbot.wait(30)
    assert dlg_c.pos() == p0 and dlg_c.size() == s0
    if ort_c.btn_advanced is not None and ort_c.btn_advanced.isVisible():
        w_x0 = ort_c.edit_x.width()
        ort_c.btn_advanced.click()
        qtbot.wait(25)
        assert dlg_c.size() == s0
        assert ort_c.edit_x.width() == w_x0

    # 2. ProjectOptionsDialog: chuyển tab Calculation giữ nguyên kích thước & vị trí
    dlg_p = ProjectOptionsDialog(doc.settings)
    dlg_p.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg_p.setStyleSheet(css)
    qtbot.addWidget(dlg_p)
    dlg_p.show()
    qtbot.wait(40)
    pp0, sp0 = dlg_p.pos(), dlg_p.size()
    for i in range(dlg_p.tab_widget.count()):
        dlg_p.tab_widget.setCurrentIndex(i)
        qtbot.wait(20)
        assert dlg_p.pos() == pp0 and dlg_p.size() == sp0

    # 3. TextWidget: bật/tắt Script mode không làm chính checkbox nhảy vị trí
    tw = TextWidget("txt1")
    panel.addItem(tw)
    dlg_t = tw.create_property_dialog()
    dlg_t.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg_t.setStyleSheet(css)
    qtbot.addWidget(dlg_t)
    dlg_t.show()
    qtbot.wait(30)
    ts = next(s for s in dlg_t.sheets if isinstance(s, TextSheet))
    y_cb0 = ts.chk_script.mapTo(dlg_t, ts.chk_script.rect().topLeft()).y()
    ts.chk_script.setChecked(not ts.chk_script.isChecked())
    qtbot.wait(20)
    assert ts.chk_script.mapTo(dlg_t, ts.chk_script.rect().topLeft()).y() == y_cb0

    # 4. MouseMeasureWidget: bấm Advanced không kéo nút Advanced nhảy ngược lên trên
    mm = MouseMeasureWidget("mm1")
    panel.addItem(mm)
    dlg_m = mm.create_property_dialog()
    dlg_m.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg_m.setStyleSheet(css)
    qtbot.addWidget(dlg_m)
    dlg_m.show()
    qtbot.wait(30)
    ort_m = next(s for s in dlg_m.sheets if isinstance(s, OrtSheet))
    dlg_m.tab_widget.setCurrentIndex(dlg_m.sheets.index(ort_m))
    qtbot.wait(25)
    y_adv0 = ort_m.btn_advanced.mapTo(dlg_m, ort_m.btn_advanced.rect().topLeft()).y()
    ort_m.btn_advanced.click()
    qtbot.wait(20)
    assert ort_m.btn_advanced.mapTo(dlg_m, ort_m.btn_advanced.rect().topLeft()).y() == y_adv0

    # 5. PolygonWidget: bấm Points (P1..PN) không làm co hẹp bảng điểm
    poly = PolygonWidget("poly1")
    panel.addItem(poly)
    dlg_poly = poly.create_property_dialog()
    dlg_poly.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg_poly.setStyleSheet(css)
    qtbot.addWidget(dlg_poly)
    dlg_poly.show()
    qtbot.wait(30)
    ort_poly = next(s for s in dlg_poly.sheets if isinstance(s, OrtSheet))
    w_pts0 = ort_poly.polygon_points_sheet.width()
    ort_poly.btn_source_points.click()
    qtbot.wait(20)
    assert ort_poly.polygon_points_sheet.width() == w_pts0


def test_status_label_smart_details_button_and_popover(qtbot):
    """Nhãn lỗi 1 dòng thông minh:
    - Lỗi ngắn vừa 1 dòng -> KHÔNG hiện nút Details, hiện đủ toàn bộ chữ.
    - Lỗi dài vượt bề rộng ô -> tự cắt '…' + hiện nút Details; bấm vào mở popover
      non-modal hiển thị đủ nội dung (copy được) với 0px dịch chuyển bố cục.
    - Khi sửa về hợp lệ -> tự đóng popover và ẩn nút Details.
    """
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QLabel
    from gui.dlg.ort_sheet import OrtSheet
    from gui.dlg.pm_function_dialog import PMFunctionDialog
    from gui.input.status_feedback import _StatusFeedbackLabel
    from gui.widget.pm_function_widget import PMFunctionWidget
    from gui.widget.rect_widget import RectWidget
    from util.resource_manager import load_all_stylesheets

    panel = WidgetPanel()
    rect = RectWidget("rect1")
    rect.setPos(430, 334)
    panel.addItem(rect)

    css = load_all_stylesheets()
    dlg = rect.create_property_dialog()
    dlg.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg.setStyleSheet(css)
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(60)

    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.btn_source_location.click()
    qtbot.wait(40)

    def _rect_of(w):
        tl = w.mapTo(dlg, w.rect().topLeft())
        return (tl.x(), tl.y(), w.width(), w.height())

    lbl_x = next(
        lbl for lbl in dlg.findChildren(QLabel)
        if lbl.objectName() == "formulaStatusLabel" and getattr(lbl, "_field", None) is ort.edit_x
    )
    assert isinstance(lbl_x, _StatusFeedbackLabel)
    assert lbl_x.testAttribute(Qt.WidgetAttribute.WA_WState_Polished)
    assert lbl_x.sizePolicy().retainSizeWhenHidden() is True
    lbl_h_0 = lbl_x.height()
    lbl_weight_0 = lbl_x.font().weight()

    base = {
        "dlg": (dlg.width(), dlg.height()),
        "x": _rect_of(ort.edit_x),
        "y": _rect_of(ort.edit_y),
        "anchor": _rect_of(ort._anchor_box),
    }

    # 1. Lỗi ngắn ("sin(" -> "Missing 1 closing parenthesis ')'") vừa khít 1 dòng -> KHÔNG hiện Details
    ort.edit_x.setText("sin(")
    ort.edit_x.editingFinished.emit()
    qtbot.wait(25)
    assert lbl_x.isVisible() is True
    assert lbl_x.height() == lbl_h_0
    assert lbl_x.font().weight() == lbl_weight_0
    assert lbl_x.is_truncated() is False
    assert lbl_x._btn_details.isVisible() is False
    assert "…" not in lbl_x.text()
    assert {
        "dlg": (dlg.width(), dlg.height()),
        "x": _rect_of(ort.edit_x),
        "y": _rect_of(ort.edit_y),
        "anchor": _rect_of(ort._anchor_box),
    } == base

    # 2. Cảnh báo rất dài (<rect1>.unknown_prop_xyz) -> tự cắt '…' + hiện nút Details
    ort.edit_x.setText("<rect1>.unknown_prop_xyz")
    ort.edit_x.editingFinished.emit()
    qtbot.wait(25)
    assert lbl_x.isVisible() is True
    assert lbl_x.is_truncated() is True
    assert lbl_x._btn_details.isVisible() is True
    assert lbl_x.text().endswith(("…", "..."))
    assert len(lbl_x.text()) < len(lbl_x.full_status_text())
    assert {
        "dlg": (dlg.width(), dlg.height()),
        "x": _rect_of(ort.edit_x),
        "y": _rect_of(ort.edit_y),
        "anchor": _rect_of(ort._anchor_box),
    } == base

    # Bấm Details -> mở popover không chặn, hiện đủ nội dung và cho copy chữ
    lbl_x._btn_details.click()
    qtbot.wait(25)
    pop = lbl_x._popover
    assert pop is not None and pop.isVisible() is True
    assert pop._card.property("status") == "warning"
    assert "X" in pop.header_label.text()
    assert "unknown_prop_xyz" in pop.status_text()
    assert "width/height" in pop.status_text()
    assert pop.status_text() == lbl_x.full_status_text().lstrip("⚠ ").strip()
    assert bool(pop.body_label.textInteractionFlags() & Qt.TextInteractionFlag.TextSelectableByMouse)
    assert {
        "dlg": (dlg.width(), dlg.height()),
        "x": _rect_of(ort.edit_x),
        "y": _rect_of(ort.edit_y),
        "anchor": _rect_of(ort._anchor_box),
    } == base

    # 3. Sửa về hợp lệ -> popover tự đóng, nút Details ẩn, bố cục giữ nguyên 0px
    ort.edit_x.setText("430")
    ort.edit_x.editingFinished.emit()
    qtbot.wait(25)
    assert pop.isVisible() is False
    assert lbl_x.isVisible() is False
    assert lbl_x._btn_details.isVisible() is False
    assert {
        "dlg": (dlg.width(), dlg.height()),
        "x": _rect_of(ort.edit_x),
        "y": _rect_of(ort.edit_y),
        "anchor": _rect_of(ort._anchor_box),
    } == base

    # 4. PMFunctionDialog cũng dùng chung cơ chế _StatusFeedbackLabel + popover
    fn_w = PMFunctionWidget("f1")
    dlg_fn = PMFunctionDialog(fn_w)
    dlg_fn.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg_fn.setStyleSheet(css)
    qtbot.addWidget(dlg_fn)
    dlg_fn.show()
    qtbot.wait(40)
    assert isinstance(dlg_fn.lbl_formula_status, _StatusFeedbackLabel)
    dlg_fn.edit_formula.setText("unconnected_long_variable_name_alpha + unconnected_long_variable_name_beta")
    dlg_fn.edit_formula.editingFinished.emit()
    qtbot.wait(25)
    assert dlg_fn.lbl_formula_status.isVisible() is True
    if dlg_fn.lbl_formula_status.is_truncated():
        assert dlg_fn.lbl_formula_status._btn_details.isVisible() is True
        dlg_fn.lbl_formula_status._btn_details.click()
        qtbot.wait(20)
        assert dlg_fn.lbl_formula_status._popover.isVisible() is True
        assert "unconnected_long_variable_name_alpha" in dlg_fn.lbl_formula_status._popover.status_text()
        dlg_fn.lbl_formula_status.close_details()


def test_measle_setup_dialog_oscilloscope_not_squashed(qtbot):
    """Measle Setup: Oscilloscope luôn >= 190px (không bị ép đè chữ Value/vạch Y),
    nút Connect bị tắt mặc định ở chế độ Synthetic và kéo nhỏ cửa sổ không ép nát đồ thị.
    """
    from PyQt6.QtCore import Qt
    from gui.dlg.measle_setup_dialog import MeasleSetupDialog
    from measle.measle_manager import BACKEND_LABPRO
    from util.resource_manager import load_all_stylesheets

    dlg = MeasleSetupDialog()
    dlg.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg.setStyleSheet(load_all_stylesheets())
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(50)

    assert dlg.oscilloscope.height() >= 190
    assert dlg.btn_connect.isEnabled() is False
    assert dlg.btn_connect.isDefault() is False

    # Kéo ngắn cửa sổ xuống -> thanh cuộn gánh thay vì ép bẹp Oscilloscope
    dlg.resize(580, 480)
    qtbot.wait(30)
    assert dlg.oscilloscope.height() >= 190

    # Đổi sang LabPro -> bật Port / Baud / Connect
    idx_lp = dlg.combo_backend.findData(BACKEND_LABPRO)
    assert idx_lp >= 0
    dlg.combo_backend.setCurrentIndex(idx_lp)
    qtbot.wait(20)
    assert dlg.btn_connect.isEnabled() is True
    assert dlg.edit_port.isEnabled() is True
    assert dlg.oscilloscope.height() >= 190
    dlg.close()




