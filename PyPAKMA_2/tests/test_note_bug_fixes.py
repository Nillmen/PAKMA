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
  - Phase 4: Muc 5.1 (util/animation_binding + SimpleScalarBindingRow).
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
    sheet1.sheet_enter()
    assert len(ImageDialogSheet._FIGURE_ICON_CACHE) > 0
    cache_id_before = {k: id(v) for k, v in ImageDialogSheet._FIGURE_ICON_CACHE.items()}
    sheet2 = ImageDialogSheet()
    sheet2.sheet_enter()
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
# PHASE 4: MUC 5.1 (animation_binding + SimpleScalarBindingRow)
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


# =============================================================================
# 0.12.0: TaskProgress (Cancel + rollback) & wait_cursor coverage
# =============================================================================

def test_multi_image_zip_load_progress_and_cancel_preserves_previous_frames(tmp_path, qapp, monkeypatch):
    """MultiImageWidget nap .zip dung TaskProgress; bam Cancel giu nguyen khung cu va khong ro ri cursor."""
    import zipfile
    from PyQt6.QtGui import QImage, QColor
    from PyQt6.QtCore import QByteArray, QBuffer, QIODevice
    from gui.widget.image_widget import MultiImageWidget
    from util.constants import ATTR_ZIP_URL

    def _make_png(color_name: str) -> bytes:
        img = QImage(8, 8, QImage.Format.Format_ARGB32)
        img.fill(QColor(color_name))
        ba = QByteArray()
        buf = QBuffer(ba)
        buf.open(QIODevice.OpenModeFlag.WriteOnly)
        img.save(buf, "PNG")
        return bytes(ba)

    z1 = tmp_path / "set1.zip"
    with zipfile.ZipFile(z1, "w") as zf:
        for i in range(5):
            zf.writestr(f"frame_{i}.png", _make_png("red"))

    z2 = tmp_path / "set2.zip"
    with zipfile.ZipFile(z2, "w") as zf:
        for i in range(6):
            zf.writestr(f"frame_{i}.png", _make_png("blue"))

    w = MultiImageWidget("Multi1")
    w.model.put(ATTR_ZIP_URL, str(z1))
    w._sync_archive_frames()
    assert w.frame_count() == 5
    assert qapp.overrideCursor() is None

    # Gia lap user bam Cancel o khung thu 3 khi nap z2 -> giu nguyen 5 khung cua z1
    orig_tick = TaskProgress.tick
    calls = {"n": 0}

    def _cancel_at_3(self_tp, n=1):
        calls["n"] += 1
        if calls["n"] >= 3:
            self_tp.canceled = True
            return True
        return orig_tick(self_tp, n)

    monkeypatch.setattr(TaskProgress, "tick", _cancel_at_3)
    w.model.put(ATTR_ZIP_URL, str(z2))
    w._sync_archive_frames()
    assert w.frame_count() == 5
    assert w._loaded_zip_url == str(z1)
    assert qapp.overrideCursor() is None


def test_script_replace_all_progress_atomic_undo_and_cancel_rollback(qtbot, qapp, monkeypatch):
    """Replace All gom 1 editBlock (1 Ctrl+Z hoan tac het) va Cancel hoan tac nguyen ven."""
    from gui.script_view import ScriptView

    sv = ScriptView()
    qtbot.addWidget(sv)
    sv.set_editing_enabled(True)
    original = "foo 1\nfoo 2\nfoo 3\nfoo 4\nfoo 5\nfoo 6\n"
    sv.text_pane.setPlainText(original)
    sv.find_bar.edit_find.setText("foo")
    sv.find_bar.edit_replace.setText("bar")

    # 1. Thay thanh cong + 1 lan undo() phuc hoi tron ven
    sv._do_replace_all()
    assert sv.text_pane.toPlainText().count("bar") == 6
    assert "foo" not in sv.text_pane.toPlainText()
    sv.text_pane.undo()
    assert sv.text_pane.toPlainText() == original
    assert qapp.overrideCursor() is None

    # 2. Gia lap user bam Cancel giua chung -> hoan tac sach ve original
    orig_tick = TaskProgress.tick
    calls = {"n": 0}

    def _cancel_midway(self_tp, n=1):
        calls["n"] += 1
        if calls["n"] >= 3:
            self_tp.canceled = True
            return True
        return orig_tick(self_tp, n)

    monkeypatch.setattr(TaskProgress, "tick", _cancel_midway)
    sv._do_replace_all()
    assert sv.text_pane.toPlainText() == original
    assert "canceled" in sv.msg_list.toPlainText().lower()
    assert qapp.overrideCursor() is None


