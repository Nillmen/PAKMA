# -*- coding: utf-8 -*-
"""Hợp đồng toàn diện @o cho cả 37/37 Animation Widget trong ANIMATION_WIDGET_MAP.

Đảm bảo:
  1. Không có widget nào trong ANIMATION_WIDGET_MAP rơi vào nhóm 'unknown'.
  2. Popup @o KHÔNG gợi ý x, y dư thừa (vốn trùng 100% centerx/centery),
     nhưng runtime & validator vẫn giữ tương thích ngược cho <obj>.x / <obj>.y.
  3. MỌI token trong catalog_for_widget(w) của cả 37 widget đều:
       - có mặt trong REF_PROPERTY_TOKENS
       - vượt qua FormulaLineEdit.validate_formula() với SEVERITY_OK (không cảnh báo oan)
       - giải được thành số thực hữu hạn ở cả runtime (_eval_bound_term) lẫn
         snapshot tĩnh (eval_widget_snapshot_value).
  4. Kiểm tra các thuộc tính đặc thù: Video (duration/fps/totalframes/currentframe/
     startframe/nativewidth/nativeheight), MultiImage (index/framecount),
     Graph (xmin..ystep), Plotter3D (xmin..zmax/aperture), Coordinate (xrange/yrange),
     Pin (angle), MouseMeasure (value/valuex/valuey/delay), Spring (coils),
     ResistorChain (count), Clock (value/hour/minute/fullcircle), Scale (min/max/ticks),
     Scrollbar (value/min/max/step), Touchpad (xmin..ymax), Oval (startangle/arcangle),
     ChainVector / MultiVector (startx..middley, count), và đúng đơn vị hiển thị.
"""
import math
import pytest

from PyQt6.QtGui import QImage, QPixmap

from gui.input.formula_line_edit import FormulaLineEdit, SEVERITY_OK
from gui.util.widget_snapshot import eval_widget_snapshot_value, unit_label_for_token
from gui.widget.widget_panel import ANIMATION_WIDGET_MAP, WidgetPanel
from gui.widget.rect_widget import RectWidget
from gui.widget.video_widget import VideoWidget
from gui.widget.image_widget import ImageWidget, MultiImageWidget
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.plotter3d.plotter3d_widget import Plotter3DWidget
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.pin_widget import PinWidget
from gui.widget.mouse_measure_widget import MouseMeasureWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.resistor_chain_widget import ResistorChainWidget
from gui.widget.clock_widget import ClockWidget
from gui.widget.scale_widget import ScaleWidget
from gui.widget.scrollbar_widget import ScrollbarWidget
from gui.widget.touchpad_widget import TouchpadWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.digit_gauge import DigitGaugeWidget
from gui.widget.chain_vector_widget import ChainVectorWidget
from gui.widget.multi_vector_widget import MultiVectorWidget
from util.constants import (
    ATTR_ARC_ANGLE,
    ATTR_COUNT,
    ATTR_SB_INC,
    ATTR_SEGMENTS,
    ATTR_START_ANGLE,
    ATTR_VIDEO_START_FRAME,
    ATTR_XRANGE,
    ATTR_YRANGE,
    REF_PROPERTY_TOKENS,
    catalog_for_widget,
    ref_category,
)


