# -*- coding: utf-8 -*-
"""Kiểm thử Wave 1 (màu Plotter3DWidget & Plotter3DSheet) và Wave 2 (đồng bộ Preview tab Display cho toàn bộ 37 đối tượng Animation)."""
import pytest
from PyQt6.QtGui import QColor, QImage, QPainter

from conftest import put_on_scene
from gui.dlg.farb_sheet import FarbSheet
from gui.dlg.plotter3d_sheet import Plotter3DSheet
from gui.util.color_codec import get_color
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.bar_widget import BarWidget
from gui.widget.button_widget import ButtonWidget
from gui.widget.chain_vector_widget import ChainVectorWidget
from gui.widget.choice_widget import ChoiceWidget
from gui.widget.circle_widget import CircleWidget
from gui.widget.clock_widget import ClockWidget
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.edit_widget import EditWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.digit_gauge import DigitGaugeWidget
from gui.widget.gauges.linear_gauge_widget import LinearGaugeWidget
from gui.widget.gauges.thermometer import ThermometerWidget
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.image_widget import ImageWidget, MultiImageWidget
from gui.widget.labeled_widget import LabeledWidget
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
from gui.widget.text_widget import TextWidget
from gui.widget.touchpad_widget import TouchpadWidget
from gui.widget.triangle_widget import TriangleWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.video_widget import VideoWidget
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_BORDER,
    ATTR_BORDER_COLOR,
    ATTR_CLASS,
    ATTR_COLOR,
    ATTR_PLOT3D_DRAW_MODE,
    DEFAULT_BORDER_COLOR,
    DEFAULT_FILL_COLOR,
    ENGINE3D_FLAT_SHADING,
    ENGINE3D_HIDDEN_LINE_REMOVAL,
    ENGINE3D_WIREFRAME,
    PLOTTER3D_COLOR_BG,
    PLOTTER3D_COLOR_BORDER,
)

ALL_37_ANIMATION_WIDGETS = [
    RectWidget, OvalWidget, CircleWidget, TriangleWidget, PolygonWidget,
    LineWidget, ArrowWidget, BarWidget, SpringWidget, ResistorChainWidget,
    VectorWidget, MultiVectorWidget, ChainVectorWidget, ClockWidget, ScaleWidget,
    TextWidget, TextAreaWidget, TextViewWidget, LabeledWidget,
    ButtonWidget, ChoiceWidget, OptionWidget, ScrollbarWidget, EditWidget, TouchpadWidget,
    AnalogGaugeWidget, LinearGaugeWidget, DigitGaugeWidget, ThermometerWidget,
    GraphWidget, Plotter3DWidget, CoordinateWidget, PinWidget, MouseMeasureWidget,
    ImageWidget, MultiImageWidget, VideoWidget,
]


def _render_widget(widget, size=(220, 180)) -> QImage:
    w, h = size
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(w / 2.0, h / 2.0)
    widget.paint(painter, None)
    painter.end()
    return img


# ============================================================================
# WAVE 1: PLOTTER3D COLOR ARCHITECTURE
# ============================================================================

def test_plotter3d_display_preview_matches_defaults_and_saves_blue(qtbot):
    p3d = Plotter3DWidget("p3d_disp")
    put_on_scene(p3d)
    dlg = p3d.create_property_dialog()
    qtbot.addWidget(dlg)

    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    assert farb.current_fill.name().upper() == QColor(PLOTTER3D_COLOR_BG).name().upper()
    assert farb.current_border.name().upper() == QColor(PLOTTER3D_COLOR_BORDER).name().upper()
    assert farb.cb_border.isChecked() is True
    assert farb.spin_width.value() == 1

    # Chọn màu xanh dương mặc định #3B82F6 ở Display phải lưu thành công
    farb._set_fill_from_preset("#3B82F6")
    dlg.save_properties()
    saved = get_color(p3d.model, ATTR_COLOR, None)
    assert saved is not None and saved.name().upper() == "#3B82F6"


def test_plotter3d_surface_and_grid_colors_in_sheet_and_all_modes(qtbot):
    p3d = Plotter3DWidget("p3d_surf")
    put_on_scene(p3d)
    dlg = p3d.create_property_dialog()
    qtbot.addWidget(dlg)

    sheet = next(s for s in dlg.sheets if isinstance(s, Plotter3DSheet))
    # Không còn nút bgcolor trùng với Display
    assert not hasattr(sheet, "btn_bgcolor")
    assert hasattr(sheet, "btn_surface_color")
    assert hasattr(sheet, "btn_scale_color")
    assert hasattr(sheet, "btn_scale_auto")
    assert sheet.btn_scale_auto.isEnabled() is False

    # Đổi màu bề mặt 3D + màu lưới 3D
    sheet._surface_color = QColor("#E11D48")
    sheet._scale_color = QColor("#16A34A")
    dlg.save_properties()
    p3d.update_from_model()

    assert get_color(p3d.model, "surfacecolor").name().upper() == "#E11D48"
    assert get_color(p3d.model, "scalecolor").name().upper() == "#16A34A"
    assert p3d.engine.surface_color.name().upper() == "#E11D48"
    assert p3d.scale_color is not None and p3d.scale_color.name().upper() == "#16A34A"

    # Kiểm tra cả 3 chế độ vẽ (Flat Shading, HLR, Wireframe) đều phản hồi đổi màu bề mặt
    for mode in (ENGINE3D_FLAT_SHADING, ENGINE3D_HIDDEN_LINE_REMOVAL, ENGINE3D_WIREFRAME):
        p3d.model.put(ATTR_PLOT3D_DRAW_MODE, mode)
        p3d.model.set_color("surfacecolor", QColor("#E11D48"))
        p3d.update_from_model()
        img_red = _render_widget(p3d)

        p3d.model.set_color("surfacecolor", QColor("#16A34A"))
        p3d.update_from_model()
        img_green = _render_widget(p3d)

        assert img_red != img_green, f"Surface color did not affect render in mode {mode}"

    # Nút Auto xóa scalecolor để quay về tự tương phản nền sáng/tối
    dlg2 = p3d.create_property_dialog()
    qtbot.addWidget(dlg2)
    sheet2 = next(s for s in dlg2.sheets if isinstance(s, Plotter3DSheet))
    assert sheet2.btn_scale_auto.isEnabled() is True
    sheet2.btn_scale_auto.click()
    assert sheet2.btn_scale_auto.isEnabled() is False
    dlg2.save_properties()
    p3d.update_from_model()
    assert not p3d.model.contains("scalecolor")
    assert p3d.scale_color is None


def test_plotter3d_display_overrides_legacy_bgcolor_and_hlr_tracks_bg(qtbot):
    # Mô phỏng file .pap cũ có bgcolor tối nhưng không có ATTR_COLOR
    m = WidgetModel("p3d_legacy")
    m.put(ATTR_CLASS, "de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.Plotter3DWidget")
    m.set_color("bgcolor", QColor("#0F172A"))
    p3d = Plotter3DWidget(model=m)
    put_on_scene(p3d)

    # Preview tab Display phải phản ánh nền tối cũ (không bị fallback #3B82F6)
    dlg = p3d.create_property_dialog()
    qtbot.addWidget(dlg)
    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    assert farb.current_fill.name().upper() == "#0F172A"

    # Vẽ HLR trên nền tối -> engine.hlr_fill_color theo đúng nền tối
    p3d.model.put(ATTR_PLOT3D_DRAW_MODE, ENGINE3D_HIDDEN_LINE_REMOVAL)
    p3d.update_from_model()
    _render_widget(p3d)
    assert p3d.engine.hlr_fill_color.name().upper() == "#0F172A"

    # Đổi màu nền ở Display -> ghi đè nền cũ (kể cả khi bgcolor vẫn còn trong model)
    farb._set_fill_from_preset("#FEF08A")
    dlg.save_properties()
    p3d.update_from_model()
    _render_widget(p3d)
    assert p3d.engine.hlr_fill_color.name().upper() == "#FEF08A"

    # Màu động (_anim_color) vẫn ưu tiên khi mô phỏng
    p3d._anim_color = QColor("#1E293B")
    _render_widget(p3d)
    assert p3d.engine.hlr_fill_color.name().upper() == "#1E293B"


