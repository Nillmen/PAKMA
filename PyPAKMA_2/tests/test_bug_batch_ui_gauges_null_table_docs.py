# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy cho loạt sửa lỗi bug.txt (#1, #2, #4, #6, #7, #8, #9)."""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from PyQt6.QtCore import QPointF, Qt, QTimer
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import QApplication, QDialog, QScrollArea

from gui.dlg.axis_var_selector import AxisVarSelector
from gui.dlg.data_table_dialog import ModelDataTableDialog
from gui.dlg.digit_gauge_dialog_sheet import DigitGaugeDialogSheet
from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.simple_arrow_sheet import SimpleArrowSheet
from gui.input.formula_line_edit import FormulaLineEdit
from gui.pm_view import PMView
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.digit_gauge import DigitGaugeWidget
from gui.widget.gauges.linear_gauge_widget import LinearGaugeWidget
from gui.widget.gauges.thermometer import ThermometerWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.resize_handle import FOUR_CORNER_HANDLES, HandlePosition
from gui.widget.scale_widget import ScaleWidget
from gui.widget.text_widget import TextWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.widget_panel import WidgetPanel
from model.data_table import (
    ModelDataTable,
    load_model_data_table,
    load_table_file,
    parse_csv_text,
    save_model_data_table,
)
from model.document import Document
from model.document_reader import DocumentReader
from model.document_writer import DocumentWriter
from model.help_loader import DocumentManager
from model.widget_model import WidgetModel
from pme.execution_mode import (
    RUN_MODE_ODE,
    has_active_data_table,
    is_script_driven,
    resolve_run_mode,
)
from pme.pme_engine import PMEEngine
from pme.solvers.table_solver import TableSolver
from util.constants import (
    ARROW_DESIGN_ANGLE,
    ARROW_DESIGN_HEUER,
    ATTR_DESIGN_FOOT,
    ATTR_DESIGN_HEAD,
    ATTR_DIGIT_PREFIX,
    ATTR_DIGIT_SHOW_PREFIX,
    ATTR_FORMULA,
)
from util.point_binding import NULL_MODE_ABSOLUTE, NULL_MODE_NONE

ROOT = Path(__file__).resolve().parent.parent


