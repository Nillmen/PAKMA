# -*- coding: utf-8 -*-
"""Bộ kiểm thử toàn diện cho đợt nâng cấp & sửa lỗi thuộc tính Animation (0.11.4 — P1, P2, P3)."""
import math
import zipfile

import pytest
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QColor, QImage, QPainter

from conftest import FakeOwner, put_on_scene
from gui.dlg.button_group_sheet import ButtonGroupSheet
from gui.dlg.chain_vector_prop_sheet import ChainVectorPropSheet
from gui.dlg.coordinate_widget_sheet import CoordinateWidgetSheet
from gui.dlg.edit_dialog_sheet import EditDialogSheet
from gui.dlg.farb_sheet import FarbSheet
from gui.dlg.graphen_properties import GraphenProperties
from gui.dlg.image_dialog_sheet import ImageDialogSheet
from gui.dlg.mouse_measure_dialog_sheet import MouseMeasureDialogSheet
from gui.dlg.multi_image_sheet import MultiImageSheet
from gui.dlg.multi_vector_elements_sheet import MultiVectorElementsSheet
from gui.dlg.multi_vector_prop_sheet import MultiVectorPropSheet
from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.oval_arc_sheet import OvalArcSheet
from gui.dlg.pin_dialog_sheet import PinDialogSheet
from gui.dlg.plotter3d_sheet import Plotter3DSheet
from gui.dlg.resistor_chain_sheet import ResistorChainSheet
from gui.dlg.scale_sheet import ScaleSheet
from gui.dlg.scrollbar_dialog_sheet import ScrollBarDialogSheet
from gui.dlg.simple_arrow_sheet import SimpleArrowSheet
from gui.dlg.touchpad_dialog_sheet import TouchpadDialogSheet
from gui.util.color_codec import get_color
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.button_widget import ButtonWidget
from gui.widget.chain_vector_widget import ChainVectorWidget
from gui.widget.choice_widget import ChoiceWidget
from gui.widget.circle_widget import CircleWidget
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.edit_widget import EditWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.digit_gauge import DigitGaugeWidget
from gui.widget.gauges.linear_gauge_widget import LinearGaugeWidget
from gui.widget.gauges.thermometer import ThermometerWidget
from gui.widget.graphwidget.graph_curve import GraphCurve
from gui.widget.graphwidget.graph_scale import GraphScale
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.image_widget import (
    ImageWidget, MultiImageWidget, decode_embedded_image_bytes,
)
from gui.widget.line_widget import LineWidget
from gui.widget.mouse_measure_widget import MouseMeasureWidget
from gui.widget.multi_vector_widget import MultiVectorWidget
from gui.widget.option_widget import OptionWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.pin_widget import PinWidget
from gui.widget.plotter3d.plotter3d_widget import Plotter3DWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.resistor_chain_widget import ResistorChainWidget
from gui.widget.scale_widget import ScaleWidget
from gui.widget.scrollbar_widget import ScrollbarWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.text_area_widget import TextAreaWidget
from gui.widget.text_view_widget import TextViewWidget
from gui.widget.touchpad_widget import TouchpadWidget
from gui.widget.triangle_widget import TriangleWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.video_widget import VideoWidget
from util.constants import (
    ANIMATION_SHEET_CLASSES,
    ATTR_ALPHA, ATTR_ANGLE, ATTR_ARC_ANGLE, ATTR_BORDER, ATTR_BORDER_COLOR,
    ATTR_COLOR, ATTR_DASHES, ATTR_GRID, ATTR_HEAD_POS, ATTR_ICON,
    ATTR_IMAGE_DATA, ATTR_IMAGE_URL, ATTR_IS_CLOSED, ATTR_LINE_DASHES,
    ATTR_LINE_WIDTH, ATTR_ONCHANGE_SCRIPT, ATTR_SB_INC, ATTR_SB_INTVALUE,
    ATTR_SB_MAX, ATTR_SB_MIN, ATTR_SCALE_REF_POINT, ATTR_SCALE_REFERENCE,
    ATTR_SCALE_VALUE, ATTR_START_ANGLE, ATTR_TAIL_POS, ATTR_TARGET_0,
    ATTR_TARGET_1, ATTR_TARGET_VAR, ATTR_TERM_ANGLE, ATTR_TERM_COLOR_R,
    ATTR_TERM_VALUE, ATTR_TICKRATIO, ATTR_TICKSTEP, ATTR_TOP_LABEL, ATTR_VALUE,
    ATTR_VALUE_0, ATTR_VALUE_1, ATTR_XMAX, ATTR_XMIN, ATTR_YMAX, ATTR_YMIN,
    DASHES_DASH, SCALE_REF_POINT_END, SCALE_REF_POINT_START,
)


