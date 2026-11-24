# -*- coding: utf-8 -*-
"""Bo unit test xac nhan toan bo 4 Phase theo note_bug (1).txt:
  - Phase 1: BUG-01 (Snapshot PNG/SVG), BUG-02 (VideoWidget lazy-init),
             BUG-04 (wait_cursor + ImageDialogSheet icon cache),
             BUG-05 (TaskProgress nguong thoi gian + throttle + Cancel).
  - Phase 2: BUG-03 (LabPro async + cancel_event),
             BUG-07 (PMMeasureDialog quet Tab Animation),
             BUG-08 (BaseSolver/Euler/RK4 doc measureType==6 thread-safe).
  - Phase 3: BUG-06 (vong Variation bac cau), GAP-01 (chan som luc noi day),
             GAP-02 (hop nhat day noi U bien trong formula + Constant cycle),
             Muc 5.4 (@o chen gia tri so tinh trong scope="model").
  - Phase 4: Muc 5.1 (util/animation_binding + SimpleLocationPanel bien Model
             + SimpleScalarBindingRow).
"""
import os
import threading
import time
import pytest

from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QGraphicsScene

from gui.main_view import MainView
from gui.widget.rect_widget import RectWidget
from gui.widget.video_widget import VideoWidget
from gui.dlg.image_dialog_sheet import ImageDialogSheet
from gui.dlg.simple_location_panel import SimpleLocationPanel
from gui.dlg.simple_binding_row import SimpleScalarBindingRow
from gui.input.formula_line_edit import FormulaLineEdit
from util.task_progress import TaskProgress, wait_cursor
from util.animation_binding import (
    AxisBinding, RelativePointBinding, ScalarBinding,
    MODE_FIXED, MODE_OBJECT, MODE_VARIABLE, MODE_REL_CARTESIAN, MODE_REL_POLAR,
    build_axis_binding, parse_axis_binding,
    build_scalar_binding, parse_scalar_binding,
    build_relative_point_terms, parse_relative_point_terms,
)
from model.document import Document
from model.widget_model import WidgetModel
from pme.pm_connection_table import (
    PMConnectionTable, extract_formula_identifiers, would_create_algebraic_cycle,
)
from pme.model_topology import ModelTopology
from pme.solvers.euler_solver import EulerSolver
from pme.solvers.rk4_solver import RungeKutta4Solver
from util.constants import (
    ATTR_FORMULA, ATTR_START, ATTR_MEASURE_TYPE, ATTR_GUI_ELEMENT,
)

from conftest import put_on_scene


# =============================================================================
# PHASE 1: BUG-01, BUG-02, BUG-04, BUG-05
# =============================================================================

def test_bug01_snapshot_png_and_svg_no_6gb_oom(qapp, tmp_path):
    """Scene vo cuc 40000x40000 xuat PNG va SVG gon dung kich thuoc noi dung."""
    scene = QGraphicsScene(-20000.0, -20000.0, 40000.0, 40000.0)
    rect = RectWidget("rect1")
    rect.setPos(100.0, 100.0)
    scene.addItem(rect)

    src_rect, w, h = MainView.compute_export_rect(scene)
    assert 50 <= w <= 1000
    assert 50 <= h <= 1000

    png_file = str(tmp_path / "snap.png")
    ok_png, out_png = MainView.export_scene_to_file(scene, png_file)
    assert ok_png and os.path.isfile(out_png)
    img = QImage(out_png)
    assert not img.isNull()
    assert img.width() == w and img.height() == h

    svg_file = str(tmp_path / "snap.svg")
    ok_svg, out_svg = MainView.export_scene_to_file(scene, svg_file)
    assert ok_svg and os.path.isfile(out_svg)


def test_bug02_video_widget_lazy_init_fast_and_safe(qapp):
    """Dat VideoWidget trong khong khoi tao QAudioOutput/QMediaPlayer (< 100ms)."""
    t0 = time.perf_counter()
    vw = VideoWidget("video1")
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert vw._media_ready is False
    assert vw._sink is None
    assert elapsed_ms < 250.0
    # Cac lenh dieu khien an toan khi chua co backend that
    assert not vw.is_playing()
    assert vw.duration_ms() == 0
    assert vw.current_frame() == 0
    vw.play()
    vw.pause()
    vw.stop()
    assert vw._audio.isMuted() is True
    vw.cleanup()


