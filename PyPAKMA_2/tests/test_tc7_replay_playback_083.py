# -*- coding: utf-8 -*-
"""
Kiem tu tu dong cho goi 0.8.3 - phat lai chuyen dong (Reproduktion) co dong ho.

Bo nay N NOI TIEP danh so TC7 cua goi z-order (ket thuc o TC7-203). Doi chieu
PAKMA 2002: Reproduktion phat LAI dau vet da ghi, tua duoc va doi toc do, khong
tinh lai vat ly. Engine (pme) giu toan bo logic + QTimer; gui chi la thanh dieu
khien noi vao API -> test phan logic chay thuan engine (khong can mo app).

Noi dung:
  TC7-204  seek_trace_index dat replay_index va phat trace_replay_progress(index,size).
  TC7-205  _replay_tick tien dung mot khung; het vet thi dung va ve STOPPED.
  TC7-206  Nhip phat = BASE/speed, clamp van toc [MIN,MAX] (4x nhanh hon 1x).
  TC7-207  Bo dem rong: Replay chay mo phong truoc (khong phat lai khong vet).
  TC7-208  step_replay chi hoat dong khi REPLAYING, bo clamp bien dau/cuoi.
  TC7-209  toggle_replay dung/chay tiep vong phat (khong cham solver).
  TC7-210  Thanh phat lai tren gui an khi dung, hien khi REPLAYING (va dai slider).
"""
from model.document import Document
from pme.pme_engine import PMEEngine, REPLAY_BASE_INTERVAL_MS, REPLAY_SPEED_MIN
from util.constants import SIM_STATE_STOPPED, SIM_STATE_FINISHED, SIM_STATE_REPLAYING


def _engine_with_trace(n):
    """Engine moi + nap n khung vet (t=i, {'x': i}); view=None nen phat lai an toan."""
    eng = PMEEngine(Document())
    eng.trace_buffer.clear()
    for i in range(n):
        eng.trace_buffer.append(float(i), {"x": float(i)})
    return eng


# ------------------------------------------------------------- TC7-204

def test_tc7_204_seek_dat_index_va_phat_tien_do():
    eng = _engine_with_trace(5)
    seen = []
    eng.trace_replay_progress.connect(lambda idx, tot: seen.append((idx, tot)))

    eng.seek_trace_index(2)
    assert eng.replay_index == 2
    assert seen and seen[-1] == (2, 5), "seek phai bao (index, total_size)"

    # Index ngoai pham vi: khong doi replay_index, khong phat tien do.
    before = list(seen)
    eng.seek_trace_index(99)
    assert eng.replay_index == 2
    assert seen == before


# ------------------------------------------------------------- TC7-205

def test_tc7_205_tick_tien_mot_khung_va_het_thi_dung():
    eng = _engine_with_trace(3)
    eng.state = SIM_STATE_REPLAYING
    eng.seek_trace_index(0)

    eng._replay_tick()
    assert eng.replay_index == 1
    eng._replay_tick()
    assert eng.replay_index == 2

    # Da o khung cuoi -> tick tiep tam dung tai khung cuoi (van o REPLAYING de tua lai),
    # chi thoat va ve STOPPED khi goi exit_replay().
    eng._replay_tick()
    assert eng.replay_index == 2
    assert eng.state == SIM_STATE_REPLAYING
    assert eng.is_replay_paused() is True
    assert not eng._replay_timer.isActive()

    eng.exit_replay(restore_design=True)
    assert eng.state == SIM_STATE_STOPPED


# ------------------------------------------------------------- TC7-206

def test_tc7_206_nhip_pat_tinh_theo_toc_do():
    eng = _engine_with_trace(2)
    eng.set_replay_speed(1.0)
    assert eng._replay_interval_ms() == REPLAY_BASE_INTERVAL_MS
    eng.set_replay_speed(4.0)
    assert eng._replay_interval_ms() == round(REPLAY_BASE_INTERVAL_MS / 4.0)
    # Toc do duoi san bi clamp -> nhip bang max, khong tiep tuc dai ra.
    eng.set_replay_speed(0.01)
    assert eng._replay_interval_ms() == round(REPLAY_BASE_INTERVAL_MS / REPLAY_SPEED_MIN)