def _render_widget(widget, size=(160, 120)) -> QImage:
    w, h = size
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(w / 2.0, h / 2.0)
    widget.paint(painter, None)
    painter.end()
    return img


def _make_png_bytes(color: QColor, w: int = 8, h: int = 8) -> bytes:
    from PyQt6.QtCore import QBuffer, QIODevice
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(color)
    buf = QBuffer()
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    img.save(buf, "PNG")
    return bytes(buf.data())


# ============================================================================
# P1 TESTS
# ============================================================================

def test_p1_1_vector_no_crash_and_dashes_not_overwritten_by_farb(qtbot):
    vec = VectorWidget("vec1")
    put_on_scene(vec)
    vec.model.set_color(ATTR_BORDER_COLOR, QColor("#224466"))
    vec.update_from_model()
    _render_widget(vec)

    dlg = vec.create_property_dialog()
    qtbot.addWidget(dlg)
    sa = next(s for s in dlg.sheets if isinstance(s, SimpleArrowSheet))
    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    assert farb._supports_dashes is False
    assert farb._supports_border_width is False

    # Chọn kiểu nét đứt + độ dày + bề rộng đầu + vị trí đầu/đuôi ở Vector Properties
    sa.combo_dashes.setCurrentIndex(1)
    sa.edit_linewidth.setText("4")
    sa.edit_breadth.setText("22")
    sa.edit_tail_pos.setText("0.2")
    sa.edit_head_pos.setText("0.8")
    dlg.save_properties()

    assert vec.model.get_string(ATTR_LINE_DASHES, "") != ""
    # FusspunktSheet._save_breadth() không còn ghi đè ATTR_LINE_WIDTH ("width") bằng breadth (22)
    assert float(vec.model.get(ATTR_LINE_WIDTH)) == pytest.approx(4.0)
    assert float(vec.model.get("breadth")) == pytest.approx(22.0)
    assert float(vec.model.get(ATTR_TAIL_POS)) == pytest.approx(0.2)
    assert float(vec.model.get(ATTR_HEAD_POS)) == pytest.approx(0.8)

    # Chuyển về Solid -> xóa khoá dashes bằng model.remove(), không crash
    sa.combo_dashes.setCurrentIndex(0)
    dlg.save_properties()
    assert not vec.model.contains(ATTR_LINE_DASHES)


def test_p1_2_pin_dialog_no_ort_overwrite_ia_and_angle_formula(qtbot):
    pin = PinWidget("pin1")
    put_on_scene(pin)
    dlg = pin.create_property_dialog()
    qtbot.addWidget(dlg)

    assert not any(isinstance(s, OrtSheet) for s in dlg.sheets)
    sheet = next(s for s in dlg.sheets if isinstance(s, PinDialogSheet))
    assert sheet.edit_x in sheet.input_targets
    assert sheet.edit_y in sheet.input_targets
    assert sheet.edit_angle in sheet.input_targets

    sheet.edit_x.setText("120")
    sheet.edit_y.setText("-45")
    sheet.rb_deg.setChecked(True)
    sheet.edit_angle.setText("30*t")
    dlg.save_properties()

    assert float(pin.model.get("x")) == pytest.approx(120.0)
    assert pin.model.get_string(ATTR_TERM_ANGLE) == "(30*t)*pi/180"

    # Kiểm tra chạy mô phỏng thực sự xoay Pin (supports_angle_term = True)
    pin.apply_simulation_step(2.0, {})
    assert pin.angle_rad == pytest.approx(math.radians(60.0), abs=1e-6)