def _paint_smoke(widget, w: float, h: float):
    widget.width, widget.height = w, h
    r = widget.rect()
    img = QImage(max(4, int(r.width()) + 40), max(4, int(r.height()) + 40), QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.translate(-r.left() + 20, -r.top() + 20)
    widget.paint(p, None)
    p.end()


# ============================================================================
# #9: Absolute AxisVarSelector stacking & zero horizontal overflow
# ============================================================================
@pytest.mark.parametrize("widget_cls", [RectWidget, ArrowWidget, TextWidget])
def test_bug9_axis_var_selector_stacked_no_overflow(qtbot, widget_cls):
    panel = WidgetPanel()
    ball = OvalWidget("Ball1")
    target = widget_cls("Target1")
    panel.addItem(ball)
    panel.addItem(target)

    pd = target.create_property_dialog()
    pd.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    qtbot.addWidget(pd)
    pd.show()
    qtbot.wait(60)
    QApplication.processEvents()

    ort_idx = next(i for i, s in enumerate(pd.sheets) if isinstance(s, OrtSheet))
    pd.tab_widget.setCurrentIndex(ort_idx)
    qtbot.wait(60)
    QApplication.processEvents()

    ort = pd.sheets[ort_idx]
    ps = ort.point_sheets["P1"]
    scroll = pd.tab_widget.widget(ort_idx)
    assert isinstance(scroll, QScrollArea)

    w_before = pd.width()
    sel = ps.combo_abs_var_x
    assert isinstance(sel, AxisVarSelector)
    assert sel.prop_combo.isHidden()

    # Chọn đối tượng Animation ở chế độ Absolute -> prop_combo hiện dưới source_combo
    assert sel.select_object("Ball1", "bottomrightx")
    qtbot.wait(60)
    QApplication.processEvents()

    assert not sel.prop_combo.isHidden()
    assert pd.width() == w_before, "Chọn đối tượng không được làm nhảy bề rộng PropertyDialog"
    assert ort.width() <= scroll.viewport().width() + 1, (
        f"OrtSheet tràn ngang: ort={ort.width()} > vp={scroll.viewport().width()}"
    )
    assert sel.prop_combo.y() > sel.source_combo.y(), "prop_combo phải xếp dọc dưới source_combo"
    assert sel.prop_combo.width() >= 116
    assert sel.prop_combo.view().minimumWidth() >= (
        sel.prop_combo.view().fontMetrics().horizontalAdvance("bottomrightx") + 40
    )

    # Kiểm tra cả chế độ Relative cũng không tràn ngang
    if "relative" in ps._mode_buttons:
        ps._mode_buttons["relative"].click()
        qtbot.wait(40)
        QApplication.processEvents()
        assert ps.combo_ref_var_x.select_object("Ball1")
        qtbot.wait(40)
        QApplication.processEvents()
        assert ort.width() <= scroll.viewport().width() + 1


# ============================================================================
# #6: VectorWidget / SimpleArrowSheet removes Heuer with legacy fallback
# ============================================================================
def test_bug6_heuer_removed_and_legacy_maps_to_angle(qtbot):
    vec = VectorWidget("v1")
    sheet = SimpleArrowSheet()
    qtbot.addWidget(sheet)

    head_vals = [sheet.combo_head.itemData(i) for i in range(sheet.combo_head.count())]
    foot_vals = [sheet.combo_foot.itemData(i) for i in range(sheet.combo_foot.count())]
    assert len(head_vals) == 7
    assert len(foot_vals) == 7
    assert ARROW_DESIGN_HEUER not in head_vals
    assert ARROW_DESIGN_HEUER not in foot_vals

    # Tương thích ngược file .pap cũ có giá trị 7 (Heuer)
    vec.model.put(ATTR_DESIGN_HEAD, ARROW_DESIGN_HEUER)
    vec.model.put(ATTR_DESIGN_FOOT, ARROW_DESIGN_HEUER)
    vec.update_from_model()
    assert vec.head_design == ARROW_DESIGN_ANGLE
    assert vec.foot_design == ARROW_DESIGN_ANGLE
    _paint_smoke(vec, 120, 40)

    sheet.load_properties(vec.model)
    assert sheet.combo_head.currentData() == ARROW_DESIGN_ANGLE
    assert sheet.combo_foot.currentData() == ARROW_DESIGN_ANGLE

    for lang in ("vi", "en", "de"):
        data = json.loads((ROOT / f"resources/i18n/{lang}.json").read_text(encoding="utf-8"))
        assert "head_heuer" not in data["sheets"]


# ============================================================================
# #2: DigitGauge optional customizable prefix + round-trip
# ============================================================================
def test_bug2_digit_gauge_prefix_and_roundtrip(qtbot, tmp_path):
    dg = DigitGaugeWidget("dig1")
    pd = dg.create_property_dialog()
    qtbot.addWidget(pd)
    sheet = next(s for s in pd.sheets if isinstance(s, DigitGaugeDialogSheet))

    # Mặc định tắt và không ghi key thừa nếu không đổi
    assert not sheet.chk_show_prefix.isChecked()
    assert not sheet.edit_prefix.isEnabled()
    sheet.save_properties(dg.model)
    assert ATTR_DIGIT_SHOW_PREFIX not in dg.model.data

    # Nhập biến v -> bật tiền tố -> tự gợi ý "v = " và giữ khoảng trắng cuối
    sheet.edit_val.setText("v")
    sheet.chk_show_prefix.setChecked(True)
    assert sheet.edit_prefix.isEnabled()
    assert sheet.edit_prefix.text() == "v = "
    sheet.edit_prefix.setText("x = ")
    sheet.save_properties(dg.model)

    assert dg.show_prefix is True
    assert dg.prefix == "x = "
    assert dg.model.get_bool(ATTR_DIGIT_SHOW_PREFIX, False) is True
    assert dg.model.get_string(ATTR_DIGIT_PREFIX, "") == "x = "
    dg.value = 12345.67
    _paint_smoke(dg, 110, 48)

    # Round-trip qua DocumentWriter / DocumentReader
    doc = Document()
    anim_dict = dict(dg.model.data)
    anim_dict["name"] = "dig1"
    anim_dict["__PID__"] = "GR"
    anim_dict["__NAME__"] = "dig1"
    anim_dict["__CLASS__"] = "de.uniwuerzburg.physik.pakma.gui.widget.gauges.DigitGaugeWidget"
    doc.animation_elements.append(anim_dict)
    out = tmp_path / "digit_prefix.pap"
    assert DocumentWriter.write_to_file(doc, str(out)) is True
    doc2 = DocumentReader.read_from_file(str(out))
    assert doc2 is not None and len(doc2.animation_elements) == 1, f"Loaded: {doc2.animation_elements!r}, meta: {doc2.metadata_items!r}"
    el2 = doc2.animation_elements[0]
    assert int(el2.get(ATTR_DIGIT_SHOW_PREFIX, 0)) == 1
    assert el2.get(ATTR_DIGIT_PREFIX, "") == "x = "


# ============================================================================
# #1: Gauge scaling, corner handles, aspect bounds, ScaleWidget baseline
# ============================================================================
def test_bug1_gauge_resize_bounds_and_paint(qtbot):
    panel = WidgetPanel()
    ag = AnalogGaugeWidget("ag1")
    th = ThermometerWidget("th1")
    dg = DigitGaugeWidget("dg1")
    lg = LinearGaugeWidget("lg1")
    sc = ScaleWidget("sc1")
    co = CoordinateWidget("co1")
    for w in (ag, th, dg, lg, sc, co):
        panel.addItem(w)

    assert ag.resize_handle_positions == FOUR_CORNER_HANDLES
    assert th.resize_handle_positions == FOUR_CORNER_HANDLES

    # Kéo góc thu nhỏ cực đoan không vượt dưới sàn min_resize_width/height
    for w in (ag, th):
        s0 = QPointF(w.scenePos())
        w.start_resizing(HandlePosition.BOTTOM_RIGHT, s0)
        w.continue_resizing(HandlePosition.BOTTOM_RIGHT, s0 + QPointF(-500.0, -500.0))
        assert w.rect().width() >= w.min_resize_width - 0.5
        assert w.rect().height() >= w.min_resize_height - 0.5

    # DigitGauge & LinearGauge kẹp tỉ lệ khi kéo cạnh giữa quá hẹp/quá dẹp
    s0 = QPointF(dg.scenePos())
    dg.start_resizing(HandlePosition.BOTTOM, s0)
    dg.continue_resizing(HandlePosition.BOTTOM, s0 + QPointF(0.0, 500.0))
    assert (dg.rect().width() / dg.rect().height()) >= dg.min_aspect_ratio - 0.05

    s1 = QPointF(lg.scenePos())
    lg.start_resizing(HandlePosition.RIGHT, s1)
    lg.continue_resizing(HandlePosition.RIGHT, s1 + QPointF(5000.0, 0.0))
    assert (lg.rect().width() / lg.rect().height()) <= lg.max_aspect_ratio + 0.05

    # ScaleWidget neo đường vạch sát đáy (ngang) / sát trái (đứng), không thừa 50%
    p0, p1 = sc._geometry()
    assert p0.y() > sc.rect().center().y() + 10.0
    sc.model.put("scalevertical", 1)
    pv0, pv1 = sc._geometry()
    assert pv0.x() < sc.rect().center().x() - 10.0

    # Vẽ smoke ở nhiều kích thước/tỉ lệ
    for w in (ag, th, dg, lg, sc, co):
        for sz in ((48, 30), (120, 90), (300, 80), (80, 300), (360, 300)):
            _paint_smoke(w, *sz)


def test_scale_widget_depth_clamp_caption_pointer_and_orientation_swap(qtbot):
    """ScaleWidget kẹp bề dày tối đa khi resize, neo nhãn/kim chỉ theo thân vạch chia và hoán đổi trục ngang/dọc."""
    from gui.dlg.scale_sheet import ScaleSheet
    from util.constants import ATTR_SCALE_UNIT, ATTR_SCALE_VERTICAL

    panel = WidgetPanel()
    sc = ScaleWidget("sc_clamp")
    sc.setPos(300.0, 200.0)
    panel.addItem(sc)

    # 1. Thang ngang: kéo cạnh trên / góc dưới-phải không thể tạo khoảng trống cao > max_depth_horizontal,
    #    đồng thời vẫn kéo dài ngang tự do và giữ nguyên cạnh neo đối diện.
    bottom_before = sc.scenePos().y() + sc.rect().bottom()
    s_top = sc.mapToScene(QPointF(0.0, sc.rect().top()))
    sc.start_resizing(HandlePosition.TOP, s_top)
    sc.continue_resizing(HandlePosition.TOP, s_top + QPointF(0.0, -400.0))
    sc.end_resizing()
    assert sc.rect().height() == pytest.approx(sc.max_depth_horizontal, abs=0.5)
    assert (sc.scenePos().y() + sc.rect().bottom()) == pytest.approx(bottom_before, abs=0.5)

    top_before = sc.scenePos().y() + sc.rect().top()
    left_before = sc.scenePos().x() + sc.rect().left()
    s_br = sc.mapToScene(sc.rect().bottomRight())
    sc.start_resizing(HandlePosition.BOTTOM_RIGHT, s_br)
    sc.continue_resizing(HandlePosition.BOTTOM_RIGHT, s_br + QPointF(300.0, 350.0))
    sc.end_resizing()
    assert sc.rect().width() >= 450.0
    assert sc.rect().height() == pytest.approx(sc.max_depth_horizontal, abs=0.5)
    assert (sc.scenePos().y() + sc.rect().top()) == pytest.approx(top_before, abs=0.5)
    assert (sc.scenePos().x() + sc.rect().left()) == pytest.approx(left_before, abs=0.5)

    # 2. Chuyển ngang -> dọc qua ScaleSheet: hoán đổi rộng/cao quanh tâm và kẹp bề dày dọc <= max_depth_vertical.
    center_before = QPointF(sc.scenePos())
    pd = sc.create_property_dialog()
    pd.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    qtbot.addWidget(pd)
    sheet = next(s for s in pd.sheets if isinstance(s, ScaleSheet))
    sheet.rad_y.setChecked(True)
    pd.save_properties()
    sc.update_from_model()
    assert sc.is_vertical() is True
    assert sc.rect().width() <= sc.max_depth_vertical + 0.5
    assert sc.rect().height() >= 450.0
    assert sc.scenePos().x() == pytest.approx(center_before.x(), abs=1.0)
    assert sc.scenePos().y() == pytest.approx(center_before.y(), abs=1.0)

    # 3. Thang dọc: kéo cạnh phải quá xa kẹp width <= max_depth_vertical, chiều cao vẫn tự do.
    left_v_before = sc.scenePos().x() + sc.rect().left()
    s_br_v = sc.mapToScene(sc.rect().bottomRight())
    sc.start_resizing(HandlePosition.BOTTOM_RIGHT, s_br_v)
    sc.continue_resizing(HandlePosition.BOTTOM_RIGHT, s_br_v + QPointF(500.0, 120.0))
    sc.end_resizing()
    assert sc.rect().width() == pytest.approx(sc.max_depth_vertical, abs=0.5)
    assert sc.rect().height() >= 550.0
    assert (sc.scenePos().x() + sc.rect().left()) == pytest.approx(left_v_before, abs=0.5)

    # 4. Ngay cả khi file .pap cũ đặt khung rất cao (320 x 260), kim chỉ & nhãn đơn vị vẫn bám sát vạch chia.
    sc_legacy = ScaleWidget("sc_legacy", width=320.0, height=260.0)
    sc_legacy.model.put(ATTR_SCALE_VERTICAL, 0)
    sc_legacy.model.put(ATTR_SCALE_UNIT, "m/s")
    sc_legacy.set_value(5.0)
    p0, p1 = sc_legacy._geometry()
    r = sc_legacy.rect()
    major_len = 28.0
    label_box = 22.0
    ptr_a, ptr_b = sc_legacy._pointer_segment(p0, p1, r, major_len, False, 0.5)
    assert abs(ptr_b.y() - ptr_a.y()) <= major_len + 10.0
    assert ptr_a.y() > r.top() + 100.0  # không kéo dài từ tận đỉnh r.top()

    cap_box = sc_legacy._caption_rect(r, p0, major_len, label_box, False, True)
    content_top = p0.y() - major_len - label_box - 2.0
    assert abs(cap_box.bottom() - content_top) <= 4.0  # bám sát ngay trên hàng số chia

    # 5. shape() chỉ bắt click sát khung thước, không chiếm lề boundingRect phía trên.
    assert sc_legacy.shape().contains(QPointF(0.0, 0.0)) is True
    assert sc_legacy.shape().contains(QPointF(0.0, r.top() - 25.0)) is False
    _paint_smoke(sc_legacy, 320.0, 260.0)


# ============================================================================
# #8: Null point workspace picker + @o / @v static numeric extraction
# ============================================================================
def test_bug8_null_point_at_extraction_and_modal_picker(qtbot):
    doc = Document()
    wm_y0 = WidgetModel("y0", "PMConstantWidget")
    wm_y0.put("__NAME__", "y0")
    wm_y0.put("__PID__", "PM")
    wm_y0.put(ATTR_FORMULA, "125.5")
    wm_y0.put("animationvisible", 0)  # Chưa export vẫn trích xuất được ở Null point!
    doc.model.widgets["y0"] = wm_y0

    panel = WidgetPanel()
    panel.doc = doc
    panel.document = doc
    ref = RectWidget("RefBox")
    ref.setPos(210.0, -80.0)  # scene y=-80 -> user Y-up = +80
    ball = OvalWidget("Ball")
    ball.doc = doc
    ball.model.doc = doc
    ball.setPos(50.0, 40.0)
    panel.addItem(ref)
    panel.addItem(ball)

    pd = ball.create_property_dialog()
    pd.doc = doc
    pd.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    qtbot.addWidget(pd)
    ort = next(s for s in pd.sheets if isinstance(s, OrtSheet))
    ps = ort.point_sheets["P1"]
    ps.bind_formula_contexts()

    assert isinstance(ps.edit_null_x, FormulaLineEdit)
    assert isinstance(ps.edit_null_y, FormulaLineEdit)
    assert ps.btn_pick_null.isHidden()

    idx_abs = ps.combo_null_mode.findData(NULL_MODE_ABSOLUTE)
    ps.combo_null_mode.setCurrentIndex(idx_abs)
    assert not ps.btn_pick_null.isHidden()

    # @o -> chèn thẳng giá trị tĩnh (cả vật khác lẫn chính mình)
    ps.edit_null_x.setText("<RefBox>.")
    ps.edit_null_x.setCursorPosition(len(ps.edit_null_x.text()))
    ps.edit_null_x._on_completer_selected("centerx", False)
    assert float(ps.edit_null_x.text()) == pytest.approx(210.0)

    ps.edit_null_y.setText("<RefBox>.")
    ps.edit_null_y.setCursorPosition(len(ps.edit_null_y.text()))
    ps.edit_null_y._on_completer_selected("centery", False)
    assert float(ps.edit_null_y.text()) == pytest.approx(80.0)

    # @v -> chèn thẳng giá trị tĩnh của biến Model (kể cả chưa export)
    ps.edit_null_y.setText("@v")
    ps.edit_null_y.setCursorPosition(2)
    ps.edit_null_y._on_completer_selected("y0", False)
    assert float(ps.edit_null_y.text()) == pytest.approx(125.5)

    # Biểu thức số học xác định vẫn đọc đúng qua _null_from_ui()
    ps.edit_null_x.setText("100 + 25")
    mode, nx, ny_scene, _, _ = ps._null_from_ui()
    assert mode == NULL_MODE_ABSOLUTE
    assert nx == pytest.approx(125.0)
    assert ny_scene == pytest.approx(-125.5)

    # Chọn điểm trực tiếp trên canvas khi đang ở trong pd.exec() (modal)
    observed = []

    def _trigger_pick():
        ps.btn_pick_null.click()
        QTimer.singleShot(40, _deliver_click)

    def _deliver_click():
        observed.append(("modal_during_pick", QApplication.activeModalWidget()))
        assert panel._pick_request is not None
        _mode, cb = panel._pick_request
        panel.cancel_canvas_pick(notify=False)
        cb((142.5, -37.25))
        QTimer.singleShot(40, _finish_accept)

    def _finish_accept():
        observed.append(("x", ps.edit_null_x.text()))
        observed.append(("y", ps.edit_null_y.text()))
        pd.accept()

    QTimer.singleShot(40, _trigger_pick)
    rc = pd.exec()
    assert rc == QDialog.DialogCode.Accepted
    assert ("modal_during_pick", None) in observed
    assert ("x", "142.5") in observed
    assert ("y", "-37.25") in observed


def test_canvas_pick_banner_empty_click_cancel_escape_and_context_menu(qtbot):
    """Banner gợi ý nổi top-center, click nền trống, nút Hủy, Esc khi mất focus và chặn contextMenu sau chuột phải."""
    from PyQt6.QtCore import QPoint
    from PyQt6.QtGui import QContextMenuEvent
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QLineEdit, QVBoxLayout, QWidget
    from gui.widget.widget_view import WidgetView

    host = QWidget()
    lay = QVBoxLayout(host)
    other_input = QLineEdit(host)
    panel = WidgetPanel()
    panel.component_menu_enabled = True
    view = WidgetView(panel)
    view.resize(720, 480)
    lay.addWidget(other_input)
    lay.addWidget(view)
    host.resize(760, 560)
    qtbot.addWidget(host)
    host.show()
    qtbot.wait(30)

    # 1. Mở chế độ pick -> hiện banner top-center kèm nút Hủy; click chuột trái vào nền trống lấy đúng tọa độ (không pan)
    picked = []
    panel.request_canvas_pick("point", lambda res: picked.append(res))
    assert view.pick_banner is not None and not view.pick_banner.isHidden()
    assert view.pick_banner._lbl.text().strip() != ""
    assert view.pick_banner._btn_cancel.text().strip() != ""
    assert panel._pick_escape_filter is not None
    # Banner căn gần giữa theo chiều ngang viewport
    vp_cx = view.viewport().geometry().center().x()
    assert abs(view.pick_banner.geometry().center().x() - vp_cx) <= 2

    click_pt = QPoint(240, 220)
    expected_scene = view.mapToScene(click_pt)
    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=click_pt)
    assert len(picked) == 1 and isinstance(picked[0], tuple)
    assert picked[0][0] == pytest.approx(round(expected_scene.x(), 2), abs=0.05)
    assert picked[0][1] == pytest.approx(round(-expected_scene.y(), 2), abs=0.05)
    assert view._is_panning is False
    assert view.pick_banner.isHidden()
    assert panel._pick_escape_filter is None

    # 2. Bấm trực tiếp nút Hủy trên banner -> trả None và ẩn banner
    panel.request_canvas_pick("point", lambda res: picked.append(res))
    assert not view.pick_banner.isHidden()
    view.pick_banner._btn_cancel.click()
    assert picked[-1] is None
    assert view.pick_banner.isHidden()
    assert panel._pick_request is None
    assert panel._pick_escape_filter is None

    # 3. Nhấn Esc khi focus nằm ở widget khác ngoài WidgetView -> vẫn hủy và trả None
    panel.request_canvas_pick("point", lambda res: picked.append(res))
    other_input.setFocus()
    QTest.keyClick(other_input, Qt.Key.Key_Escape)
    assert picked[-1] is None
    assert view.pick_banner.isHidden()
    assert panel._pick_request is None
    assert panel._pick_escape_filter is None

    # 4. Chuột phải hủy pick và chặn contextMenuEvent kế tiếp; chuột phải mới sau đó không bị chặn
    menu_opened = []
    panel.build_component_menu = lambda _pos: (menu_opened.append(True), type("_M", (), {"isEmpty": lambda self: True})())[1]
    panel.request_canvas_pick("point", lambda res: picked.append(res))
    pt_rc = QPoint(200, 200)
    QTest.mouseClick(view.viewport(), Qt.MouseButton.RightButton, pos=pt_rc)
    assert picked[-1] is None
    ctx1 = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, pt_rc, view.viewport().mapToGlobal(pt_rc))
    QApplication.sendEvent(view.viewport(), ctx1)
    assert menu_opened == []

    # Cú chuột phải mới khi không còn pick -> mở menu bình thường
    QTest.mouseClick(view.viewport(), Qt.MouseButton.RightButton, pos=pt_rc)
    ctx2 = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, pt_rc, view.viewport().mapToGlobal(pt_rc))
    QApplication.sendEvent(view.viewport(), ctx2)
    assert menu_opened == [True]

    # 5. Luồng PropertyDialog modal: bấm Pick... -> banner hiện -> bấm Hủy -> giữ nguyên tọa độ cũ & mở lại dialog
    doc = Document()
    panel.doc = doc
    panel.document = doc
    ball = OvalWidget("BallPickCancel")
    ball.doc = doc
    ball.model.doc = doc
    panel.addItem(ball)
    pd = ball.create_property_dialog()
    pd.doc = doc
    pd.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    qtbot.addWidget(pd)
    ort = next(s for s in pd.sheets if isinstance(s, OrtSheet))
    ps = ort.point_sheets["P1"]
    ps.combo_null_mode.setCurrentIndex(ps.combo_null_mode.findData(NULL_MODE_ABSOLUTE))
    ps.edit_null_x.setText("12")
    ps.edit_null_y.setText("34")
    saw_banner = []

    def _start():
        ps.btn_pick_null.click()
        QTimer.singleShot(40, _cancel)

    def _cancel():
        saw_banner.append(bool(view.pick_banner and not view.pick_banner.isHidden()))
        view.pick_banner._btn_cancel.click()
        QTimer.singleShot(40, _close)

    def _close():
        assert ps.edit_null_x.text() == "12"
        assert ps.edit_null_y.text() == "34"
        assert view.pick_banner.isHidden()
        pd.reject()

    QTimer.singleShot(40, _start)
    assert pd.exec() == QDialog.DialogCode.Rejected
    assert saw_banner == [True]


