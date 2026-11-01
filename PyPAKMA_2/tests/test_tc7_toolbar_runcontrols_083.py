# -*- coding: utf-8 -*-
"""Kiem thu Viec 1 (0.8.3): dua nut Step / Replay / Reset len toolbar chinh.

Engine PME da ho tro single_step (F11), replay_trace (F10), reset (Ctrl+R) tu
lau, nhung ba action nay chi dang o cap phim tat chu KHONG xuat hien tren
thanh cong cu. Cac test nay bao dam:
  TC7-196  Ba nut co mat tren toolbar (khong con la code chet sau phim tat).
  TC7-197  Trang thai bat/tut khoi diem dung khi engine dang STOPPED.
  TC7-198  Bat/tut cap nhat theo state (RUNNING / REPLAYING) va bo dem vet.
  TC7-199  Moi nut co icon va dung phim tat quy uoc (F11 / F10 / Ctrl+R).
  TC7-200  Du an chay bang kich ban PASCL -> Step bi xm (khong bam nut chet).
  TC7-201  Tam dung -> nut Pause doi thanh mui Play (run.gif) de nhan tiep.
"""
import pytest

from gui.main_view import MainView
from util.resource_manager import get_icon
from util.constants import (
    Icons, SIM_STATE_STOPPED, SIM_STATE_RUNNING, SIM_STATE_REPLAYING,
    SIM_STATE_PAUSED,
)


@pytest.fixture()
def view(qtbot):
    v = MainView()
    qtbot.addWidget(v)
    return v


def _toolbar_actions(v):
    return v.toolbar.actions()


def test_tc7_196_ba_nut_co_mat_tren_toolbar(view):
    acts = _toolbar_actions(view)
    for name, act in (("Step", view.step_action),
                      ("Replay", view.replay_action),
                      ("Reset", view.reset_action)):
        assert act in acts, f"nut {name} phai nam tren toolbar chinh"


def test_tc7_197_trang_thai_khoi_diem_khi_dung_yen(view):
    # Engine moi khoi dong: STOPPED + bo dem vet trong -> chi Step duoc bam.
    assert view.pme_engine.state == SIM_STATE_STOPPED
    assert view.step_action.isEnabled(), "Step phai bat o che do dung yen"
    assert not view.replay_action.isEnabled(), "Replay phai tat khi chua co vet"
    assert not view.reset_action.isEnabled(), "Reset phai tat khi chua chay"


def test_tc7_198_cap_nhat_theo_state_va_bo_dem_vet(view):
    eng = view.pme_engine
    # Gia lap bo dem vet da co du lieu (sau mot lan chay).
    eng.trace_buffer.size = lambda: 5

    view._refresh_run_controls(SIM_STATE_RUNNING)
    assert view.replay_action.isEnabled(), "Replay bat khi co vet du lieu"
    assert view.reset_action.isEnabled(), "Reset bat khi dang chay"
    assert view.step_action.isEnabled(), "Step van bat khi dang chay"

    view._refresh_run_controls(SIM_STATE_REPLAYING)
    assert not view.step_action.isEnabled(), "Step tat khi dang phat lai vet"

    view._refresh_run_controls(SIM_STATE_STOPPED)
    assert not view.reset_action.isEnabled(), "Reset tat khi dung yen o ban thiet ke"


def test_tc7_199_moi_nut_co_icon_va_dung_phim_tat(view):
    mong_muon = {
        view.step_action: "F11",
        view.replay_action: "F10",
        view.reset_action: "Ctrl+R",
    }
    for act, phim in mong_muon.items():
        assert not act.icon().isNull(), f"{act.text()} phai co icon tren toolbar"
        assert act.shortcut().toString() == phim, \
            f"{act.text()} phai giu phim tat {phim}"


def test_tc7_200_xm_step_khi_du_an_chay_bang_kich_ban(view):
    eng = view.pme_engine
    # Gia lap du an kich ban PASCL -> Step phai bi xm (single_step se bo qua).
    eng._is_script_driven = lambda: True
    view._refresh_run_controls(SIM_STATE_STOPPED)
    assert not view.step_action.isEnabled(), "Step phai tat khi kich ban PASCL"

    # Du an ODE model-driven -> Step bat lai.
    eng._is_script_driven = lambda: False
    view._refresh_run_controls(SIM_STATE_STOPPED)
    assert view.step_action.isEnabled(), "Step phai bat khi la mo hinh ODE"


def test_tc7_201_tam_dung_doi_nut_pause_thanh_mui_play(view):
    from PyQt6.QtCore import QSize
    # Khi PAUSED, icon nut Pause phai la mui Play (run.gif) nhu nut Run luc dung.
    view.pme_engine.state_changed.emit(SIM_STATE_PAUSED)
    mong = get_icon(Icons.RUN).pixmap(QSize(24, 24)).cacheKey()
    thuc = view.pause_action.icon().pixmap(QSize(24, 24)).cacheKey()
    assert thuc == mong, "Luc tam dung, nut Pause phai dung icon Play (run.gif)"

    # Quay lai RUNNING -> icon phai ve Pause (hai vuong), khong con Play.
    view.pme_engine.state_changed.emit(SIM_STATE_RUNNING)
    pause_key = get_icon(Icons.PAUSE).pixmap(QSize(24, 24)).cacheKey()
    assert view.pause_action.icon().pixmap(QSize(24, 24)).cacheKey() == pause_key, \
        "Luc dang chay, nut Pause phai dung icon pause.gif"