def test_all_37_animation_widgets_have_dedicated_category_and_working_tokens(qtbot):
    """Cả 37 loại Animation Widget (36 trên bảng công cụ + ImageWidget): không rơi unknown, không dư x/y, mọi token chạy thật."""
    panel = WidgetPanel()
    observer = RectWidget("observer")
    panel.addItem(observer)

    all_classes = list(ANIMATION_WIDGET_MAP.values()) + [ImageWidget]
    assert len(all_classes) == 37

    for idx, cls in enumerate(all_classes):
        w = cls(f"obj_{idx}")
        panel.addItem(w)

        cat = ref_category(w)
        assert cat != "unknown", f"{cls.__name__} bị rơi vào 'unknown' trong _PREFIX_TO_CATEGORY"

        catalog = catalog_for_widget(w)
        tokens = [tok for tok, _grp in catalog]
        assert len(tokens) > 0, f"{cls.__name__} không có token gợi ý nào"

        # 1. Không gợi ý x, y dư thừa trong popup @o
        assert "x" not in tokens, f"{cls.__name__} vẫn gợi ý 'x' dư thừa"
        assert "y" not in tokens, f"{cls.__name__} vẫn gợi ý 'y' dư thừa"

        # 2. Mọi token trong catalog đều phải nằm trong REF_PROPERTY_TOKENS,
        #    qua được validator không cảnh báo, và giải ra số hữu hạn ở cả runtime & static
        for tok in tokens:
            assert tok.lower() in REF_PROPERTY_TOKENS, (
                f"Dead token '{tok}' của {cls.__name__} thiếu trong REF_PROPERTY_TOKENS"
            )
            expr = f"<{w.name}>.{tok}"
            ok, msg, sev = FormulaLineEdit.validate_formula(
                expr,
                allowed_vars=set(),
                model_vars=set(),
                scope="animation",
                allow_object_refs=True,
            )
            assert ok and sev == SEVERITY_OK, (
                f"Validator báo lỗi/cảnh báo oan cho '{expr}' ({cls.__name__}): {msg}"
            )

            is_x = not tok.lower().endswith("y")
            rt_val = observer._eval_bound_term(expr, {}, is_x=is_x)
            assert rt_val is not None and math.isfinite(float(rt_val)), (
                f"Runtime _eval_bound_term('{expr}') của {cls.__name__} trả về {rt_val!r}"
            )

            snap_val = eval_widget_snapshot_value(w, tok)
            assert snap_val is not None and math.isfinite(float(snap_val)), (
                f"Static eval_widget_snapshot_value({cls.__name__}, '{tok}') trả về {snap_val!r}"
            )


def test_legacy_xy_refs_remain_backward_compatible(qtbot):
    """Dù bỏ x, y khỏi popup @o, file cũ dùng <obj>.x / <obj>.y vẫn validate & chạy đúng."""
    panel = WidgetPanel()
    r1 = RectWidget("box1")
    r1.setPos(120.0, -80.0)
    obs = RectWidget("obs")
    panel.addItem(r1)
    panel.addItem(obs)

    for expr, expected in (
        ("<box1>.x", 120.0),
        ("<box1>.y", 80.0),  # y_scene_to_user(-80) = +80
    ):
        ok, _msg, sev = FormulaLineEdit.validate_formula(
            expr, allowed_vars=set(), model_vars=set(), scope="animation", allow_object_refs=True
        )
        assert ok and sev == SEVERITY_OK
        assert obs._eval_bound_term(expr, {}, is_x=expr.endswith(".x")) == pytest.approx(expected)