# ------------------------------------------------------------- TC7-207

def test_tc7_207_khong_vet_thi_replay_chay_mo_phong_truoc():
    eng = PMEEngine(Document())
    eng.trace_buffer.clear()
    called = {"run": False}

    def fake_start():
        called["run"] = True

    eng.start_simulation = fake_start
    eng.replay_trace()          # buffer rong
    assert called["run"] is True, "bo dem rong phai chay mo phong truoc khi phat lai"


# ------------------------------------------------------------- TC7-208

def test_tc7_208_step_replay_clamp_va_can_trang_thai():
    eng = _engine_with_trace(3)
    # Ngoai REPLAYING: step_replay tu choi.
    assert eng.step_replay(1) is False

    eng.state = SIM_STATE_REPLAYING
    eng.seek_trace_index(0)
    assert eng.step_replay(-1) is True     # khong vuot ve am
    assert eng.replay_index == 0
    assert eng.step_replay(+10) is True    # clamp cuoi
    assert eng.replay_index == 2


# ------------------------------------------------------------- TC7-209

def test_tc7_209_toggle_dung_chay_tiep_vong_phat():
    eng = _engine_with_trace(3)
    eng.play_replay(0)
    assert eng.state == SIM_STATE_REPLAYING
    assert eng._replay_timer.isActive() is True

    eng.toggle_replay()                     # dang chay -> dung
    assert eng._replay_timer.isActive() is False
    assert eng.is_replay_paused() is True

    eng.toggle_replay()                     # dung -> chay tiep
    assert eng._replay_timer.isActive() is True
    eng.pause_replay()                      # don dep vong cho test khac


# ------------------------------------------------------------- TC7-210

def test_tc7_210_thanh_phat_lai_an_hien_theo_state(qtbot):
    from gui.main_view import MainView
    view = MainView()
    qtbot.addWidget(view)

    # Mac dinh (STOPPED): thanh phat lai bi an.
    view._refresh_run_controls(SIM_STATE_STOPPED)
    assert view.replay_bar.isHidden() is True

    eng = view.pme_engine
    eng.trace_buffer.clear()
    for i in range(4):
        eng.trace_buffer.append(float(i), {"x": float(i)})

    view._refresh_run_controls(SIM_STATE_REPLAYING)
    assert view.replay_bar.isHidden() is False
    assert view.replay_slider.maximum() == 3     # size-1

    # Engine bao tien do -> slider chay theo, va khong phat lai vong nguoc.
    view._on_replay_progress(2, 4)
    assert view.replay_slider.value() == 2
    assert "3 / 4" in view.replay_time_label.text()


# ------------------------------------------------------------- Regression 0.11.3 (Single Step & Replay)