def test_null_point_interactive_pick_marker_drag_nudge_and_ok_confirm(qtbot):
    """Pick... của Null point hiện điểm mốc ban đầu, cho click/kéo thả/phím mũi tên tinh chỉnh rồi bấm OK mới chốt."""
    from PyQt6.QtCore import QPoint
    from PyQt6.QtTest import QTest
    from gui.widget.widget_view import WidgetView
    from gui.widget.canvas_pick_marker import CanvasPickMarkerItem
    from util.coord_convention import y_scene_to_user

    panel = WidgetPanel()
    view = WidgetView(panel)
    view.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    view.resize(700, 460)
    qtbot.addWidget(view)
    view.show()
    view.centerOn(0.0, 0.0)
    QApplication.processEvents()

    doc = Document()
    panel.doc = doc
    panel.document = doc
    ball = OvalWidget("BallInteractivePick")
    ball.doc = doc
    ball.model.doc = doc
    ball.setPos(100.0, -50.0)
    panel.addItem(ball)

    pd = ball.create_property_dialog()
    pd.doc = doc
    pd.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    qtbot.addWidget(pd)
    ort = next(s for s in pd.sheets if isinstance(s, OrtSheet))
    ps = ort.point_sheets["P1"]
    ps.combo_null_mode.setCurrentIndex(ps.combo_null_mode.findData(NULL_MODE_ABSOLUTE))
    ps.edit_null_x.setText("20")
    ps.edit_null_y.setText("30")

    # 1. Bấm Pick... (non-modal): marker xuất hiện đúng tại (20, -30) scene + đường dẫn + nút OK hiện rõ
    ps._on_pick_null_clicked()
    state = panel._pick_confirm_state
    assert state is not None
    marker = state["marker"]
    assert isinstance(marker, CanvasPickMarkerItem)
    assert marker.scene() is panel
    assert state["guide_line"] is not None and state["guide_line"].scene() is panel
    assert marker.pos().x() == pytest.approx(20.0, abs=0.5)
    assert marker.pos().y() == pytest.approx(-30.0, abs=0.5)
    assert view.pick_banner is not None and not view.pick_banner.isHidden()
    assert not view.pick_banner._btn_ok.isHidden()

    # 2. Click và kéo thả trên canvas: chỉ dời marker + cập nhật nhãn, CHƯA đóng chế độ pick
    p_start = QPoint(260, 200)
    p_drag = QPoint(340, 170)
    QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, pos=p_start)
    assert panel._pick_request is not None
    QTest.mouseMove(view.viewport(), pos=p_drag)
    QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, pos=p_drag)
    assert panel._pick_request is not None  # Chưa chốt vì chưa bấm OK
    expected_after_drag = view.mapToScene(p_drag)
    assert marker.pos().x() == pytest.approx(expected_after_drag.x(), abs=1.5)
    assert marker.pos().y() == pytest.approx(expected_after_drag.y(), abs=1.5)

    # 3. Phím mũi tên tinh chỉnh (+1px phải, Shift+Up -> -10px scene.y = +10 user.y)
    before_nudge = QPointF(marker.pos())
    QTest.keyClick(view, Qt.Key.Key_Right)
    QTest.keyClick(view, Qt.Key.Key_Up, Qt.KeyboardModifier.ShiftModifier)
    assert marker.pos().x() == pytest.approx(before_nudge.x() + 1.0, abs=0.1)
    assert marker.pos().y() == pytest.approx(before_nudge.y() - 10.0, abs=0.1)

    final_scene = QPointF(marker.pos())
    # 4. Bấm OK trên banner -> chốt tọa độ, dọn marker + guide line, điền vào Null x / Null y
    view.pick_banner._btn_ok.click()
    assert panel._pick_request is None
    assert panel._pick_confirm_state is None
    assert view.pick_banner.isHidden()
    assert marker.scene() is None
    assert float(ps.edit_null_x.text()) == pytest.approx(round(final_scene.x(), 2), abs=0.05)
    assert float(ps.edit_null_y.text()) == pytest.approx(round(y_scene_to_user(final_scene.y()), 2), abs=0.05)

    # 5. Nhấn Enter cũng xác nhận nhanh; Double-click xác nhận nhanh
    picked = []
    panel.request_canvas_pick(
        "point", lambda res: picked.append(res), confirm=True, initial_scene_pos=QPointF(55.0, -75.0)
    )
    QTest.keyClick(view, Qt.Key.Key_Return)
    assert picked[-1] == (55.0, 75.0)
    assert panel._pick_confirm_state is None

    panel.request_canvas_pick(
        "point", lambda res: picked.append(res), confirm=True, initial_scene_pos=QPointF(0.0, 0.0)
    )
    dbl_pt = QPoint(310, 190)
    expected_dbl = view.mapToScene(dbl_pt)
    QTest.mouseDClick(view.viewport(), Qt.MouseButton.LeftButton, pos=dbl_pt)
    assert picked[-1] == (round(expected_dbl.x(), 2), round(y_scene_to_user(expected_dbl.y()), 2))
    assert panel._pick_confirm_state is None