# ============================================================================
# WAVE 2: DISPLAY PREVIEW SYNC ACROSS ALL 37 ANIMATION WIDGETS
# ============================================================================

@pytest.mark.parametrize("widget_cls", ALL_37_ANIMATION_WIDGETS, ids=lambda c: c.__name__)
def test_all_37_animation_widgets_display_preview_and_blue_save(qtbot, widget_cls):
    w = widget_cls(f"{widget_cls.__name__.lower()}_test")
    put_on_scene(w)
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)

    farb = next((s for s in dlg.sheets if isinstance(s, FarbSheet)), None)
    if farb is None:
        return

    raw_color = w.model.get(ATTR_COLOR, None)
    # Không bao giờ để Preview rơi vào fallback xanh #3B82F6 khi model chưa có màu
    assert not (
        raw_color is None and farb.current_fill.name().upper() == DEFAULT_FILL_COLOR.upper()
    ), f"{widget_cls.__name__} fell back to unseeded DEFAULT_FILL_COLOR (#3B82F6)"

    if farb._supports_fill_color:
        farb._set_fill_from_preset("#3B82F6")
        dlg.save_properties()
        saved = get_color(w.model, ATTR_COLOR, None)
        assert saved is not None and saved.name().upper() == "#3B82F6", (
            f"{widget_cls.__name__} failed to save #3B82F6 preset"
        )

    if farb._supports_border:
        raw_b = w.model.get(ATTR_BORDER_COLOR, None) or w.model.get("bordercolor", None)
        assert not (
            raw_b is None and farb.current_border.name().upper() == DEFAULT_BORDER_COLOR.upper()
        ), f"{widget_cls.__name__} fell back to unseeded DEFAULT_BORDER_COLOR (#1D4ED8)"


@pytest.mark.parametrize("widget_cls", [
    Plotter3DWidget, AnalogGaugeWidget, LinearGaugeWidget, DigitGaugeWidget,
    ThermometerWidget, CoordinateWidget, PinWidget, ArrowWidget, BarWidget,
    ClockWidget, PolygonWidget, ScaleWidget, SpringWidget, LabeledWidget,
    TextViewWidget,
], ids=lambda c: c.__name__)
def test_framed_widgets_show_border_enabled_in_display(qtbot, widget_cls):
    w = widget_cls(f"{widget_cls.__name__.lower()}_bdr")
    put_on_scene(w)
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    assert farb._effective_width() > 0, (
        f"{widget_cls.__name__} draws a border/stroke by default but Display shows 0 px"
    )


@pytest.mark.parametrize("widget_cls", [
    ImageWidget, MultiImageWidget, MouseMeasureWidget,
], ids=lambda c: c.__name__)
def test_transparent_media_and_icon_widgets_stay_transparent_on_noop_ok(qtbot, widget_cls):
    w = widget_cls(f"{widget_cls.__name__.lower()}_noop")
    put_on_scene(w)
    assert not w.model.contains(ATTR_COLOR)
    assert not w.model.contains(ATTR_BORDER)

    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    assert farb.cb_border.isChecked() is False
    assert farb.spin_width.value() == 0

    # Bấm OK không đổi màu -> KHÔNG ghi đè ATTR_COLOR vào model (giữ nền ảnh/icon trong suốt)
    dlg.save_properties()
    assert not w.model.contains(ATTR_COLOR)
    assert not w.model.contains(ATTR_BORDER)


@pytest.mark.parametrize("widget_cls", [PolygonWidget, LabeledWidget], ids=lambda c: c.__name__)
def test_polygon_and_labeled_border_color_renders_after_farb_save(qtbot, widget_cls):
    w = widget_cls(f"{widget_cls.__name__.lower()}_bcol")
    put_on_scene(w)
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)

    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    farb._set_border_from_preset("#DC2626")
    farb.spin_width.setValue(4)
    dlg.save_properties()
    w.update_from_model()

    img = _render_widget(w, (160, 120))
    # Xác nhận thực sự có pixel viền đỏ (trước đây QColor(int âm) làm viền sai/lỗi)
    has_red = False
    for x in range(img.width()):
        for y in range(img.height()):
            c = img.pixelColor(x, y)
            if c.red() > 190 and c.green() < 60 and c.blue() < 60:
                has_red = True
                break
        if has_red:
            break
    assert has_red, f"{widget_cls.__name__} did not render saved red border color"


def test_legacy_pap_text_widgets_preview_text_color_not_blue(qtbot):
    for cls, expected_hex in ((TextWidget, "#0F172A"), (TextAreaWidget, "#000000")):
        w = cls(f"legacy_{cls.__name__.lower()}")
        # Giả lập file .pap cũ không có key ATTR_COLOR
        w.model.put(ATTR_CLASS, f"legacy.{cls.__name__}")
        w.model.remove(ATTR_COLOR)
        w.update_from_model()

        dlg = w.create_property_dialog()
        qtbot.addWidget(dlg)
        farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
        assert farb.current_fill.name().upper() == expected_hex
        # OK mà không chỉnh -> giữ nguyên file cũ không thêm ATTR_COLOR
        dlg.save_properties()
        assert not w.model.contains(ATTR_COLOR)


def _render_preview(preview_widget, w: int = 280, h: int = 64) -> QImage:
    preview_widget.resize(w, h)
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    preview_widget.render(img)
    return img


def _count_light_and_dark_interior(img: QImage):
    light = 0
    dark = 0
    total = 0
    for x in range(14, img.width() - 14):
        for y in range(12, img.height() - 12):
            c = img.pixelColor(x, y)
            luma = 0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()
            if luma > 220:
                light += 1
            elif luma < 100:
                dark += 1
            total += 1
    return light, dark, total


@pytest.mark.parametrize("widget_cls", [TextWidget, TextAreaWidget], ids=lambda c: c.__name__)
def test_text_widgets_display_preview_renders_text_not_solid_black_box(qtbot, widget_cls):
    from util.i18n import tr

    w = widget_cls(f"prev_{widget_cls.__name__.lower()}")
    put_on_scene(w)
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)

    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    assert farb.shape_preview._shape == "text"
    assert farb._box_fill.title() == tr("dialog.lbl_text_color", "Text color")

    # Preview phải hiển thị chữ trên nền sáng, KHÔNG bị tô thành khối đen đặc
    img = _render_preview(farb.shape_preview)
    light, dark, total = _count_light_and_dark_interior(img)
    assert light / total > 0.65, f"{widget_cls.__name__} preview looks filled instead of text on light bg"
    assert dark > 20, f"{widget_cls.__name__} preview did not render visible dark text"

    # Đổi màu chữ sang đỏ -> xuất hiện pixel chữ đỏ trên nền trắng
    farb._set_fill_from_preset("#EF4444")
    img_red = _render_preview(farb.shape_preview)
    has_red = any(
        img_red.pixelColor(x, y).red() > 200
        and img_red.pixelColor(x, y).green() < 110
        and img_red.pixelColor(x, y).blue() < 110
        for x in range(14, img_red.width() - 14)
        for y in range(12, img_red.height() - 12)
    )
    assert has_red, f"{widget_cls.__name__} preview did not tint text red"


def test_textarea_display_preview_reflects_bgcolor_from_text_tab(qtbot):
    ta = TextAreaWidget("ta_bg_prev")
    put_on_scene(ta)
    dlg = ta.create_property_dialog()
    qtbot.addWidget(dlg)

    text_sheet = dlg.sheets[0]
    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    text_sheet.chk_bgcolor.setChecked(True)
    text_sheet._bg_color = QColor("#FEF08A")
    farb._refresh_preview()

    assert farb.shape_preview.preview_bg is not None
    assert farb.shape_preview.preview_bg.name().upper() == "#FEF08A"
    img = _render_preview(farb.shape_preview)
    # Góc trong hộp Preview phải mang đúng màu nền vàng nhạt #FEF08A
    corner = img.pixelColor(16, 16)
    assert corner.name().upper() == "#FEF08A"