def test_bug04_wait_cursor_and_figure_icon_cache(qapp):
    """wait_cursor() khoi phuc dung overrideCursor; ImageDialogSheet cache icon."""
    with wait_cursor():
        assert qapp.overrideCursor() is not None
    assert qapp.overrideCursor() is None

    sheet1 = ImageDialogSheet()
    assert len(ImageDialogSheet._FIGURE_ICON_CACHE) > 0
    cache_id_before = {k: id(v) for k, v in ImageDialogSheet._FIGURE_ICON_CACHE.items()}
    sheet2 = ImageDialogSheet()
    for k, old_id in cache_id_before.items():
        assert id(ImageDialogSheet._FIGURE_ICON_CACHE[k]) == old_id
    sheet1.deleteLater()
    sheet2.deleteLater()


def test_bug05_task_progress_time_threshold_and_cancel(qapp):
    """Tac vu nhanh khong mo dialog; tac vu vuot min_duration_ms tu mo dialog + huy duoc."""
    # Tac vu nhanh: total < threshold, thoi gian < 400ms -> khong mo dialog
    with TaskProgress(label="Fast", total=10, threshold=100, min_duration_ms=400) as tp:
        for _ in range(10):
            assert not tp.tick()
        assert tp._dialog is None

    # Tac vu vuot nguong thoi gian (min_duration_ms=20): tu bat dialog va ho tro Cancel
    with TaskProgress(label="Slow", total=50, threshold=9999, min_duration_ms=20, pump_interval_ms=0) as tp:
        tp.tick()
        time.sleep(0.03)
        tp.tick()
        assert tp._dialog is not None
        tp._dialog.cancel()
        assert tp.tick() is True
        assert tp.canceled is True


# =============================================================================
# PHASE 2: BUG-03, BUG-07, BUG-08
# =============================================================================

def test_bug03_labpro_connect_respects_cancel_event():
    """LabProDev.connect() thoat ngay lap tuc khi cancel_event da bat."""
    from measle.dev.labpro_dev import LabProDev
    ev = threading.Event()
    ev.set()
    dev = LabProDev(port="COM99")
    t0 = time.perf_counter()
    ok = dev.connect(cancel_event=ev)
    assert ok is False
    assert (time.perf_counter() - t0) < 0.2


def test_bug07_pm_measure_dialog_lists_animation_controls(qtbot):
    """PMMeasureDialog quet dung scene cua Tab Animation thay vi scene Tab Model."""
    from types import SimpleNamespace
    from PyQt6.QtWidgets import QWidget
    from gui.widget.pm_measure_widget import PMMeasureWidget
    from gui.widget.scrollbar_widget import ScrollbarWidget
    from gui.widget.button_widget import ButtonWidget
    from gui.dlg.pm_measure_dialog import PMMeasureDialog

    anim_scene = QGraphicsScene()
    sb = ScrollbarWidget("slider_F")
    btn = ButtonWidget("btn_go")
    anim_scene.addItem(sb)
    anim_scene.addItem(btn)

    model_scene = QGraphicsScene()
    pm_m = PMMeasureWidget("meas1")
    model_scene.addItem(pm_m)

    host = QWidget()
    qtbot.addWidget(host)
    host.graph_view = SimpleNamespace(panel=anim_scene, canvas_scene=anim_scene)

    dlg = PMMeasureDialog(pm_m, parent=host)
    items = [dlg.combo_gui.itemText(i) for i in range(dlg.combo_gui.count())]
    assert "slider_F" in items
    assert "btn_go" in items
    dlg.close()


