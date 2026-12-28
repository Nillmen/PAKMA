# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy cho gói tối ưu hiệu năng runtime animation (perf 0.13.0)."""
import time

import numpy as np
import pytest
from PyQt6.QtCore import QObject, QPointF, QRectF, pyqtSignal
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget

from gui.dlg.live_values_dialog import LiveValuesDialog
from gui.util.color_codec import to_qcolor
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.linear_gauge_widget import LinearGaugeWidget
from gui.widget.gauges.thermometer import ThermometerWidget
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.shapes import OvalWidget, RectWidget
from gui.widget.sim_status_badge import SimStatusBadge
from gui.widget.video_widget import VideoWidget
from gui.widget.widget_panel import WidgetPanel
from model.data_table import ModelDataTable
from model.document import Document
from model.widget_model import WidgetModel
from pme.model_parameters import ModelParameters
from pme.pme_engine import PMEEngine
from pme.pme_thread import PMEThread
from pme.solvers.euler_solver import EulerSolver
from pme.solvers.table_solver import TableSolver
from util import math_util, point_binding
from util.app_settings import AppSettings, KEY_LANGUAGE
from util.constants import (
    ATTR_BREAK_CONDITION,
    ATTR_BREAK_OPTION,
    ATTR_END_TIME,
    ATTR_POS_SOURCE,
    ATTR_START_TIME,
    ATTR_TERM_ANGLE,
    ATTR_TERM_X,
    ATTR_TIME_STEP,
    POS_SOURCE_POINTS,
    SIM_STATE_PAUSED,
    SIM_STATE_RUNNING,
    SIM_STATE_STOPPED,
)


def test_eval_math_term_zero_copy_shadowing_and_cache():
    math_util.clear_math_cache()
    # context (locals) phai che _SAFE_GLOBALS (globals)
    assert math_util.eval_math_term("e + min", {"e": 10, "min": 5}) == 15.0
    # Duong nhanh bien don trong context
    assert math_util.eval_math_term("t", {"t": 3.5}) == 3.5
    assert math_util.eval_math_term("flag", {"flag": True}) == 1.0
    # Cache theo chuoi goc (gom '^')
    assert math_util.eval_math_term("x^3", {"x": 2}) == 8.0
    assert "x^3" in math_util._COMPILE_CACHE
    # Cache loi cu phap (negative cache)
    assert math_util.eval_math_term("1 + * 2", {}) is None
    assert math_util._COMPILE_CACHE.get("1 + * 2") is math_util._COMPILE_ERROR
    # Khong cho phep builtins va khong co context van chay binh thuong
    assert math_util.eval_math_term("sin(0)") == 0.0
    assert math_util.eval_math_term("__import__('os')") is None
    assert math_util.eval_math_term("#ff00aa") == "#ff00aa"


def test_break_condition_skips_default_eval_and_honors_custom(monkeypatch):
    doc = Document()
    doc.settings.put(ATTR_BREAK_OPTION, 0)
    doc.settings.put(ATTR_END_TIME, "10.0")
    params = ModelParameters(doc.settings)
    assert params.has_custom_break_condition is False
    assert params.break_condition_string == "t > tEnde"

    solver = EulerSolver(doc)
    calls = []
    orig_eval = math_util.eval_math_term

    def _spy_eval(expr, ctx=None):
        calls.append(expr)
        return orig_eval(expr, ctx)

    monkeypatch.setattr("pme.solvers.base_solver.eval_math_term", _spy_eval)
    assert solver.is_finished() is False
    assert calls == []

    # Bat dieu kien dung tuy chinh -> phai danh gia
    doc.settings.put(ATTR_BREAK_OPTION, 1)
    doc.settings.put(ATTR_BREAK_CONDITION, "x > 5")
    solver2 = EulerSolver(doc)
    assert solver2.params.has_custom_break_condition is True
    solver2.state["x"] = 4.0
    assert solver2.is_finished() is False
    solver2.state["x"] = 6.0
    assert solver2.is_finished() is True
    assert len(calls) == 2


def test_table_solver_caches_times_arr_and_derived_nodes():
    doc = Document()
    doc.settings.put(ATTR_TIME_STEP, "0.5")
    doc.settings.put(ATTR_START_TIME, "0.0")
    table = ModelDataTable(
        columns=["t", "y"],
        rows=[[0.0, 0.0], [1.0, 10.0], [2.0, 20.0]],
        time_column="t",
        interpolate=True,
    )
    solver = TableSolver(doc, table)
    assert isinstance(solver._times_arr, np.ndarray)
    arr_id = id(solver._times_arr)
    t1, st1 = solver.step()
    assert id(solver._times_arr) == arr_id
    assert pytest.approx(t1, abs=1e-9) == 0.5
    assert pytest.approx(st1["y"], abs=1e-9) == 5.0
    assert isinstance(solver._derived_nodes, list)