@pytest.mark.parametrize("widget_cls,expected_shape", [
    (LineWidget, "line"),
    (SpringWidget, "spring"),
    (ScaleWidget, "scale"),
    (CoordinateWidget, "axes"),
    (VectorWidget, "vector"),
    (CircleWidget, "oval"),
    (ClockWidget, "oval"),
    (AnalogGaugeWidget, "oval"),
    (PinWidget, "oval"),
    (TriangleWidget, "triangle"),
    (ArrowWidget, "arrow"),
], ids=lambda v: v.__name__ if isinstance(v, type) else str(v))
def test_non_rect_widgets_use_matching_preview_shape(qtbot, widget_cls, expected_shape):
    w = widget_cls(f"shape_{widget_cls.__name__.lower()}")
    put_on_scene(w)
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)

    farb = next(s for s in dlg.sheets if isinstance(s, FarbSheet))
    assert farb.shape_preview._shape == expected_shape
    img = _render_preview(farb.shape_preview)

    # Nhóm nét/trục/lò xo/thang/vector phải vẽ trên nền sáng chứ không tô kín hộp bằng 1 màu đặc
    if expected_shape in ("line", "spring", "scale", "axes", "vector"):
        light, _dark, total = _count_light_and_dark_interior(img)
        assert light / total > 0.60, (
            f"{widget_cls.__name__} ({expected_shape}) preview filled too much of the box"
        )


# ============================================================================
# GROUP 3: INITIAL CANVAS STATE VS PROPERTIES PARITY (OK & CANCEL NO-OP)
# ============================================================================

def test_group3_all_13_widgets_zero_drift_on_ok_and_cancel(qtbot):
    """Mọi đối tượng Nhóm 3 (Gauges & measurement) khi mở Properties rồi bấm OK
    hoặc Cancel (không sửa gì) phải giữ nguyên 100% pixel và vị trí trên Canvas."""
    from PyQt6.QtCore import QPointF, QTime
    from gui.widget.widget_panel import ANIMATION_WIDGET_GROUPS, WidgetPanel

    group3_tools = ANIMATION_WIDGET_GROUPS[2][3]
    assert len(group3_tools) == 13

    for tid in group3_tools:
        # 1. Đường OK
        panel = WidgetPanel()
        w = panel.create_widget_at(tid, QPointF(120.0, 80.0))
        if isinstance(w, ClockWidget):
            w.now_provider = lambda: QTime(10, 10, 30)
        w.setSelected(False)
        img_before = _render_widget(w, (240, 180))
        pos_before = (w.x(), w.y())

        dlg = w.create_property_dialog()
        qtbot.addWidget(dlg)
        dlg._on_ok()
        w.update_from_model()
        img_after_ok = _render_widget(w, (240, 180))
        assert (w.x(), w.y()) == pytest.approx(pos_before)
        assert img_before == img_after_ok, f"{w.__class__.__name__} drifted visually after no-op OK"

        # 2. Đường Cancel / X (reject)
        panel2 = WidgetPanel()
        w2 = panel2.create_widget_at(tid, QPointF(120.0, 80.0))
        if isinstance(w2, ClockWidget):
            w2.now_provider = lambda: QTime(10, 10, 30)
        w2.setSelected(False)
        img_before_c = _render_widget(w2, (240, 180))

        dlg2 = w2.create_property_dialog()
        qtbot.addWidget(dlg2)
        dlg2.reject()
        img_after_c = _render_widget(w2, (240, 180))
        assert img_before_c == img_after_c, f"{w2.__class__.__name__} drifted visually after Cancel/X"


def test_group3_gauges_properties_match_initial_values_and_linear_unit_editable(qtbot):
    from gui.dlg.digit_gauge_dialog_sheet import DigitGaugeDialogSheet
    from gui.dlg.scaled_gauge_dialog_sheet import ScaledGaugeDialogSheet
    from gui.dlg.scale_sheet import ScaleSheet

    # 1. AnalogGaugeWidget: 0..100, value=25.0, step=10.0, spacing=2
    ag = AnalogGaugeWidget("ag_init")
    put_on_scene(ag)
    dlg_ag = ag.create_property_dialog()
    qtbot.addWidget(dlg_ag)
    s_ag = next(s for s in dlg_ag.sheets if isinstance(s, ScaledGaugeDialogSheet))
    assert float(s_ag.edit_min.text()) == pytest.approx(0.0)
    assert float(s_ag.edit_max.text()) == pytest.approx(100.0)
    assert float(s_ag.edit_val.text()) == pytest.approx(25.0)
    assert float(s_ag.edit_step.text()) == pytest.approx(10.0)
    assert int(s_ag.edit_spacing.text()) == 2

    # 2. ThermometerWidget: 0..100, value=37.0, step=20.0, spacing=1
    th = ThermometerWidget("th_init")
    put_on_scene(th)
    dlg_th = th.create_property_dialog()
    qtbot.addWidget(dlg_th)
    s_th = next(s for s in dlg_th.sheets if isinstance(s, ScaledGaugeDialogSheet))
    assert float(s_th.edit_min.text()) == pytest.approx(0.0)
    assert float(s_th.edit_max.text()) == pytest.approx(100.0)
    assert float(s_th.edit_val.text()) == pytest.approx(37.0)
    assert float(s_th.edit_step.text()) == pytest.approx(20.0)
    assert int(s_th.edit_spacing.text()) == 1

    # 3. DigitGaugeWidget: value=24.5, pre=3, post=2
    dg = DigitGaugeWidget("dg_init")
    put_on_scene(dg)
    dlg_dg = dg.create_property_dialog()
    qtbot.addWidget(dlg_dg)
    s_dg = next(s for s in dlg_dg.sheets if isinstance(s, DigitGaugeDialogSheet))
    assert float(s_dg.edit_val.text()) == pytest.approx(24.5)
    assert int(s_dg.edit_pre.text()) == 3
    assert int(s_dg.edit_post.text()) == 2

    # 4. LinearGaugeWidget: Label / Unit hiển thị đúng "V", sửa sang "A" và xóa được
    lg = LinearGaugeWidget("lg_init")
    put_on_scene(lg)
    dlg_lg = lg.create_property_dialog()
    qtbot.addWidget(dlg_lg)
    s_lg = next(s for s in dlg_lg.sheets if isinstance(s, ScaledGaugeDialogSheet))
    assert s_lg.edit_txt.text() == "V"
    s_lg.edit_txt.setText("A")
    dlg_lg.save_properties()
    assert lg.model.get_string("unit", "") == "A"
    assert not lg.model.contains("text")
    s_lg.edit_txt.setText("")
    dlg_lg.save_properties()
    assert lg.model.get_string("unit", "") == ""

    # 5. ScaleWidget: không tự điền Pointer value = "0" do rò WidgetModel.value == 0.0
    sc = ScaleWidget("sc_init")
    put_on_scene(sc)
    assert sc.scale_params()[4] is None
    dlg_sc = sc.create_property_dialog()
    qtbot.addWidget(dlg_sc)
    s_sc = next(s for s in dlg_sc.sheets if isinstance(s, ScaleSheet))
    assert s_sc.edit_value.text() == ""
    dlg_sc.save_properties()
    assert "value" not in sc.model.data
    assert sc.scale_params()[4] is None


# ============================================================================
# POLYGON PROPERTIES MASTER-DETAIL REDESIGN
# ============================================================================