def test_p1_3_plotter3d_sheet_replaces_2d_graph_and_renders(qtbot):
    p3d = Plotter3DWidget("p3d_1")
    put_on_scene(p3d)
    dlg = p3d.create_property_dialog()
    qtbot.addWidget(dlg)

    assert isinstance(dlg.sheets[0], Plotter3DSheet)
    assert any(isinstance(s, OrtSheet) for s in dlg.sheets)
    assert any(isinstance(s, FarbSheet) for s in dlg.sheets)
    assert not any(type(s).__name__ == "GraphenPlotterSheet" for s in dlg.sheets)

    sheet = dlg.sheets[0]
    sheet.edit_zformula.setText("2*sin(x) + cos(y)")
    sheet.spin_numx.setValue(8)
    sheet.spin_numy.setValue(8)
    sheet.combo_mode.setCurrentIndex(2)  # Wireframe
    sheet.edit_aperture.setText("1500.0")
    dlg.save_properties()

    assert p3d.model.get_string("zformula") == "2*sin(x) + cos(y)"
    assert int(p3d.model.get("numx")) == 8
    assert int(p3d.model.get("drawmode")) == sheet.combo_mode.currentData()
    p3d.update_from_model()
    assert p3d.draw_mode == sheet.combo_mode.currentData()
    assert p3d.engine.aperture == pytest.approx(1500.0)
    _render_widget(p3d, (200, 160))


def test_p1_4_image_remove_hex_base64_and_multi_image_zip(qtbot, tmp_path):
    # 1. ImageWidget Hex + Base64 decoding & Remove button
    png_red = _make_png_bytes(QColor(220, 20, 20))
    png_blue = _make_png_bytes(QColor(20, 20, 220))
    import base64
    assert decode_embedded_image_bytes(png_red.hex()) == png_red
    assert decode_embedded_image_bytes(base64.b64encode(png_red).decode("ascii")) == png_red

    img_w = ImageWidget("img1")
    img_w.model.put(ATTR_IMAGE_DATA, png_red.hex())
    img_w.update_from_model()
    assert img_w._pixmap is not None and not img_w._pixmap.isNull()

    dlg = img_w.create_property_dialog()
    qtbot.addWidget(dlg)
    sheet = next(s for s in dlg.sheets if isinstance(s, ImageDialogSheet))
    sheet.btn_remove.click()
    dlg.save_properties()
    assert not img_w.model.contains(ATTR_IMAGE_DATA)
    assert not img_w.model.contains(ATTR_IMAGE_URL)
    img_w.update_from_model()
    assert img_w._pixmap is None

    # 2. MultiImageWidget đọc .zip nhiều khung hình và đổi khung theo index-script
    zp = tmp_path / "frames.zip"
    with zipfile.ZipFile(zp, "w") as zf:
        zf.writestr("frame_1.png", png_red)
        zf.writestr("frame_2.png", png_blue)

    multi = MultiImageWidget("mimg1")
    put_on_scene(multi)
    multi.model.put("ziparchive", str(zp))
    multi.model.put("index-script", "t")
    multi.update_from_model()
    assert multi.frame_count() == 2

    multi.apply_simulation_step(1.0, {})
    assert multi._frame_index == 1

    mdlg = multi.create_property_dialog()
    qtbot.addWidget(mdlg)
    msheet = next(s for s in mdlg.sheets if isinstance(s, MultiImageSheet))
    assert msheet.edit_index.text() == "t"
    msheet.edit_index.setText("0")
    mdlg.save_properties()
    assert int(multi.model.get("index")) == 0
    assert not multi.model.contains("index-script")