def test_to_qcolor_hex_named_and_int():
    assert to_qcolor("#ff0000") == QColor("#ff0000")
    assert to_qcolor("blue") == QColor("blue")
    c_int = to_qcolor(str(0xFF112233))
    assert (c_int.red(), c_int.green(), c_int.blue(), c_int.alpha()) == (0x11, 0x22, 0x33, 0xFF)
    assert to_qcolor(None, "fallback") == "fallback"


def test_app_settings_cache_language_bypass_and_store_swap():
    class CountingStore:
        def __init__(self, initial=None):
            self.data = dict(initial or {})
            self.reads = 0

        def value(self, key, default=None):
            self.reads += 1
            return self.data.get(key, default)

        def setValue(self, key, value):
            self.data[key] = value

        def remove(self, key):
            self.data.pop(key, None)

        def sync(self):
            pass

    s1 = CountingStore({"ui_font_size": 11, KEY_LANGUAGE: "en"})
    cfg = AppSettings(store=s1)
    assert cfg.get("ui_font_size", 10) == 11
    assert cfg.get("ui_font_size", 10) == 11
    assert s1.reads == 1

    cfg.set("ui_font_size", 14)
    assert cfg.get("ui_font_size", 10) == 14
    assert s1.reads == 1

    # KEY_LANGUAGE khong duoc cache (I18nManager ghi truc tiep vao store)
    assert cfg.language() == "en"
    s1.data[KEY_LANGUAGE] = "vi"
    assert cfg.language() == "vi"

    # Doi store -> xoa cache
    s2 = CountingStore({"ui_font_size": 9})
    cfg._store = s2
    assert cfg.get("ui_font_size", 10) == 9
    assert s2.reads == 1


def test_eval_bound_term_placeholder_does_not_poison_compile_cache(qtbot):
    panel = WidgetPanel()
    ball = OvalWidget("Ball")
    follower = RectWidget("Follower")
    panel.addItem(ball)
    panel.addItem(follower)

    math_util.clear_math_cache()
    for i in range(50):
        ball.setPos(float(i * 3.7), 0.0)
        val = follower._eval_bound_term("<Ball>.centerx + 10", {}, is_x=True)
        cx = ball.get_anchor_scene_pos("centerx").x()
        assert pytest.approx(val, abs=1e-6) == cx + 10.0
    assert len(math_util._COMPILE_CACHE) <= 2

    # Tham chieu tran khong tao entry cache moi
    math_util.clear_math_cache()
    ball.setPos(42.5, 0.0)
    val_bare = follower._eval_bound_term("<Ball>.centerx", {}, is_x=True)
    assert pytest.approx(val_bare, abs=1e-6) == ball.get_anchor_scene_pos("centerx").x()
    assert len(math_util._COMPILE_CACHE) == 0


def test_widget_angle_arrow_and_point_binding_noop_guards(qtbot, monkeypatch):
    panel = WidgetPanel()
    r = RectWidget("Box")
    r.model.put(ATTR_TERM_ANGLE, "0.5")
    panel.addItem(r)

    angle_calls = []
    orig_set_angle = r.set_angle_rad

    def _spy_angle(a):
        angle_calls.append(a)
        orig_set_angle(a)

    monkeypatch.setattr(r, "set_angle_rad", _spy_angle)
    r.apply_simulation_step(0.0, {"t": 0.0})
    r.apply_simulation_step(0.1, {"t": 0.1})
    assert pytest.approx(r.angle_rad, abs=1e-9) == 0.5
    assert len(angle_calls) == 1

    arr = ArrowWidget("Vec")
    panel.addItem(arr)
    assert arr.set_endpoints(QPointF(10.0, 20.0), QPointF(80.0, 40.0)) is True
    assert arr.set_endpoints(QPointF(10.0, 20.0), QPointF(80.0, 40.0)) is False
    assert arr.set_endpoints(QPointF(10.0, 20.0), QPointF(90.0, 40.0)) is True

    pb = RectWidget("PB")
    pb.model.put(ATTR_POS_SOURCE, POS_SOURCE_POINTS)
    pb.model.put("p1_mode", point_binding.MODE_ABSOLUTE)
    pb.model.put("p1_var_x", "x")
    pb.model.put("p1_y", 20.0)
    pb.model.put("p2_mode", point_binding.MODE_ABSOLUTE)
    pb.model.put("p2_x", 200.0)
    pb.model.put("p2_y", 100.0)
    panel.addItem(pb)
    assert pb._apply_point_binding_live({"x": 50.0}) is True
    assert pb._apply_point_binding_live({"x": 50.0}) is False

    # resolve_point_live khong doc null_point khi mode != absolute
    null_calls = []
    monkeypatch.setattr(point_binding, "null_point_value", lambda *a, **kw: null_calls.append(1))
    wm = WidgetModel()
    wm.put("x", 10.0)
    wm.put("y", 10.0)
    wm.put("width", 40.0)
    wm.put("height", 40.0)
    wm.put("p1_mode", point_binding.MODE_FIXED)
    point_binding.resolve_point_live(wm, "P1", lambda t, ref: None)
    assert null_calls == []


