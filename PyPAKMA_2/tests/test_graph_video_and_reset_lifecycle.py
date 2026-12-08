# -*- coding: utf-8 -*-
"""Hồi quy toàn diện cho 3 trụ cột (GraphScale/Ticks, VideoWidget Lifecycle, Reset Leaks).

  1. GraphScale autoscaling không tự sinh miền âm cho dữ liệu >= 0, tôn trọng
     biên thiết kế khi Reset / khi chỉnh sửa SkalenProperties, và giữ bước chia +
     lưới đẹp (bội tròn của bước đã đặt thay vì nhảy cóc lẻ hay mất lưới).
  2. VideoWidget đồng bộ hoàn chỉnh với vòng đời Animation (Design Mode đứng yên
     tại Start frame, Run/Pause/Resume/Stop/Finish/Reset/Replay/Step hoạt động đúng).
  3. Khắc phục rò rỉ trạng thái sau khi dừng/reset trên ClockWidget, ResistorChainWidget,
     MultiVectorWidget, Widget cache (_anim_last_value/_text), AbstractGaugeWidget,
     PMEEngine.user_overrides (MouseMeasureWidget + kéo thanh trượt giữa chừng),
     và nút Reset thông minh trên thanh công cụ chính.
"""
import math
import pytest

from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter

from conftest import put_on_scene
from gui.widget.graphwidget.graph_scale import GraphScale
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.video_widget import VideoWidget
from gui.widget.clock_widget import ClockWidget
from gui.widget.resistor_chain_widget import ResistorChainWidget
from gui.widget.multi_vector_widget import MultiVectorWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.thermometer import ThermometerWidget
from gui.widget.mouse_measure_widget import MouseMeasureWidget
from gui.widget.widget_panel import WidgetPanel
from gui.pme_view_bridge import PMEViewBridge
from gui.main_view import MainView
from model.document import Document
from pme.pme_engine import PMEEngine
from util.constants import (
    ATTR_COUNT,
    ATTR_FROM_X,
    ATTR_FROM_Y,
    ATTR_TO_X,
    ATTR_TO_Y,
    ATTR_TERM_VALUE,
    ATTR_TERM_X,
    ATTR_TERM_Y,
    ATTR_VIDEO_AUTOPLAY,
    ATTR_VIDEO_LOOP,
    ATTR_VIDEO_MUTE,
    ATTR_VIDEO_START_FRAME,
    SIM_STATE_PAUSED,
    SIM_STATE_RUNNING,
    SIM_STATE_STOPPED,
)


# ---------------------------------------------------------------------------
# 1. GraphScale autoscaling, nice-multiple ticks, and Reset / Properties sync
# ---------------------------------------------------------------------------
def test_graph_autoscale_non_negative_never_creates_negative_region():
    """Dữ liệu >= 0 (dù design min = 0 hay -10) KHÔNG BAO GIỜ mở thêm phần âm."""
    scale = GraphScale("s1")
    scale.x_min, scale.x_max = 0.0, 10.0
    scale.y_min, scale.y_max = 0.0, 10.0
    scale.auto_scale = True

    for i in range(101):
        t = i * 0.1
        y = 2.0 * t
        scale.update_auto_bounds(t, y)
        assert scale.x_min >= 0.0, f"x_min bị âm tại t={t}: {scale.x_min}"
        assert scale.y_min >= 0.0, f"y_min bị âm tại t={t}: {scale.y_min}"

    assert scale.x_min == pytest.approx(0.0)
    assert scale.x_max == pytest.approx(10.0)
    assert scale.y_min == pytest.approx(0.0)
    assert scale.y_max == pytest.approx(20.0)


def test_graph_autoscale_tiny_negative_fp_noise_stays_zero():
    """Sai số dấu phẩy động -1e-16 cạnh dữ liệu dương không làm nảy trục âm."""
    scale = GraphScale("s1")
    scale.x_min, scale.x_max = 0.0, 5.0
    scale.y_min, scale.y_max = 0.0, 10.0
    scale.auto_scale = True

    scale.update_auto_bounds(0.0, 10.0)
    scale.update_auto_bounds(1.0, -1e-16)
    assert scale.y_min == pytest.approx(0.0)
    assert scale.y_max == pytest.approx(10.0)