def test_polygon_master_detail_layout_picker_sync_and_shape_bar(qtbot):
    from PyQt6.QtCore import Qt
    from gui.dlg.ort_sheet import OrtSheet
    from util.constants import ATTR_IS_CLOSED, ATTR_POINTS_COUNT, POS_SOURCE_LOCATION

    poly = PolygonWidget("poly_redesign")
    put_on_scene(poly)
    dlg = poly.create_property_dialog()
    qtbot.addWidget(dlg)

    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ps = ort.polygon_points_sheet
    assert ps is not None

    # 1. Bảng tóm tắt 3 cột gọn (không thanh cuộn ngang) + sơ đồ PolygonVertexPicker
    assert ps.table.columnCount() == 3
    assert ps.table.horizontalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAlwaysOff
    assert ps.vertex_picker is not None
    assert len(ps.vertex_picker._screen_pts) == 3

    # 2. Chọn đỉnh P2 từ sơ đồ -> đồng bộ bảng, stack chi tiết và tiêu đề khung
    ps.vertex_picker.vertex_selected.emit(1)
    assert ps._selected_index == 1
    assert ps._detail_stack.currentIndex() == 1
    assert "P2" in ps._detail_box.title()

    # 3. Thanh Polygon (Vertices / Closed / Edit path) vẫn hiển thị khi đổi sang 1 point & Size
    assert ort._poly_shape_box is not None
    assert ort.spin_poly_vertices.value() == 3
    ort.set_pos_source(POS_SOURCE_LOCATION)
    assert not ort._poly_shape_box.isHidden()

    # 4. Bỏ tick Closed polygon ngay trong chế độ 1 point & Size -> vẫn được lưu đúng
    ps.chk_closed.setChecked(False)
    dlg.save_properties()
    assert poly.model.get_int(ATTR_IS_CLOSED, 1) == 0

    # 5. Đổi số đỉnh 3 -> 5 bằng spin_poly_vertices: xem trước & lưu thành công; Cancel khôi phục nguyên
    poly2 = PolygonWidget("poly_vcount")
    put_on_scene(poly2)
    orig_data = dict(poly2.model.data)
    dlg2 = poly2.create_property_dialog()
    qtbot.addWidget(dlg2)
    ort2 = next(s for s in dlg2.sheets if isinstance(s, OrtSheet))
    ps2 = ort2.polygon_points_sheet
    ort2.spin_poly_vertices.setValue(5)
    assert len(ps2._rows) == 5
    assert ps2.table.rowCount() == 5
    assert len(ps2.vertex_picker._screen_pts) == 5
    # Cancel không ghi bẩn model
    dlg2.reject()
    assert poly2.model.get_int(ATTR_POINTS_COUNT, 3) == 3
    assert dict(poly2.model.data) == orig_data

    # OK thì lưu 5 đỉnh thật
    dlg3 = poly2.create_property_dialog()
    qtbot.addWidget(dlg3)
    ort3 = next(s for s in dlg3.sheets if isinstance(s, OrtSheet))
    ort3.spin_poly_vertices.setValue(5)
    dlg3._on_ok()
    poly2.update_from_model()
    assert poly2.model.get_int(ATTR_POINTS_COUNT, 0) == 5
    assert len(poly2._raw_points()) == 5

    # 6. Nút Edit path kích hoạt chế độ sửa đỉnh trực tiếp trên canvas
    dlg4 = poly2.create_property_dialog()
    qtbot.addWidget(dlg4)
    ort4 = next(s for s in dlg4.sheets if isinstance(s, OrtSheet))
    ort4.btn_poly_edit_path.click()
    assert poly2.is_vertex_editing() is True


def test_polygon_drawn_open_close_and_mode_toggle_zero_drift(qtbot):
    """Vẽ đa giác lõm 6 đỉnh bằng PolygonDrawingStrategy: mở/tắt Properties và đổi qua lại
    Points <-> Location (Formula) không bao giờ làm nhảy vị trí hay tách rời khung bao xanh."""
    from PyQt6.QtCore import QPointF, Qt
    from gui.control.polygon_drawing_strategy import PolygonDrawingStrategy
    from gui.dlg.ort_sheet import OrtSheet
    from gui.widget.polygon_widget import PolygonWidget
    from gui.widget.widget_panel import WidgetPanel
    from util.constants import ATTR_X, ATTR_Y, POS_SOURCE_LOCATION, POS_SOURCE_POINTS

    class _Ev:
        def __init__(self, pt, btn=Qt.MouseButton.LeftButton):
            self._pt = pt
            self._btn = btn
        def scenePos(self):
            return self._pt
        def button(self):
            return self._btn

    panel = WidgetPanel()
    raw_verts = [
        QPointF(436.0, -352.0),
        QPointF(516.0, -327.0),
        QPointF(418.0, -245.0),
        QPointF(320.0, -295.0),
        QPointF(340.0, -380.0),
        QPointF(500.0, -400.0),
    ]
    strat = PolygonDrawingStrategy(panel, raw_verts[0])
    for pt in raw_verts[1:]:
        strat.mouse_press(_Ev(pt))
    strat.mouse_press(_Ev(raw_verts[-1], btn=Qt.MouseButton.RightButton))

    polys = [it for it in panel.items() if isinstance(it, PolygonWidget)]
    assert len(polys) == 1
    poly = polys[0]
    poly.end_vertex_edit()

    def _scene_verts():
        return [(poly.mapToScene(p).x(), poly.mapToScene(p).y()) for p in poly.get_points()]

    def _assert_bbox_wraps_poly(tol=1e-4):
        br = poly.get_points().boundingRect()
        r = poly.rect()
        assert br.left() == pytest.approx(r.left(), abs=tol)
        assert br.right() == pytest.approx(r.right(), abs=tol)
        assert br.top() == pytest.approx(r.top(), abs=tol)
        assert br.bottom() == pytest.approx(r.bottom(), abs=tol)

    # 1. model['x'/'y'] ngay sau khi vẽ phải khớp góc trên-trái (không phải tâm cx/cy)
    mx, my = poly.model_xy_from_pos(poly.pos())
    assert float(poly.model.get(ATTR_X)) == pytest.approx(mx, abs=1e-5)
    assert float(poly.model.get(ATTR_Y)) == pytest.approx(my, abs=1e-5)
    _assert_bbox_wraps_poly()

    init_pos = QPointF(poly.pos())
    init_rect = poly.rect()
    init_verts = _scene_verts()
    init_data = dict(poly.model.data)

    # 2. Mở Properties và bấm đổi qua lại Location <-> Points nhiều lần: 0px trôi + khung luôn ôm sát
    dlg = poly.create_property_dialog()
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    for mode in (POS_SOURCE_LOCATION, POS_SOURCE_POINTS, POS_SOURCE_LOCATION, POS_SOURCE_POINTS):
        ort.set_pos_source(mode)
        assert poly.pos().x() == pytest.approx(init_pos.x(), abs=1e-4)
        assert poly.pos().y() == pytest.approx(init_pos.y(), abs=1e-4)
        assert poly.rect().width() == pytest.approx(init_rect.width(), abs=1e-4)
        assert poly.rect().height() == pytest.approx(init_rect.height(), abs=1e-4)
        _assert_bbox_wraps_poly()
        for (ax, ay), (bx, by) in zip(_scene_verts(), init_verts):
            assert ax == pytest.approx(bx, abs=1e-4)
            assert ay == pytest.approx(by, abs=1e-4)

    # 3. Cancel giữ nguyên 100% vị trí, khung, đỉnh và model
    dlg.reject()
    assert poly.pos().x() == pytest.approx(init_pos.x(), abs=1e-4)
    assert poly.pos().y() == pytest.approx(init_pos.y(), abs=1e-4)
    assert dict(poly.model.data) == init_data
    _assert_bbox_wraps_poly()

    # 4. Mở lại rồi bấm OK không sửa gì -> vẫn đứng yên tuyệt đối
    dlg2 = poly.create_property_dialog()
    qtbot.addWidget(dlg2)
    dlg2._on_ok()
    poly.update_from_model()
    assert poly.pos().x() == pytest.approx(init_pos.x(), abs=1e-4)
    assert poly.pos().y() == pytest.approx(init_pos.y(), abs=1e-4)
    _assert_bbox_wraps_poly()