def test_gauges_tiny_tick_spacing_no_hang_and_set_value_guard(qtbot, monkeypatch):
    img = QImage(320, 260, QImage.Format.Format_ARGB32)
    opt = QStyleOptionGraphicsItem()
    # Warm up offscreen font cache before timing so first-draw font scan doesn't flake
    _wp = QPainter(img)
    _wp.drawText(0, 0, "0")
    _wp.end()
    for cls in (AnalogGaugeWidget, LinearGaugeWidget, ThermometerWidget):
        g = cls("G")
        g.min_val = 0.0
        g.max_val = 100.0
        if hasattr(g, "tick_spacing"):
            g.tick_spacing = 1e-6
        if g.model is not None:
            g.model.put("tickstep", 1e-6)
            g.model.put("min", 0.0)
            g.model.put("max", 100.0)
        painter = QPainter(img)
        t0 = time.perf_counter()
        g.paint(painter, opt, None)
        elapsed = time.perf_counter() - t0
        painter.end()
        assert elapsed < 0.5, f"{cls.__name__} took {elapsed:.3f}s"

    g = AnalogGaugeWidget("AG")
    puts = []
    orig_put = g.model.put

    def _spy_put(k, v):
        if k == "value":
            puts.append(v)
        return orig_put(k, v)

    monkeypatch.setattr(g.model, "put", _spy_put)
    g.set_value(42.0)
    g.set_value(42.0)
    assert puts == [42.0]


def test_graph_widget_incremental_path_cache_and_no_dot_skip(qtbot, monkeypatch):
    gw = GraphWidget("Plot")
    gw.setRect(QRectF(-160, -110, 320, 220))
    scale = gw.scales[0]
    scale.x_min, scale.x_max = 0.0, 20.0
    scale.y_min, scale.y_max = 0.0, 20.0
    scale.auto_scale = False
    curve = gw.curves[0] if gw.curves else gw.add_curve("c1")
    curve.lines_on = True
    curve.dot_shape = 11  # SHAPE_NO_DOT
    for i in range(10):
        gw.add_point(0, float(i), float(i))

    marker_calls = []
    monkeypatch.setattr(gw, "_draw_marker_geom", lambda *a, **kw: marker_calls.append(1))

    img = QImage(360, 260, QImage.Format.Format_ARGB32)
    opt = QStyleOptionGraphicsItem()

    def _paint():
        p = QPainter(img)
        p.translate(180, 130)
        gw.paint(p, opt, None)
        p.end()

    _paint()
    assert marker_calls == []
    assert curve._cached_path is not None
    assert curve._cached_path_len == 10
    path_id_1 = id(curve._cached_path)

    for i in range(10, 15):
        gw.add_point(0, float(i), float(i))
    _paint()
    assert id(curve._cached_path) == path_id_1
    assert curve._cached_path_len == 15

    # Doi bien truc -> dung lai path moi
    scale.x_max = 100.0
    _paint()
    assert id(curve._cached_path) != path_id_1

    gw.reset_graph()
    assert curve._cached_path is None

    # GraphScale.update_auto_bounds bo qua _compute_auto_axis khi diem nam trong bien
    scale.auto_scale = True
    scale.reset_auto_bounds()
    compute_calls = []
    orig_compute = scale._compute_auto_axis

    def _spy_compute(*a, **kw):
        compute_calls.append(1)
        return orig_compute(*a, **kw)

    monkeypatch.setattr(scale, "_compute_auto_axis", _spy_compute)
    scale.update_auto_bounds(0.0, 0.0)
    scale.update_auto_bounds(10.0, 10.0)
    n_after_expand = len(compute_calls)
    scale.update_auto_bounds(5.0, 5.0)
    assert len(compute_calls) == n_after_expand