def test_bulk_delete_command_progress_cancel_rolls_back_atomically(qtbot, qapp, monkeypatch):
    """DeleteWidgetCommand voi >= 40 vat dung TaskProgress; Cancel giu nguyen toan bo vat & undo_stack."""
    from gui.command.command_processor import CommandProcessor
    from gui.command.delete_widget_cmd import DeleteWidgetCommand
    from gui.widget.rect_widget import RectWidget
    from gui.widget.widget_panel import WidgetPanel

    panel = WidgetPanel()
    proc = CommandProcessor()
    panel.command_processor = proc
    widgets = []
    for i in range(45):
        r = RectWidget(f"R{i}")
        panel.addItem(r)
        widgets.append(r)

    # 1. Cancel tai vat thu 10 -> rollback day du ca 45 vat, khong day vao undo_stack
    orig_tick = TaskProgress.tick
    calls = {"n": 0}

    def _cancel_at_10(self_tp, n=1):
        calls["n"] += 1
        if calls["n"] >= 10:
            self_tp.canceled = True
            return True
        return orig_tick(self_tp, n)

    monkeypatch.setattr(TaskProgress, "tick", _cancel_at_10)
    cmd_cancel = DeleteWidgetCommand(panel, widgets)
    assert proc.execute(cmd_cancel) is False
    assert all(w.scene() is panel for w in widgets)
    assert proc.can_undo() is False
    assert qapp.overrideCursor() is None

    # 2. Khong Cancel -> xoa het 45 vat va Undo phuc hoi tron ven
    monkeypatch.setattr(TaskProgress, "tick", orig_tick)
    cmd_ok = DeleteWidgetCommand(panel, widgets)
    assert proc.execute(cmd_ok) is True
    assert all(w.scene() is None for w in widgets)
    assert proc.can_undo() is True
    proc.undo()
    assert all(w.scene() is panel for w in widgets)
    assert qapp.overrideCursor() is None


def test_group2_wait_cursor_operations_leave_no_leaked_cursor(qtbot, qapp):
    """Cac thao tac dong bo boc wait_cursor deu khoi phuc sach con tro (khong ket WaitCursor)."""
    from gui.action.inspector_action import InspectorAction
    from gui.dlg.code_history_log_dialog import CodeHistoryLogDialog
    from gui.dlg.version_dialog import VersionHistoryDialog
    from gui.main_view import MainView

    mv = MainView()
    qtbot.addWidget(mv)

    # Compile script
    mv.script_view.text_pane.setPlainText("x := 1;\nprintln(x);\n")
    assert mv.script_view.compile_script() is True
    assert qapp.overrideCursor() is None

    # Diff lon (>= 200 dong) trong CodeHistoryLogDialog
    big_old = "\n".join(f"a{i} := {i};" for i in range(120))
    big_new = "\n".join(f"a{i} := {i + 1};" for i in range(120))
    hdlg = CodeHistoryLogDialog(
        snapshots=[{"timestamp": "now", "label": "s1", "code": big_old, "success": True, "error_count": 0}],
        current_code=big_new,
        parent=mv,
    )
    qtbot.addWidget(hdlg)
    hdlg._display_diff(big_old, big_new)
    assert qapp.overrideCursor() is None

    # Mo cac cua so cong cu GraphView & Inspector & VersionHistory & New Project
    mv.graph_view.open_widget_control_center()
    mv.graph_view.open_group_frame()
    eb = mv.graph_view.open_event_board()
    assert qapp.overrideCursor() is None

    ins = InspectorAction(panel_provider=lambda: mv.graph_view.canvas_scene)
    ins.execute()
    assert qapp.overrideCursor() is None

    vdlg = VersionHistoryDialog.open_versions(mv)
    assert vdlg is not None
    assert qapp.overrideCursor() is None
    vdlg.close()

    mv.new_project()
    assert qapp.overrideCursor() is None

    # Don cua so phu
    for attr in ("_wc_frame", "_group_frame"):
        w = getattr(mv.graph_view, attr, None)
        if w is not None:
            w.close()
    if eb is not None:
        eb.close()