def test_video_specific_properties_in_at_o_and_runtime(qtbot):
    """VideoWidget cung cấp đầy đủ duration (s), fps, totalframes, currentframe, startframe, nativewidth/height."""
    class _StubPlayer:
        def duration(self):
            return 20000  # 20.0 s

        def position(self):
            return 4000   # 4.0 s -> frame 100 @ 25 fps

        def metaData(self):
            return None

        def isPlaying(self):
            return False

        def pause(self):
            pass

        def setPosition(self, _ms):
            pass

    panel = WidgetPanel()
    v = VideoWidget("vid1")
    v._player = _StubPlayer()
    v._resolved_path = "demo.mp4"
    v.model.put(ATTR_VIDEO_START_FRAME, 15)
    v.native_size = lambda: (1280, 720)
    obs = RectWidget("obs")
    panel.addItem(v)
    panel.addItem(obs)

    assert ref_category(v) == "video"
    tokens = {tok for tok, _ in catalog_for_widget(v)}
    assert {"duration", "fps", "totalframes", "currentframe", "startframe", "nativewidth", "nativeheight", "angle"} <= tokens

    assert obs._eval_bound_term("<vid1>.duration", {}, True) == pytest.approx(20.0)
    assert obs._eval_bound_term("<vid1>.fps", {}, True) == pytest.approx(25.0)
    assert obs._eval_bound_term("<vid1>.totalframes", {}, True) == pytest.approx(500.0)
    assert obs._eval_bound_term("<vid1>.currentframe", {}, True) == pytest.approx(100.0)
    assert obs._eval_bound_term("<vid1>.startframe", {}, True) == pytest.approx(15.0)
    assert obs._eval_bound_term("<vid1>.nativewidth", {}, True) == pytest.approx(1280.0)
    assert obs._eval_bound_term("<vid1>.nativeheight", {}, False) == pytest.approx(720.0)

    # Đơn vị hiển thị chính xác trong popup @o tĩnh
    assert unit_label_for_token("duration") == "s"
    assert unit_label_for_token("fps") == "fps"
    assert unit_label_for_token("totalframes") == ""
    assert unit_label_for_token("nativewidth") == "px"
    assert unit_label_for_token("delay") == "ms"
    assert unit_label_for_token("startangle") == "°"
    assert unit_label_for_token("angle") == "rad"