# ============================================================================
# #4: Model data table import (CSV/XLSX), TableSolver, persistence, PMView UI
# ============================================================================
def test_bug4_data_table_parse_solver_roundtrip_and_ui(qtbot, tmp_path):
    # Semicolon + dấu phẩy thập phân + BOM + đơn vị + dòng lỗi bị bỏ qua
    csv_text = "\ufefft (s);x (m);v (m/s)\n0;0,0;10,0\n0,5;5,0;10,0\n1,0;10,0;10,0\nbad;row;here\n"
    cols, rows, skipped = parse_csv_text(csv_text)
    assert cols == ["t", "x", "v"]
    assert len(rows) == 3
    assert skipped == 1
    assert rows[1] == pytest.approx([0.5, 5.0, 10.0])

    # File CSV + XLSX
    csv_path = tmp_path / "exp.csv"
    csv_path.write_text(csv_text, encoding="utf-8")
    c2, r2, s2 = load_table_file(str(csv_path))
    assert c2 == cols and len(r2) == 3 and s2 == 1

    import openpyxl
    xlsx_path = tmp_path / "exp.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["time", "pos"])
    ws.append([0.0, 1.0])
    ws.append([1.0, 3.0])
    wb.save(str(xlsx_path))
    cx, rx, _ = load_table_file(str(xlsx_path))
    assert cx == ["time", "pos"] and rx == [[0.0, 1.0], [1.0, 3.0]]

    # ModelDataTableDialog nạp từ file
    dlg = ModelDataTableDialog()
    qtbot.addWidget(dlg)
    dlg._load_from_path(str(csv_path), auto_enable=True)
    tbl = dlg.result_table()
    assert tbl is not None and tbl.is_active()
    assert tbl.time_column == "t"
    assert tbl.variable_names() == ["x", "v"]
    assert dlg.preview.rowCount() == 3

    # Lưu vào Document + thêm khối Function dẫn xuất Ek = 0.5 * v^2
    doc = Document()
    save_model_data_table(doc, tbl)
    fn_ek = WidgetModel("Ek", "PMFunctionWidget")
    fn_ek.put("__NAME__", "Ek")
    fn_ek.put("__PID__", "PM")
    fn_ek.put(ATTR_FORMULA, "0.5 * v * v")
    doc.model.widgets["Ek"] = fn_ek

    assert has_active_data_table(doc) is True
    assert is_script_driven(doc) is False
    assert resolve_run_mode(doc) == RUN_MODE_ODE

    # Round-trip .pap
    pap = tmp_path / "table_model.pap"
    assert DocumentWriter.write_to_file(doc, str(pap)) is True
    doc2 = DocumentReader.read_from_file(str(pap))
    tbl2 = load_model_data_table(doc2)
    assert tbl2 is not None and tbl2.is_active() and len(tbl2.rows) == 3

    # PMEEngine chọn TableSolver & chạy từng dòng + tính Ek
    eng = PMEEngine(doc)
    solver = eng._create_solver()
    assert isinstance(solver, TableSolver)
    assert solver.time == pytest.approx(0.0)
    assert solver.state["x"] == pytest.approx(0.0)
    assert solver.state["Ek"] == pytest.approx(50.0)

    t1, st1 = solver.step()
    assert t1 == pytest.approx(0.5) and st1["x"] == pytest.approx(5.0)
    t2, st2 = solver.step()
    assert t2 == pytest.approx(1.0) and st2["x"] == pytest.approx(10.0)
    assert solver.is_finished() is True

    # Chế độ nội suy tuyến tính theo dt = 0.25
    tbl_interp = ModelDataTable(
        enabled=True, columns=["t", "x"], time_column="t",
        rows=[[0.0, 0.0], [1.0, 10.0]], interpolate=True,
    )
    doc.settings.put("coreTimeStep", "0.25")
    s_interp = TableSolver(doc, tbl_interp)
    ti, sti = s_interp.step()
    assert ti == pytest.approx(0.25) and sti["x"] == pytest.approx(2.5)

    # Biến bảng tự lộ ra ở get_exported_variables()
    rect = RectWidget("r1")
    rect.doc = doc
    rect.model.doc = doc
    pd = rect.create_property_dialog()
    pd.doc = doc
    qtbot.addWidget(pd)
    ort = next(s for s in pd.sheets if isinstance(s, OrtSheet))
    exported = ort.get_exported_variables()
    assert "x" in exported and "v" in exported

    # PMView hiển thị banner khi bảng đang bật
    pm_view = PMView()
    qtbot.addWidget(pm_view)
    pm_view.set_document(doc)
    assert not pm_view.table_banner.isHidden()
    assert pm_view.act_import_data.isChecked()

    # Nút Import / Clear không cướp trạng thái :default của OK và không đổi font-weight gây cắt chữ
    dlg = ModelDataTableDialog()
    dlg.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    qtbot.addWidget(dlg)
    assert dlg.btn_choose.autoDefault() is False
    assert dlg.btn_clear.autoDefault() is False
    dlg_qss = (ROOT / "resources/style/dialog.qss").read_text(encoding="utf-8")
    idx_def = dlg_qss.index("QDialog QPushButton:default {")
    def_block = dlg_qss[idx_def:dlg_qss.index("}", idx_def)]
    assert "font-weight: 600" not in def_block and "font-weight: bold" not in def_block