def _build_simple_ode_main_view(qtbot, *, t_end="0.2", dt="0.1"):
    """Tao MainView voi 1 Cumulate x (dx/dt = 10, x0 = 0), 1 Rect (design x=50, xterm='x') va 1 GraphWidget."""
    from gui.main_view import MainView
    from gui.widget.rect_widget import RectWidget
    from gui.widget.graphwidget.graph_widget import GraphWidget
    from model.widget_model import WidgetModel
    from util.constants import (
        ATTR_START_TIME, ATTR_TIME_STEP, ATTR_END_TIME, ATTR_CURVE_PREFIX,
    )

    mv = MainView()
    qtbot.addWidget(mv)
    doc = mv.document
    doc.settings.put(ATTR_START_TIME, "0.0")
    doc.settings.put(ATTR_TIME_STEP, dt)
    doc.settings.put(ATTR_END_TIME, t_end)

    wm = WidgetModel(name="x", widget_type="de.uniwuerzburg.physik.pakma.gui.widget.PMCumulateWidget")
    wm.put("__NAME__", "x")
    wm.put("__CLASS__", "de.uniwuerzburg.physik.pakma.gui.widget.PMCumulateWidget")
    wm.put("start", "0")
    wm.put("formula", "10")
    doc.model.widgets["x"] = wm

    rect = RectWidget("Rect1")
    rect.setPos(50.0, 0.0)
    rect.model.put("x", 50.0 - rect.rect().width() / 2.0)
    rect.model.put("y", 0.0 - rect.rect().height() / 2.0)
    rect.model.put("xterm", "x")
    mv.graph_view.canvas_scene.addItem(rect)
    mv.graph_view.animation_widgets.append(rect)

    gw = GraphWidget("Graph1")
    gw.curves[0].name = "x(t)"
    gw.curves[0].term_x_func = "t"
    gw.curves[0].term_y_func = "x"
    gw.curves[0].save_to_model(gw.model, f"{ATTR_CURVE_PREFIX}0")
    mv.graph_view.canvas_scene.addItem(gw)
    mv.graph_view.animation_widgets.append(gw)

    return mv, rect, gw


def test_single_step_snapshots_design_enables_replay_and_respects_t_end(qtbot):
    """Single Step tu STOPPED: chup thiet ke, bat Replay ngay, dung dung t_end va Reset ve dung x=50."""
    from util.constants import SIM_STATE_PAUSED

    mv, rect, gw = _build_simple_ode_main_view(qtbot, t_end="0.2", dt="0.1")
    eng = mv.pme_engine
    finished = []
    eng.simulation_finished.connect(lambda: finished.append(True))

    # Bam Step lan 1 -> ghi t0=0.0 va buoc toi t1=0.1; Replay bat ngay; snapshot thiet ke da chup
    eng.single_step()
    qtbot.waitUntil(lambda: eng.trace_buffer.size() >= 2, timeout=2000)
    assert eng.state == SIM_STATE_PAUSED
    assert len(eng._design_snapshot) > 0
    assert mv.replay_action.isEnabled() is True
    assert round(eng.solver.time, 4) == 0.1
    assert round(rect.pos().x(), 2) == 10.0
    assert len(gw.curves[0].points) == 2

    # Bam Step lan 2 -> cham t_end = 0.2 -> dung o FINISHED (giu frame cuoi x=20, khoa Design Mode)
    eng.single_step()
    qtbot.waitUntil(lambda: len(finished) == 1 and eng.state == SIM_STATE_FINISHED, timeout=2000)
    assert round(eng.solver.time, 4) == 0.2
    assert eng.trace_buffer.size() == 3
    assert round(rect.pos().x(), 2) == 20.0
    assert mv.graph_view.panel.is_design_mode is False
    # Bam Stop (F9 / run_or_stop) -> ve STOPPED + vi tri thiet ke x=50, GIU do thi (B1)
    eng.run_or_stop()
    assert eng.state == SIM_STATE_STOPPED
    assert round(rect.pos().x(), 2) == 50.0
    assert len(gw.curves[0].points) == 3


def test_single_step_reset_restores_design_geometry(qtbot):
    """Step dang tam dung (chua het t_end) -> bam Reset phai dua vat ve dung vi tri thiet ke x=50."""
    mv, rect, _gw = _build_simple_ode_main_view(qtbot, t_end="5.0", dt="0.1")
    eng = mv.pme_engine

    eng.single_step()
    qtbot.waitUntil(lambda: eng.trace_buffer.size() >= 2, timeout=2000)
    assert round(rect.pos().x(), 2) == 10.0

    eng.reset()
    assert eng.state == SIM_STATE_STOPPED
    assert round(rect.pos().x(), 2) == 50.0