def test_polygon_live_preview_location_points_edit_and_bbox_alignment(qtbot):
    """Sửa X/Width/Height ở tab Formula, đổi qua Points, tăng số đỉnh/tắt Closed rồi lưu ở Formula:
    khung bao luôn bám chặt hình, Cancel không làm bẩn model, OK không scale kép hay ghi đè pos_source."""
    from PyQt6.QtCore import QPointF
    from gui.dlg.ort_sheet import OrtSheet
    from gui.widget.polygon_widget import PolygonWidget
    from util.constants import (
        ATTR_IS_CLOSED, ATTR_POINTS_COUNT, ATTR_POS_SOURCE,
        POS_SOURCE_LOCATION, POS_SOURCE_POINTS,
    )

    poly = PolygonWidget("poly_sync_edit", width=100.0, height=80.0)
    put_on_scene(poly)
    poly.setPos(250.0, 180.0)

    def _assert_bbox_wraps_poly(tol=1e-3):
        br = poly.get_points().boundingRect()
        r = poly.rect()
        assert br.left() == pytest.approx(r.left(), abs=tol)
        assert br.right() == pytest.approx(r.right(), abs=tol)
        assert br.top() == pytest.approx(r.top(), abs=tol)
        assert br.bottom() == pytest.approx(r.bottom(), abs=tol)

    orig_pos = QPointF(poly.pos())
    orig_data = dict(poly.model.data)

    # 1. Live preview đổi X, Width, Height ở Formula -> quay về Points -> quay lại Formula -> Cancel
    dlg = poly.create_property_dialog()
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION)
    ort.edit_x.setText("360")
    ort.edit_w.setText("200")
    ort.edit_h.setText("120")
    ort._preview_location(force=True)
    ort._live_preview_size(force=True)
    assert poly.pos().x() == pytest.approx(360.0, abs=1e-3)
    assert poly.rect().width() == pytest.approx(200.0, abs=1e-3)
    assert poly.rect().height() == pytest.approx(120.0, abs=1e-3)
    _assert_bbox_wraps_poly()
    assert dict(poly.model.data) == orig_data  # live preview không ghi bẩn model

    # Quay về Points: cả hình LẪN khung bao phải về đúng vị trí Points (không tách rời)
    ort.set_pos_source(POS_SOURCE_POINTS)
    assert poly.pos().x() == pytest.approx(orig_pos.x(), abs=1e-3)
    assert poly.rect().width() == pytest.approx(100.0, abs=1e-3)
    _assert_bbox_wraps_poly()

    # Tăng số đỉnh 3 -> 5 & tắt Closed trong live preview vẫn giữ model sạch
    ort.spin_poly_vertices.setValue(5)
    ort.polygon_points_sheet.chk_closed.setChecked(False)
    assert len(poly._raw_points()) == 5
    assert poly._is_closed() is False
    _assert_bbox_wraps_poly()
    assert dict(poly.model.data) == orig_data

    # Cancel khôi phục 100% (không bị double-scale trong update_from_model)
    dlg.reject()
    assert poly.pos().x() == pytest.approx(orig_pos.x(), abs=1e-3)
    assert poly.rect().width() == pytest.approx(100.0, abs=1e-3)
    assert poly.rect().height() == pytest.approx(80.0, abs=1e-3)
    assert len(poly._raw_points()) == 3
    assert poly._is_closed() is True
    assert dict(poly.model.data) == orig_data
    _assert_bbox_wraps_poly()

    # 2. Mở lại: đổi X=360, W=200, H=120 ở Formula + tăng đỉnh 3 -> 5 + tắt Closed rồi OK
    dlg2 = poly.create_property_dialog()
    qtbot.addWidget(dlg2)
    ort2 = next(s for s in dlg2.sheets if isinstance(s, OrtSheet))
    ort2.set_pos_source(POS_SOURCE_LOCATION)
    ort2.edit_x.setText("360")
    ort2.edit_w.setText("200")
    ort2.edit_h.setText("120")
    ort2._preview_location(force=True)
    ort2._live_preview_size(force=True)
    ort2.spin_poly_vertices.setValue(5)
    ort2.polygon_points_sheet.chk_closed.setChecked(False)
    dlg2._on_ok()
    poly.update_from_model()

    assert poly.model.get(ATTR_POS_SOURCE) == POS_SOURCE_LOCATION
    assert poly.model.get_int(ATTR_POINTS_COUNT, 0) == 5
    assert poly.model.get_int(ATTR_IS_CLOSED, 1) == 0
    assert poly.pos().x() == pytest.approx(360.0, abs=1e-3)
    assert poly.rect().width() == pytest.approx(200.0, abs=1e-3)
    assert poly.rect().height() == pytest.approx(120.0, abs=1e-3)
    _assert_bbox_wraps_poly()

    # 3. Mở lại Properties lần 3: đổi qua lại Points <-> Location phải khớp 100%, 0px nhảy
    dlg3 = poly.create_property_dialog()
    qtbot.addWidget(dlg3)
    ort3 = next(s for s in dlg3.sheets if isinstance(s, OrtSheet))
    ort3.set_pos_source(POS_SOURCE_POINTS)
    assert poly.pos().x() == pytest.approx(360.0, abs=1e-3)
    assert poly.rect().width() == pytest.approx(200.0, abs=1e-3)
    _assert_bbox_wraps_poly()
    ort3.set_pos_source(POS_SOURCE_LOCATION)
    assert poly.pos().x() == pytest.approx(360.0, abs=1e-3)
    assert poly.rect().width() == pytest.approx(200.0, abs=1e-3)
    _assert_bbox_wraps_poly()
    dlg3.reject()