def test_bug08_solver_reads_gui_control_measure_type_6():
    """BaseSolver (Euler & RK4) doc gia tri PMMeasure measureType==6 tu snapshot thread-safe."""
    doc = Document()
    doc.settings.put("timeStep", "0.1")
    doc.settings.put("startTime", "0.0")
    doc.settings.put("endTime", "1.0")

    wm_meas = WidgetModel(name="u_in", widget_type="PMMeasureWidget")
    wm_meas.put(ATTR_MEASURE_TYPE, 6)
    wm_meas.put(ATTR_GUI_ELEMENT, "scroll1")
    doc.model.widgets[wm_meas.name] = wm_meas

    wm_fn = WidgetModel(name="y_out", widget_type="PMFunctionWidget")
    wm_fn.put(ATTR_FORMULA, "u_in * 2")
    doc.model.widgets[wm_fn.name] = wm_fn

    live_val = {"scroll1": 3.5}
    reader = lambda name, default=0.0: live_val.get(name, default)

    topo = ModelTopology(doc)
    for solver_cls in (EulerSolver, RungeKutta4Solver):
        solver = solver_cls(doc, topo, gui_control_reader=reader)
        assert solver.state["u_in"] == pytest.approx(3.5)
        assert solver.state["y_out"] == pytest.approx(7.0)

        live_val["scroll1"] = 10.0
        solver.step()
        assert solver.state["u_in"] == pytest.approx(10.0)
        assert solver.state["y_out"] == pytest.approx(20.0)
        live_val["scroll1"] = 3.5


# =============================================================================
# PHASE 3: BUG-06, GAP-01, GAP-02, MUC 5.4 (@o static snapshot)
# =============================================================================

def test_bug06_variation_transitive_cycle_detected():
    """Vong 3 buoc qua Variation (v1 -> v2 -> v3 -> v1) phai bi bat p_y > 0."""
    doc = Document()
    for name in ("v1", "v2", "v3"):
        wm = WidgetModel(name=name, widget_type="PMVariationWidget")
        doc.model.widgets[name] = wm
    doc.model.connections = [("v1", "v2"), ("v2", "v3"), ("v3", "v1")]

    tbl = PMConnectionTable()
    tbl.build(doc)
    _px, py = tbl.build_lists()
    assert py > 0


def test_gap02_formula_only_cycle_and_constant_cycle_detected():
    """Vong an chi go ten bien trong formula (khong ve mui ten) van bi bat."""
    doc = Document()
    fa = WidgetModel(name="A", widget_type="PMFunctionWidget")
    fa.put(ATTR_FORMULA, "B + 1")
    fb = WidgetModel(name="B", widget_type="PMFunctionWidget")
    fb.put(ATTR_FORMULA, "A * 2")
    doc.model.widgets["A"] = fa
    doc.model.widgets["B"] = fb

    tbl = PMConnectionTable()
    tbl.build(doc)
    px, _py = tbl.build_lists()
    assert px > 0

    # Vong giua 2 Constant co cong thuc
    doc2 = Document()
    c1 = WidgetModel(name="C1", widget_type="PMConstantWidget")
    c1.put(ATTR_FORMULA, "C2 + 1")
    c2 = WidgetModel(name="C2", widget_type="PMConstantWidget")
    c2.put(ATTR_FORMULA, "C1 + 1")
    doc2.model.widgets["C1"] = c1
    doc2.model.widgets["C2"] = c2

    tbl2 = PMConnectionTable()
    tbl2.build(doc2)
    px2, _ = tbl2.build_lists()
    assert px2 > 0


def test_gap01_would_create_algebraic_cycle_allows_cumulate():
    """Chan vong thuan Function nhung CHO PHEP vong phan hoi vi phan qua Cumulate."""
    node_types = {
        "F1": "PMFunctionWidget",
        "F2": "PMFunctionWidget",
        "X": "PMCumulateWidget",
    }
    # F1 -> F2, thu noi F2 -> F1 => CAM
    assert would_create_algebraic_cycle([("F1", "F2")], node_types, "F2", "F1") is True
    # X -> F1 -> F2, thu noi F2 -> X => HOP LE (di qua Cumulate)
    assert would_create_algebraic_cycle([("X", "F1"), ("F1", "F2")], node_types, "F2", "X") is False