def test_replay_locks_design_slices_graph_no_zigzag_and_restores_design_on_exit(qtbot):
    """Replay: khoa design mode, nut F9 thanh Stop, cat lat do thi O(1) khong zig-zag, LiveValues khong trung, thoat ve x=50."""
    from PyQt6.QtCore import QSize
    from gui.dlg.live_values_dialog import LiveValuesDialog
    from util.constants import Icons
    from util.resource_manager import get_icon

    mv, rect, gw = _build_simple_ode_main_view(qtbot, t_end="0.2", dt="0.1")
    eng = mv.pme_engine
    lv = LiveValuesDialog(eng)
    qtbot.addWidget(lv)

    # Gia lap lan chay truoc dai hon (slider dang o 50) -> khi bat Replay moi (3 khung) KHONG duoc tu pause!
    mv.replay_slider.setMaximum(50)
    mv.replay_slider.setValue(40)

    # Chay 2 buoc Step toi ket thuc de co 3 khung [0.0, 0.1, 0.2] va 3 diem do thi
    eng.single_step()
    qtbot.waitUntil(lambda: eng.trace_buffer.size() >= 2, timeout=2000)
    eng.single_step()
    qtbot.waitUntil(lambda: eng.state == SIM_STATE_FINISHED, timeout=2000)
    assert len(gw.curves[0].points) == 3
    snaps_before_replay = len(lv._snapshots)

    # Bat Replay -> khoa Design mode, F9 thanh Stop, toggle button doi sang icon Pause, khong bi pause boi setMaximum
    eng.play_replay(0)
    assert eng.state == SIM_STATE_REPLAYING
    assert mv.graph_view.panel.is_design_mode is False
    assert mv.run_action._running is True
    assert eng.is_replay_paused() is False
    pause_key = get_icon(Icons.PAUSE).pixmap(QSize(24, 24)).cacheKey()
    run_key = get_icon(Icons.RUN).pixmap(QSize(24, 24)).cacheKey()
    assert mv.replay_toggle_btn.icon().pixmap(QSize(24, 24)).cacheKey() == pause_key
    assert len(gw.curves[0].points) == 1

    # Tua toi khung 2 -> lui ve khung 0 -> toi khung 2: do thi phai cat lat dung 3 -> 1 -> 3 (khong zig-zag)
    eng.seek_trace_index(2)
    assert len(gw.curves[0].points) == 3
    assert round(rect.pos().x(), 2) == 20.0
    eng.seek_trace_index(0)
    assert len(gw.curves[0].points) == 1
    assert round(rect.pos().x(), 2) == 0.0
    eng.seek_trace_index(2)
    assert len(gw.curves[0].points) == 3

    # LiveValuesDialog KHONG duoc chen them snapshot trung lap trong luc Replay
    assert len(lv._snapshots) == snaps_before_replay

    # Cham khung cuoi -> dung tam trong REPLAYING va doi nut toggle ve Play; bam Exit Replay -> ve STOPPED, phuc hoi x=50 & du 3 diem do thi
    eng._replay_tick()
    assert eng.state == SIM_STATE_REPLAYING
    assert eng.is_replay_paused() is True
    assert mv.replay_toggle_btn.icon().pixmap(QSize(24, 24)).cacheKey() == run_key

    mv.replay_exit_btn.click()
    assert eng.state == SIM_STATE_STOPPED
    assert mv.graph_view.panel.is_design_mode is True
    assert mv.run_action._running is False
    assert round(rect.pos().x(), 2) == 50.0
    assert len(gw.curves[0].points) == 3