def test_polygon_relative_to_other_object_snap_live_play_and_cycle_guard(qtbot):
    """Polygon hỗ trợ mode Relative bám điểm đối tượng khác + Rel-to tự tính offset không nhảy hình."""
    from PyQt6.QtCore import QPointF
    from gui.dlg.ort_sheet import OrtSheet
    from gui.widget.rect_widget import RectWidget
    from util.constants import ATTR_TERM_X, ATTR_POS_SOURCE, POS_SOURCE_LOCATION
    from util.point_binding import MODE_RELATIVE, MODE_RELTO, PointBinding, read_binding, write_binding

    lead = RectWidget("lead_box")
    poly = PolygonWidget("poly_rel", width=80.0, height=60.0)
    put_on_scene(lead, poly)
    lead.setPos(100.0, 100.0)
    poly.setPos(300.0, 220.0)
    lead.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    lead.model.put(ATTR_TERM_X, "100 + 25*t")

    p1_before = poly.mapToScene(poly._raw_points()[0])
    p2_before = poly.mapToScene(poly._raw_points()[1])

    dlg = poly.create_property_dialog()
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ps = ort.polygon_points_sheet
    assert ps is not None

    # 1. Chọn P2 -> chuyển sang Rel-to P1: tự tính offset thực tế (0px nhảy)
    _pt2, mode2, ref2, xe2, ye2 = ps._rows[1]
    mode2.setCurrentIndex(mode2.findData(MODE_RELTO))
    assert ref2.currentData() == "P1"
    p2_after_relto = poly.mapToScene(poly._preview_points[1]) if poly._preview_points else poly.mapToScene(poly._raw_points()[1])
    assert (p2_after_relto.x(), p2_after_relto.y()) == pytest.approx((p2_before.x(), p2_before.y()), abs=1e-3)
    assert float(xe2.text()) == pytest.approx(p2_before.x() - p1_before.x(), abs=1e-2)

    # 2. Chọn P1 -> Relative -> chọn vật lead_box, điểm P2: giữ nguyên vị trí bằng offset thực tế
    _pt1, mode1, _ref1, xe1, ye1 = ps._rows[0]
    obj1, tgt_pt1, btn_snap1, _w1, _w2, _w3, lbl_x1, lbl_y1 = ps._target_rows[0]
    assert ps._MODES if hasattr(ps, "_MODES") else True
    assert "Rel. to {point}" not in mode1.itemText(mode1.findData(MODE_RELTO))
    mode1.setCurrentIndex(mode1.findData(MODE_RELATIVE))
    assert "dx" in lbl_x1.text().lower()
    assert "dy" in lbl_y1.text().lower()
    assert obj1.isEnabled() is True
    assert tgt_pt1.isEnabled() is False
    obj1.setCurrentIndex(obj1.findData("lead_box"))
    assert tgt_pt1.isEnabled() is True
    assert tgt_pt1.findData("P1") >= 0
    assert tgt_pt1.findData("Center") >= 0
    tgt_pt1.setCurrentIndex(tgt_pt1.findData("Center"))
    # P1 đứng yên theo vị trí cũ nhờ tự tính dx/dy
    p1_after_rel = poly.mapToScene(poly._preview_points[0]) if poly._preview_points else poly.mapToScene(poly._raw_points()[0])
    assert (p1_after_rel.x(), p1_after_rel.y()) == pytest.approx((p1_before.x(), p1_before.y()), abs=1e-3)

    # 3. Đổi số đỉnh 3 -> 5 vẫn bảo toàn MODE_RELATIVE của P1
    ort.spin_poly_vertices.setValue(5)
    assert ps._rows[0][1].currentData() == MODE_RELATIVE
    assert ps._target_rows[0][0].currentData() == "lead_box"
    assert ps._target_rows[0][1].currentData() == "Center"

    # 4. Bấm Snap (0, 0) cho P1 -> P1 dịch ngay lên đúng tâm lead_box (100, 100)
    ps._target_rows[0][2].click()
    assert ps._rows[0][3].text() == "0"
    assert ps._rows[0][4].text() == "0"
    assert "lead_box.Center" in ps.table.item(0, 2).text()
    p1_snap = poly.mapToScene(poly._preview_points[0])
    assert (p1_snap.x(), p1_snap.y()) == pytest.approx((100.0, 100.0), abs=1e-2)

    # Lưu OK và kiểm tra binding + Play simulation bám theo lead_box
    dlg._on_ok()
    assert dlg.result() == dlg.DialogCode.Accepted
    poly.update_from_model()
    b1 = read_binding(poly.model, "P1", poly.point_adapter())
    assert b1.mode == MODE_RELATIVE
    assert b1.target == "lead_box"
    assert b1.ref_point == "Center"
    assert (b1.dx, b1.dy) == pytest.approx((0.0, 0.0), abs=1e-4)

    # Bước mô phỏng t=2.0 -> lead_box tâm X = 150 -> poly.P1 bám đúng (150, 100)
    lead.apply_simulation_step(2.0, {})
    poly.apply_simulation_step(2.0, {})
    p1_sim = poly.point_adapter().read_point(poly.model, "P1")
    assert p1_sim == pytest.approx((150.0, 100.0), abs=1e-2)

    # 5. Save Guard chặn vòng tham chiếu chéo qua Relative target
    lead.model.put(ATTR_POS_SOURCE, "points")
    write_binding(lead.model, "P1", PointBinding(mode=MODE_RELATIVE, target="poly_rel", ref_point="P1"))
    dlg_cyc = poly.create_property_dialog()
    qtbot.addWidget(dlg_cyc)
    ort_cyc = next(s for s in dlg_cyc.sheets if isinstance(s, OrtSheet))
    ok, _w, msg = ort_cyc.polygon_points_sheet.validate_all_inputs()
    assert ok is False
    assert "lead_box" in msg.lower() or "poly_rel" in msg.lower()


def test_polygon_vertex_edit_drag_link_guard_and_cascade(qtbot, monkeypatch):
    """Kéo riêng 1 đỉnh Polygon ở Edit path: kích hoạt link guard cho đỉnh Relative và cascade vật bám theo."""
    from PyQt6.QtCore import QPointF
    from gui.widget.arrow_widget import ArrowWidget
    from gui.widget.rect_widget import RectWidget
    from gui.widget.widget import Widget
    from util.constants import ATTR_POS_SOURCE, POS_SOURCE_POINTS
    from util.point_binding import MODE_RELATIVE, PointBinding, read_binding, write_binding

    lead = RectWidget("lead_v")
    poly = PolygonWidget("poly_v", width=100.0, height=80.0)
    arr = ArrowWidget("arr_v")
    put_on_scene(lead, poly, arr)
    lead.setPos(100.0, 100.0)
    poly.setPos(100.0, 140.0)
    poly.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    write_binding(poly.model, "P1", PointBinding(
        mode=MODE_RELATIVE, target="lead_v", ref_point="Center", dx=0.0, dy=0.0,
    ))
    poly._apply_point_binding_design()
    write_binding(arr.model, "P1", PointBinding(
        mode=MODE_RELATIVE, target="poly_v", ref_point="P2", dx=0.0, dy=0.0,
    ))
    arr._apply_point_binding_design()

    p1_before = poly.point_adapter().read_point(poly.model, "P1")
    poly.begin_vertex_edit()

    # 1. Kéo P1 (Relative -> lead_v) rồi Cancel guard -> khôi phục nguyên vẹn
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, _a: "cancel"))
    poly._start_vertex_drag(0)
    poly._move_vertex_to(0, poly.mapFromScene(QPointF(p1_before[0] + 40.0, p1_before[1] - 20.0)))
    poly._finish_vertex_drag()
    assert poly.point_adapter().read_point(poly.model, "P1") == pytest.approx(p1_before, abs=1e-4)

    # 2. Kéo P1 và chọn Update offset -> cập nhật dx, dy của P1
    monkeypatch.setattr(Widget, "ask_point_link_change", staticmethod(lambda _p, _a: "update_offset"))
    poly._start_vertex_drag(0)
    poly._move_vertex_to(0, poly.mapFromScene(QPointF(p1_before[0] + 35.0, p1_before[1] - 15.0)))
    poly._finish_vertex_drag()
    bnd = read_binding(poly.model, "P1", poly.point_adapter())
    assert bnd.mode == MODE_RELATIVE
    assert (bnd.dx, bnd.dy) == pytest.approx((35.0, -15.0), abs=1e-2)

    # 3. Kéo P2 (Fixed) -> arr_v (bám poly_v.P2) tự động cascade chạy theo
    p2_before = poly.point_adapter().read_point(poly.model, "P2")
    new_p2 = (p2_before[0] + 30.0, p2_before[1] + 25.0)
    poly._start_vertex_drag(1)
    poly._move_vertex_to(1, poly.mapFromScene(QPointF(*new_p2)))
    poly._finish_vertex_drag()
    assert arr.point_adapter().read_point(arr.model, "P1") == pytest.approx(new_p2, abs=1e-2)


