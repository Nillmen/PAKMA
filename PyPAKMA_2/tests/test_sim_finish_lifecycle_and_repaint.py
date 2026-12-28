# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy cho sửa bóng ma repaint, SIM_STATE_FINISHED (A+B1),
hiển thị t / t_end trên SimStatusBadge và chế độ chạy liên tục (break_opt=2)."""
import math

import pytest
from PyQt6.QtCore import QEvent, QObject, QPoint, QPointF, QRect, QSize
from PyQt6.QtGui import QRegion
from PyQt6.QtWidgets import QMessageBox

from gui.dlg.project_options_dialog import ProjectOptionsDialog
from gui.main_view import MainView
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.shapes import RectWidget
from gui.widget.sim_status_badge import SimStatusBadge
from gui.widget.video_widget import VideoWidget
from gui.widget.widget_panel import WidgetPanel
from gui.widget.widget_view import WidgetView
from model.document import Document
from model.widget_model import WidgetModel
from pme.model_parameters import ModelParameters
from pme.model_scripter import ModelScripter
from pme.model_topology import ModelTopology
from pme.pme_engine import PMEEngine
from pme.solvers.euler_solver import EulerSolver
from util.constants import (
    ATTR_ANGLE,
    ATTR_AUTO_SCRIPT,
    ATTR_BREAK_CONDITION,
    ATTR_BREAK_OPTION,
    ATTR_CORE_TIME_SPEED_UP,
    ATTR_END_TIME,
    ATTR_SETUP_SCRIPT,
    ATTR_START_TIME,
    ATTR_TERM_ANGLE,
    ATTR_TERM_X,
    ATTR_TIME_STEP,
    BREAK_OPTION_CONDITION,
    BREAK_OPTION_END_TIME,
    BREAK_OPTION_NEVER,
    Icons,
    SIM_STATE_FINISHED,
    SIM_STATE_PAUSED,
    SIM_STATE_REPLAYING,
    SIM_STATE_RUNNING,
    SIM_STATE_STOPPED,
)
from util.resource_manager import get_icon


def _build_ode_main_view(qtbot, *, t_end="0.2", dt="0.1", speed_up="10.0"):
    mv = MainView()
    qtbot.addWidget(mv)
    doc = mv.document
    doc.settings.put(ATTR_START_TIME, "0.0")
    doc.settings.put(ATTR_END_TIME, t_end)
    doc.settings.put(ATTR_TIME_STEP, dt)
    doc.settings.put(ATTR_CORE_TIME_SPEED_UP, speed_up)
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_END_TIME)

    # Thêm 1 hằng số PM để bật chế độ ODE model-driven
    c = WidgetModel("k1")
    c.put("__CLASS__", "de.uniwuerzburg.physik.pakma.gui.widget.PMConstantWidget")
    c.put("formula", "1.0")
    doc.model.add_widget(c)

    panel = mv.graph_view.panel
    rect = RectWidget("Box", width=20.0, height=20.0)
    rect.setPos(50.0, 0.0)
    rect.model.put("x", 40.0)
    rect.model.put("y", -10.0)
    rect.model.put("width", 20.0)
    rect.model.put("height", 20.0)
    rect.model.put(ATTR_TERM_X, "t * 100")
    panel.addItem(rect)

    gw = GraphWidget("Plot")
    gw.curves[0].term_x_func = "t"
    gw.curves[0].term_y_func = "t * 10"
    gw.sync_to_model()
    panel.addItem(gw)

    return mv, rect, gw


def test_prepare_geometry_change_before_p_to_and_viewport_refresh(qtbot, monkeypatch):
    panel = WidgetPanel()
    view = WidgetView(panel)
    qtbot.addWidget(view)

    arr = ArrowWidget("Vec")
    arr.set_endpoints(QPointF(0.0, 0.0), QPointF(100.0, 0.0), commit_model=True)
    panel.addItem(arr)

    snap = panel.snapshot_design_state()
    # Kéo dài ra frame cuối mà không đổi snapshot
    arr.set_endpoints(QPointF(0.0, 0.0), QPointF(400.0, 200.0), commit_model=True)

    seen_p_to_on_prepare = []
    orig_prepare = arr.prepareGeometryChange

    def _spy_prepare():
        seen_p_to_on_prepare.append((arr.p_to.x(), arr.p_to.y()))
        orig_prepare()

    monkeypatch.setattr(arr, "prepareGeometryChange", _spy_prepare)

    vp_updates = []
    cache_resets = []
    orig_reset = view.resetCachedContent
    monkeypatch.setattr(view, "resetCachedContent", lambda: (cache_resets.append(1), orig_reset()))
    monkeypatch.setattr(view.viewport(), "update", lambda *a, **kw: vp_updates.append(1))

    panel.restore_design_state(snap)
    assert seen_p_to_on_prepare, "prepareGeometryChange phai duoc goi khi restore"
    # Lần gọi đầu tiên phải nhìn thấy p_to CŨ (400, 200) trước khi bị ghi đè thành (100, 0)
    assert seen_p_to_on_prepare[0] == (400.0, 200.0)
    assert (arr.p_to.x(), arr.p_to.y()) == (100.0, 0.0)
    assert len(cache_resets) >= 1
    assert len(vp_updates) >= 1

    # Góc quay từ angleterm (model gốc không lưu ATTR_ANGLE) được trả về 0 khi restore
    box = RectWidget("RotBox")
    box.is_rotatable = True
    box.model.remove(ATTR_ANGLE)
    box.model.put(ATTR_TERM_ANGLE, "1.0")
    panel.addItem(box)
    snap2 = panel.snapshot_design_state()
    box.setRotation(45.0)
    panel.restore_design_state(snap2)
    assert pytest.approx(box.rotation(), abs=1e-6) == 0.0
    assert not box.model.contains(ATTR_ANGLE)


def test_finish_stays_at_last_frame_then_run_again_stop_and_reset(qtbot, monkeypatch):
    mv, rect, gw = _build_ode_main_view(qtbot, t_end="0.2", dt="0.1", speed_up="20.0")
    mv.show()
    eng = mv.pme_engine

    video_actions = []
    monkeypatch.setattr(
        eng,
        "_control_videos",
        lambda action, t=0.0: video_actions.append(action),
    )

    eng.start_simulation()
    qtbot.waitUntil(lambda: eng.state == SIM_STATE_FINISHED, timeout=3000)

    # Giữ frame cuối, khóa Design Mode, video pause ở frame cuối
    assert round(rect.pos().x(), 2) == 20.0
    assert mv.graph_view.panel.is_design_mode is False
    assert video_actions[-1] == "pause"
    assert len(gw.curves[0].points) == 3

    # Nút Run-Stop giữ icon Stop (■); nút Pause-Resume bật với icon Play (▶)
    stop_key = get_icon(Icons.STOP).pixmap(QSize(24, 24)).cacheKey()
    play_key = get_icon(Icons.RUN).pixmap(QSize(24, 24)).cacheKey()
    assert mv.run_action.icon().pixmap(QSize(24, 24)).cacheKey() == stop_key
    assert mv.pause_action.isEnabled() is True
    assert mv.pause_action.icon().pixmap(QSize(24, 24)).cacheKey() == play_key

    # Badge hiện t / t_end và simState="finished"
    badge = mv.graph_view.sim_status_badge
    assert badge.isVisible()
    assert badge.property("simState") == "finished"
    assert "0.20 / 0.20s" in badge.text()

    # _on_simulation_stopped đến sau KHÔNG được ghi đè SIM_STATE_FINISHED
    eng._on_simulation_stopped()
    assert eng.state == SIM_STATE_FINISHED

    # Bấm Space (toggle_pause) ở FINISHED -> chạy lại từ t0 (Phương án A), KHÔNG chụp nhầm x=20 làm gốc
    eng.toggle_pause()
    qtbot.waitUntil(lambda: eng.state == SIM_STATE_FINISHED, timeout=3000)
    assert round(rect.pos().x(), 2) == 20.0
    assert len(gw.curves[0].points) == 3

    # Bấm ■ (run_or_stop, B1) -> về STOPPED, mở Design Mode, trả về x=50 gốc, GIỮ đồ thị
    eng.run_or_stop()
    assert eng.state == SIM_STATE_STOPPED
    assert mv.graph_view.panel.is_design_mode is True
    assert round(rect.pos().x(), 2) == 50.0
    assert len(gw.curves[0].points) == 3
    assert video_actions[-1] == "stop"

    # Bấm ↻ (reset) -> xóa sạch đồ thị
    eng.reset()
    assert len(gw.curves[0].points) == 0


def test_pause_mid_run_resumes_to_end_without_extending(qtbot):
    mv, rect, _gw = _build_ode_main_view(qtbot, t_end="0.3", dt="0.1", speed_up="20.0")
    eng = mv.pme_engine

    # Step 1 lần (t = 0.1 < 0.3), đang PAUSED -> toggle_pause() chạy nốt tới 0.3 (không thành 0.6)
    eng.single_step()
    qtbot.waitUntil(lambda: eng.state == SIM_STATE_PAUSED and eng.trace_buffer.size() >= 2, timeout=2000)
    assert pytest.approx(eng.solver.time, abs=1e-6) == 0.1

    eng.toggle_pause()
    qtbot.waitUntil(lambda: eng.state == SIM_STATE_FINISHED, timeout=3000)
    assert pytest.approx(eng.solver.time, abs=1e-6) == 0.3
    assert pytest.approx(eng.solver.params.t_end, abs=1e-6) == 0.3


def test_sim_status_badge_time_limit_and_qss_lowercase(qtbot):
    badge = SimStatusBadge()
    qtbot.addWidget(badge)

    badge.update_status(SIM_STATE_RUNNING, t=5.2, t_end=20.0, is_endless=False)
    assert badge.property("simState") == "running"
    assert "(t = 5.20 / 20.00s)" in badge.text()

    badge.update_time(7.5)
    assert "(t = 7.50 / 20.00s)" in badge.text()

    badge.update_status(SIM_STATE_RUNNING, t=3.0, t_end=None, is_endless=True)
    assert "(t = 3.00s / ∞)" in badge.text()

    badge.update_status(SIM_STATE_FINISHED, t=20.0, t_end=20.0, is_endless=False)
    assert badge.property("simState") == "finished"
    assert badge.text().startswith("✓ ")
    assert "(t = 20.00 / 20.00s)" in badge.text()

    badge.update_status(SIM_STATE_STOPPED)
    assert badge._t_end is None
    assert badge._is_endless is False


def test_break_options_condition_never_and_project_options_dialog(qtbot, monkeypatch):
    doc = Document()
    doc.settings.put(ATTR_START_TIME, "0.0")
    doc.settings.put(ATTR_END_TIME, "1.0")
    doc.settings.put(ATTR_TIME_STEP, "0.5")

    # 1. Condition ("0") KHÔNG bị cắt ngang bởi End time = 1.0
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_CONDITION)
    doc.settings.put(ATTR_BREAK_CONDITION, "0")
    solver_cond = EulerSolver(doc)
    for _ in range(5):
        solver_cond.step()
    assert solver_cond.time >= 2.5
    assert solver_cond.is_finished() is False

    # 2. Never (break_opt=2): t_end = inf, chạy vô hạn, ModelScripter không sinh `break;`
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_NEVER)
    params = ModelParameters(doc.settings)
    assert params.is_endless is True
    assert math.isinf(params.t_end)
    solver_never = EulerSolver(doc)
    for _ in range(5):
        solver_never.step()
    assert solver_never.is_finished() is False

    eng = PMEEngine(doc)
    eng.solver = solver_never
    assert eng.get_time_limit() == (None, True)

    scripter = ModelScripter(settings=doc.settings, params=params, topology=ModelTopology(doc), doc=doc)
    break_lines = []
    orig_if = scripter.script.if_line
    monkeypatch.setattr(scripter.script, "if_line", lambda cond, body: (break_lines.append((cond, body)), orig_if(cond, body))[1])
    scripter.print_end_while()
    assert break_lines == []

    # 3. ProjectOptionsDialog: disable txt_end_time & không báo lỗi end <= start khi chọn Never
    doc.settings.put(ATTR_START_TIME, "5.0")
    doc.settings.put(ATTR_END_TIME, "0.0")
    dlg = ProjectOptionsDialog(doc.settings)
    qtbot.addWidget(dlg)
    assert dlg.rb_break_never.isChecked() is True
    assert dlg.txt_end_time.isEnabled() is False
    assert dlg.txt_break_cond.isEnabled() is False

    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **kw: warnings.append(a))
    dlg.save_and_accept()
    assert warnings == []
    assert int(doc.settings.get(ATTR_BREAK_OPTION)) == BREAK_OPTION_NEVER

    # Chuyển về Condition -> bật txt_break_cond, giữ txt_end_time tắt
    dlg2 = ProjectOptionsDialog(doc.settings)
    qtbot.addWidget(dlg2)
    dlg2.rb_break_cond.setChecked(True)
    assert dlg2.txt_end_time.isEnabled() is False
    assert dlg2.txt_break_cond.isEnabled() is True


def test_get_time_limit_auto_generated_vs_manual_script(qtbot):
    """Script tự sinh (vd có setupScript như gekpendel.pap) vẫn hiện t_end / ∞; script viết tay thì không."""
    doc = Document()
    doc.settings.put(ATTR_AUTO_SCRIPT, 1)
    doc.settings.put(ATTR_SETUP_SCRIPT, "x := 1;")
    doc.settings.put(ATTR_END_TIME, "40")
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_END_TIME)
    doc.script_content = "loop timed begin if (t > tEnde) then break; end"

    eng = PMEEngine(doc)
    assert eng._is_script_driven() is True
    assert eng.get_time_limit() == (40.0, False)

    # Đổi sang Never (stop manually) -> hiển thị vô hạn
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_NEVER)
    assert eng.get_time_limit() == (None, True)

    # Đổi sang Condition -> không hiện t_end hay ∞
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_CONDITION)
    doc.settings.put(ATTR_BREAK_CONDITION, "t > 10")
    assert eng.get_time_limit() == (None, False)

    # Đang replaying -> không áp giới hạn chạy
    eng.state = SIM_STATE_REPLAYING
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_END_TIME)
    assert eng.get_time_limit() == (None, False)
    eng.state = SIM_STATE_STOPPED

    # Script viết tay (autoScript = 0, như kanone.pap / sinusbommel.pap) -> luôn (None, False)
    doc.settings.put(ATTR_AUTO_SCRIPT, 0)
    assert eng._is_script_driven() is True
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_END_TIME)
    assert eng.get_time_limit() == (None, False)
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_NEVER)
    assert eng.get_time_limit() == (None, False)

    # Kịch bản chuẩn JPAKMA cũ (autoScript = 1, không PM/Extensions, có tEnde + if (t > tEnde) then break)
    doc_leg = Document()
    doc_leg.settings.put(ATTR_AUTO_SCRIPT, 1)
    doc_leg.script_content = "t0 := 0.0;\ntEnde := 20.0;\nloop timed begin\n  t := t + 0.1;\n  if (t > tEnde) then break;\nend\n"
    eng_leg = PMEEngine(doc_leg)
    assert eng_leg.get_time_limit() == (20.0, False)

    # Đổi sang vòng lặp viết tay không có tEnde -> (None, False)
    doc_leg.script_content = "for i:=0 to 200 do timed(50) begin t := i/10.0; end"
    assert eng_leg.get_time_limit() == (None, False)


def test_project_options_manual_script_banner_and_disable_calc(qtbot, monkeypatch):
    """Tab Calculation hiện banner và làm mờ khi chạy script PASCL thủ công; bật lại tự sinh thì mở lại."""
    from PyQt6.QtWidgets import QMessageBox
    from util.constants import SCRIPT_MODE_ODE, SCRIPT_MODE_AUTO

    doc = Document()
    doc.settings.put(ATTR_AUTO_SCRIPT, 0)
    doc.settings.put(ATTR_START_TIME, "5.0")
    doc.settings.put(ATTR_END_TIME, "0.0")  # Giá trị cũ lệch start/end không được chặn OK khi đang disabled
    doc.settings.put(ATTR_BREAK_OPTION, BREAK_OPTION_END_TIME)
    doc.script_content = "for i:=0 to 200 do timed(50) begin t := i/10.0; end"

    dlg = ProjectOptionsDialog(doc.settings)
    qtbot.addWidget(dlg)
    assert dlg.manual_script_banner.isHidden() is False
    for grp in (dlg.grp_solver, dlg.grp_time, dlg.grp_break, dlg.grp_var):
        assert grp.isEnabled() is False

    # Đổi chế độ chạy sang ODE -> ẩn banner và mở lại tab Calculation
    idx_ode = dlg.combo_script_mode.findData(SCRIPT_MODE_ODE)
    dlg.combo_script_mode.setCurrentIndex(idx_ode)
    assert dlg.manual_script_banner.isHidden() is True
    assert dlg.grp_time.isEnabled() is True

    # Trả về Auto -> tắt lại, bấm OK vẫn giữ nguyên giá trị gốc và không báo lỗi
    dlg.combo_script_mode.setCurrentIndex(dlg.combo_script_mode.findData(SCRIPT_MODE_AUTO))
    assert dlg.manual_script_banner.isHidden() is False
    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **kw: warnings.append(a))
    dlg.save_and_accept()
    assert warnings == []
    assert doc.settings.get(ATTR_END_TIME) == "0.0"

    # Dự án có setupScript + autoScript = 1 -> Calculation hoạt động; bỏ tick autoScript -> khóa ngay
    doc2 = Document()
    doc2.settings.put(ATTR_AUTO_SCRIPT, 1)
    doc2.settings.put(ATTR_SETUP_SCRIPT, "x := 1;")
    doc2.script_content = "loop timed begin break; end"
    dlg2 = ProjectOptionsDialog(doc2.settings)
    qtbot.addWidget(dlg2)
    assert dlg2.manual_script_banner.isHidden() is True
    assert dlg2.grp_time.isEnabled() is True
    dlg2.cb_auto_script.setChecked(False)
    assert dlg2.manual_script_banner.isHidden() is False
    assert dlg2.grp_time.isEnabled() is False


def test_widget_view_partial_paint_preserves_old_dirty_region(qtbot):
    """Paint cục bộ (vd từ SimStatusBadge) chen trước _q_emitUpdated không làm rớt vùng cũ của widget."""
    panel = WidgetPanel()
    view = WidgetView(panel)
    view.resize(800, 500)
    view.scale(0.75, 0.75)
    view.centerOn(300.0, 250.0)
    qtbot.addWidget(view)

    item = RectWidget("Target", width=50.0, height=50.0)
    item.setPos(420.0, 250.0)
    panel.addItem(item)

    badge = SimStatusBadge(view)
    view.add_floating_control(badge, margin=12, corner="top-right")
    badge.update_status(SIM_STATE_RUNNING, 0.50)

    view.show()
    qtbot.wait(60)

    class _PaintCollector(QObject):
        def __init__(self):
            super().__init__()
            self.region = QRegion()

        def eventFilter(self, obj, ev):
            if ev.type() == QEvent.Type.Paint:
                self.region = self.region.united(ev.region())
            return False

    collector = _PaintCollector()
    vp = view.viewport()
    vp.installEventFilter(collector)

    def _assert_covered(old_vp: QRect, label: str):
        pts = [
            old_vp.center(),
            old_vp.topLeft() + QPoint(2, 2),
            old_vp.topRight() + QPoint(-2, 2),
            old_vp.bottomLeft() + QPoint(2, -2),
            old_vp.bottomRight() + QPoint(-2, -2),
        ]
        qtbot.waitUntil(lambda: all(collector.region.contains(p) for p in pts), timeout=1000)
        for p in pts:
            assert collector.region.contains(p), f"{label}: thiếu điểm {p} của vùng cũ {old_vp}"

    # 1. setPos + update rồi Paint cục bộ ở góc trên-phải (zoom 0.75)
    old_vp = view.mapFromScene(item.mapRectToScene(item.rect())).boundingRect()
    collector.region = QRegion()
    item.setPos(200.0, 250.0)
    item.update()
    vp.repaint(QRect(620, 10, 100, 20))
    _assert_covered(old_vp, "setPos+partial_repaint@0.75")

    # 2. scene.update() toàn cảnh + setPos + SimStatusBadge repaint (phải flush ở viewportEvent)
    old_vp = view.mapFromScene(item.mapRectToScene(item.rect())).boundingRect()
    collector.region = QRegion()
    panel.update()
    item.setPos(420.0, 250.0)
    badge.update_time(1.25)
    badge.repaint()
    _assert_covered(old_vp, "scene_update+badge_repaint")

    # 3. QRegion 2 góc rời rạc có bounding box trùng đúng viewport().rect() (rectCount == 2)
    old_vp = view.mapFromScene(item.mapRectToScene(item.rect())).boundingRect()
    collector.region = QRegion()
    item.setPos(200.0, 250.0)
    two_corners = QRegion(0, 0, 10, 10).united(QRegion(vp.width() - 10, vp.height() - 10, 10, 10))
    assert two_corners.rectCount() == 2 and two_corners.boundingRect() == vp.rect()
    vp.repaint(two_corners)
    _assert_covered(old_vp, "two_corners_region")

    # 4. zoom 1.0 + setPos + Paint cục bộ
    view.resetTransform()
    view.centerOn(300.0, 250.0)
    qtbot.wait(40)
    old_vp = view.mapFromScene(item.mapRectToScene(item.rect())).boundingRect()
    collector.region = QRegion()
    item.setPos(420.0, 250.0)
    item.update()
    vp.repaint(QRect(620, 10, 100, 20))
    _assert_covered(old_vp, "setPos+partial_repaint@1.0")

    # 5. WidgetView không gắn scene vẫn repaint an toàn
    empty_view = WidgetView(None)
    qtbot.addWidget(empty_view)
    empty_view.resize(200, 150)
    empty_view.show()
    empty_view.viewport().repaint(QRect(0, 0, 20, 20))


def test_script_time_resolution_supports_simT_custom_var_and_hides_missing_time(qtbot):
    """PMEEngine._resolve_script_time nhận diện biến thời gian cấu hình, fallback simT/time,
    và ẩn giả 't = 0.00s' trên SimStatusBadge khi kịch bản chưa/không khai báo thời gian."""
    from types import SimpleNamespace
    from gui.main_view import MainView
    from util.constants import ATTR_IMPLICIT_VARIABLE, SIM_STATE_RUNNING

    doc = Document()
    doc.settings.put(ATTR_AUTO_SCRIPT, 0)
    doc.script_content = "simT := 0.0;"
    eng = PMEEngine(doc)

    # 1. Fallback simT (như Demo_01..Demo_10)
    assert eng._resolve_script_time({"x": 1.0, "simT": 2.75}) == (2.75, True)

    # 2. Ưu tiên biến cấu hình trong Project Options (vd tau) hơn fallback
    doc.settings.put(ATTR_IMPLICIT_VARIABLE, "tau")
    assert eng._resolve_script_time({"tau": 4.25, "simT": 1.0, "t": 0.5}) == (4.25, True)

    # 3. Không có biến thời gian nào (vd kanone.pap đang chờ bấm nút Feuer) -> has_time = False
    doc.settings.put(ATTR_IMPLICIT_VARIABLE, "t")
    assert eng._resolve_script_time({"btn": 0.0, "x": 10.0}) == (0.0, False)

    # 4. Tích hợp với MainView + SimStatusBadge: không có thời gian -> không hiện "t = 0.00s";
    #    khi biến thời gian xuất hiện -> hiện ngay giá trị thực.
    mv = MainView()
    qtbot.addWidget(mv)
    mv.set_document(doc)
    mv.show()
    try:
        mv.pme_engine.state = SIM_STATE_RUNNING
        mv.pme_engine.script_interpreter = SimpleNamespace(
            thread=SimpleNamespace(evaluator=SimpleNamespace(globals={"btn": 0.0})),
            stop=lambda: None,
        )
        mv._on_sim_state_changed(SIM_STATE_RUNNING)
        mv.pme_engine._on_script_frame()
        badge = mv.graph_view.sim_status_badge
        assert badge.isHidden() is False
        assert "t =" not in badge.text()

        # Khi kịch bản bắt đầu tăng simT -> huy hiệu cập nhật đúng 3.50s
        mv.pme_engine.script_interpreter.thread.evaluator.globals["simT"] = 3.5
        mv.pme_engine._on_script_frame()
        assert "t = 3.50s" in badge.text()
    finally:
        mv.pme_engine.script_interpreter = None
        mv.pme_engine.state = SIM_STATE_STOPPED

