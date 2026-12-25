"""
Ánh xạ từ RunScriptAction.java, PASCLEvent.java và kiến trúc mô phỏng Delphi 5.0.
Bộ điều phối mô phỏng vật lý trung tâm (Physics Modeling Engine - PMEEngine).
Quản lý vòng đời mô phỏng, luồng vi phân nền (PMEThread), bộ đệm lưu vết chuyển động
(SimulationTraceBuffer), 3 chế độ vận hành (F9/F10/F11) và phân phối dữ liệu hoạt họa thời gian thực.
"""
import math
from typing import Optional, Any
from PyQt6.QtCore import QObject, QTimer, pyqtSignal
from model.document import Document
from model.widget_model import WidgetModel
from pme.model_topology import ModelTopology
from pme.model_parameters import ModelParameters
from pme.solvers.base_solver import BaseSolver
from pme.solvers.euler_solver import EulerSolver
from pme.solvers.rk4_solver import RungeKutta4Solver
from pme.pme_thread import PMEThread
from util.math_util import eval_math_term
from util.constants import (
    SIM_STATE_STOPPED, SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_FINISHED, SIM_STATE_REPLAYING,
    BREAK_OPTION_END_TIME, BREAK_OPTION_CONDITION, BREAK_OPTION_NEVER,
    SOLVER_OPT_EULER_LN, SOLVER_OPT_EULER_ENHANCED_LN, SOLVER_OPT_RK4_LN,
    SOLVER_OPT_EULER_QN, SOLVER_OPT_EULER_ENHANCED_QN, SOLVER_OPT_RK4_QN,
    ATTR_STAMP, ATTR_STAMP_STEP, ATTR_STAMP_CLEAR, ATTR_AUTO_SCRIPT,
    ATTR_START_TIME, ATTR_TIME_STEP, ATTR_CORE_TIME_SPEED_UP,
    ATTR_IMPLICIT_VARIABLE, DEFAULT_SIM_IMPLICIT_VAR,
    ATTR_SETUP_SCRIPT, ATTR_UPDATE_SCRIPT,
    ATTR_MEASURE_CHANNEL, ATTR_MEASURE_TYPE
)


from pme.simulation_trace_buffer import SimulationTraceBuffer


# Nhịp phát lại goc (ms) tai toc do 1x (~25 khung/giay). Nhap do = goc / speed.
REPLAY_BASE_INTERVAL_MS = 40
REPLAY_SPEED_MIN = 0.25
REPLAY_SPEED_MAX = 8.0

# Hang so PASCL dat san trong bang toan cuc (ast_evaluator) - khong phai do
# nguoi dung tinh ra, loai ra khoi buoc tinh phat cho Live values.
SCRIPT_CONST_VARIABLES = frozenset(("PI", "pi", "E", "e", "G", "NIL", "nil"))
# Tên biến thời gian phổ biến (chữ thường) làm dự phòng cho kịch bản PASCL thủ công
# không đặt tên biến là `t` (vd `simT` trong Demo_01..Demo_10).
SCRIPT_TIME_VAR_FALLBACKS = ("t", "simt", "sim_t", "simtime", "sim_time", "time", "zeit")