def test_single_step_and_replay_in_interactive_event_board_mode(qtbot):
    """Che do thuan Event Board (khong PM): Single Step cham luat & Replay phat lai dung visual frame an/hien."""
    from gui.main_view import MainView
    from gui.widget.rect_widget import RectWidget
    from model.event_rules import EventRule, TriggerSpec, ActionSpec, EventRuleSet, serialize_event_rules
    from util.constants import ATTR_TIME_STEP
    from util.constants.event_rule_constants import TRIGGER_SIM_TIME, ACTION_SET_VISIBLE, REPEAT_ONCE

    mv = MainView()
    qtbot.addWidget(mv)
    rect = RectWidget("Box1")
    rect.setPos(100.0, 0.0)
    mv.graph_view.canvas_scene.addItem(rect)
    mv.graph_view.animation_widgets.append(rect)

    # Luat: khi t >= 0.08 -> an Box1
    rule = EventRule(
        id="r1", name="Hide at 0.08", enabled=True, repeat=REPEAT_ONCE,
        when=TriggerSpec(type=TRIGGER_SIM_TIME, op=">=", value=0.08),
        do=[ActionSpec(action=ACTION_SET_VISIBLE, target="Box1", value=False)],
    )
    mv.document.settings.event_rules_json = serialize_event_rules(EventRuleSet(rules=[rule]))
    mv.document.settings.put(ATTR_TIME_STEP, "0.05")

    eng = mv.pme_engine
    # Step 1 (t=0.0 -> t=0.05): Box1 van hien
    eng.single_step()
    assert eng.trace_buffer.size() == 2
    assert rect.isVisible() is True

    # Step 2 (t=0.10 >= 0.08): Event Board an Box1
    eng.single_step()
    assert eng.trace_buffer.size() == 3
    assert rect.isVisible() is False

    # Replay khung 0 (hien) -> khung 2 (an) -> thoat Replay (phuc hoi hien)
    eng.play_replay(0)
    eng.pause_replay()
    assert rect.isVisible() is True
    eng.seek_trace_index(2)
    assert rect.isVisible() is False
    eng.exit_replay(restore_design=True)
    assert rect.isVisible() is True


def test_pascl_script_replay_replays_visual_motion_and_restores_design(qtbot):
    """Kich ban PASCL (moveTo + wait): ghi du visual frames, tua qua lai doi vi tri that va thoat ve thiet ke."""
    from gui.main_view import MainView
    from gui.widget.rect_widget import RectWidget
    from util.constants import ATTR_AUTO_SCRIPT

    mv = MainView()
    qtbot.addWidget(mv)
    rect = RectWidget("Ball")
    rect.setPos(10.0, 0.0)
    rect.model.put("x", 10.0 - rect.rect().width() / 2.0)
    rect.model.put("y", 0.0 - rect.rect().height() / 2.0)
    mv.graph_view.canvas_scene.addItem(rect)
    mv.graph_view.animation_widgets.append(rect)

    mv.document.settings.put(ATTR_AUTO_SCRIPT, 0)
    code = (
        "t = 1;\n<Ball>.moveTo(100, 0);\nwait(25);\n"
        "t = 2;\n<Ball>.moveTo(200, 0);\nwait(25);\n"
        "t = 3;\n<Ball>.moveTo(300, 0);\nwait(25);\n"
    )
    mv.document.script_content = code
    mv.script_view.text_pane.setPlainText(code)

    eng = mv.pme_engine
    eng.start_simulation()
    qtbot.waitUntil(lambda: eng.state == SIM_STATE_FINISHED and eng.trace_buffer.size() == 3, timeout=3000)
    assert all(v is not None for v in eng.trace_buffer.visual_frames)
    assert round(rect.pos().x(), 2) == round(300.0 + rect.rect().width() / 2.0, 2)

    eng.play_replay(0)
    eng.pause_replay()
    x0 = round(rect.pos().x(), 2)
    eng.seek_trace_index(2)
    x2 = round(rect.pos().x(), 2)
    eng.seek_trace_index(0)
    assert round(rect.pos().x(), 2) == x0
    assert x2 > x0

    eng.exit_replay(restore_design=True)
    assert eng.state == SIM_STATE_STOPPED
    assert round(rect.pos().x(), 2) == 10.0


