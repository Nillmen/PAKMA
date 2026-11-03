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
from util.constants import SIM_STATE_STOPPED, SIM_STATE_REPLAYING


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

    # Da o khung cuoi -> tick tiep dung vong, tra ve STOPPED (khong vuot qua).
    eng._replay_tick()
    assert eng.replay_index == 2
    assert eng.state == SIM_STATE_STOPPED
    assert not eng._replay_timer.isActive()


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