def test_polygon_formula_whole_shape_anchor_picker_and_ref_tokens(qtbot):
    """Formula Whole shape của Polygon hiện rõ + cho chọn Anchor (Center / P1..PN) và mở rộng token @o."""
    from PyQt6.QtCore import QPointF
    from gui.dlg.ort_sheet import OrtSheet
    from gui.input.formula_line_edit import FormulaLineEdit
    from gui.widget.rect_widget import RectWidget
    from gui.widget.widget import Widget
    from util.constants import (
        ATTR_POS_SOURCE, ATTR_SELF_ANCHOR, ATTR_TERM_X,
        POLY_FORMULA_SHAPE, POS_SOURCE_LOCATION, catalog_for_widget,
    )
    from util.coord_convention import y_scene_to_user

    lead = RectWidget("lead_f")
    poly = PolygonWidget("poly_f", width=100.0, height=80.0)
    put_on_scene(lead, poly)
    lead.setPos(100.0, 200.0)
    poly.setPos(320.0, 240.0)
    lead.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    lead.model.put(ATTR_TERM_X, "100 + 25*t")

    dlg = poly.create_property_dialog()
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    assert ort.current_poly_formula_mode() == POLY_FORMULA_SHAPE
    assert ort._anchor_box.isHidden() is False
    assert ort._poly_anchor_combo is not None
    assert ort._poly_anchor_picker is not None
    assert ort._poly_anchor_combo.currentData() == "center"
    assert ort._poly_anchor_picker.selected_anchor() == "center"

    # Chọn Anchor = P1 -> hình đứng yên, X/Y tự đổi sang tọa độ P1
    pos_before = QPointF(poly.pos())
    p1_scene = poly.mapToScene(poly.self_anchor_local_point("p1"))
    ort._poly_anchor_picker.anchor_selected.emit("p1")
    ort._poly_anchor_picker.set_selected_anchor("p1")
    assert ort._poly_anchor_combo.currentData() == "p1"
    assert poly.pos() == pos_before
    assert float(ort.edit_x.text()) == pytest.approx(p1_scene.x(), abs=1e-2)
    assert float(ort.edit_y.text()) == pytest.approx(y_scene_to_user(p1_scene.y()), abs=1e-2)

    # Chọn Anchor = P2 qua combo và đặt công thức bám rightx của lead_f
    idx_p2 = ort._poly_anchor_combo.findData("p2")
    assert idx_p2 >= 0
    ort._poly_anchor_combo.setCurrentIndex(idx_p2)
    ort.edit_x.setText("<lead_f>.rightx + 10")
    ort.edit_x._run_validation()
    ort.edit_y.setText("<lead_f>.centery")
    ort.edit_y._run_validation()

    dlg._on_ok()
    assert dlg.result() == dlg.DialogCode.Accepted
    poly.update_from_model()
    poly.apply_design_location_preview()
    assert poly.model.get_string(ATTR_SELF_ANCHOR) == "p2"

    lead_right = lead.get_anchor_scene_pos("rightx").x()
    lead_cy = lead.get_anchor_scene_pos("centery").y()
    p2_now = poly.get_anchor_scene_pos("p2")
    assert p2_now.x() == pytest.approx(lead_right + 10.0, abs=1e-2)
    assert p2_now.y() == pytest.approx(lead_cy, abs=1e-2)

    # Kéo lead -> cascade đẩy poly.P2 bám theo; Play simulation -> bám theo t
    lead.setPos(220.0, 180.0)
    Widget.cascade_formula_updates(lead)
    p2_cas = poly.get_anchor_scene_pos("p2")
    assert p2_cas.x() == pytest.approx(lead.get_anchor_scene_pos("rightx").x() + 10.0, abs=1e-2)
    lead.apply_simulation_step(2.0, {})
    poly.apply_simulation_step(2.0, {})
    p2_sim = poly.get_anchor_scene_pos("p2")
    assert p2_sim.x() == pytest.approx(lead.get_anchor_scene_pos("rightx").x() + 10.0, abs=1e-2)

    # Catalog @o và công thức của vật khác đọc đúng <poly_f>.p1x / p2y (1-based)
    cat_tokens = [t for t, _g in catalog_for_widget(poly)]
    assert "p1x" in cat_tokens and "p3y" in cat_tokens and "p4x" not in cat_tokens
    ok, _msg, _sev = FormulaLineEdit.validate_formula(
        "<poly_f>.p2x + 5", scope="animation", known_props=set(cat_tokens),
    )
    assert ok is True
    follower = RectWidget("fol_f")
    put_on_scene(lead, poly, follower)
    follower.model.put(ATTR_POS_SOURCE, POS_SOURCE_LOCATION)
    follower.model.put(ATTR_TERM_X, "<poly_f>.p2x")
    follower.apply_simulation_step(0.0, {})
    assert follower.pos().x() == pytest.approx(poly.get_anchor_scene_pos("p2").x(), abs=1e-2)


def test_polygon_zoom_picker_dialog_many_vertices_zoom_pan_and_sync(qtbot):
    """Đa giác 16 đỉnh: nút phóng to (⤢) mở PolygonZoomPickerDialog, zoom/pan chọn chính xác đỉnh & đồng bộ ngược."""
    import math
    from PyQt6.QtCore import QPointF
    from gui.dlg.ort_sheet import OrtSheet
    from util.constants import POS_SOURCE_LOCATION

    poly = PolygonWidget("poly_16", width=120.0, height=120.0)
    put_on_scene(poly)
    pts = [QPointF(55.0 * math.cos(2.0 * math.pi * i / 16),
                   55.0 * math.sin(2.0 * math.pi * i / 16)) for i in range(16)]
    poly._write_points(pts)
    poly._sync_bounds_to_points()

    dlg = poly.create_property_dialog()
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ps = ort.polygon_points_sheet

    # 1. Ở Points mode: bấm ⤢ mở Zoom dialog cho PolygonVertexPicker
    assert ps.vertex_picker.btn_expand is not None
    ps.vertex_picker.btn_expand.click()
    z_dlg = ps.vertex_picker._zoom_dialog
    assert z_dlg is not None and z_dlg.isVisible()
    qtbot.addWidget(z_dlg)
    assert z_dlg.picker._show_all_labels is True
    assert len(z_dlg.picker._screen_pts) == 16

    # Zoom in / fit trên dialog phóng to
    z_dlg.btn_zoom_in.click()
    assert z_dlg.picker.zoom_factor() > 1.2
    assert z_dlg.lbl_zoom.text() != "100%"
    z_dlg.btn_zoom_fit.click()
    assert z_dlg.picker.zoom_factor() == pytest.approx(1.0)
    assert z_dlg.lbl_zoom.text() == "100%"

    # Chọn đỉnh P14 từ Zoom dialog -> tự đồng bộ về bảng và sơ đồ nhỏ
    z_dlg.picker.set_selected_anchor("p14")
    z_dlg.picker.anchor_selected.emit("p14")
    z_dlg.picker.vertex_selected.emit(13)
    assert ps._selected_index == 13
    assert ps.vertex_picker.selected_anchor() == "p14"
    assert "P14" in z_dlg.lbl_readout.text()
    z_dlg.accept()

    # 2. Ở Formula -> Whole shape: sơ đồ Anchor cũng có nút phóng to & chọn được Center / đỉnh
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    ort._poly_anchor_picker.btn_expand.click()
    az_dlg = ort._poly_anchor_picker._zoom_dialog
    assert az_dlg is not None and az_dlg.isVisible()
    qtbot.addWidget(az_dlg)
    assert az_dlg.picker._include_center is True
    az_dlg.picker.set_selected_anchor("p11")
    az_dlg.picker.anchor_selected.emit("p11")
    assert ort._poly_anchor_combo.currentData() == "p11"
    az_dlg.accept()