def test_graph_autoscale_expands_cleanly_for_negative_and_mixed_data():
    """Dữ liệu thực sự âm / hỗn hợp phải mở tròn mốc đẹp sang miền âm."""
    s_neg = GraphScale("neg")
    s_neg.auto_scale = True
    s_neg.update_auto_bounds(0.0, 0.0)
    s_neg.update_auto_bounds(2.0, -9.8)
    assert s_neg.x_min == pytest.approx(0.0)
    assert s_neg.x_max == pytest.approx(2.0)
    assert s_neg.y_min == pytest.approx(-10.0)
    assert s_neg.y_max == pytest.approx(0.0)

    s_mix = GraphScale("mix")
    s_mix.auto_scale = True
    s_mix.update_auto_bounds(-3.2, -1.4)
    s_mix.update_auto_bounds(4.7, 2.3)
    assert s_mix.x_min == pytest.approx(-4.0)
    assert s_mix.x_max == pytest.approx(5.0)
    assert s_mix.y_min == pytest.approx(-1.5)
    assert s_mix.y_max == pytest.approx(2.5)


def test_graph_effective_step_uses_clean_multiples_and_keeps_grid(qtbot):
    """Bước chia dày (như nhập nhầm 0.01 hay 0.2 trên 0..10) nâng theo bội tròn {1,2,5}*10^k."""
    g = GraphWidget("g_step", width=280.0, height=190.0)
    s = g.scales[0]
    s.x_min, s.x_max = 0.0, 10.0
    s.y_min, s.y_max = 0.0, 20.0
    fm = QFontMetrics(QFont("Segoe UI", 8))
    pr = g.get_plot_rect()

    # Bước hợp lý (x_step = 2.0) -> giữ NGUYÊN 100%
    s.x_step = 2.0
    assert GraphWidget._effective_axis_step(s, True, pr.width(), fm) == pytest.approx(2.0)

    # Bước nhập nhầm quá nhỏ (x_step = 0.01) -> bội tròn 2.0 hoặc 5.0 (KHÔNG ra 1.7 / 3.4)
    s.x_step = 0.01
    eff = GraphWidget._effective_axis_step(s, True, pr.width(), fm)
    assert eff in (pytest.approx(1.0), pytest.approx(2.0), pytest.approx(5.0))
    # Tỉ số eff / base phải là bội nguyên đẹp
    ratio = eff / s.x_step
    assert math.isclose(ratio, round(ratio), abs_tol=1e-6)

    # Vẽ thực tế với x_step=0.01 vẫn vẽ được lưới và nhãn rõ ràng, không đè nhau
    r = g.rect()
    img = QImage(int(r.width()) + 16, int(r.height()) + 16, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.translate(8 - r.left(), 8 - r.top())
    g.paint(p, None)
    p.end()
    rects = g._last_label_rects
    assert len(rects) >= 4
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            assert not rects[i].intersects(rects[j])


def test_graph_reset_restores_design_bounds_and_properties_edit_applies_immediately(qtbot):
    """reset_graph() khôi phục biên thiết kế; sửa min/max trong Properties áp dụng ngay."""
    g = GraphWidget("g_reset")
    s = g.scales[0]
    s.x_min, s.x_max = 0.0, 5.0
    s.y_min, s.y_max = 0.0, 10.0
    s.auto_scale = True
    g.sync_to_model()
    g.sync_from_model()

    # Chạy mô phỏng mở rộng biên lên x=25, y=50
    g.add_point(0, 0.0, 0.0)
    g.add_point(0, 25.0, 50.0)
    assert g.scales[0].x_max == pytest.approx(25.0)
    assert g.scales[0].y_max == pytest.approx(50.0)

    # Mở Properties và đổi x_min=2, x_max=12 (vẫn bật Autoscaling) -> áp ngay thay vì giữ 25!
    pd = g.create_property_dialog()
    qtbot.addWidget(pd)
    sheet = pd.sheets[0]
    sheet.scales[0].x_min = 2.0
    sheet.scales[0].x_max = 12.0
    sheet.save_properties(g.model)
    assert g.scales[0].x_min == pytest.approx(2.0)
    assert g.scales[0].x_max == pytest.approx(12.0)
    assert len(g.curves[0].points) == 2  # vẫn giữ dữ liệu đường cong đã vẽ

    # Chạy lại mở rộng rồi gọi reset_graph() -> xóa điểm VÀ khôi phục biên thiết kế [2..12]
    g.add_point(0, 40.0, 80.0)
    assert g.scales[0].x_max == pytest.approx(40.0)
    g.reset_graph()
    assert len(g.curves[0].points) == 0
    assert g.scales[0].x_min == pytest.approx(2.0)
    assert g.scales[0].x_max == pytest.approx(12.0)
    assert g.scales[0].y_min == pytest.approx(0.0)
    assert g.scales[0].y_max == pytest.approx(10.0)


# ---------------------------------------------------------------------------
# 2. VideoWidget lifecycle synchronization with Animation
# ---------------------------------------------------------------------------
class _FakeMediaPlayer:
    def __init__(self, duration: int = 10000):
        self.calls = []
        self._playing = False
        self._pos = 0
        self._duration = duration
        self._rate = 1.0

    def setLoops(self, loops):
        self.calls.append(("loops", loops))

    def setPlaybackRate(self, rate: float):
        self.calls.append(("rate", float(rate)))
        self._rate = float(rate)

    def playbackRate(self) -> float:
        return self._rate

    def setPosition(self, ms: int):
        self.calls.append(("pos", ms))
        self._pos = ms

    def play(self):
        self.calls.append(("play",))
        self._playing = True

    def pause(self):
        self.calls.append(("pause",))
        self._playing = False

    def isPlaying(self) -> bool:
        return self._playing

    def duration(self) -> int:
        return self._duration

    def position(self) -> int:
        return self._pos

    def metaData(self):
        return None


class _FakeStatus:
    def __init__(self, name: str):
        self.name = name


def test_video_widget_stays_paused_in_design_mode_and_syncs_with_simulation(qtbot):
    """Video KHÔNG tự chạy trong Design Mode; đồng bộ Start/Pause/Resume/Stop/Replay."""
    v = VideoWidget("vid1")
    put_on_scene(v)
    player = _FakeMediaPlayer(duration=10000)
    v._player = player
    v._resolved_path = "demo.mp4"
    v._invalid = False
    v._autoplay = True
    v._mute = False
    v.model.put(ATTR_VIDEO_AUTOPLAY, 1)
    v.model.put(ATTR_VIDEO_START_FRAME, 0)

    # LoadedMedia trong Design Mode -> đứng yên tại poster (0 ms), KHÔNG gọi play()
    v._on_media_status(_FakeStatus("LoadedMedia"))
    assert ("pos", 0) in player.calls
    assert ("play",) not in player.calls
    assert not v.is_playing()

    # Run (start) -> phát từ Start frame (0 ms) và mở âm thanh theo cấu hình
    player.calls.clear()
    v.on_simulation_start()
    assert v.is_playing()
    assert ("pos", 0) in player.calls
    assert ("play",) in player.calls
    assert v._audio.isMuted() is False

    # Pause -> tạm dừng
    v.on_simulation_pause()
    assert not v.is_playing()

    # Resume -> phát tiếp
    v.on_simulation_resume()
    assert v.is_playing()

    # Replay / Single-step seek -> tua đúng mốc t=2.5s (2500 ms) rồi pause
    player.calls.clear()
    v.seek_simulation_time(2.5, t0=0.0)
    assert player.position() == 2500
    assert not v.is_playing()
    assert player.calls[-1] == ("pause",)  # Qt 6.11: pause() phải gọi SAU setPosition()

    # Stop / Reset -> ngắt tiếng, tua về Start frame (kể cả start_frame == 0!) và dừng
    player.calls.clear()
    v.on_simulation_stop()
    assert not v.is_playing()
    assert v._audio.isMuted() is True
    assert player.position() == 0
    assert player.calls[-2:] == [("pos", 0), ("pause",)]


def test_video_widget_unchecked_autoplay_does_not_play_on_run(qtbot):
    """Tắt 'Play with animation' -> bấm Run không tự phát video."""
    v = VideoWidget("vid2")
    put_on_scene(v)
    player = _FakeMediaPlayer(duration=5000)
    v._player = player
    v._resolved_path = "demo.mp4"
    v._invalid = False
    v._autoplay = False

    v.on_simulation_start()
    assert not v.is_playing()
    assert ("play",) not in player.calls


# ---------------------------------------------------------------------------
# 3. Widget & Engine Reset Leaks + Smart Toolbar Reset Button
# ---------------------------------------------------------------------------
def test_clock_and_resistor_chain_reset_runtime_value_on_restore(qtbot):
    """Clock và ResistorChain có valueterm vẫn phải reset về trạng thái thiết kế khi dừng."""
    panel = WidgetPanel()
    clk = ClockWidget("clk1")
    clk.model.put(ATTR_TERM_VALUE, "t")
    rc = ResistorChainWidget("rc1")
    rc.model.put(ATTR_COUNT, 4)
    rc.model.put(ATTR_TERM_VALUE, "n")
    panel.addItem(clk)
    panel.addItem(rc)

    snap = panel.snapshot_design_state()
    clk.apply_simulation_step(5.0, {"t": 5.0})
    rc.apply_simulation_step(5.0, {"n": 12})
    assert clk._var_value == pytest.approx(5.0)
    assert rc.segment_count() == 12

    panel.restore_design_state(snap)
    assert clk._var_value is None
    assert rc._var_count is None
    assert rc.segment_count() == 4


def test_multi_vector_does_not_drift_permanently_after_simulation(qtbot):
    """MultiVectorWidget chạy x1-script hoặc bị Event Board/PASCL dời vị trí không cộng dồn pos() vào x1/y1/x2/y2."""
    panel = WidgetPanel()
    mv = MultiVectorWidget("mv1")
    mv.model.put(ATTR_FROM_X, 10.0)
    mv.model.put(ATTR_FROM_Y, 20.0)
    mv.model.put(ATTR_TO_X, 110.0)
    mv.model.put(ATTR_TO_Y, 20.0)
    mv.model.put("x1-script", "10 + t * 50")
    mv.update_from_model()
    panel.addItem(mv)

    snap = panel.snapshot_design_state()
    mv.apply_simulation_step(2.0, {"t": 2.0})
    assert getattr(mv, "_has_runtime_geometry", False) is True
    assert mv._p_from.x() == pytest.approx(110.0)

    # Kể cả khi pos() bị lệch trong phiên chạy cùng với _has_runtime_geometry
    mv.setPos(50.0, 30.0)
    panel.restore_design_state(snap)
    assert mv.pos() == QPointF(0.0, 0.0)
    assert mv._p_from.x() == pytest.approx(10.0)
    assert float(mv.model.get(ATTR_FROM_X)) == pytest.approx(10.0)
    assert float(mv.model.get(ATTR_FROM_Y)) == pytest.approx(20.0)
    assert float(mv.model.get(ATTR_TO_X)) == pytest.approx(110.0)
    assert float(mv.model.get(ATTR_TO_Y)) == pytest.approx(20.0)

    # Kể cả khi Event Board / PASCL gọi setPos trực tiếp mà không đặt _has_runtime_geometry
    mv.setPos(75.0, -40.0)
    panel.restore_design_state(snap)
    assert mv.pos() == QPointF(0.0, 0.0)
    assert float(mv.model.get(ATTR_FROM_X)) == pytest.approx(10.0)
    assert float(mv.model.get(ATTR_FROM_Y)) == pytest.approx(20.0)

    # Trong Design Mode bình thường: kéo thả rồi mở/lưu Properties vẫn gộp độ dời thiết kế đúng
    mv.setPos(20.0, 30.0)
    mv.update_from_model()
    assert mv.pos() == QPointF(0.0, 0.0)
    assert float(mv.model.get(ATTR_FROM_X)) == pytest.approx(30.0)
    assert float(mv.model.get(ATTR_FROM_Y)) == pytest.approx(50.0)


def test_legacy_gauge_without_value_key_resets_to_default_and_clears_anim_cache(qtbot):
    """Gauge không có khóa 'value' trong model.data vẫn reset về _default_value và xóa _anim_last_value."""
    panel = WidgetPanel()
    ag = AnalogGaugeWidget("ag1")
    th = ThermometerWidget("th1")
    # Giả lập file .pap cũ thiếu khóa 'value'
    ag.model.remove("value")
    th.model.remove("value")
    ag.model.put(ATTR_TERM_VALUE, "v")
    th.model.put(ATTR_TERM_VALUE, "temp")
    panel.addItem(ag)
    panel.addItem(th)

    default_ag = ag._default_value
    default_th = th._default_value
    snap = panel.snapshot_design_state()

    ag.apply_simulation_step(1.0, {"v": 88.0})
    th.apply_simulation_step(1.0, {"temp": 95.0})
    assert ag.value == pytest.approx(88.0)
    assert th.value == pytest.approx(95.0)
    assert hasattr(ag, "_anim_last_value")

    panel.restore_design_state(snap)
    assert ag.value == pytest.approx(default_ag)
    assert th.value == pytest.approx(default_th)
    assert not hasattr(ag, "_anim_last_value")
    assert not hasattr(ag, "_anim_last_text")


def test_engine_restores_user_overrides_on_stop_and_clears_on_set_document(qtbot):
    """Giá trị thiết kế trước khi chạy được giữ; override sinh ra trong lúc chạy (MouseMeasure/drag) bị dọn."""
    doc = Document()
    eng = PMEEngine(doc)

    # Trước khi chạy (Design Mode): người dùng đặt thanh trượt v0 = 25
    eng.update_variable("v0", 25.0)
    eng._snapshot_design_overrides()

    # Trong phiên chạy: MouseMeasure ghi mouse1_x và người dùng kéo v0 = 80
    eng.state = SIM_STATE_RUNNING
    eng.update_variable("v0", 80.0)
    eng.update_variable("mouse1_x", 123.5)
    eng.update_variable("mouse1_y", 45.0)
    assert eng.user_overrides["v0"] == pytest.approx(80.0)
    assert eng.user_overrides["mouse1_x"] == pytest.approx(123.5)

    # Khi dừng / kết thúc: v0 về 25, biến chuột runtime biến mất
    eng.stop()
    assert eng.user_overrides.get("v0") == pytest.approx(25.0)
    assert "mouse1_x" not in eng.user_overrides
    assert "mouse1_y" not in eng.user_overrides

    # Chuyển tài liệu mới: dọn trắng toàn bộ user_overrides cũ
    eng.set_document(Document())
    assert not getattr(eng, "user_overrides", {})


def test_toolbar_reset_enabled_when_graph_has_curve_and_clears_on_reset(qtbot):
    """Sau khi chạy xong còn đường cong trên Graph -> nút Reset bật; bấm Reset -> xóa sạch và tắt nút."""
    view = MainView()
    qtbot.addWidget(view)

    # Thêm GraphWidget lên animation canvas và vẽ vài điểm như vừa chạy xong
    g = GraphWidget("g_toolbar")
    g.scales[0].x_min, g.scales[0].x_max = 0.0, 5.0
    g.scales[0].auto_scale = True
    g.sync_to_model()
    g.sync_from_model()
    view.graph_view.canvas_scene.addItem(g)

    # Lúc chưa có dữ liệu vẽ: nút Reset tắt
    view._refresh_run_controls(SIM_STATE_STOPPED)
    assert not view.reset_action.isEnabled()

    # Sau mô phỏng: có điểm vẽ & autoscale mở lên 15 -> Reset phải BẬT dù engine đã STOPPED
    g.add_point(0, 0.0, 0.0)
    g.add_point(0, 15.0, 30.0)
    view._refresh_run_controls(SIM_STATE_STOPPED)
    assert view.reset_action.isEnabled()

    # Bấm Reset (kể cả dự án không có PM widget!) -> xóa sạch đường cong, khôi phục biên [0..5] và tắt nút
    view.pme_engine.reset()
    assert len(g.curves[0].points) == 0
    assert g.scales[0].x_max == pytest.approx(5.0)
    assert not view.reset_action.isEnabled()


# ---------------------------------------------------------------------------
# 4. Real-time PMEThread pacing & Video playbackRate synchronization
# ---------------------------------------------------------------------------
def test_pme_thread_respects_realtime_duration_and_speed_up(qtbot):
    """PMEThread không bị kẹp trần 16ms/bước: t=0..0.5, dt=0.1 chạy ~0.5s ở 1x và ~0.25s ở 2x."""
    import time
    from pme.pme_thread import PMEThread
    from pme.solvers.euler_solver import EulerSolver
    from util.constants import (
        ATTR_START_TIME, ATTR_TIME_STEP, ATTR_END_TIME,
        ATTR_CORE_TIME_SPEED_UP, ATTR_BREAK_OPTION,
    )

    def _run_case(speed_up: float) -> float:
        doc = Document()
        doc.settings.put(ATTR_START_TIME, "0.0")
        doc.settings.put(ATTR_TIME_STEP, "0.1")
        doc.settings.put(ATTR_END_TIME, "0.5")
        doc.settings.put(ATTR_CORE_TIME_SPEED_UP, str(speed_up))
        doc.settings.put(ATTR_BREAK_OPTION, 0)
        solver = EulerSolver(doc)
        th = PMEThread(solver, emit_initial=False)
        done = []
        th.simulation_finished.connect(lambda: done.append(True))
        t_start = time.perf_counter()
        th.start()
        qtbot.waitUntil(lambda: bool(done), timeout=3000)
        elapsed = time.perf_counter() - t_start
        th.wait(500)
        return elapsed

    elapsed_1x = _run_case(1.0)
    elapsed_2x = _run_case(2.0)

    # Trước đây 5 bước bị kẹp ở 5 * 16ms ~ 0.08s; nay phải bám sát 0.5s (1x) và 0.25s (2x)
    assert 0.42 <= elapsed_1x <= 0.90, f"1x phải gần 0.5s, thực tế {elapsed_1x:.3f}s"
    assert 0.18 <= elapsed_2x <= 0.50, f"2x phải gần 0.25s, thực tế {elapsed_2x:.3f}s"
    assert elapsed_1x > elapsed_2x * 1.4


def test_pme_thread_stop_responds_quickly_during_long_dt(qtbot):
    """Ngay cả khi dt = 2.0s, stop_simulation() vẫn thoát trong < 0.2s nhờ ngủ theo lát ngắn."""
    import time
    from pme.pme_thread import PMEThread
    from pme.solvers.euler_solver import EulerSolver
    from util.constants import (
        ATTR_START_TIME, ATTR_TIME_STEP, ATTR_END_TIME,
        ATTR_CORE_TIME_SPEED_UP, ATTR_BREAK_OPTION,
    )

    doc = Document()
    doc.settings.put(ATTR_START_TIME, "0.0")
    doc.settings.put(ATTR_TIME_STEP, "2.0")
    doc.settings.put(ATTR_END_TIME, "20.0")
    doc.settings.put(ATTR_CORE_TIME_SPEED_UP, "1.0")
    doc.settings.put(ATTR_BREAK_OPTION, 0)
    th = PMEThread(EulerSolver(doc), emit_initial=False)
    th.start()
    qtbot.wait(40)
    t_stop = time.perf_counter()
    th.stop_simulation()
    stop_delay = time.perf_counter() - t_stop
    assert stop_delay < 0.25, f"Stop quá chậm: {stop_delay:.3f}s"


def test_video_playback_rate_syncs_with_time_speed_up(qtbot):
    """VideoWidget đặt playbackRate theo Time speed-up khi chạy và khôi phục về 1.0 khi dừng."""
    v = VideoWidget("vid_rate")
    put_on_scene(v)
    player = _FakeMediaPlayer(duration=10000)
    v._player = player
    v._resolved_path = "demo.mp4"
    v._invalid = False
    v._autoplay = True

    v.on_simulation_start(playback_rate=2.0)
    assert player.playbackRate() == pytest.approx(2.0)

    v.on_simulation_pause()
    v.on_simulation_resume()
    assert player.playbackRate() == pytest.approx(2.0)

    v.on_simulation_stop()
    assert player.playbackRate() == pytest.approx(1.0)