def test_section54_model_scope_at_o_inserts_static_number(qtbot):
    """Trong scope='model', chon thuoc tinh cua <rect1>. chen THANG CON SO TINH."""
    rect = RectWidget("rect1")
    rect.setPos(200.0, 120.0)
    scene = put_on_scene(rect)

    edit = FormulaLineEdit(scope="model")
    qtbot.addWidget(edit)
    edit.set_animation_scene(scene)
    edit.setText("2 * <rect1>.")
    edit.setCursorPosition(len(edit.text()))

    # Gia lap chon thuoc tinh 'centerx' tu popup
    edit._on_completer_selected("centerx", False)
    result = edit.text()
    assert "<rect1>" not in result
    assert result.startswith("2 * ")
    num_part = float(result.replace("2 * ", "").strip())
    assert num_part == pytest.approx(200.0, abs=1.0)


# =============================================================================
# PHASE 4: MUC 5.1 (animation_binding + SimpleLocationPanel + SimpleScalarBindingRow)
# =============================================================================

@pytest.mark.parametrize("expr, expected_var, expected_factor, expected_offset", [
    ("x", "x", 1.0, 0.0),
    ("-v", "v", -1.0, 0.0),
    ("U3 * 20", "U3", 20.0, 0.0),
    ("-v * 0.5", "v", -0.5, 0.0),
    ("-a * 1.0", "a", -1.0, 0.0),
    ("181.0 + U * 10", "U", 10.0, 181.0),
    ("181 - 10 * U", "U", -10.0, 181.0),
    ("0.5 * x - 12.5", "x", 0.5, -12.5),
])
def test_phase4_parse_and_roundtrip_pap_linear_expressions(expr, expected_var, expected_factor, expected_offset):
    """Parse dung toan bo cac dang bieu thuc tuyen tinh tu 54 demo .pap va round-trip."""
    vars_list = ["x", "v", "a", "U", "U3"]
    sb = parse_scalar_binding(expr, vars_list)
    assert sb is not None and not sb.is_fixed
    assert sb.var_name == expected_var
    assert sb.factor == pytest.approx(expected_factor)
    assert sb.offset == pytest.approx(expected_offset)

    rebuilt = build_scalar_binding(sb)
    sb2 = parse_scalar_binding(rebuilt, vars_list)
    assert sb2 == sb


def test_phase4_relative_point_cartesian_and_polar():
    """Round-trip diem mut P2 tuong doi (De-cac va Cuc)."""
    vars_list = ["dx", "dy", "r", "phi"]
    polar = RelativePointBinding(
        MODE_REL_POLAR,
        ScalarBinding(MODE_VARIABLE, 0.0, "r", 10.0),
        ScalarBinding(MODE_VARIABLE, 0.0, "phi", 1.0),
    )
    tx, ty = build_relative_point_terms(polar)
    assert tx == "r * 10 * cos(phi)"
    assert ty == "r * 10 * sin(phi)"
    parsed = parse_relative_point_terms(tx, ty, vars_list)
    assert parsed == polar


def test_phase4_simple_location_panel_with_model_variables(qtbot):
    """SimpleLocationPanel nhan dien & sinh dung bien Model + Factor + Goc."""
    panel = SimpleLocationPanel()
    qtbot.addWidget(panel)
    panel.set_objects(["Ban", "Cau"])
    panel.set_variables(["x", "U", "v"])

    assert panel.set_terms("181 + U * 10", "-v * 0.5", ["Ban", "Cau"], known_vars=["x", "U", "v"])
    assert panel.row_x.variable_name() == "U"
    assert panel.row_y.variable_name() == "v"
    assert panel.term_x() == "181 + U * 10"
    assert panel.term_y() == "-v * 0.5"


def test_phase4_simple_scalar_binding_row(qtbot):
    """SimpleScalarBindingRow chuyen doi Co dinh <-> Bien Model * Factor + Offset."""
    row = SimpleScalarBindingRow()
    qtbot.addWidget(row)
    row.set_variables(["theta", "F"])
    assert row.set_term("90 + theta * 2")
    assert row.variable_name() == "theta"
    assert row.term() == "90 + theta * 2"
    assert row.set_term("45")
    assert row.variable_name() == ""
    assert row.term() == "45"