def test_polygon_formula_vertices_mode_preview_save_sim_and_cycle_guard(qtbot):
    """Formula -> Vertices (P1..PN): nhập công thức tự do cho từng đỉnh, live preview, Play simulation & Reset sạch."""
    from gui.dlg.ort_sheet import OrtSheet
    from gui.widget.rect_widget import RectWidget
    from util.constants import (
        ATTR_POLY_FORMULA_MODE, ATTR_POS_SOURCE,
        POLY_FORMULA_VERTICES, POS_SOURCE_LOCATION,
    )

    lead = RectWidget("lead_vtx")
    poly = PolygonWidget("poly_vtx", width=100.0, height=80.0)
    put_on_scene(lead, poly)
    lead.setPos(300.0, 120.0)
    poly.setPos(200.0, 200.0)
    lead.model.put(ATTR_POS_SOURCE, "points")

    p3_init = poly.mapToScene(poly._raw_points()[2])

    dlg = poly.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.show()
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    ort.set_poly_formula_mode(POLY_FORMULA_VERTICES)
    vp = ort._poly_formula_vertices_panel
    assert vp is not None and not vp.isHidden() and vp.isEnabled()
    assert ort._poly_shape_box_loc.isVisible() is False
    assert ort.has_input_assistance() is True

    # Đỉnh P1: công thức động theo t; Đỉnh P2: bám <lead_vtx>.centerx
    _p1, ex1, ey1, _rx1, _ry1 = vp._rows[0]
    _p2, ex2, ey2, _rx2, _ry2 = vp._rows[1]
    ex1.setText("100 + 20*t")
    ex1._run_validation()
    ey1.setText("-50")
    ey1._run_validation()
    ex2.setText("<lead_vtx>.centerx")
    ex2._run_validation()
    assert "100 + 20*t" in vp.table.item(0, 1).text()
    assert "<lead_vtx>.centerx" in vp.table.item(1, 1).text()

    # Live preview đặt P2 theo tâm lead_vtx (X=300), giữ P3 tại vị trí ban đầu
    assert poly._preview_points is not None
    p2_live = poly.mapToScene(poly._preview_points[1])
    assert p2_live.x() == pytest.approx(300.0, abs=1e-2)
    p3_live = poly.mapToScene(poly._preview_points[2])
    assert (p3_live.x(), p3_live.y()) == pytest.approx((p3_init.x(), p3_init.y()), abs=1e-2)

    # Đổi số đỉnh 3 -> 5 giữ nguyên công thức trên P1/P2
    ort.spin_poly_vertices.setValue(5)
    assert len(vp._rows) == 5
    assert vp._rows[0][1].text() == "100 + 20*t"
    assert vp._rows[1][1].text() == "<lead_vtx>.centerx"

    dlg._on_ok()
    assert dlg.result() == dlg.DialogCode.Accepted
    poly.update_from_model()
    assert poly.model.get_string(ATTR_POS_SOURCE) == POS_SOURCE_LOCATION
    assert poly.model.get_string(ATTR_POLY_FORMULA_MODE) == POLY_FORMULA_VERTICES
    assert poly.model.get_string("p1_term_x") == "100 + 20*t"
    assert poly.model.get_string("p2_term_x") == "<lead_vtx>.centerx"

    # Simulation t = 2.0 -> P1.x = 140, P2.x = 300/350 (theo lead_vtx), đỉnh tĩnh P4 giữ nguyên thiết kế
    p4_design = poly.get_anchor_scene_pos("p4")
    lead.setPos(350.0, 120.0)
    poly.apply_simulation_step(2.0, {})
    p1_sim = poly.get_anchor_scene_pos("p1")
    p2_sim = poly.get_anchor_scene_pos("p2")
    assert p1_sim.x() == pytest.approx(140.0, abs=1e-2)
    assert p1_sim.y() == pytest.approx(50.0, abs=1e-2)
    assert p2_sim.x() == pytest.approx(350.0, abs=1e-2)
    assert (poly.get_anchor_scene_pos("p4").x(), poly.get_anchor_scene_pos("p4").y()) == pytest.approx(
        (p4_design.x(), p4_design.y()), abs=1e-2
    )

    # Stop/Reset -> khôi phục về tọa độ thiết kế (t=0 không ghi đè model)
    poly.update_from_model()
    assert poly.model.get_string("p1_term_x") == "100 + 20*t"

    # Save Guard chặn vòng tham chiếu chéo qua Vertices formula
    from util.point_binding import MODE_RELATIVE, PointBinding, write_binding
    write_binding(lead.model, "P1", PointBinding(mode=MODE_RELATIVE, target="poly_vtx", ref_point="P1"))
    dlg_cyc = poly.create_property_dialog()
    qtbot.addWidget(dlg_cyc)
    ort_cyc = next(s for s in dlg_cyc.sheets if isinstance(s, OrtSheet))
    assert ort_cyc.current_poly_formula_mode() == POLY_FORMULA_VERTICES
    ok, _w, msg = ort_cyc.validate_all_inputs()
    assert ok is False
    assert "lead_vtx" in msg.lower() or "poly_vtx" in msg.lower()


def test_polygon_property_dialog_preserves_manual_resize_and_position_across_zoom_selection(qtbot):
    """Resize/kéo Properties của Polygon rồi mở sơ đồ phóng to chọn điểm: không tự co/nhảy vị trí, nút zoom hiện icon kính lúp rõ nét."""
    from PyQt6.QtCore import QPoint, QSize
    from PyQt6.QtWidgets import QApplication
    from gui.dlg.ort_sheet import OrtSheet
    from util.constants import (
        POLY_FORMULA_SHAPE,
        POLY_FORMULA_VERTICES,
        POS_SOURCE_LOCATION,
    )

    poly = PolygonWidget("poly_resize_keep", width=100.0, height=80.0)
    put_on_scene(poly)
    poly.setPos(180.0, 160.0)

    dlg = poly.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(30)

    # Mở bình thường: autofit ban đầu KHÔNG tự đánh dấu là user đã chỉnh tay
    assert getattr(dlg, "_user_resized", False) is False
    assert getattr(dlg, "_user_moved", False) is False

    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    # Kiểm tra nút phóng to sơ đồ có icon rõ (>= 24x22, non-null QIcon, không dùng ký tự text mờ)
    pickers = [ort.polygon_points_sheet.vertex_picker, ort._poly_anchor_picker]
    for picker in pickers:
        assert picker.btn_expand is not None
        assert not picker.btn_expand.icon().isNull()
        assert picker.btn_expand.text() == ""
        assert picker.btn_expand.width() >= 24
        assert picker.btn_expand.height() >= 22

    # User tự kéo rộng & dời Properties xuống gần cạnh dưới màn hình
    avail = QApplication.primaryScreen().availableGeometry()
    custom_size = QSize(740, 620)
    custom_pos = QPoint(210, max(40, avail.bottom() - 260))
    dlg.resize(custom_size)
    dlg.move(custom_pos)
    qtbot.wait(20)
    assert getattr(dlg, "_user_resized", False) is True
    assert getattr(dlg, "_user_moved", False) is True
    assert dlg.size() == custom_size
    assert dlg.pos() == custom_pos

    # 1. Chọn đỉnh qua cửa sổ phóng to ở tab Points (P1..PN)
    pts_picker = ort.polygon_points_sheet.vertex_picker
    pts_picker.open_zoom_dialog()
    qtbot.wait(20)
    pts_picker._zoom_dialog._on_zoom_anchor_selected("p3")
    qtbot.wait(20)
    pts_picker._zoom_dialog.close()
    assert dlg.size() == custom_size
    assert dlg.pos() == custom_pos

    # 2. Chuyển sang Formula -> Whole shape, mở zoom dialog chọn Anchor P2
    ort.set_pos_source(POS_SOURCE_LOCATION, sync_refit=False)
    ort.set_poly_formula_mode(POLY_FORMULA_SHAPE)
    qtbot.wait(20)
    assert dlg.size() == custom_size
    assert dlg.pos() == custom_pos

    ort._poly_anchor_picker.open_zoom_dialog()
    qtbot.wait(20)
    ort._poly_anchor_picker._zoom_dialog._on_zoom_anchor_selected("p2")
    qtbot.wait(20)
    ort._poly_anchor_picker._zoom_dialog.close()
    assert dlg.size() == custom_size
    assert dlg.pos() == custom_pos

    # 3. Chuyển sang Formula -> Vertices (P1..PN), mở zoom dialog chọn P4
    ort.set_poly_formula_mode(POLY_FORMULA_VERTICES)
    qtbot.wait(20)
    vtx_picker = ort._poly_formula_vertices_panel.vertex_picker
    assert vtx_picker.btn_expand is not None and not vtx_picker.btn_expand.icon().isNull()
    vtx_picker.open_zoom_dialog()
    qtbot.wait(20)
    vtx_picker._zoom_dialog._on_zoom_anchor_selected("p4")
    qtbot.wait(20)
    vtx_picker._zoom_dialog.close()
    assert dlg.size() == custom_size
    assert dlg.pos() == custom_pos

    # 4. Khi user CHƯA resize/kéo tay: chuyển tab Display/Geometry vẫn tự co giãn vừa nội dung
    dlg_auto = poly.create_property_dialog()
    qtbot.addWidget(dlg_auto)
    dlg_auto.show()
    qtbot.wait(30)
    assert getattr(dlg_auto, "_user_resized", False) is False
    dlg_auto.select_tab_by_title("Display")
    qtbot.wait(20)
    w_display = dlg_auto.width()
    dlg_auto.select_tab_by_title("Geometry")
    qtbot.wait(20)
    assert w_display <= dlg_auto.width()