def test_p1_5_scrollbar_clamping_and_initial_value_target(qtbot):
    sb = ScrollbarWidget("sb1")
    sb.model.put(ATTR_SB_MIN, 0.0)
    sb.model.put(ATTR_SB_MAX, 10.0)
    sb.model.put(ATTR_SB_INC, 2.0)

    sb.set_value(99.0)
    assert sb.current_value == pytest.approx(10.0)
    assert int(sb.model.get(ATTR_SB_INTVALUE)) == 5

    sb.set_value(-5.0)
    assert sb.current_value == pytest.approx(0.0)

    dlg = sb.create_property_dialog()
    qtbot.addWidget(dlg)
    sheet = next(s for s in dlg.sheets if isinstance(s, ScrollBarDialogSheet))
    sheet.edit_value.setText("6")
    sheet.edit_target.setText("v_init")
    dlg.save_properties()
    assert float(sb.model.get(ATTR_VALUE)) == pytest.approx(6.0)
    assert sb.model.get_string(ATTR_TARGET_VAR) == "v_init"


def test_p1_6_ort_sheet_degree_formula_roundtrip_and_legacy_rad(qtbot):
    rect = RectWidget("r_ang")
    put_on_scene(rect)
    dlg = rect.create_property_dialog()
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))

    # Nhập công thức ở chế độ Độ -> lưu có *pi/180
    ort.angles.rad_deg.setChecked(True)
    ort.angles.edit_angle.setText("45*t")
    dlg.save_properties()
    assert rect.model.get_string(ATTR_TERM_ANGLE) == "(45*t)*pi/180"

    # Mở lại -> tự mở ở chế độ Độ và bóc vỏ về đúng "45*t"
    dlg2 = rect.create_property_dialog()
    qtbot.addWidget(dlg2)
    ort2 = next(s for s in dlg2.sheets if isinstance(s, OrtSheet))
    assert ort2.angles.rad_deg.isChecked()
    assert ort2.angles.edit_angle.text() == "45*t"

    # Công thức radian thuần từ file .pap cũ -> mở ở Rad và lưu nguyên vẹn
    rect.model.put(ATTR_TERM_ANGLE, "omega*t")
    dlg3 = rect.create_property_dialog()
    qtbot.addWidget(dlg3)
    ort3 = next(s for s in dlg3.sheets if isinstance(s, OrtSheet))
    assert ort3.angles.rad_rad.isChecked()
    assert ort3.angles.edit_angle.text() == "omega*t"
    dlg3.save_properties()
    assert rect.model.get_string(ATTR_TERM_ANGLE) == "omega*t"


def test_p1_7_multivector_and_chainvector_colors_runtime_and_no_pos_conflict(qtbot):
    # MultiVector: màu + *-script runtime + đồng bộ bảng Elements + Save Guard
    mv = MultiVectorWidget("mv1")
    put_on_scene(mv)
    mv.model.put("count", 2)
    mv.model.put("length-script", "40 + 10*t")
    mv.update_from_model()
    mv.apply_simulation_step(2.0, {})
    # Không làm bẩn model thiết kế nhưng vector runtime đổi độ dài
    assert mv.model.get_string("length-script") == "40 + 10*t"
    assert len(mv._vectors) == 2

    dlg = mv.create_property_dialog()
    qtbot.addWidget(dlg)
    prop = next(s for s in dlg.sheets if isinstance(s, MultiVectorPropSheet))
    elems = next(s for s in dlg.sheets if isinstance(s, MultiVectorElementsSheet))
    prop._vec_color = QColor("#112233")
    prop._foot_color = QColor("#445566")
    prop._head_color = QColor("#778899")
    prop.tf_count.setText("4")
    elems.sheet_enter()
    assert elems.table.rowCount() == 4
    dlg.save_properties()
    assert get_color(mv.model, "color").name().lower() == "#112233"
    assert get_color(mv.model, "footColor").name().lower() == "#445566"
    assert get_color(mv.model, "headColor").name().lower() == "#778899"

    # ChainVector: không còn tf_pos_x/y gây xung đột với Geometry P1 + có màu sumColor
    cv = ChainVectorWidget("cv1")
    put_on_scene(cv)
    cdlg = cv.create_property_dialog()
    qtbot.addWidget(cdlg)
    cprop = next(s for s in cdlg.sheets if isinstance(s, ChainVectorPropSheet))
    assert not hasattr(cprop, "tf_pos_x")
    cprop._sum_color = QColor("#aa3300")
    cdlg.save_properties()
    assert get_color(cv.model, "sumColor").name().lower() == "#aa3300"

    cv.model.put("length-script", "30 + 5*t")
    cv.update_from_model()
    cv.apply_simulation_step(4.0, {})
    assert len(cv._vectors) >= 1