def test_special_widget_properties_accuracy(qtbot):
    """Kiểm tra giá trị thực tế của các thuộc tính đặc thù mới trên nhiều loại widget."""
    panel = WidgetPanel()
    obs = RectWidget("obs")
    panel.addItem(obs)

    # 1. GraphWidget
    g = GraphWidget("g1")
    g.scales[0].x_min, g.scales[0].x_max, g.scales[0].x_step = 0.0, 20.0, 2.0
    g.scales[0].y_min, g.scales[0].y_max, g.scales[0].y_step = -5.0, 15.0, 5.0
    panel.addItem(g)
    assert obs._eval_bound_term("<g1>.xmin", {}, True) == pytest.approx(0.0)
    assert obs._eval_bound_term("<g1>.xmax", {}, True) == pytest.approx(20.0)
    assert obs._eval_bound_term("<g1>.ymin", {}, False) == pytest.approx(-5.0)
    assert obs._eval_bound_term("<g1>.ymax", {}, False) == pytest.approx(15.0)
    assert obs._eval_bound_term("<g1>.xstep", {}, True) == pytest.approx(2.0)
    assert obs._eval_bound_term("<g1>.ystep", {}, False) == pytest.approx(5.0)

    # 2. CoordinateWidget & AnalogGauge (xrange/yrange thuộc Coordinate, KHÔNG thuộc AnalogGauge!)
    coord = CoordinateWidget("coord1")
    coord.model.put(ATTR_XRANGE, 40.0)
    coord.model.put(ATTR_YRANGE, 30.0)
    ag = AnalogGaugeWidget("ag1")
    ag.set_min_max(10.0, 250.0)
    dg = DigitGaugeWidget("dg1")
    panel.addItem(coord)
    panel.addItem(ag)
    panel.addItem(dg)
    assert obs._eval_bound_term("<coord1>.xrange", {}, True) == pytest.approx(40.0)
    assert obs._eval_bound_term("<coord1>.yrange", {}, False) == pytest.approx(30.0)
    assert obs._eval_bound_term("<ag1>.min", {}, True) == pytest.approx(10.0)
    assert obs._eval_bound_term("<ag1>.max", {}, True) == pytest.approx(250.0)
    ag_tokens = {t for t, _ in catalog_for_widget(ag)}
    assert "xrange" not in ag_tokens and "yrange" not in ag_tokens
    dg_tokens = {t for t, _ in catalog_for_widget(dg)}
    assert "min" not in dg_tokens and "max" not in dg_tokens

    # 3. OvalWidget (startangle / arcangle + case-insensitive startAngle)
    ov = OvalWidget("ov1")
    ov.model.put(ATTR_START_ANGLE, 45)
    ov.model.put(ATTR_ARC_ANGLE, 180)
    panel.addItem(ov)
    assert obs._eval_bound_term("<ov1>.startangle", {}, True) == pytest.approx(45.0)
    assert obs._eval_bound_term("<ov1>.startAngle", {}, True) == pytest.approx(45.0)
    assert obs._eval_bound_term("<ov1>.arcangle", {}, True) == pytest.approx(180.0)

    # 4. Spring, ResistorChain, Scrollbar, Touchpad, MouseMeasure, Clock, Scale, MultiImage
    sp = SpringWidget("sp1")
    sp.model.put(ATTR_SEGMENTS, 12)
    rc = ResistorChainWidget("rc1")
    rc.model.put(ATTR_COUNT, 7)
    sb = ScrollbarWidget("sb1")
    sb.model.put("min", -10.0)
    sb.model.put("max", 50.0)
    sb.model.put(ATTR_SB_INC, 2.5)
    mm = MouseMeasureWidget("mm1")
    mm.model.put("mouseX", 12.0)
    mm.model.put("mouseY", 34.0)
    mm.model.put("delay", 80)
    clk = ClockWidget("clk1")
    clk.full_circle = 120.0
    sc = ScaleWidget("sc1")
    mi = MultiImageWidget("mi1")
    mi._frames = [QPixmap.fromImage(QImage(64, 48, QImage.Format.Format_ARGB32)) for _ in range(5)]
    mi._frame_index = 2
    for w in (sp, rc, sb, mm, clk, sc, mi):
        panel.addItem(w)

    assert obs._eval_bound_term("<sp1>.coils", {}, True) == pytest.approx(12.0)
    assert obs._eval_bound_term("<rc1>.count", {}, True) == pytest.approx(7.0)
    assert obs._eval_bound_term("<sb1>.min", {}, True) == pytest.approx(-10.0)
    assert obs._eval_bound_term("<sb1>.max", {}, True) == pytest.approx(50.0)
    assert obs._eval_bound_term("<sb1>.step", {}, True) == pytest.approx(2.5)
    assert obs._eval_bound_term("<mm1>.valuex", {}, True) == pytest.approx(12.0)
    assert obs._eval_bound_term("<mm1>.valuey", {}, False) == pytest.approx(34.0)
    assert obs._eval_bound_term("<mm1>.delay", {}, True) == pytest.approx(80.0)
    assert obs._eval_bound_term("<clk1>.fullcircle", {}, True) == pytest.approx(120.0)
    assert obs._eval_bound_term("<sc1>.ticks", {}, True) == pytest.approx(10.0)
    assert ref_category(mi) == "multi_image"
    assert obs._eval_bound_term("<mi1>.framecount", {}, True) == pytest.approx(5.0)
    assert obs._eval_bound_term("<mi1>.index", {}, True) == pytest.approx(2.0)

    # 5. ChainVector & MultiVector anchors resolve (no longer None!)
    cv = ChainVectorWidget("cv1")
    mv = MultiVectorWidget("mv1")
    panel.addItem(cv)
    panel.addItem(mv)
    assert cv.get_anchor_scene_pos("startx") is not None
    assert cv.get_anchor_scene_pos("endx") is not None
    assert mv.get_anchor_scene_pos("startx") is not None
    assert mv.get_anchor_scene_pos("endx") is not None
    assert mv.get_anchor_scene_pos("middlex") is not None