def test_sim_status_badge_and_live_values_hidden_guard(qtbot, monkeypatch):
    class DummyParent(QWidget):
        def __init__(self):
            super().__init__()
            self.repos = 0

        def _reposition_floating(self):
            self.repos += 1

    parent = DummyParent()
    qtbot.addWidget(parent)
    parent.show()
    badge = SimStatusBadge(parent)

    polish_calls = []
    style = badge.style()
    orig_polish = style.polish

    def _spy_polish(w):
        polish_calls.append(w)
        return orig_polish(w)

    monkeypatch.setattr(style, "polish", _spy_polish)
    badge.update_status(SIM_STATE_RUNNING, 0.10)
    assert len(polish_calls) == 1
    assert parent.repos == 1

    # Cung chuoi hien thi "0.10s" -> khong polish, khong reposition
    badge.update_time(0.101)
    assert len(polish_calls) == 1
    assert parent.repos == 1

    # Doi so t -> van khong polish lai QSS
    badge.update_time(0.25)
    assert len(polish_calls) == 1

    # Doi sang PAUSED -> polish lai 1 lan
    badge.update_status(SIM_STATE_PAUSED, 0.25)
    assert len(polish_calls) == 2

    # LiveValuesDialog: khong con _step_indexes va ngung ghi khi hide()
    class FakeEngine(QObject):
        step_dispatched = pyqtSignal(float, dict)
        state_changed = pyqtSignal(str)
        simulation_finished = pyqtSignal()

        def __init__(self):
            super().__init__()
            self.doc = Document()
            self.solver = None
            self.trace_buffer = type("TB", (), {"snapshots": []})()

    eng = FakeEngine()
    dlg = LiveValuesDialog(eng)
    qtbot.addWidget(dlg)
    assert not hasattr(dlg, "_step_indexes")
    dlg.show()
    dlg.hide()
    eng.step_dispatched.emit(0.1, {"x": 1.0})
    assert len(dlg._snapshots) == 0
    dlg.show()
    eng.step_dispatched.emit(0.2, {"x": 2.0})
    assert len(dlg._snapshots) == 1


def test_pme_engine_pause_backlog_stamp_cache_and_video_seek(qtbot, monkeypatch):
    doc = Document()
    solver = EulerSolver(doc)
    thread = PMEThread(solver, emit_initial=False, use_batch_queue=True)
    thread.running = True
    gen0 = thread.generation
    for i in range(5):
        thread._publish_step(i * 0.1, {"t": i * 0.1})

    eng = PMEEngine(doc)
    eng.thread = thread
    eng.state = SIM_STATE_RUNNING
    eng.pause()
    assert eng.state == SIM_STATE_PAUSED
    # Signal cu voi gen0 bi bo qua, khong day trace_buffer len
    eng._on_steps_ready(gen0)
    assert eng.trace_buffer.size() == 0
    thread.running = False

    # Stamp cache: them item _is_stamp=True khong lam vo _referrers_cache
    panel = WidgetPanel()
    box = RectWidget("Box")
    follower = RectWidget("Follower")
    follower.model.put(ATTR_TERM_X, "<Box>.centerx + 5")
    panel.addItem(box)
    panel.addItem(follower)

    scan_calls = []
    orig_has_ref = eng._has_object_ref_terms

    def _spy_has_ref(it):
        scan_calls.append(it)
        return orig_has_ref(it)

    monkeypatch.setattr(eng, "_has_object_ref_terms", _spy_has_ref)
    items = [box, follower]
    _, refs1, _ = eng._get_scene_cache(items)
    n_scans = len(scan_calls)

    stamp_stub = type("Stamp", (), {"_is_stamp": True})()
    _, refs2, _ = eng._get_scene_cache(items + [stamp_stub])
    assert refs2 is refs1
    assert len(scan_calls) == n_scans

    # VideoWidget.seek_simulation_time bo qua cac lan seek trung / lech < 8ms
    class StubPlayer:
        def __init__(self):
            self.positions = []
            self._playing = False

        def isPlaying(self):
            return self._playing

        def setPosition(self, ms):
            self.positions.append(ms)

        def pause(self):
            self._playing = False

        def setPlaybackRate(self, rate):
            pass

        def duration(self):
            return 10000

        def setSource(self, url):
            pass

    vid = VideoWidget("Vid")
    stub = StubPlayer()
    vid._player = stub
    vid._resolved_path = "dummy.mp4"
    vid._invalid = False
    vid._autoplay = True
    vid._loop = False
    vid.seek_simulation_time(1.0, t0=0.0)
    vid.seek_simulation_time(1.0, t0=0.0)
    vid.seek_simulation_time(1.002, t0=0.0)
    assert stub.positions == [1000]
    vid.seek_simulation_time(1.05, t0=0.0)
    assert stub.positions == [1000, 1050]
    vid.stop()
    vid.seek_simulation_time(1.05, t0=0.0)
    assert stub.positions[-1] == 1050