# ============================================================================
# P2 TESTS
# ============================================================================

def test_p2_1_global_static_opacity_applied_on_widgets():
    for widget in (
        RectWidget("r_op"),
        ButtonWidget("b_op"),
        AnalogGaugeWidget("ag_op"),
        GraphWidget("g_op"),
        ImageWidget("im_op"),
        MultiVectorWidget("mv_op"),
        ChainVectorWidget("cv_op"),
    ):
        widget.model.put(ATTR_ALPHA, 128)
        widget.update_from_model()
        assert widget.opacity() == pytest.approx(128.0 / 255.0, abs=1e-3), type(widget).__name__


def test_p2_2_dynamic_color_prioritized_on_six_widgets():
    widgets = [
        CircleWidget("c_dyn"),
        LineWidget("l_dyn"),
        TriangleWidget("t_dyn"),
        ResistorChainWidget("rc_dyn"),
        ScaleWidget("sc_dyn"),
        SpringWidget("sp_dyn"),
    ]
    put_on_scene(*widgets)
    for w in widgets:
        w.model.set_color(ATTR_COLOR, QColor(10, 20, 30))
        w.model.put(ATTR_TERM_COLOR_R, "240")
        w.apply_simulation_step(1.0, {})
        assert w._anim_color.red() == 240
    assert widgets[0]._fill_color().red() == 240
    assert widgets[1]._line_color().red() == 240
    assert widgets[3]._chain_colors()[0].red() == 240
    assert widgets[4].scale_color().red() == 240
    assert widgets[5].spring_color.red() == 240
    # Đảm bảo paint() của cả 6 widget không lỗi
    for w in widgets:
        _render_widget(w)


def test_p2_3_ort_hides_unsupported_controls_and_rotation_guard(qtbot):
    # ButtonWidget: không xoay, không xiên -> ẩn Rotation & không xoay khi chạy
    btn = ButtonWidget("btn_norot")
    put_on_scene(btn)
    bdlg = btn.create_property_dialog()
    qtbot.addWidget(bdlg)
    bort = next(s for s in bdlg.sheets if isinstance(s, OrtSheet))
    assert bort.angles is None
    btn.model.put(ATTR_TERM_ANGLE, "1.5")
    btn.apply_simulation_step(1.0, {})
    assert btn.rotation() == pytest.approx(0.0)

    # PolygonWidget: xoay được, không hỗ trợ Shear -> ẩn Shear
    poly = PolygonWidget("poly_nosh")
    pdlg = poly.create_property_dialog()
    qtbot.addWidget(pdlg)
    port = next(s for s in pdlg.sheets if isinstance(s, OrtSheet))
    assert port.angles is not None and port.angles.edit_shear is None

    # MouseMeasureWidget: is_resizable=False -> ẩn khung Width/Height
    mm = MouseMeasureWidget("mm_noresize")
    mdlg = mm.create_property_dialog()
    qtbot.addWidget(mdlg)
    mort = next(s for s in mdlg.sheets if isinstance(s, OrtSheet))
    assert mort._box_dim.isHidden() is True

    # ResistorChainSheet không còn đăng ký edit_breadth_tail ẩn; FarbSheet tắt border_width
    rc = ResistorChainWidget("rc_nodup")
    rdlg = rc.create_property_dialog()
    qtbot.addWidget(rdlg)
    rc_sheet = next(s for s in rdlg.sheets if isinstance(s, ResistorChainSheet))
    rc_farb = next(s for s in rdlg.sheets if isinstance(s, FarbSheet))
    assert rc_sheet.edit_breadth_tail not in rc_sheet.input_targets
    assert rc_sheet.edit_breadth_tail.isEnabled() is False
    assert rc_farb._supports_border_width is False