# ---------------------------------------------------------------------------
# 2. Hợp đồng @f (Functions) & @v (Variables / Constants / Time variable)
# ---------------------------------------------------------------------------
def test_at_f_and_at_v_100_percent_runtime_and_validator_parity():
    """MỌI hàm trong MATH_FUNCTIONS và hằng số trong MATH_CONSTANTS đều chạy thật ở eval_math_term."""
    from util.constants import (
        MATH_FUNCTIONS,
        MATH_FUNCTIONS_NUMERIC_SUGGESTIONS,
        MATH_FUNCTIONS_TEXT_EXTRA,
        MATH_CONSTANTS,
        MATH_CONSTANTS_SUGGESTIONS,
    )
    from util.math_util import SAFE_MATH_FUNCTIONS, eval_math_term

    # Không có hàm chết hay hằng số chết; 2 chiều khớp 100%
    safe_callables = {k for k, v in SAFE_MATH_FUNCTIONS.items() if callable(v)}
    assert MATH_FUNCTIONS == safe_callables
    assert MATH_CONSTANTS <= set(SAFE_MATH_FUNCTIONS.keys())
    assert set(MATH_FUNCTIONS_NUMERIC_SUGGESTIONS) <= MATH_FUNCTIONS
    assert set(MATH_FUNCTIONS_TEXT_EXTRA) <= MATH_FUNCTIONS
    assert set(MATH_CONSTANTS_SUGGESTIONS) <= MATH_CONSTANTS

    # Kiểm thử thực tế từng nhóm hàm từng bị chết trước đây + các hằng số alias
    samples = {
        "sin(0)": 0.0,
        "cos(0)": 1.0,
        "tan(0)": 0.0,
        "asin(0.5)": math.asin(0.5),
        "arcsin(0.5)": math.asin(0.5),
        "acos(0.5)": math.acos(0.5),
        "arccos(0.5)": math.acos(0.5),
        "atan(1)": math.atan(1),
        "arctan(1)": math.atan(1),
        "atan2(1, 1)": math.atan2(1, 1),
        "arctan2(1, 1)": math.atan2(1, 1),
        "sinh(0)": 0.0,
        "cosh(0)": 1.0,
        "tanh(0)": 0.0,
        "sqrt(9)": 3.0,
        "sqr(4)": 16.0,
        "exp(0)": 1.0,
        "log(e)": 1.0,
        "ln(e)": 1.0,
        "log10(100)": 2.0,
        "abs(-7)": 7.0,
        "sgn(-5)": -1.0,
        "sgn(0)": 0.0,
        "sgn(5)": 1.0,
        "floor(2.7)": 2.0,
        "ceil(2.1)": 3.0,
        "round(2.6)": 3.0,
        "rad(180)": math.pi,
        "deg(pi)": 180.0,
        "min(3, 5)": 3.0,
        "max(3, 5)": 5.0,
        "pow(2, 3)": 8.0,
        "int(3.9)": 3.0,
        "float(3)": 3.0,
        "2 * PI": 2.0 * math.pi,
        "Pi": math.pi,
        "E": math.e,
    }
    for expr, expected in samples.items():
        val = eval_math_term(expr)
        assert val == pytest.approx(expected), f"eval_math_term({expr!r}) = {val!r}, expected {expected!r}"
        ok, msg, sev = FormulaLineEdit.validate_formula(expr, allowed_vars=set(), model_vars=set(), scope="model")
        assert ok and sev == SEVERITY_OK, f"validate_formula({expr!r}) failed: {msg}"

    assert eval_math_term("str(42)") == "42"
    assert eval_math_term("format(3.14159, '.2f')") == "3.14"