class PMEEngine(QObject):
    """
    Động cơ điều phối mô phỏng vật lý trung tâm (PME Engine).
    """
    state_changed = pyqtSignal(str)              # SIM_STATE_*
    step_dispatched = pyqtSignal(float, dict)    # (t, variables)
    simulation_finished = pyqtSignal()
    trace_replay_progress = pyqtSignal(int, int) # (current_index, total_steps)
    replay_playing_changed = pyqtSignal(bool)    # True: dang tu phat replay; False: tam dung/dung
    script_error = pyqtSignal(str)               # loi thuc thi PASCL
    script_output = pyqtSignal(str)              # mot dong print/println cua kich ban
    rule_fired = pyqtSignal(float, str, str)     # (t, rule_id, summary) tu RuleEngine
    rule_message = pyqtSignal(str, float)        # (text, duration_s) tu ACTION_SHOW_MESSAGE

    _instance: Optional['PMEEngine'] = None

    @classmethod
    def get_instance(cls, doc: Optional[Document] = None) -> 'PMEEngine':
        """Singleton pattern cho động cơ PME toàn ứng dụng."""
        if cls._instance is None:
            cls._instance = PMEEngine(doc or Document())
        elif doc is not None and cls._instance.doc != doc:
            cls._instance.set_document(doc)
        return cls._instance

    def __init__(self, doc: Document, parent=None):
        super().__init__(parent)
        self.doc: Document = doc
        self.topology: Optional[ModelTopology] = None
        self.solver: Optional[BaseSolver] = None
        self.thread: Optional[PMEThread] = None

        self.state: str = SIM_STATE_STOPPED
        self.trace_buffer = SimulationTraceBuffer()
        self.replay_index: int = 0
        # Dong ho phat lai (Reproduktion): QTimer boc qua tung khung da ghi,
        # khong cham solver. Toc do chi thay doi nhip cua no.
        self.replay_speed: float = 1.0
        self._replay_timer = QTimer(self)
        self._replay_timer.setSingleShot(False)
        self._replay_timer.timeout.connect(self._replay_tick)
        # Dong ho nhip nhe cho che do thuan tuong tac (khong PM, khong PASCL, co eventRules)
        self._interactive_timer = QTimer(self)
        self._interactive_timer.setSingleShot(False)
        self._interactive_timer.timeout.connect(self._interactive_tick)
        self._interactive_t: float = 0.0
        self._interactive_dt: float = 0.05
        self._interactive_active: bool = False
        self._last_rule_t: float = 0.0
        self._last_script_has_time: bool = True
        self._on_stop_fired: bool = False

        from pme.rules.rule_engine import RuleEngine
        self.rule_engine = RuleEngine()
        self.rule_engine.add_listener(self._on_rule_fired)
        # Theo dõi các biến Model bị RuleEngine gán trong phiên chạy để dọn sạch khi Stop/Reset/Restart
        # (giữ nguyên giá trị thanh trượt/ô nhập do người dùng tự đặt tay).
        self._rule_var_overrides: set[str] = set()
        self.rule_engine.set_action_hooks(
            set_var=self.set_rule_variable,
            sim_control=self._handle_rule_sim_control,
            show_message=self._handle_rule_message,
        )

        self.view = None
        self.script_interpreter = None
        # Snapshot model.data cua moi Widget luc bam Play (de tra ve thiet ke).
        self._design_snapshot: dict = {}
        # Snapshot user_overrides truoc phien chay (bao toan gia tri dat tay luc thiet ke,
        # don sach bien do runtime nhu MouseMeasure / keo thanh truot giua chung khi dung/reset).
        self._design_user_overrides: dict[str, float] = {}
        self._has_design_override_snapshot: bool = False
        # Cache day du diem do thi cua lan chay vua roi de cat lat O(1) khi Replay.
        self._replay_graph_cache: dict = {}
        # Snapshot thread-safe cho GUI controls (measureType==6, BUG-08).
        import threading
        self._gui_control_lock = threading.Lock()
        self._gui_control_values: dict[str, float] = {}
        # Nha cung cap gia tri kenh do (chi tao khi mo hinh co PM Measure).
        self.measle_manager = None

    def set_document(self, doc: Document):
        """Chuyển giao tài liệu mô hình làm việc mới."""
        if self.is_running():
            self.stop()
        if self.script_interpreter and self.script_interpreter.is_running():
            self.script_interpreter.stop()
        self.script_interpreter = None
        self.doc = doc
        self.topology = None
        self.solver = None
        self.measle_manager = None
        self.trace_buffer.clear()
        self._replay_graph_cache = {}
        if hasattr(self, "user_overrides") and isinstance(self.user_overrides, dict):
            self.user_overrides.clear()
        self._design_user_overrides = {}
        self._has_design_override_snapshot = False
        with self._gui_control_lock:
            self._gui_control_values.clear()
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)

    def attach_view(self, view):
        """Gắn cầu nối giao diện (interface do lớp gui cài đặt, xem gui/pme_view_bridge.py)."""
        self.view = view

    def is_running(self) -> bool:
        return self.state == SIM_STATE_RUNNING

    def is_paused(self) -> bool:
        return self.state == SIM_STATE_PAUSED

    def is_stopped(self) -> bool:
        return self.state == SIM_STATE_STOPPED

    def is_finished_state(self) -> bool:
        return self.state == SIM_STATE_FINISHED

    def is_replaying(self) -> bool:
        return self.state == SIM_STATE_REPLAYING

    @staticmethod
    def _extract_legacy_script_end_time(script: str) -> Optional[float]:
        """Đọc mốc `tEnde` trong kịch bản chuẩn do JPAKMA tự sinh cũ (`tEnde := X;` + `if (t > tEnde) then break;`)."""
        if not script:
            return None
        import re
        if not re.search(r"if\s*\(\s*t\s*>\s*tEnde\s*\)\s*then\s*break\b", script):
            return None
        m = re.search(r"(?m)^\s*tEnde\s*:=\s*([0-9]+(?:\.[0-9]+)?)\s*;", script)
        if not m:
            return None
        val = float(m.group(1))
        return val if math.isfinite(val) else None

    def get_time_limit(self) -> tuple[Optional[float], bool]:
        """Trả về ``(t_end_display, is_endless)`` cho huy hiệu trạng thái trên Canvas."""
        if self._interactive_active or self.is_replaying():
            return (None, False)
        if self._is_script_driven():
            from pme.execution_mode import should_auto_generate_script
            settings = getattr(self.doc, "settings", None) if self.doc is not None else None
            if settings is None:
                return (None, False)
            if not should_auto_generate_script(self.doc):
                auto_flag = (
                    bool(settings.get_bool(ATTR_AUTO_SCRIPT, True))
                    if hasattr(settings, "get_bool")
                    else bool(settings.get(ATTR_AUTO_SCRIPT, True))
                )
                if auto_flag:
                    legacy_end = self._extract_legacy_script_end_time(
                        getattr(self.doc, "script_content", "") or ""
                    )
                    if legacy_end is not None:
                        return (legacy_end, False)
                return (None, False)
            params = ModelParameters(settings)
            times = None
        else:
            solver = self.solver
            if solver is None:
                return (None, False)
            params = getattr(solver, "params", None)
            times = getattr(solver, "_times", None)
        break_opt = (
            getattr(params, "break_option", BREAK_OPTION_END_TIME)
            if params is not None
            else BREAK_OPTION_END_TIME
        )
        if times is not None:
            if times and break_opt == BREAK_OPTION_END_TIME:
                return (float(times[-1]), False)
            return (None, False)
        if break_opt == BREAK_OPTION_NEVER:
            return (None, True)
        if break_opt == BREAK_OPTION_CONDITION:
            return (None, False)
        t_end = getattr(params, "t_end", None)
        if t_end is not None and math.isfinite(float(t_end)):
            return (float(t_end), False)
        return (None, False)

    def _collect_measure_channels(self) -> list:
        """Tổng hợp tên kênh đo (measureType==9) được các PM Measure tham chiếu."""
        channels: list[str] = []
        measures = getattr(self.topology, "list_of_measures", None)
        if measures is None:
            return channels
        for wm in measures.models:
            if wm.get_int(ATTR_MEASURE_TYPE, 9) != 9:
                continue
            ch = str(wm.get(ATTR_MEASURE_CHANNEL, "") or "")
            if ch and ch not in channels:
                channels.append(ch)
        return channels

    def _build_measle_provider(self):
        """Tạo MeasleManager (mặc định = SyntheticDevice) và định nghĩa các kênh
        đo của mô hình. Trả None nếu không kênh nào -> solver dùng Noop
        (không đo lường), bảo toàn hành vi cũ."""
        channels = self._collect_measure_channels()
        if not channels:
            self.measle_manager = None
            return None
        from measle.measle_manager import get_shared_measle_manager
        # Dung chung singleton voi dialog Measle Setup (Phase 32) de Oscilloscope
        # va bo giai so xem/cung cap DUNG MOT thiet bi do luong.
        mgr = self.measle_manager or get_shared_measle_manager()
        mgr.define_measurement(channels)
        self.measle_manager = mgr
        return mgr

    def _start_measle(self):
        """Khởi động phiên đo theo nhịp vi phân của bộ giải."""
        if self.measle_manager is None or self.solver is None:
            return
        dt_ms = max(1.0, float(self.solver.dt) * 1000.0)
        self.measle_manager.start_measurement(dt_ms)

    def _stop_measle(self):
        if self.measle_manager is not None:
            try:
                self.measle_manager.stop_measurement()
            except Exception:
                pass

    def _script_measle_manager(self):
        """Manager đo lường cho kịch bản PASCL (setupMeasurement(), getMeasurement()...).

        Dùng lại manager của bộ giải nếu đã có, nếu không thì lấy singleton chung
        với dialog Measle Setup -> kịch bản và PM Measure đọc CÙNG một thiết bị.
        """
        if self.measle_manager is not None:
            return self.measle_manager
        try:
            from measle.measle_manager import get_shared_measle_manager
            self.measle_manager = get_shared_measle_manager()
        except Exception:
            self.measle_manager = None
        return self.measle_manager

    def _refresh_gui_control_snapshot(self):
        """Doc gia tri ban dau cua cac GUI control tren Tab Animation (GUI thread)."""
        reader = getattr(self.view, "read_gui_control_values", None)
        if not callable(reader):
            return
        try:
            vals = reader() or {}
        except Exception:
            vals = {}
        with self._gui_control_lock:
            self._gui_control_values.update(vals)
            if hasattr(self, "user_overrides") and self.user_overrides:
                self._gui_control_values.update(self.user_overrides)

    def set_gui_control_value(self, name: str, val: float):
        """Cap nhat thread-safe gia tri 1 GUI control de solver doc o measureType==6."""
        try:
            num = float(val)
        except (TypeError, ValueError):
            return
        with self._gui_control_lock:
            self._gui_control_values[str(name)] = num

    def get_gui_control_value(self, name: str, default: float = 0.0) -> float:
        """Doc thread-safe gia tri GUI control (goi tu PMEThread/BaseSolver)."""
        with self._gui_control_lock:
            if name in self._gui_control_values:
                return float(self._gui_control_values[name])
        return float(default)

    def _create_solver(self) -> BaseSolver:
        """Khởi tạo bộ giải số tương ứng với tùy chọn cấu hình."""
        self.topology = ModelTopology(self.doc)
        opt = self.doc.settings.get_int("coreProgramOption", 0)

        # Nap gia tri GUI control khoi dau (GUI thread) truoc khi khoi chay solver (BUG-08).
        self._refresh_gui_control_snapshot()

        # Chèn provider đo lường (nếu mô hình có PM Measure) vào bộ giải.
        provider = self._build_measle_provider()

        # Ưu tiên chạy theo bảng dữ liệu đã import nếu người dùng bật trong tab Model.
        from model.data_table import load_model_data_table
        data_table = load_model_data_table(self.doc)
        if data_table is not None and data_table.is_active():
            from pme.solvers.table_solver import TableSolver
            solver = TableSolver(
                self.doc, data_table, self.topology, provider=provider,
                gui_control_reader=self.get_gui_control_value)
        # Ánh xạ tùy chọn phương pháp giải số
        elif opt in (SOLVER_OPT_RK4_LN, SOLVER_OPT_RK4_QN):
            solver = RungeKutta4Solver(
                self.doc, self.topology, provider=provider,
                gui_control_reader=self.get_gui_control_value)
        elif opt in (SOLVER_OPT_EULER_ENHANCED_LN, SOLVER_OPT_EULER_ENHANCED_QN):
            solver = EulerSolver(
                self.doc, self.topology, enhanced=True, provider=provider,
                gui_control_reader=self.get_gui_control_value)
        else:
            solver = EulerSolver(
                self.doc, self.topology, enhanced=False, provider=provider,
                gui_control_reader=self.get_gui_control_value)

        if solver and hasattr(solver, "state"):
            # Nap gia tri khoi tao cho cac bien dich ro rang (vd Touchpad target0/target1) tai t=0
            target_reader = getattr(self.view, "read_gui_target_values", None)
            if callable(target_reader):
                try:
                    for tname, tval in (target_reader() or {}).items():
                        if tname in solver.state:
                            solver.state[tname] = float(tval)
                except Exception:
                    pass
            if hasattr(self, "user_overrides"):
                solver.state.update(self.user_overrides)
        return solver

    # =========================================================================
    # 3 CHẾ ĐỘ VẬN HÀNH: F9 (ORIGINAL SIMULATION), F10 (REPLAY), F11 (STEP)
    # =========================================================================

    def run_or_stop(self):
        """Thực thi hoặc Dừng mô phỏng (Phím tắt F9 / Nút Run-Stop).

        B1: khi đang chạy / tạm dừng / vừa hoàn tất, bấm ■ trả widget + video
        về trạng thái thiết kế và mở khóa chỉnh sửa nhưng GIỮ lại đường cong
        đồ thị và vệt stamp (chỉ nút Reset Ctrl+R mới xóa sạch chúng).
        """
        if self.is_running() or self.is_paused() or self.is_finished_state():
            self.stop(restore_design=True)
        elif self.is_replaying():
            self.exit_replay(restore_design=True)
        else:
            self.start_simulation()

    def _is_script_driven(self) -> bool:
        """Kiểm tra xem dự án có chạy bằng kịch bản PASCL hay không (nguồn sự thật: pme/execution_mode.py)."""
        from pme.execution_mode import is_script_driven
        return is_script_driven(self.doc)

    def _auto_create_script(self):
        """
        Ánh xạ từ RunScriptAction.createScript() trong Java (dòng 100-109).
        Nếu auto_script bật và có PM widget / onChange / Extensions, tự động sinh
        kịch bản PASCL và cập nhật doc.script_content + ScriptView.
        """
        if not self.doc:
            return

        # Đồng bộ model từ GUI trước khi kiểm tra và sinh script
        sync = getattr(self.view, "sync_document", None)
        if callable(sync):
            sync()

        try:
            from pme.execution_mode import auto_generate_script

            script = auto_generate_script(self.doc)
            if script:
                # Cập nhật vào ScriptView nếu đang mở
                set_script = getattr(self.view, "set_script_text", None)
                if callable(set_script):
                    set_script(script)
        except Exception as e:
            print(f"[PMEEngine._auto_create_script] Error: {e}")

    def start_simulation(self):
        """Bắt đầu chạy mô phỏng vi phân liên tục hoặc kịch bản hoạt họa (Chế độ F9)."""
        # Nếu khởi chạy lại từ PAUSED/FINISHED/RUNNING/REPLAYING, phải khôi phục hình học
        # thiết kế TRƯỚC khi chụp _snapshot_design_geometry() để không chụp nhầm frame cuối.
        need_restore = (self.state != SIM_STATE_STOPPED) and bool(getattr(self, "_design_snapshot", None))
        if self.is_replaying():
            self.exit_replay(restore_design=need_restore)
        else:
            self.stop(restore_design=need_restore)
        self._on_stop_fired = False

        from util.task_progress import wait_cursor
        with wait_cursor():
            # Chup snapshot thiet KE TRUOC khi chay (moi ghi de cua animation xuong
            # model duoc thuc hien sau nay) -> STOP/Reset/ket-thuc tra ve dung
            # trang thai thiet ke truoc bam Play (ap2 JPAKMA).
            self._snapshot_design_geometry()
            self._snapshot_design_overrides()

            # Tự động sinh kịch bản PASCL từ model trước khi chạy
            # Ánh xạ từ RunScriptAction.runScript() dòng 52-53: createScript(doc)
            self._auto_create_script()

            # Nap tap luat khong code (__SETTINGS__.eventRules) va reset trang thai runtime
            self.rule_engine.load_from_doc(self.doc)
            self._last_rule_t = self._read_start_time()

        from pme.execution_mode import resolve_run_mode, RUN_MODE_SCRIPT, RUN_MODE_INTERACTIVE
        run_mode = resolve_run_mode(self.doc)

        # 1. Chế độ kịch bản hoạt họa PASCL (Script-driven Animation như kanone.pap, sinusbommel.pap)
        if run_mode == RUN_MODE_SCRIPT:
            # Tự động chuyển sang Tab Hoạt họa (Animation Tab - index 0) để người dùng theo dõi và tương tác
            show_tab = getattr(self.view, "show_animation_tab", None)
            if callable(show_tab):
                show_tab()

            scene = None
            get_scene = getattr(self.view, "animation_scene", None)
            if callable(get_scene):
                scene = get_scene()
            if scene:
                import os
                from pme.script.pascl_interpreter import PASCLInterpreter
                base_path = os.path.dirname(self.doc.file_path) if self.doc.file_path else ""
                self.script_interpreter = PASCLInterpreter()
                with wait_cursor():
                    compiled = self.script_interpreter.compile(self.doc.script_content, base_path=base_path)
                if compiled:
                    self.script_interpreter.simulation_finished.connect(self._on_simulation_finished)
                    self.script_interpreter.runtime_error.connect(self.script_error)
                    self.script_interpreter.console_output.connect(self.script_output)
                    self.script_interpreter.step_executed.connect(self._on_script_frame)
                    self._last_script_has_time = False
                    self.state = SIM_STATE_RUNNING
                    self.state_changed.emit(self.state)
                    self.trace_buffer.clear()
                    self._replay_graph_cache = {}
                    self._fire_rule_lifecycle("on_start", self._last_rule_t, {})
                    self._control_videos("start")
                    self.script_interpreter.execute(scene, measle=self._script_measle_manager())
                    return

        # 1b. Che do thuan tuong tac (KHONG co PM widget, KHONG PASCL, CO eventRules)
        if run_mode == RUN_MODE_INTERACTIVE:
            show_tab = getattr(self.view, "show_animation_tab", None)
            if callable(show_tab):
                show_tab()
            self.trace_buffer.clear()
            self._replay_graph_cache = {}
            self._interactive_t = self._read_start_time()
            self._interactive_dt = self._read_interactive_dt()
            self._interactive_active = True
            self.state = SIM_STATE_RUNNING
            self._fire_rule_lifecycle("on_start", self._interactive_t, {})
            st0 = dict(getattr(self, "user_overrides", {}))
            st0["t"] = self._interactive_t
            idx0 = self.trace_buffer.append(self._interactive_t, st0)
            self._save_frame_meta(idx0, force_visual=True)
            self.state_changed.emit(self.state)
            self._control_videos("start")
            speed_up = self._read_speed_up()
            interval_ms = max(16, int(round(self._interactive_dt * 1000.0 / speed_up)))
            self._interactive_timer.start(interval_ms)
            return

        # 2. Chế độ mô hình vi phân ODE thông thường (Model-driven ODE Physics như kanone.pap, gekpendel.pap)
        with wait_cursor():
            self.topology = ModelTopology(self.doc)
        # De check_consistency(show_dialog=True) ngoai wait_cursor de dialog bao loi khong bi con tro cho
        from pme.execution_mode import has_active_data_table
        if not has_active_data_table(self.doc) and not self.topology.check_consistency(show_dialog=True):
            return

        with wait_cursor():
            self.solver = self._create_solver()
            self._start_measle()
        self.trace_buffer.clear()
        self._replay_graph_cache = {}

        # Dọn sạch vết Stamping nếu có cấu hình stampClear
        if self.doc.settings.get_bool(ATTR_STAMP_CLEAR, False):
            self.clear_canvas_stamps()

        # Xóa các đường cong đồ thị của lần chạy trước để vẽ mới từ t0
        reset_graphs = getattr(self.view, "reset_graphs", None)
        if callable(reset_graphs):
            reset_graphs()

        # Ghi và đồng bộ khung khởi đầu tại t0 ĐÚNG 1 LẦN trước khi bật luồng nền
        self.state = SIM_STATE_RUNNING
        self._fire_rule_lifecycle("on_start", self.solver.time, self.solver.state)
        idx0 = self.trace_buffer.append(self.solver.time, self.solver.state)
        self.dispatch_simulation_step(self.solver.time, self.solver.state)
        self._save_frame_meta(idx0)

        # Khởi tạo luồng tính toán nền (emit_initial=False để không lặp lại t0, bật batch queue tránh nghẽn event loop)
        self.thread = PMEThread(self.solver, emit_initial=False, use_batch_queue=True)
        self.thread.steps_ready.connect(self._on_steps_ready)
        self.thread.simulation_finished.connect(self._on_simulation_finished)
        self.thread.simulation_stopped.connect(self._on_simulation_stopped)

        self.state_changed.emit(self.state)
        self._control_videos("start")
        self.thread.start()

    def pause(self):
        """Tạm dừng tính toán mô phỏng (Phím Space)."""
        if self.is_running():
            if self._interactive_active:
                self._interactive_timer.stop()
                self._control_videos("pause")
                self.state = SIM_STATE_PAUSED
                self.state_changed.emit(self.state)
            elif self.script_interpreter and self.script_interpreter.is_running():
                self.script_interpreter.pause()
                self._control_videos("pause")
                self.state = SIM_STATE_PAUSED
                self.state_changed.emit(self.state)
            elif self.thread:
                self.thread.pause_simulation(True)
                self._control_videos("pause")
                self.state = SIM_STATE_PAUSED
                self.state_changed.emit(self.state)

    def resume(self):
        """Tiếp tục tính toán sau khi tạm dừng."""
        if self.is_paused():
            if self._interactive_active:
                speed_up = self._read_speed_up()
                interval_ms = max(16, int(round(self._interactive_dt * 1000.0 / speed_up)))
                self._interactive_timer.start(interval_ms)
                self._control_videos("resume")
                self.state = SIM_STATE_RUNNING
                self.state_changed.emit(self.state)
            elif self.script_interpreter and self.script_interpreter.is_paused():
                self.script_interpreter.resume()
                self._control_videos("resume")
                self.state = SIM_STATE_RUNNING
                self.state_changed.emit(self.state)
            elif self.thread:
                self.thread.pause_simulation(False)
                self._control_videos("resume")
                self.state = SIM_STATE_RUNNING
                self.state_changed.emit(self.state)

    def toggle_pause(self):
        """Hoán đổi trạng thái Pause / Resume; khi đã FINISHED thì chạy lại từ đầu (Phương án A)."""
        if self.is_running():
            self.pause()
        elif self.is_paused():
            self.resume()
        elif self.is_finished_state():
            self.start_simulation()

    def single_step(self):
        """Tiến đúng 1 bước vi phân dt (Chế độ F11)."""
        if self.is_replaying():
            return
        if self._is_script_driven():
            # Trong chế độ script, không hỗ trợ single step ODE
            return

        from pme.execution_mode import resolve_run_mode, RUN_MODE_INTERACTIVE

        if self.is_finished_state():
            self.stop(restore_design=bool(getattr(self, "_design_snapshot", None)))

        if self.is_stopped():
            self._on_stop_fired = False
            # Chụp snapshot thiết kế và đồng bộ thay đổi trên canvas vào Document trước khi bước
            self._snapshot_design_geometry()
            self._snapshot_design_overrides()
            sync = getattr(self.view, "sync_document", None)
            if callable(sync):
                sync()
            if self._is_script_driven():
                return

            self.rule_engine.load_from_doc(self.doc)
            self._last_rule_t = self._read_start_time()
            self.trace_buffer.clear()
            self._replay_graph_cache = {}

            if self.doc.settings.get_bool(ATTR_STAMP_CLEAR, False):
                self.clear_canvas_stamps()
            reset_graphs = getattr(self.view, "reset_graphs", None)
            if callable(reset_graphs):
                reset_graphs()

            run_mode = resolve_run_mode(self.doc)
            if run_mode == RUN_MODE_INTERACTIVE:
                self._interactive_t = self._read_start_time()
                self._interactive_dt = self._read_interactive_dt()
                self._interactive_active = True
                self.state = SIM_STATE_PAUSED
                self._fire_rule_lifecycle("on_start", self._interactive_t, {})
                st0 = dict(getattr(self, "user_overrides", {}))
                st0["t"] = self._interactive_t
                idx0 = self.trace_buffer.append(self._interactive_t, st0)
                self._save_frame_meta(idx0, force_visual=True)
                self._step_interactive_once()
                self.state_changed.emit(self.state)
                return

            # Chế độ ODE: khởi tạo mô hình, ghi khung t0 và bước đúng 1 nhịp dt
            from pme.execution_mode import has_active_data_table
            self.topology = ModelTopology(self.doc)
            if not has_active_data_table(self.doc) and not self.topology.check_consistency(show_dialog=True):
                return
            self.solver = self._create_solver()
            self._start_measle()

            self.state = SIM_STATE_PAUSED
            self._fire_rule_lifecycle("on_start", self.solver.time, self.solver.state)
            idx0 = self.trace_buffer.append(self.solver.time, self.solver.state)
            self.dispatch_simulation_step(self.solver.time, self.solver.state)
            self._save_frame_meta(idx0)

            self.thread = PMEThread(self.solver, emit_initial=False, use_batch_queue=True)
            self.thread.steps_ready.connect(self._on_steps_ready)
            self.thread.simulation_finished.connect(self._on_simulation_finished)
            self.thread.simulation_stopped.connect(self._on_simulation_stopped)

            self.thread.paused = True
            self.thread.trigger_single_step()
            self.state_changed.emit(self.state)
            self.thread.start()
        elif self.is_running():
            self.pause()
            if self._interactive_active:
                self._step_interactive_once()
            elif self.thread and self.thread.isRunning():
                self.thread.trigger_single_step()
        elif self.is_paused():
            if self._interactive_active:
                self._step_interactive_once()
            elif self.thread and self.thread.isRunning():
                self.thread.trigger_single_step()

    def stop(self, *, restore_design: bool = False):
        """Dừng hoàn toàn quá trình mô phỏng.

        ``restore_design=True``: trả widget về trạng thái thiết kế (dùng cho nút ■ Stop F9
        và khi khởi chạy lại từ FINISHED/PAUSED mà vẫn giữ nguyên đồ thị & vệt stamp).
        """
        was_active = self.state in (SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_FINISHED)
        stop_t = self._interactive_t if self._interactive_active else (
            self.solver.time if self.solver is not None else self._last_rule_t
        )
        stop_state = dict(self.solver.state) if (self.solver is not None and hasattr(self.solver, "state")) else {}

        self._replay_timer.stop()
        self.replay_playing_changed.emit(False)
        self._interactive_timer.stop()
        self._interactive_active = False
        if self.script_interpreter:
            self.script_interpreter.stop()
            self.script_interpreter = None
        if self.thread:
            try:
                self.thread.steps_ready.disconnect()
            except Exception:
                pass
            try:
                self.thread.step_computed.disconnect()
            except Exception:
                pass
            try:
                self.thread.simulation_finished.disconnect()
            except Exception:
                pass
            try:
                self.thread.simulation_stopped.disconnect()
            except Exception:
                pass
            if self.thread.isRunning():
                self.thread.stop_simulation()
                self.thread.wait(500)
            else:
                if hasattr(self.thread, "clear_pending_queue"):
                    self.thread.clear_pending_queue()
        self._stop_measle()
        self._control_videos("stop")
        if was_active and not self._on_stop_fired:
            self._fire_rule_lifecycle("on_stop", stop_t, stop_state)
        self._on_stop_fired = False
        self._restore_design_overrides()
        self._clear_rule_var_overrides()
        self.rule_engine.reset_runtime()
        if restore_design:
            self._restore_design_geometry()
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)

    def _read_speed_up(self) -> float:
        """Đọc hệ số Time speed-up từ cấu hình dự án (mặc định 1.0 = thời gian thực 1:1)."""
        settings = getattr(self.doc, "settings", None)
        if settings is None:
            return 1.0
        try:
            val = float(settings.get(ATTR_CORE_TIME_SPEED_UP, 1.0) or 1.0)
            return max(0.01, val)
        except (TypeError, ValueError):
            return 1.0

    def _control_videos(self, action: str, t: float = 0.0):
        """Điều phối vòng đời VideoWidget trên Canvas thông qua cầu nối view."""
        fn = getattr(self.view, "control_videos", None)
        if not callable(fn):
            return
        speed_up = self._read_speed_up()
        try:
            fn(action, t=float(t), t0=float(self._read_start_time()), speed_up=speed_up)
        except TypeError:
            try:
                fn(action, float(t))
            except Exception:
                pass
        except Exception:
            pass

    def _snapshot_design_overrides(self):
        """Chụp bảng user_overrides trước khi chạy mô phỏng để không lẫn biến runtime sau khi dừng."""
        cur = getattr(self, "user_overrides", None)
        self._design_user_overrides = dict(cur) if isinstance(cur, dict) else {}
        self._has_design_override_snapshot = True

    def _restore_design_overrides(self):
        """Khôi phục user_overrides về đúng trạng thái thiết kế trước phiên chạy."""
        if not getattr(self, "_has_design_override_snapshot", False):
            return
        restored = dict(getattr(self, "_design_user_overrides", {}) or {})
        if hasattr(self, "user_overrides") and isinstance(self.user_overrides, dict):
            self.user_overrides.clear()
            self.user_overrides.update(restored)
        elif restored:
            self.user_overrides = restored
        self._has_design_override_snapshot = False
        with self._gui_control_lock:
            self._gui_control_values.clear()
            self._gui_control_values.update(restored)

    def _clear_rule_var_overrides(self):
        """Gỡ các giá trị biến do RuleEngine gán tạm trong phiên chạy trước (không đụng thanh trượt user)."""
        overrides = getattr(self, "user_overrides", None)
        rule_keys = getattr(self, "_rule_var_overrides", None)
        if overrides and rule_keys:
            for k in list(rule_keys):
                overrides.pop(k, None)
        if rule_keys is not None:
            rule_keys.clear()

    def set_rule_variable(self, var_name: str, val: float):
        """Gán biến Model từ hành động ACTION_SET_VAR của Event Board (an toàn theo phiên chạy)."""
        if not var_name:
            return
        self._rule_var_overrides.add(var_name)
        self.update_variable(var_name, val)

    def restart_simulation(self):
        """Đưa toàn bộ trạng thái Model & đối tượng về ban đầu rồi chạy lại ngay (ACTION_SIM_CONTROL='restart')."""
        self.reset()
        self.start_simulation()

    def _handle_rule_sim_control(self, cmd: str):
        """Điều khiển vòng đời mô phỏng từ Event Board (hoãn sang cuối tick để tránh đệ quy)."""
        from util.constants.event_rule_constants import (
            SIM_CMD_PAUSE, SIM_CMD_STOP, SIM_CMD_RESET, SIM_CMD_RESTART,
        )
        action_map = {
            SIM_CMD_PAUSE: self.pause,
            SIM_CMD_STOP: self.stop,
            SIM_CMD_RESET: self.reset,
            SIM_CMD_RESTART: self.restart_simulation,
        }
        fn = action_map.get((cmd or "").strip().lower())
        if fn is not None:
            QTimer.singleShot(0, fn)

    def _handle_rule_message(self, text: str, duration_s: float):
        """Phát thông báo nổi cho MainView hiển thị (ACTION_SHOW_MESSAGE)."""
        self.rule_message.emit(str(text or ""), float(duration_s))

    def reset(self):
        """Dung/Reset: dua solver ve t0 va (ap2 JPAKMA) hoi phuc widget ve
        TRANG THAI THIET KE truoc khi chay animation (khong dung o t0/frame cuoi)."""
        from pme.execution_mode import has_pm_widgets, has_active_data_table

        self.stop()
        self._replay_graph_cache = {}
        self.clear_canvas_stamps()
        if self._is_script_driven():
            rebuild = getattr(self.view, "rebuild_animation", None)
            if callable(rebuild):
                rebuild()
            self.state = SIM_STATE_STOPPED
            self.state_changed.emit(self.state)
            return

        if not has_pm_widgets(self.doc) and not has_active_data_table(self.doc):
            reset_graphs = getattr(self.view, "reset_graphs", None)
            if callable(reset_graphs):
                reset_graphs()
            self._restore_design_geometry()
            self.state = SIM_STATE_STOPPED
            self.state_changed.emit(self.state)
            return

        if self.solver is None:
            self.solver = self._create_solver()
        else:
            self.solver.reset()

        # Phat trang thai khoi dau tai t0 (cap gia tri solver/Model tab), sau do
        # hoi phuc HINH HOC widget ve thiet ke va xoa sach do thi / vet stamp
        # (tranh dispatch_simulation_step chen lai 1 diem (t0, y0) hoac 1 vet stamp thua).
        self.dispatch_simulation_step(self.solver.time, self.solver.state)
        reset_graphs = getattr(self.view, "reset_graphs", None)
        if callable(reset_graphs):
            reset_graphs()
        self.clear_canvas_stamps()
        self._restore_design_geometry()
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)

    def replay_trace(self, start_index: int = 0):
        """Tai hien dau vet chuyen dong tu bo dem lich su (Che do F10).

        Gio day BAT DAU mot vong phat lai co dong ho (khong chi nhay toi khung
        dau nhu cu). Xem them play_replay/pause_replay/toggle_replay/set_replay_speed.
        """
        self.play_replay(start_index)

    def play_replay(self, start_index: int = 0):
        """Phat lai chuyen dong da ghi, bat dau tu `start_index`.

        - Bo dem rong: chay mo phong truoc roi moi co vet.
        - Dang chay/tam (khong phai REPLAYING): dung luong/solver de khong xung dot.
        - Tu STOPPED: chup lai snapshot thiet ke hien tai de khi thoat Replay
          phuc hoi dung vi tri nguoi dung vua thiet ke.
        - Chup cache diem do thi (O(1) cat lat khi tua, khong ve zig-zag nguoc).
        """
        if self.trace_buffer.size() == 0:
            print("[PMEEngine] Trace buffer is empty, running simulation first...")
            self.start_simulation()
            return
        self._replay_timer.stop()
        if self.state != SIM_STATE_REPLAYING:
            was_stopped = (self.state == SIM_STATE_STOPPED)
            if not was_stopped:
                self.stop()
            else:
                self._snapshot_design_geometry()
            self._replay_graph_cache = self._snapshot_graph_curves()
            self.state = SIM_STATE_REPLAYING
            self.state_changed.emit(self.state)
        size = self.trace_buffer.size()
        clamped = max(0, min(int(start_index), size - 1))
        self.seek_trace_index(clamped)
        self._replay_timer.start(self._replay_interval_ms())
        self.replay_playing_changed.emit(True)

    def pause_replay(self):
        """Tam dung phat lai (giu nguyen khung dang hien)."""
        self._replay_timer.stop()
        if self.state == SIM_STATE_REPLAYING:
            self.replay_playing_changed.emit(False)

    def is_replay_paused(self) -> bool:
        return (self.state == SIM_STATE_REPLAYING
                and not self._replay_timer.isActive())

    def toggle_replay(self):
        """Nut play/pause cua thanh phat lai: dang chay -> dung; dung -> chay tiep.

        Da chay den khung cuoi thi bam lai quay ve dau.
        """
        if self.state != SIM_STATE_REPLAYING:
            self.play_replay(0)
            return
        if self._replay_timer.isActive():
            self.pause_replay()
        else:
            if self.replay_index >= self.trace_buffer.size() - 1:
                self.seek_trace_index(0)
            self._replay_timer.start(self._replay_interval_ms())
            self.replay_playing_changed.emit(True)

    def step_replay(self, delta: int = 1) -> bool:
        """Buoc tung khung khi dang phat lai (khong dung solver). Tra ve False
        neu khong o che do REPLAYING hoac khong co vet.
        """
        if self.state != SIM_STATE_REPLAYING:
            return False
        size = self.trace_buffer.size()
        if size == 0:
            return False
        self.pause_replay()
        idx = max(0, min(self.replay_index + delta, size - 1))
        self.seek_trace_index(idx)
        return True

    def exit_replay(self, restore_design: bool = True):
        """Thoat che do phat lai, khoi phuc do thi day du va tra vat ve trang thai thiet ke."""
        self._replay_timer.stop()
        self.replay_playing_changed.emit(False)
        if self._replay_graph_cache:
            self._apply_graph_slice(self._replay_graph_cache, None)
            self._replay_graph_cache = {}
        self._control_videos("stop")
        if restore_design:
            self._restore_design_geometry()
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)

    def _replay_tick(self):
        """Mot nhip dong ho: tien mot khung; cham khung cuoi thi tam dung de nguoi dung tua/xem lai."""
        nxt = self.replay_index + 1
        if nxt < self.trace_buffer.size():
            self.seek_trace_index(nxt)
        else:
            self.pause_replay()

    def _replay_interval_ms(self) -> int:
        speed = max(REPLAY_SPEED_MIN, min(self.replay_speed, REPLAY_SPEED_MAX))
        return max(1, int(round(REPLAY_BASE_INTERVAL_MS / speed)))

    def set_replay_speed(self, speed: float):
        """Doi toc do phat lai (0.25x..8x); cap nhat nhip ngay neu dang chay."""
        self.replay_speed = float(speed)
        if self._replay_timer.isActive():
            self._replay_timer.start(self._replay_interval_ms())

    def seek_trace_index(self, index: int):
        """Tua dòng thời gian tới chỉ mục snapshot chỉ định."""
        snap = self.trace_buffer.get_snapshot(index)
        if snap is not None:
            t, state = snap
            self.replay_index = index
            self.dispatch_simulation_step(t, state, is_replay=True, frame_index=index)
            self.trace_replay_progress.emit(index, self.trace_buffer.size())

    def update_variable(self, var_name: str, val: float):
        """Cập nhật giá trị biến số tức thời vào solver từ tương tác người dùng (Scrollbar, Touchpad, EditWidget).
        Chan gia tri phi so: solver.state chi nhan SO (chuoi rac se lam NaN/crash
        buoc tich phan tiep theo) -> ignore im lang la du, UI da bao do tu goc."""
        try:
            num = float(val)
        except (TypeError, ValueError):
            return
        if not hasattr(self, "user_overrides"):
            self.user_overrides = {}
        self.user_overrides[var_name] = num
        self.set_gui_control_value(var_name, num)

        if self.solver and hasattr(self.solver, "state"):
            self.solver.state[var_name] = self.user_overrides[var_name]
            if self.state != SIM_STATE_RUNNING:
                self.dispatch_simulation_step(self.solver.time, self.solver.state)

        if self.state == SIM_STATE_RUNNING:
            self.rule_engine.notify_widget_changed(var_name)

    def get_variable(self, var_name: str, default=None):
        """Lấy giá trị hiện tại của biến số từ solver hoặc user_overrides."""
        if self.solver and hasattr(self.solver, "state") and var_name in self.solver.state:
            return self.solver.state[var_name]
        if hasattr(self, "user_overrides") and var_name in self.user_overrides:
            return self.user_overrides[var_name]
        return default

    # =========================================================================
    # PHÂN PHỐI DỮ LIỆU TỨC THỜI (LIVE DATA DISPATCHER)
    # =========================================================================

    def _on_rule_fired(self, t: float, rule_id: str, summary: str):
        self.rule_fired.emit(t, rule_id, summary)

    def _read_start_time(self) -> float:
        settings = getattr(self.doc, "settings", None)
        if settings is None:
            return 0.0
        try:
            return float(settings.get(ATTR_START_TIME, 0.0) or 0.0)
        except (TypeError, ValueError):
            return 0.0

    def _read_interactive_dt(self) -> float:
        settings = getattr(self.doc, "settings", None)
        if settings is None:
            return 0.05
        try:
            dt = float(settings.get(ATTR_TIME_STEP, 0.05) or 0.05)
            return max(0.01, min(dt, 0.5))
        except (TypeError, ValueError):
            return 0.05

    def _get_rule_scene_and_items(self):
        get_scene = getattr(self.view, "animation_scene", None)
        scene = get_scene() if callable(get_scene) else None
        get_items = getattr(self.view, "animation_items", None)
        items = get_items() if callable(get_items) else []
        return scene, items

    def _fire_rule_lifecycle(self, trigger_type: str, t: float, state: dict):
        if not self.rule_engine.has_enabled_rules():
            return
        scene, items = self._get_rule_scene_and_items()
        self.rule_engine.fire_lifecycle(trigger_type, t, state, scene, items)

    def _tick_rules(self, t: float, state: dict, *, from_step: bool = False, items=None):
        """Cham luat Event Board khi dang RUNNING hoac vua tien 1 buoc Single Step (khong chay luc Reset/Replay)."""
        allowed = (self.state == SIM_STATE_RUNNING) or (from_step and self.state == SIM_STATE_PAUSED)
        if not allowed or not self.rule_engine.has_enabled_step_rules():
            return
        dt = max(0.0, float(t) - self._last_rule_t)
        self._last_rule_t = float(t)
        if items is None:
            scene, items = self._get_rule_scene_and_items()
        else:
            get_scene = getattr(self.view, "animation_scene", None)
            scene = get_scene() if callable(get_scene) else None
        self.rule_engine.tick(float(t), state, scene, items, dt=dt)

    def _capture_graph_counts(self) -> Optional[dict]:
        fn = getattr(self.view, "capture_graph_counts", None)
        if callable(fn):
            try:
                counts = fn()
                return counts if counts else None
            except Exception:
                pass
        return None

    def _snapshot_graph_curves(self) -> dict:
        fn = getattr(self.view, "snapshot_graph_curves", None)
        if callable(fn):
            try:
                return fn() or {}
            except Exception:
                pass
        return {}

    def _apply_graph_slice(self, full_curves: dict, counts=None) -> None:
        fn = getattr(self.view, "apply_graph_slice", None)
        if callable(fn):
            try:
                fn(full_curves, counts)
            except Exception:
                pass

    def _capture_visual_frame(self) -> Optional[dict]:
        fn = getattr(self.view, "capture_visual_frame", None)
        if callable(fn):
            try:
                frame = fn()
                return frame if frame else None
            except Exception:
                pass
        return None

    def _apply_visual_frame(self, frame: dict) -> None:
        fn = getattr(self.view, "apply_visual_frame", None)
        if callable(fn):
            try:
                fn(frame)
            except Exception:
                pass

    @staticmethod
    def _graph_counts_from_list(graphs) -> Optional[dict]:
        if not graphs:
            return None
        counts: dict = {}
        for g in graphs:
            try:
                counts[id(g)] = [len(c.points) for c in g.curves]
            except Exception:
                pass
        return counts if counts else None

    def _save_frame_meta(self, frame_index: int, *, force_visual: bool = False, graphs=None):
        """Luu kem so diem do thi va (khi can) anh chup truc quan cua khung `frame_index`."""
        if graphs is not None:
            gcounts = self._graph_counts_from_list(graphs)
        else:
            gcounts = self._capture_graph_counts()
        vframe = None
        if force_visual or self.rule_engine.has_enabled_rules():
            vframe = self._capture_visual_frame()
        if vframe is not None or gcounts is not None:
            self.trace_buffer.update_frame_meta(frame_index, visual_frame=vframe, graph_counts=gcounts)

    def _step_interactive_once(self):
        """Tien dung 1 buoc _interactive_dt o che do thuan tuong tac (Event Board)."""
        self._interactive_t += self._interactive_dt
        state = dict(getattr(self, "user_overrides", {}))
        state["t"] = self._interactive_t
        idx = self.trace_buffer.append(self._interactive_t, state)
        self.step_dispatched.emit(self._interactive_t, state)
        if self.is_paused():
            self._control_videos("seek", t=self._interactive_t)
        self._tick_rules(self._interactive_t, state, from_step=True)
        self._save_frame_meta(idx, force_visual=True)

    def _interactive_tick(self):
        """Mot nhip dong ho che do thuan tuong tac (khong PM, khong PASCL)."""
        if self.state != SIM_STATE_RUNNING or not self._interactive_active:
            return
        self._step_interactive_once()

    @staticmethod
    def _append_graph_points_only(graphs, t: float, state: dict) -> None:
        """Ghi điểm trực tiếp vào GraphWidget cho các bước trung gian khi gộp lô (không mất điểm)."""
        if not graphs:
            return
        ctx = state if state.get("t") == t else {**state, "t": t}
        for g in graphs:
            for idx, curve in enumerate(g.curves):
                px = eval_math_term(curve.term_x_func, ctx) if curve.term_x_func else t
                py = eval_math_term(curve.term_y_func, ctx) if curve.term_y_func else None
                if px is not None and py is not None:
                    g.add_point(idx, px, py)

    def _on_steps_ready(self, generation: int):
        """Xả lô bước tính từ PMEThread; giữ đủ mọi điểm dữ liệu nhưng gộp vẽ widget khi GUI chậm."""
        if self.state == SIM_STATE_STOPPED or self.thread is None:
            return
        batch = self.thread.drain_steps(expected_gen=generation)
        if not batch:
            return
        self._process_step_batch(batch)

    def _drain_pending_steps(self):
        """Xả các bước còn lại trước khi kết thúc tự nhiên để không bỏ sót khung cuối."""
        if self.state == SIM_STATE_STOPPED or self.thread is None:
            return
        batch = self.thread.drain_steps(expected_gen=self.thread.generation)
        if batch:
            self._process_step_batch(batch)

    def _process_step_batch(self, batch):
        if len(batch) == 1:
            t, state = batch[0]
            self._on_step_computed(t, state)
            return

        get_items = getattr(self.view, "animation_items", None)
        raw_items = get_items() if callable(get_items) else []
        non_stamp, _, graphs = self._get_scene_cache(raw_items)
        has_rules = self.rule_engine.has_enabled_rules()
        has_stamps = any(
            hasattr(it, "model") and it.model and it.model.get_bool(ATTR_STAMP, False)
            for it in non_stamp
        )
        can_coalesce = (not has_rules) and (not has_stamps)

        if not can_coalesce:
            for t, state in batch:
                if self.state == SIM_STATE_STOPPED:
                    return
                self._on_step_computed(t, state)
            return

        # Bước trung gian: ghi đủ trace_buffer, phát step_dispatched và nối điểm GraphWidget;
        # bỏ qua cập nhật hình học/repaint lặp lại của widget thường (sẽ vẽ ở bước cuối lô).
        for t, state in batch[:-1]:
            if self.state == SIM_STATE_STOPPED:
                return
            idx = self.trace_buffer.append(t, state)
            self.step_dispatched.emit(t, state)
            self._append_graph_points_only(graphs, t, state)
            gcounts = self._graph_counts_from_list(graphs)
            if gcounts is not None:
                self.trace_buffer.update_frame_meta(idx, graph_counts=gcounts)

        if self.state != SIM_STATE_STOPPED:
            t_last, state_last = batch[-1]
            self._on_step_computed(t_last, state_last)

    def _on_step_computed(self, t: float, state: dict):
        """Xử lý khi luồng nền tính toán xong 1 bước vi phân."""
        idx = self.trace_buffer.append(t, state)
        res = self.dispatch_simulation_step(t, state)
        non_stamp, graphs = res if isinstance(res, tuple) and len(res) == 2 else (None, None)
        self._tick_rules(t, state, from_step=True, items=non_stamp)
        self._save_frame_meta(idx, graphs=graphs)

    def _resolve_script_time(self, state: dict) -> tuple[float, bool]:
        """Tìm giá trị thời gian thực sự của kịch bản PASCL từ `state`.

        Thứ tự ưu tiên:
          1. Biến thời gian cấu hình trong Project Options (`ATTR_IMPLICIT_VARIABLE`, mặc định `"t"`).
          2. Dự phòng không phân biệt hoa/thường cho các kịch bản thủ công (`simT`, `sim_t`, `time`, ...).
        Trả về ``(t_value, has_time_var)``. Khi kịch bản chưa/không dùng biến thời gian
        (vd `kanone.pap` đang chờ bấm nút *Feuer*), trả ``(0.0, False)`` để huy hiệu trạng thái
        không hiển thị giả `t = 0.00s`.
        """
        if not state:
            return 0.0, False
        settings = getattr(self.doc, "settings", None) if self.doc is not None else None
        pref = ""
        if settings is not None:
            raw_pref = settings.get(ATTR_IMPLICIT_VARIABLE, DEFAULT_SIM_IMPLICIT_VAR)
            pref = str(raw_pref or DEFAULT_SIM_IMPLICIT_VAR).strip()
        if not pref:
            pref = DEFAULT_SIM_IMPLICIT_VAR

        if pref in state:
            return float(state[pref]), True

        lower_map = {k.lower(): v for k, v in state.items()}
        pref_low = pref.lower()
        if pref_low in lower_map:
            return float(lower_map[pref_low]), True

        for cand in SCRIPT_TIME_VAR_FALLBACKS:
            if cand in lower_map:
                return float(lower_map[cand]), True

        return 0.0, False

    def _on_script_frame(self):
        """Che do kich ban: phat mot buoc tinh moi khi kich ban ngat khung hinh.

        Chi ghi vet + anh chup truc quan + bao Live values (emit step_dispatched),
        KHONG goi dispatch_simulation_step vi kich ban tu dieu khien widget va tu
        vet quy dao; neu dispatch nua thi stamping se in vet trung hai lan.
        """
        interp = self.script_interpreter
        evaluator = getattr(interp.thread, "evaluator", None) if interp and interp.thread else None
        state: dict = {}
        if evaluator is not None:
            for name, value in list(getattr(evaluator, "globals", {}).items()):
                if name in SCRIPT_CONST_VARIABLES:
                    continue
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    state[name] = float(value)
        t, has_time = self._resolve_script_time(state)
        self._last_script_has_time = has_time
        idx = self.trace_buffer.append(t, state)
        self.step_dispatched.emit(t, state)
        self._tick_rules(t, state)
        self._save_frame_meta(idx, force_visual=True)

    def _on_simulation_finished(self):
        """Xử lý khi mô phỏng hoàn tất: giữ nguyên frame cuối ở trạng thái FINISHED
        (khóa Design Mode để tránh sửa nhầm tọa độ gốc); chỉ trả về thiết kế khi
        người dùng bấm Stop (F9) hoặc Reset (Ctrl+R)."""
        if self.state == SIM_STATE_STOPPED:
            return
        self._drain_pending_steps()
        was_interactive = self._interactive_active
        self._interactive_timer.stop()
        self._interactive_active = False
        stop_t = self._interactive_t if was_interactive else (
            self.solver.time if self.solver is not None else self._last_rule_t
        )
        stop_state = dict(self.solver.state) if (self.solver is not None and hasattr(self.solver, "state")) else {}
        if not self._on_stop_fired:
            self._on_stop_fired = True
            self._fire_rule_lifecycle("on_stop", stop_t, stop_state)
        # Tạm dừng video tại khung hình cuối (khớp vật thể trên canvas); chỉ tua về đầu khi Stop/Reset.
        self._control_videos("pause")
        self._restore_design_overrides()
        self._clear_rule_var_overrides()
        self.rule_engine.reset_runtime()
        self._stop_measle()
        self.state = SIM_STATE_FINISHED
        self.state_changed.emit(self.state)
        self.simulation_finished.emit()

    def _on_simulation_stopped(self):
        # PMEThread.run() phát simulation_stopped ngay sau simulation_finished -> không ghi đè FINISHED.
        if self.state not in (SIM_STATE_STOPPED, SIM_STATE_FINISHED):
            self.state = SIM_STATE_STOPPED
            self.state_changed.emit(self.state)

    def _get_animation_panel(self):
        """Panel hoạt họa do lớp gui cung cấp (PME không biết MainView)."""
        get_panel = getattr(self.view, "animation_panel", None)
        return get_panel() if callable(get_panel) else None

    def _snapshot_design_geometry(self):
        """Chụp model.data của mọi Widget animation LÚC BẮT ĐẦU chạy.

        Áp2 JPAKMA: model THIẾT KẾ không bị animation làm nhiễm. Việc đọc/ghi
        model của Widget thuộc lớp hiển thị (WidgetPanel.snapshot_design_state),
        tầng PME chỉ giữ snapshot dạng dict.
        """
        self._design_snapshot = {}
        # Vào phiên chạy mới: bỏ cache danh sách vật thể phụ thuộc hình học & đồ thị.
        self._referrers_cache = None
        self._graphs_cache = None
        self._referrers_cache_len = -1
        self._model_val_cache = None
        self._model_val_cache_len = -1
        panel = self._get_animation_panel()
        snapshot = getattr(panel, "snapshot_design_state", None)
        if callable(snapshot):
            try:
                self._design_snapshot = snapshot() or {}
            except Exception:
                self._design_snapshot = {}

    def _restore_design_geometry(self):
        """Áp2 JPAKMA (RUNTIME_STOP -> setDesignMode -> update(model)): khi
        STOP/Reset hoặc animation KẾT THÚC TỰ NHIÊN, phục hồi model.data từ
        snapshot lúc bấm Play rồi update_from_model -> widget về ĐÚNG TRẠNG
        THÁI THIẾT KẾ trước chạy (không phải frame t0, không dùng lại frame
        cuối). Chi phạm Animation panel; KHÔNG động graph curve / stamp trail
        (giữ nguyên 100% sau khi dừng theo thông lệ PAKMA).

        Phần đọc/ghi model của Widget do lớp hiển thị đảm nhận
        (WidgetPanel.restore_design_state)."""
        panel = self._get_animation_panel()
        restore = getattr(panel, "restore_design_state", None)
        if callable(restore):
            try:
                restore(getattr(self, "_design_snapshot", None))
            except Exception:
                pass

    @staticmethod
    def _has_object_ref_terms(item) -> bool:
        """Item co bat ky term nao (xterm/yterm/lengthterm/xstartterm/...) chua
        tham chieu doi tuong dang '<Ten>.token' -> phu thuoc HINH cua vat khac."""
        model = getattr(item, "model", None)
        if not model:
            return False
        try:
            data = getattr(model, "data", {})
            for key, val in dict(data).items():
                if not isinstance(key, str) or not isinstance(val, str):
                    continue
                if "term" in key.lower() and "<" in val:
                    return True
                # Liên kết điểm P1/P2 (Relative / Null point) cũng phụ thuộc hình vật đích.
                if key.endswith("_target") and val.strip():
                    return True
                # Tham chiếu trực tiếp thuộc tính vật Animation trong var_x / var_y: "<Ball>.centerx".
                if "_var_" in key.lower() and "<" in val:
                    return True
        except Exception:
            pass
        return False

    @staticmethod
    def _geometry_key(item):
        """Chan doan hinh hoc (pos + diem mut neu la ArrowWidget) de phat hien
        thay doi giua 2 lan apply_simulation_step."""
        try:
            p = item.pos()
            key = [round(p.x(), 3), round(p.y(), 3)]
            if hasattr(item, "p_to"):
                pt = item.mapToScene(item.p_to)
                key += [round(pt.x(), 3), round(pt.y(), 3)]
            return tuple(key)
        except Exception:
            return None

    def _get_scene_cache(self, items):
        """Cache danh sách non-stamp, referrers và graphs.

        Lọc bỏ các QGraphicsPixmapItem vết stamping (`_is_stamp=True`) trước khi
        so sánh số lượng để tránh làm vỡ cache mỗi khung hình khi bật Stamping.
        """
        non_stamp = [it for it in items if not getattr(it, "_is_stamp", False)]
        n = len(non_stamp)
        cached_ref = getattr(self, "_referrers_cache", None)
        cached_graphs = getattr(self, "_graphs_cache", None)
        if (cached_ref is not None and cached_graphs is not None
                and getattr(self, "_referrers_cache_len", -1) == n):
            try:
                if (all(it.scene() is not None for it in cached_ref)
                        and all(it.scene() is not None for it in cached_graphs)):
                    return non_stamp, cached_ref, cached_graphs
            except RuntimeError:
                pass
        referrers = []
        graphs = []
        for it in non_stamp:
            if hasattr(it, "apply_simulation_step") and self._has_object_ref_terms(it):
                referrers.append(it)
            if hasattr(it, "curves") and hasattr(it, "add_point"):
                graphs.append(it)
        self._referrers_cache = referrers
        self._graphs_cache = graphs
        self._referrers_cache_len = n
        return non_stamp, referrers, graphs

    def _get_referrers(self, items):
        """Vật thể có term tham chiếu vật khác - TÍNH SẴN một lần cho cả phiên chạy."""
        return self._get_scene_cache(items)[1]

    def dispatch_simulation_step(self, t: float, state: dict[str, float], *,
                                 is_replay: bool = False,
                                 frame_index: Optional[int] = None):
        """
        Phát tán dữ liệu thời gian t và từ điển biến số tới các thành phần giao diện:
        - Animation Widgets: Tọa độ x, y, góc xoay, kích thước, kim đo Gauges
        - Đồ thị GraphWidget: Điểm đường cong thời gian thực (khi Replay chỉ cắt lát O(1), không nối ngược)
        - Stamping: In dấu vệt quỹ đạo (chỉ khi chạy thật, không in tràn khi tua Replay)
        - Model Tab: Cập nhật chỉ số hiển thị của MeasureWidget
        """
        self.step_dispatched.emit(t, state)
        non_stamp_out = None
        graphs_out = None

        # 1. Cập nhật Tab Hoạt họa (Animation Tab - GraphView)
        if is_replay:
            vframe = self.trace_buffer.get_visual_frame(frame_index) if frame_index is not None else None
            if vframe:
                self._apply_visual_frame(vframe)
            else:
                get_items = getattr(self.view, "animation_items", None)
                items = get_items() if callable(get_items) else []
                if items:
                    non_stamp, referrers, _ = self._get_scene_cache(items)
                    for item in non_stamp:
                        if hasattr(item, "apply_simulation_step"):
                            try:
                                item.apply_simulation_step(t, state, skip_graph=True)
                            except TypeError:
                                item.apply_simulation_step(t, state)
                    for _ in range(3):
                        changed = False
                        for item in referrers:
                            before = self._geometry_key(item)
                            try:
                                item.apply_simulation_step(t, state, skip_graph=True)
                            except TypeError:
                                item.apply_simulation_step(t, state)
                            if self._geometry_key(item) != before:
                                changed = True
                        if not changed:
                            break
            if self._replay_graph_cache and frame_index is not None:
                gcounts = self.trace_buffer.get_graph_counts(frame_index)
                if gcounts is not None:
                    self._apply_graph_slice(self._replay_graph_cache, gcounts)
            self._control_videos("seek", t=t)
        else:
            get_items = getattr(self.view, "animation_items", None)
            items = get_items() if callable(get_items) else []
            non_stamp, referrers, graphs = self._get_scene_cache(items)
            non_stamp_out = non_stamp
            graphs_out = graphs
            if non_stamp:
                stamp_step = self.doc.settings.get_int(ATTR_STAMP_STEP, 1)

                for item in non_stamp:
                    # Cập nhật động lực học
                    if hasattr(item, "apply_simulation_step"):
                        item.apply_simulation_step(t, state)

                    # Cơ chế Stamping quỹ đạo
                    if hasattr(item, "model") and item.model:
                        is_stamp = item.model.get_bool(ATTR_STAMP, False)
                        if is_stamp:
                            step_idx = len(self.trace_buffer.snapshots)
                            if stamp_step <= 1 or (step_idx % stamp_step == 1):
                                if hasattr(item, "stamp_current_state"):
                                    item.stamp_current_state()

                # === Pass bu dependency (boi canh thu tu Z-order) ===
                for _ in range(3):
                    changed = False
                    for item in referrers:
                        before = self._geometry_key(item)
                        try:
                            item.apply_simulation_step(t, state, skip_graph=True)
                        except TypeError:
                            item.apply_simulation_step(t, state)
                        if self._geometry_key(item) != before:
                            changed = True
                    if not changed:
                        break
            if self.is_paused():
                self._control_videos("seek", t=t)

        # 2. Cập nhật Tab Mô hình (chỉ giữ cache các item thật sự có set_current_value)
        get_model_items = getattr(self.view, "model_items", None)
        if callable(get_model_items):
            m_items = get_model_items()
            m_len = len(m_items)
            if (getattr(self, "_model_val_cache_len", -1) != m_len
                    or getattr(self, "_model_val_cache_view", None) is not self.view):
                self._model_val_cache = [
                    it for it in m_items
                    if hasattr(it, "set_current_value") and hasattr(it, "name")
                ]
                self._model_val_cache_len = m_len
                self._model_val_cache_view = self.view
            for item in self._model_val_cache:
                if item.name in state:
                    item.set_current_value(state[item.name])

        return non_stamp_out, graphs_out

    def clear_canvas_stamps(self):
        """Xóa sạch các vệt quỹ đạo Stamping trên Canvas."""
        clear = getattr(self.view, "clear_stamps", None)
        if callable(clear):
            clear()