def test_p2_4_animation_sheet_classes_complete():
    for cls_name in (
        "FarbSheet", "DigitGaugeDialogSheet", "MultiVectorPropSheet",
        "ChainVectorPropSheet", "ResistorChainSheet", "PointBindingSheet",
        "PolygonPointsSheet", "TextAreaSheet", "Plotter3DSheet",
        "MultiImageSheet", "TouchpadDialogSheet", "EditDialogSheet",
        "MouseMeasureDialogSheet",
    ):
        assert cls_name in ANIMATION_SHEET_CLASSES


def test_p2_5_graph_border_secondary_scale_and_curve_dashes(qtbot):
    gw = GraphWidget("g_adv")
    put_on_scene(gw)
    gw.model.set_color(ATTR_BORDER_COLOR, QColor("#cc0000"))
    gw.model.put(ATTR_BORDER, 3)
    gw.model.put(ATTR_DASHES, DASHES_DASH)
    gw.update_from_model()
    assert gw.border_color.name().lower() == "#cc0000"
    assert gw.border_width == pytest.approx(3.0)

    # Thêm thang phụ + đường cong nét đứt
    sec = GraphScale("scale2")
    sec.y_min, sec.y_max, sec.label_y = 0.0, 50.0, "V"
    gw.scales.append(sec)
    curve = gw.curves[0]
    curve.dashes = DASHES_DASH
    curve.set_data([(0.0, 0.0), (1.0, 2.0), (2.0, 4.0)])
    _render_widget(gw, (320, 220))

    # GraphenProperties round-trip curve.dashes
    c2 = GraphCurve("c2")
    dlg = GraphenProperties(c2, ["scale1"])
    qtbot.addWidget(dlg)
    idx = dlg.cmb_dashes.findData(DASHES_DASH)
    assert idx > 0
    dlg.cmb_dashes.setCurrentIndex(idx)
    dlg._on_ok()
    assert c2.dashes == DASHES_DASH


def test_p2_5_thermometer_linear_gauge_scale_rect_coord_fixes(qtbot):
    # ThermometerWidget áp dụng tickstep/tickratio
    th = ThermometerWidget("th_ticks")
    th.model.put("min", 0.0)
    th.model.put("max", 100.0)
    th.model.put(ATTR_TICKSTEP, 10.0)
    th.model.put(ATTR_TICKRATIO, 2)
    th.update_from_model()
    img1 = _render_widget(th, (90, 180))
    th.model.put(ATTR_TICKSTEP, 25.0)
    th.model.put(ATTR_TICKRATIO, 1)
    th.update_from_model()
    img2 = _render_widget(th, (90, 180))
    assert img1 != img2

    # LinearGaugeWidget > 20 bước chia không bị mất trắng vạch + có vẽ đơn vị
    lg = LinearGaugeWidget("lg_many")
    lg.model.put("min", 0.0)
    lg.model.put("max", 100.0)
    lg.model.put(ATTR_TICKSTEP, 2.0)  # 50 bước (> 20)
    lg.model.put("unit", "m/s")
    lg.update_from_model()
    _render_widget(lg, (220, 80))

    # ScaleWidget: scalerefpoint start vs end, mở rộng boundingRect, có pointer value
    axes = CoordinateWidget("ax1")
    sc = ScaleWidget("sc1")
    put_on_scene(axes, sc)
    sc.model.put(ATTR_SCALE_REFERENCE, "ax1")
    sc.model.put(ATTR_SCALE_REF_POINT, SCALE_REF_POINT_START)
    r_start = sc.value_range()
    sc.model.put(ATTR_SCALE_REF_POINT, SCALE_REF_POINT_END)
    r_end = sc.value_range()
    assert r_start != r_end

    sc.set_value(5.0)
    assert sc.scale_params()[4] == pytest.approx(5.0)
    assert sc.boundingRect().height() >= sc.rect().height() + 40.0

    # RectWidget & MouseMeasureWidget mở rộng boundingRect khi có nhãn biên dài
    rect = RectWidget("r_lbl")
    base_br = rect.boundingRect()
    rect.model.put(ATTR_TOP_LABEL, "Very Long Top Caption Expanding Bounding Rect Width")
    assert rect.boundingRect().width() > base_br.width()

    mm = MouseMeasureWidget("mm_lbl")
    mm_base = mm.boundingRect()
    mm.model.put(ATTR_TOP_LABEL, "Very Long Mouse Caption")
    assert mm.boundingRect().width() > mm_base.width()

    # CoordinateWidgetSheet: edit_xrange/edit_yrange là validation_targets, không bật IA
    cw = CoordinateWidget("cw1")
    cdlg = cw.create_property_dialog()
    qtbot.addWidget(cdlg)
    csheet = next(s for s in cdlg.sheets if isinstance(s, CoordinateWidgetSheet))
    assert csheet.edit_xrange not in csheet.input_targets
    assert csheet.edit_xrange in csheet.validation_targets