def test_at_f_and_at_v_popup_cleanliness_custom_time_var_and_scene_ref(qtbot):
    """Popup @f ẩn format/str trên ô số, @v chỉ hiện pi/e (không lặp PI/Pi/E) và nhận Time variable tùy biến."""
    from gui.dlg.input_assistance_dialog import InputAssistanceDialog
    from gui.dlg.property_dialog import PropertyDialog
    from gui.dlg.property_dialog_sheet import PropertyDialogSheet
    from model.document import Document
    from model.widget_model import WidgetModel
    from util.constants import (
        ATTR_IMPLICIT_VARIABLE,
        MATH_FUNCTIONS_NUMERIC_SUGGESTIONS,
        MATH_CONSTANTS_SUGGESTIONS,
    )

    doc = Document()
    doc.settings.put(ATTR_IMPLICIT_VARIABLE, "tau")

    panel = WidgetPanel()
    edit = FormulaLineEdit(scope="animation")
    qtbot.addWidget(edit)
    edit.configure_context(allowed_variables=["v0"], model_variables=["v0"], scene=panel, doc=doc)
    assert edit._scene_ref is panel

    # 1. @f trên ô số: có atan2/ln/floor/ceil/rad/deg/sgn/sqr, KHÔNG có format/str hay alias trùng
    edit.setText("@f")
    edit.setCursorPosition(2)
    edit._check_and_trigger_completer()
    fn_names = [it[2] for it in edit._completer.all_items]
    assert set(fn_names) == set(MATH_FUNCTIONS_NUMERIC_SUGGESTIONS)
    assert "atan2" in fn_names and "ln" in fn_names and "sgn" in fn_names and "sqr" in fn_names
    assert "format" not in fn_names and "str" not in fn_names
    assert "arcsin" not in fn_names
    edit._completer.hide()

    # 2. @f trên ô văn bản/script (expect_number=False): bổ sung format và str
    edit.set_number_expected(False)
    edit.setText("@f")
    edit.setCursorPosition(2)
    edit._check_and_trigger_completer()
    fn_text_names = [it[2] for it in edit._completer.all_items]
    assert "format" in fn_text_names and "str" in fn_text_names
    edit._completer.hide()
    edit.set_number_expected(True)

    # 3. @v: hằng số chỉ hiện pi, e (không lặp PI/Pi/E), và nhận biến thời gian tùy biến tau/dtau
    edit.setText("@v")
    edit.setCursorPosition(2)
    edit._check_and_trigger_completer()
    v_items = [(it[0], it[2]) for it in edit._completer.all_items]
    const_names = [name for badge, name in v_items if badge == "const"]
    var_names = [name for badge, name in v_items if badge == "var"]
    assert const_names == list(MATH_CONSTANTS_SUGGESTIONS)
    assert "tau" in var_names and "dtau" in var_names and "v0" in var_names
    edit._completer.hide()

    # Validator cũng công nhận tau + dtau mà không cảnh báo vàng
    edit.setText("v0 * tau + dtau")
    edit._run_validation()
    assert edit._severity == SEVERITY_OK

    # 4. get_exported_variables() lọc bỏ PMSteer và PMAdopt (không phải biến giá trị)
    wm_const = WidgetModel("g")
    wm_const.put("__PID__", "PM")
    wm_const.put("__CLASS__", "de.uniwuerzburg.physik.pakma.gui.widget.PMConstantWidget")
    wm_steer = WidgetModel("steer1")
    wm_steer.put("__PID__", "PM")
    wm_steer.put("__CLASS__", "de.uniwuerzburg.physik.pakma.gui.widget.PMSteerWidget")
    wm_adopt = WidgetModel("adopt1")
    wm_adopt.put("__PID__", "PM")
    wm_adopt.put("__CLASS__", "de.uniwuerzburg.physik.pakma.gui.widget.PMAdoptWidget")
    doc.model.widgets = {"g": wm_const, "steer1": wm_steer, "adopt1": wm_adopt}

    host_model = WidgetModel("rect1")
    host_model.doc = doc
    pd = PropertyDialog(host_model)
    qtbot.addWidget(pd)
    sheet = PropertyDialogSheet(pd, "Test")
    assert sheet.get_exported_variables() == ["g"]
    assert sheet.get_all_model_variables() == ["g"]

    # 5. InputAssistanceDialog đồng bộ với gợi ý @f/@v
    ia_labels = [lbl for lbl, _val in InputAssistanceDialog.DEFAULT_FUNCTIONS]
    assert set(ia_labels) == set(MATH_FUNCTIONS_NUMERIC_SUGGESTIONS) | set(MATH_CONSTANTS_SUGGESTIONS)