# ============================================================================
# #7: Help documentation structural parity & search across vi/en/de
# ============================================================================
def test_bug7_help_docs_and_i18n_parity():
    docs = {
        lang: json.loads((ROOT / f"resources/i18n/doc/{lang}.json").read_text(encoding="utf-8"))
        for lang in ("vi", "en", "de")
    }
    base = docs["vi"]
    for lang in ("en", "de"):
        other = docs[lang]
        assert [c["id"] for c in base["categories"]] == [c["id"] for c in other["categories"]]
        assert list(base["topics"].keys()) == list(other["topics"].keys())
        for tid, bt in base["topics"].items():
            ot = other["topics"][tid]
            assert len(bt["sections"]) == len(ot["sections"])
            assert bt.get("widget_classes", []) == ot.get("widget_classes", [])
            assert bt.get("related_topics", []) == ot.get("related_topics", [])
            for bs, os_ in zip(bt["sections"], ot["sections"]):
                assert len(bs.get("items", [])) == len(os_.get("items", []))

    ui = {
        lang: json.loads((ROOT / f"resources/i18n/{lang}.json").read_text(encoding="utf-8"))
        for lang in ("vi", "en", "de")
    }
    for lang in ("en", "de"):
        for sec in ("dialog", "ui", "sheets", "completer", "help"):
            assert set(ui["vi"][sec].keys()) == set(ui[lang][sec].keys())

    for lang, d in docs.items():
        cat_ids = [tid for c in d["categories"] for tid in c["topics"]]
        assert set(cat_ids) == set(d["topics"].keys())

    for lang in ("vi", "en", "de"):
        dm = DocumentManager()
        dm.load(lang)
        assert len(dm._topics_by_id) == 56
        for expected_tid in (
            "dialog_live_values",
            "dialog_settings",
            "widget_coordinate",
            "widget_scale",
            "dialog_display",
            "dialog_data_table",
            "dialog_wcc_groups",
        ):
            assert dm.get_topic(expected_tid) is not None, f"Missing {expected_tid} in {lang}"
        assert dm.get_topic_for_widget("CoordinateWidget").id == "widget_coordinate"
        assert dm.get_topic_for_widget("ScaleWidget").id == "widget_scale"
        assert dm.search("coordinate")
        assert dm.search("scale")
        assert dm.search("display")
        assert dm.search("groups")
        assert dm.search("import")
        assert dm.search("@o")
        assert dm.search("video")
        assert dm.search("prefix" if lang != "de" else "präfix")


def test_widget_model_versioned_dict_cache_invalidation():
    from model.widget_model import _VersionedDict

    wm = WidgetModel("w1")
    wm.put("Foo", 1)
    assert wm.get("foo") == 1

    # |= phải làm mới cache lowercase
    wm.data |= {"Foo": 2}
    assert wm.get("foo") == 2

    # pop key không tồn tại không làm tăng version dư
    ver_before = wm.data.version
    assert wm.data.pop("missing", None) is None
    assert wm.data.version == ver_before

    # Thay bằng một _VersionedDict mới có cùng version phải không trả cache cũ
    fresh = _VersionedDict({"Foo": 99})
    fresh.version = wm.data.version
    wm.data = fresh
    assert wm.get("foo") == 99