# ============================================================================
# P3 TESTS
# ============================================================================

def test_p3_touchpad_edit_mouse_oval_polygon_textarea_buttongroup_video(qtbot, tmp_path):
    # 1. TouchpadDialogSheet
    tp = TouchpadWidget("tp1")
    tdlg = tp.create_property_dialog()
    qtbot.addWidget(tdlg)
    tsheet = tdlg.sheets[0]
    assert isinstance(tsheet, TouchpadDialogSheet)
    tsheet.edit_xmin.setText("-5")
    tsheet.edit_xmax.setText("5")
    tsheet.edit_ymin.setText("0")
    tsheet.edit_ymax.setText("10")
    tsheet.chk_grid.setChecked(True)
    tsheet.edit_val0.setText("2.5")
    tsheet.edit_val1.setText("7.5")
    tsheet.edit_target0.setText("px")
    tsheet.edit_target1.setText("py")
    tdlg.save_properties()
    assert float(tp.model.get(ATTR_XMIN)) == pytest.approx(-5.0)
    assert float(tp.model.get(ATTR_XMAX)) == pytest.approx(5.0)
    assert float(tp.model.get(ATTR_YMIN)) == pytest.approx(0.0)
    assert float(tp.model.get(ATTR_YMAX)) == pytest.approx(10.0)
    assert tp.model.get_bool(ATTR_GRID) is True
    assert float(tp.model.get(ATTR_VALUE_0)) == pytest.approx(2.5)
    assert float(tp.model.get(ATTR_VALUE_1)) == pytest.approx(7.5)
    assert tp.model.get_string(ATTR_TARGET_0) == "px"
    assert tp.model.get_string(ATTR_TARGET_1) == "py"

    # 2. EditDialogSheet
    ed = EditWidget("ed1")
    edlg = ed.create_property_dialog()
    qtbot.addWidget(edlg)
    esheet = edlg.sheets[0]
    assert isinstance(esheet, EditDialogSheet)
    esheet.edit_value.setText("42.5")
    edlg.save_properties()
    assert float(ed.get_value()) == pytest.approx(42.5)

    # 3. MouseMeasureDialogSheet + sample_cursor runtime
    mm = MouseMeasureWidget("mm_p3")
    put_on_scene(mm)
    mdlg = mm.create_property_dialog()
    qtbot.addWidget(mdlg)
    msheet = mdlg.sheets[0]
    assert isinstance(msheet, MouseMeasureDialogSheet)
    msheet.chk_active.setChecked(True)
    msheet.spin_delay.setValue(120)
    mdlg.save_properties()
    assert int(mm.model.get("delay")) == 120
    mx, my = mm.sample_cursor(QPointF(150.0, -80.0))
    assert mx == pytest.approx(150.0)
    assert my == pytest.approx(80.0)
    assert mm.get_mouse_x() == pytest.approx(150.0)
    assert mm.get_mouse_y() == pytest.approx(80.0)

    # 4. ButtonGroupSheet: màu từng mục color<i> + chọn mặc định value (Choice & Option)
    ch = ChoiceWidget("ch_p3")
    chdlg = ch.create_property_dialog()
    qtbot.addWidget(chdlg)
    bgs = chdlg.sheets[0]
    assert isinstance(bgs, ButtonGroupSheet)
    bgs.list_widget.setCurrentRow(1)
    bgs.list_widget.item(1).setData(int(bgs.list_widget.item(1).data.__self__.__class__ is object) or 256, QColor("#cc2200"))
    bgs.chk_selected.setChecked(True)
    chdlg.save_properties()
    assert int(ch.model.get(ATTR_VALUE)) == 2
    assert get_color(ch.model, "color1").name().lower() == "#cc2200"

    opt = OptionWidget("opt_p3")
    odlg = opt.create_property_dialog()
    qtbot.addWidget(odlg)
    obgs = odlg.sheets[0]
    obgs.list_widget.setCurrentRow(0)
    obgs.chk_selected.setChecked(True)
    obgs.list_widget.setCurrentRow(2)
    obgs.chk_selected.setChecked(True)
    odlg.save_properties()
    assert int(opt.model.get(ATTR_VALUE)) == (1 | 4)

    # 5. OvalArcSheet
    ov = OvalWidget("ov_p3")
    ovdlg = ov.create_property_dialog()
    qtbot.addWidget(ovdlg)
    asheet = next(s for s in ovdlg.sheets if isinstance(s, OvalArcSheet))
    asheet.chk_arc.setChecked(True)
    asheet.spin_start.setValue(45)
    asheet.spin_arc.setValue(180)
    ovdlg.save_properties()
    assert int(ov.model.get(ATTR_START_ANGLE)) == 45
    assert int(ov.model.get(ATTR_ARC_ANGLE)) == 180
    _render_widget(ov)

    # 6. PolygonPointsSheet Closed checkbox
    poly = PolygonWidget("poly_p3")
    pldlg = poly.create_property_dialog()
    qtbot.addWidget(pldlg)
    port = next(s for s in pldlg.sheets if isinstance(s, OrtSheet))
    port.polygon_points_sheet.chk_closed.setChecked(False)
    pldlg.save_properties()
    assert poly.model.get_int(ATTR_IS_CLOSED, 1) == 0
    _render_widget(poly)

    # 7. ButtonWidget iconfile + Display
    icon_file = tmp_path / "btn_ico.png"
    icon_file.write_bytes(_make_png_bytes(QColor(0, 128, 255), 16, 16))
    btn = ButtonWidget("btn_ico")
    btn.model.put(ATTR_ICON, str(icon_file))
    btn.model.set_color(ATTR_COLOR, QColor("#3399ff"))
    btn.update_from_model()
    assert btn._resolve_icon_pixmap() is not None
    _render_widget(btn)

    # 8. TextAreaSheet bgcolor + TextAreaWidget border=0
    ta = TextAreaWidget("ta_p3")
    tadlg = ta.create_property_dialog()
    qtbot.addWidget(tadlg)
    ts = tadlg.sheets[0]
    ts.chk_bgcolor.setChecked(True)
    ts._bg_color = QColor("#ffeeaa")
    tadlg.save_properties()
    assert get_color(ta.model, "bgcolor").name().lower() == "#ffeeaa"
    ta.model.put(ATTR_BORDER, 0)
    _render_widget(ta)

    # 9. TextViewWidget: OnChangeScriptSheet & supports_border_width=False
    tv = TextViewWidget("tv_p3")
    tv.model.put(ATTR_ONCHANGE_SCRIPT, "beep();")
    tvdlg = tv.create_property_dialog()
    qtbot.addWidget(tvdlg)
    assert isinstance(tvdlg.sheets[-1], OnChangeScriptSheet)
    tv_farb = next(s for s in tvdlg.sheets if isinstance(s, FarbSheet))
    assert tv_farb._supports_border_width is False

    # 10. VideoWidget: FarbSheet + CoordinateSystemSheet
    vw = VideoWidget("vid_p3")
    vdlg = vw.create_property_dialog()
    qtbot.addWidget(vdlg)
    assert any(isinstance(s, FarbSheet) for s in vdlg.sheets)
    assert any(type(s).__name__ == "CoordinateSystemSheet" for s in vdlg.sheets)
