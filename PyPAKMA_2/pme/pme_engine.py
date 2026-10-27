"""
Ánh xạ từ RunScriptAction.java, PASCLEvent.java và kiến trúc mô phỏng Delphi 5.0.
Bộ điều phối mô phỏng vật lý trung tâm (Physics Modeling Engine - PMEEngine).
Quản lý vòng đời mô phỏng, luồng vi phân nền (PMEThread), bộ đệm lưu vết chuyển động
(SimulationTraceBuffer), 3 chế độ vận hành (F9/F10/F11) và phân phối dữ liệu hoạt họa thời gian thực.
"""
from typing import Optional, Any
from PyQt6.QtCore import QObject, pyqtSignal
from model.document import Document
from model.widget_model import WidgetModel
from pme.model_topology import ModelTopology
from pme.model_parameters import ModelParameters
from pme.solvers.base_solver import BaseSolver
from pme.solvers.euler_solver import EulerSolver
from pme.solvers.rk4_solver import RungeKutta4Solver
from pme.pme_thread import PMEThread
from util.constants import (
    SIM_STATE_STOPPED, SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_REPLAYING,
    SOLVER_OPT_EULER_LN, SOLVER_OPT_EULER_ENHANCED_LN, SOLVER_OPT_RK4_LN,
    SOLVER_OPT_EULER_QN, SOLVER_OPT_EULER_ENHANCED_QN, SOLVER_OPT_RK4_QN,
    ATTR_STAMP, ATTR_STAMP_STEP, ATTR_STAMP_CLEAR, ATTR_AUTO_SCRIPT,
    ATTR_SETUP_SCRIPT, ATTR_UPDATE_SCRIPT,
    ATTR_MEASURE_CHANNEL, ATTR_MEASURE_TYPE
)


from pme.simulation_trace_buffer import SimulationTraceBuffer


class PMEEngine(QObject):
    """
    Động cơ điều phối mô phỏng vật lý trung tâm (PME Engine).
    """
    state_changed = pyqtSignal(str)              # SIM_STATE_*
    step_dispatched = pyqtSignal(float, dict)    # (t, variables)
    simulation_finished = pyqtSignal()
    trace_replay_progress = pyqtSignal(int, int) # (current_index, total_steps)
    script_error = pyqtSignal(str)               # loi thuc thi PASCL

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
        self.main_view = None
        self.script_interpreter = None
        # Snapshot model.data cua moi Widget luc bam Play (de tra ve thiet ke).
        self._design_snapshot: dict = {}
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
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)

    def attach_main_view(self, main_view):
        """Gắn liên kết với MainView để điều phối giao diện."""
        self.main_view = main_view

    def is_running(self) -> bool:
        return self.state == SIM_STATE_RUNNING

    def is_paused(self) -> bool:
        return self.state == SIM_STATE_PAUSED

    def is_stopped(self) -> bool:
        return self.state == SIM_STATE_STOPPED

    def is_replaying(self) -> bool:
        return self.state == SIM_STATE_REPLAYING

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

    def _create_solver(self) -> BaseSolver:
        """Khởi tạo bộ giải số tương ứng với tùy chọn cấu hình."""
        self.topology = ModelTopology(self.doc)
        opt = self.doc.settings.get_int("coreProgramOption", 0)

        # Chèn provider đo lường (nếu mô hình có PM Measure) vào bộ giải.
        provider = self._build_measle_provider()

        # Ánh xạ tùy chọn phương pháp giải số
        if opt in (SOLVER_OPT_RK4_LN, SOLVER_OPT_RK4_QN):
            solver = RungeKutta4Solver(self.doc, self.topology, provider=provider)
        elif opt in (SOLVER_OPT_EULER_ENHANCED_LN, SOLVER_OPT_EULER_ENHANCED_QN):
            solver = EulerSolver(self.doc, self.topology, enhanced=True, provider=provider)
        else:
            solver = EulerSolver(self.doc, self.topology, enhanced=False, provider=provider)

        if hasattr(self, "user_overrides") and solver and hasattr(solver, "state"):
            solver.state.update(self.user_overrides)
        return solver

    # =========================================================================
    # 3 CHẾ ĐỘ VẬN HÀNH: F9 (ORIGINAL SIMULATION), F10 (REPLAY), F11 (STEP)
    # =========================================================================

    def run_or_stop(self):
        """Thực thi hoặc Dừng/Reset mô phỏng (Phím tắt F9 / Nút Run)."""
        if self.is_running() or self.is_paused():
            self.reset()
        elif self.is_replaying():
            self.reset()
        else:
            self.start_simulation()

    def _is_script_driven(self) -> bool:
        """Kiểm tra xem dự án có phải là kịch bản PASCL hoạt họa hay không."""
        has_script = bool(self.doc.script_content and self.doc.script_content.strip())
        if not has_script:
            return False

        # Nếu autoScript tắt (autoScript == 0 / False), dự án chạy bằng kịch bản PASCL tùy biến (như kanone.pap, mondlandung.pap,...)
        auto_script = self.doc.settings.get_bool(ATTR_AUTO_SCRIPT, True) if hasattr(self.doc, "settings") and self.doc.settings else True
        if not auto_script:
            return True

        # Nếu có setupScript hoặc updateScript tương tác (như gekpendel.pap với nút bấm Starten / scrollbar)
        if hasattr(self.doc, "settings") and self.doc.settings:
            setup_s = str(self.doc.settings.get(ATTR_SETUP_SCRIPT, "") or "").strip()
            update_s = str(self.doc.settings.get(ATTR_UPDATE_SCRIPT, "") or "").strip()
            if setup_s or update_s:
                return True

        # Nếu không có widget mô hình ODE nào, bắt buộc chạy theo kịch bản (như sinusbommel.pap, funcplot4.pap,...)
        has_pm_widgets = bool(self.doc.model.widgets) if hasattr(self.doc, "model") and self.doc.model else False
        return not has_pm_widgets

    def _auto_create_script(self):
        """
        Ánh xạ từ RunScriptAction.createScript() trong Java (dòng 100-109).
        Nếu auto_script bật, tự động sinh kịch bản PASCL từ ModelTopology và cập nhật doc.script_content.
        """
        if not self.doc:
            return

        settings = getattr(self.doc, "settings", None)
        auto_script = True
        if settings:
            auto_script = settings.get_bool(ATTR_AUTO_SCRIPT, True)

        if not auto_script:
            return

        # Đồng bộ model từ GUI trước khi kiểm tra và sinh script
        if self.main_view and hasattr(self.main_view, "sync_document_from_views"):
            self.main_view.sync_document_from_views()

        has_pm_widgets = (
            hasattr(self.doc, "model")
            and self.doc.model
            and bool(self.doc.model.widgets)
        )
        if not has_pm_widgets:
            return

        try:
            from pme.pms_script_generator import PMScriptGenerator

            gen = PMScriptGenerator(self.doc)
            script = gen.generate_script()
            if script and script.strip():
                self.doc.script_content = script
                # Cập nhật vào ScriptView nếu đang mở
                if self.main_view and hasattr(self.main_view, "script_view") and self.main_view.script_view:
                    self.main_view.script_view.text_pane.setPlainText(script)
        except Exception as e:
            print(f"[PMEEngine._auto_create_script] Error: {e}")

    def start_simulation(self):
        """Bắt đầu chạy mô phỏng vi phân liên tục hoặc kịch bản hoạt họa (Chế độ F9)."""
        self.stop()

        # Chup snapshot thiet KE TRUOC khi chay (moi ghi de cua animation xuong
        # model duoc thuc hien sau nay) -> STOP/Reset/ket-thuc tra ve dung
        # trang thai thiet ke truoc bam Play (ap2 JPAKMA).
        self._snapshot_design_geometry()

        # Tự động sinh kịch bản PASCL từ model trước khi chạy
        # Ánh xạ từ RunScriptAction.runScript() dòng 52-53: createScript(doc)
        self._auto_create_script()

        # 1. Chế độ kịch bản hoạt họa PASCL (Script-driven Animation như kanone.pap, sinusbommel.pap)
        if self._is_script_driven():
            # Tự động chuyển sang Tab Hoạt họa (Animation Tab - index 0) để người dùng theo dõi và tương tác
            if self.main_view and hasattr(self.main_view, "tabbed_pane"):
                self.main_view.tabbed_pane.setCurrentIndex(0)

            scene = None
            if self.main_view and hasattr(self.main_view, "graph_view"):
                scene = getattr(self.main_view.graph_view, "canvas_scene", None)
            if scene:
                import os
                from pme.script.pascl_interpreter import PASCLInterpreter
                base_path = os.path.dirname(self.doc.file_path) if self.doc.file_path else ""
                self.script_interpreter = PASCLInterpreter()
                if self.script_interpreter.compile(self.doc.script_content, base_path=base_path):
                    self.script_interpreter.simulation_finished.connect(self._on_simulation_finished)
                    self.script_interpreter.runtime_error.connect(self.script_error)
                    self.state = SIM_STATE_RUNNING
                    self.state_changed.emit(self.state)
                    self.script_interpreter.execute(scene, measle=self._script_measle_manager())
                    return

        # 2. Chế độ mô hình vi phân ODE thông thường (Model-driven ODE Physics như kanone.pap, gekpendel.pap)
        self.topology = ModelTopology(self.doc)
        if not self.topology.check_consistency(show_dialog=True):
            return

        self.solver = self._create_solver()
        self._start_measle()
        self.trace_buffer.clear()

        # Dọn sạch vết Stamping nếu có cấu hình stampClear
        if self.doc.settings.get_bool(ATTR_STAMP_CLEAR, False):
            self.clear_canvas_stamps()

        # Xóa các đường cong đồ thị của lần chạy trước để vẽ mới từ t0
        if self.main_view and hasattr(self.main_view, "graph_view"):
            gv = self.main_view.graph_view
            panel = getattr(gv, "panel", None) or getattr(gv, "canvas_scene", None)
            if panel:
                for item in panel.items():
                    if hasattr(item, "reset_graph"):
                        item.reset_graph()

        # Đồng bộ trạng thái khởi đầu tại t0 lên canvas trước khi bắt đầu tính toán
        self.dispatch_simulation_step(self.solver.time, self.solver.state)

        # Khởi tạo luồng tính toán nền
        self.thread = PMEThread(self.solver)
        self.thread.step_computed.connect(self._on_step_computed)
        self.thread.simulation_finished.connect(self._on_simulation_finished)
        self.thread.simulation_stopped.connect(self._on_simulation_stopped)

        self.state = SIM_STATE_RUNNING
        self.state_changed.emit(self.state)
        self.thread.start()

    def pause(self):
        """Tạm dừng tính toán mô phỏng (Phím Space)."""
        if self.is_running():
            if self.script_interpreter and self.script_interpreter.is_running():
                self.script_interpreter.pause()
                self.state = SIM_STATE_PAUSED
                self.state_changed.emit(self.state)
            elif self.thread:
                self.thread.pause_simulation(True)
                self.state = SIM_STATE_PAUSED
                self.state_changed.emit(self.state)

    def resume(self):
        """Tiếp tục tính toán sau khi tạm dừng."""
        if self.is_paused():
            if self.script_interpreter and self.script_interpreter.is_paused():
                self.script_interpreter.resume()
                self.state = SIM_STATE_RUNNING
                self.state_changed.emit(self.state)
            elif self.thread:
                self.thread.pause_simulation(False)
                self.state = SIM_STATE_RUNNING
                self.state_changed.emit(self.state)

    def toggle_pause(self):
        """Hoán đổi trạng thái Pause / Resume."""
        if self.is_running():
            self.pause()
        elif self.is_paused():
            self.resume()

    def single_step(self):
        """Tiến đúng 1 bước vi phân dt (Chế độ F11)."""
        if self._is_script_driven():
            # Trong chế độ script, không hỗ trợ single step ODE
            return

        if self.is_stopped():
            # Khởi tạo mô hình và bước đầu tiên
            self.topology = ModelTopology(self.doc)
            if not self.topology.check_consistency(show_dialog=True):
                return
            self.solver = self._create_solver()
            self._start_measle()
            self.trace_buffer.clear()

            self.thread = PMEThread(self.solver)
            self.thread.step_computed.connect(self._on_step_computed)
            self.thread.simulation_finished.connect(self._on_simulation_finished)
            self.thread.simulation_stopped.connect(self._on_simulation_stopped)

            self.thread.paused = True
            self.thread.trigger_single_step()
            self.state = SIM_STATE_PAUSED
            self.state_changed.emit(self.state)
            self.thread.start()
        elif self.is_running():
            self.pause()
            if self.thread:
                self.thread.trigger_single_step()
        elif self.is_paused():
            if self.thread:
                self.thread.trigger_single_step()

    def stop(self):
        """Dừng hoàn toàn quá trình mô phỏng."""
        if self.script_interpreter:
            self.script_interpreter.stop()
            self.script_interpreter = None
        if self.thread and self.thread.isRunning():
            try:
                self.thread.step_computed.disconnect()
                self.thread.simulation_finished.disconnect()
                self.thread.simulation_stopped.disconnect()
            except Exception:
                pass
            self.thread.stop_simulation()
            self.thread.wait(500)
        self._stop_measle()
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)

    def reset(self):
        """Dung/Reset: dua solver ve t0 va (ap2 JPAKMA) hoi phuc widget ve
        TRANG THAI THIET KE truoc khi chay animation (khong dung o t0/frame cuoi)."""
        self.stop()
        self.clear_canvas_stamps()
        if self._is_script_driven():
            if self.main_view and hasattr(self.main_view, "graph_view"):
                self.main_view.graph_view.set_document(self.doc)
            # KHONG goi _restore_design_geometry() o day. set_document() DA dung
            # lai TOAN BO widget tu doc thiet ke (pristine) bang cach rebuild.
            # Sau rebuild, moi widget la object MOI; _design_snapshot van keyed
            # theo id() cua object CU (da bi GC va id() bi tai su dung), nen
            # snap.get(id(item)) co the tra ve model cua widget KHAC (vi du Pin
            # co hidden=1) roi ap nguoc len oval -> oval bi AN + sai vi tri
            # (trieu chung "bam O vuong/Stop roi chay lai thi mat 1 oval").
            self.state = SIM_STATE_STOPPED
            self.state_changed.emit(self.state)
            return

        if self.solver is None:
            self.solver = self._create_solver()
        else:
            self.solver.reset()

        # Xóa các đường cong đồ thị
        if self.main_view and hasattr(self.main_view, "graph_view"):
            gv = self.main_view.graph_view
            panel = getattr(gv, "panel", None) or getattr(gv, "canvas_scene", None)
            if panel:
                for item in panel.items():
                    if hasattr(item, "reset_graph"):
                        item.reset_graph()

        # Phat trang thai khoi dau tai t0 (cap gia tri solver/Model tab), sau do
        # hoi phuc HINH HOC widget ve thiet ke (ap2 JPAKMA setDesignMode->update).
        self.dispatch_simulation_step(self.solver.time, self.solver.state)
        self._restore_design_geometry()
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)

    def replay_trace(self, start_index: int = 0):
        """Tái hiện dấu vết chuyển động từ bộ đệm lịch sử (Chế độ F10)."""
        if self.trace_buffer.size() == 0:
            print("[PMEEngine] Trace buffer is empty, running simulation first...")
            self.start_simulation()
            return

        self.stop()
        self.state = SIM_STATE_REPLAYING
        self.state_changed.emit(self.state)
        self.seek_trace_index(start_index)

    def seek_trace_index(self, index: int):
        """Tua dòng thời gian tới chỉ mục snapshot chỉ định."""
        snap = self.trace_buffer.get_snapshot(index)
        if snap is not None:
            t, state = snap
            self.replay_index = index
            self.dispatch_simulation_step(t, state)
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

        if self.solver and hasattr(self.solver, "state"):
            self.solver.state[var_name] = self.user_overrides[var_name]
            if self.state != SIM_STATE_RUNNING:
                self.dispatch_simulation_step(self.solver.time, self.solver.state)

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

    def _on_step_computed(self, t: float, state: dict):
        """Xử lý khi luồng nền tính toán xong 1 bước vi phân."""
        self.trace_buffer.append(t, state)
        self.dispatch_simulation_step(t, state)

    def _on_simulation_finished(self):
        """Xu ly khi mo phong hoan tat: hoi phuc widget ve thiet ke (ap2 JPAKMA
        RUNTIME_STOP), khong de object dung lai o frame cuoi cua animation."""
        self._stop_measle()
        self._restore_design_geometry()
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)
        self.simulation_finished.emit()

    def _on_simulation_stopped(self):
        self.state = SIM_STATE_STOPPED
        self.state_changed.emit(self.state)

    def _get_animation_panel(self):
        if not (self.main_view and hasattr(self.main_view, "graph_view")):
            return None
        gv = self.main_view.graph_view
        return (getattr(gv, "panel", None)
                or getattr(gv, "canvas_scene", None)
                or getattr(gv, "widget_panel", None))

    def _snapshot_design_geometry(self):
        """Chup FULL model.data cua moi Widget animation LUC VUA BAM PLAY, truoc
        moi ghi de cua animation.

        Ap2 JPAKMA: model THIET KE khong bi animation lam nhiem. Port nay ghi
        xuong'y' (itemChange ItemPositionChange) va ATTR_FROM/TO/X/Y
        (set_endpoints commit_model=True) khi chay, nen model sau animation =
        frame cuoi -> phai luu snapshot de phuc hoi chinh xac trang thai
        TRUOC chay."""
        self._design_snapshot = {}
        # Vào phiên chạy mới: bỏ cache danh sách vật thể phụ thuộc hình học.
        self._referrers_cache = None
        self._referrers_cache_len = -1
        panel = self._get_animation_panel()
        if not panel:
            return
        from gui.widget.widget import Widget
        for item in panel.items():
            if isinstance(item, Widget) and getattr(item, "model", None):
                try:
                    self._design_snapshot[id(item)] = dict(item.model.data)
                except Exception:
                    pass

    def _restore_design_geometry(self):
        """Ap2 JPAKMA (RUNTIME_STOP -> setDesignMode -> update(model)): khi
        STOP/Reset hoac animation KET THUC TU NHIEN, phuc hoi model.data tu
        snapshot luc bam Play roi update_from_model -> widget ve DUNG TRANG
        THAI THIET KE truoc chay (khong phai frame t0, khong dung lai frame
        cuoi). Chi pham Animation panel; KHONG dong graph curve / stamp trail
        (giu nguyen 100% sau khi dung theo thong le PAKMA)."""
        panel = self._get_animation_panel()
        if not panel:
            return
        snap = getattr(self, "_design_snapshot", None) or {}
        from gui.widget.widget import Widget
        for item in panel.items():
            if not (isinstance(item, Widget) and getattr(item, "model", None)):
                continue
            saved = snap.get(id(item))
            if saved is not None:
                try:
                    item.model.data.clear()
                    item.model.data.update(saved)
                except Exception:
                    pass
            if hasattr(item, "reset_dynamic_color"):
                # Mau dong (colortermr/g/b/alpha) khong duoc giu lai sau khi dung;
                # reset o day vi mot so widget ghi de update_from_model ma khong
                # goi super.
                item.reset_dynamic_color()
            if hasattr(item, "update_from_model"):
                try:
                    item.update_from_model()
                except Exception:
                    pass
        if hasattr(panel, "update"):
            panel.update()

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
                if isinstance(key, str) and "term" in key.lower() \
                        and isinstance(val, str) and "<" in val:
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

    def _get_referrers(self, items):
        """Vật thể có term tham chiếu vật khác - TÍNH SẴN một lần cho cả phiên chạy.

        Trước đây mỗi khung hình đều duyệt mọi item và quét toàn bộ model.data
        của từng vật để tìm tham chiếu `'<Tên>...'`. Danh sách này chỉ thay đổi
        khi Scene thêm/bớt vật thể nên được cache lại (tự dựng lại khi số item
        đổi hoặc có vật đã bị xoá khỏi Scene).
        """
        cached = getattr(self, "_referrers_cache", None)
        if cached is not None and getattr(self, "_referrers_cache_len", -1) == len(items):
            try:
                if all(it.scene() is not None for it in cached):
                    return cached
            except RuntimeError:
                pass
        referrers = [
            it for it in items
            if hasattr(it, "apply_simulation_step") and self._has_object_ref_terms(it)
        ]
        self._referrers_cache = referrers
        self._referrers_cache_len = len(items)
        return referrers

    def dispatch_simulation_step(self, t: float, state: dict[str, float]):
        """
        Phát tán dữ liệu thời gian t và từ điển biến số tới các thành phần giao diện:
        - Animation Widgets: Tọa độ x, y, góc xoay, kích thước, kim đo Gauges
        - Đồ thị GraphWidget: Điểm đường cong thời gian thực
        - Stamping: In dấu vệt quỹ đạo
        - Model Tab: Cập nhật chỉ số hiển thị của MeasureWidget
        """
        self.step_dispatched.emit(t, state)

        # 1. Cập nhật Tab Hoạt họa (Animation Tab - GraphView)
        if self.main_view and hasattr(self.main_view, "graph_view"):
            gv = self.main_view.graph_view
            panel = getattr(gv, "panel", None) or getattr(gv, "widget_panel", None) or getattr(gv, "canvas_scene", None)
            if panel:
                stamp_step = self.doc.settings.get_int(ATTR_STAMP_STEP, 1)
                # panel.items() trả về list MỚI mỗi lần gọi -> chỉ lấy một lần/khung hình
                items = panel.items()

                for item in items:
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
                # Term chua tham chieu doi tuong ('<block1>.centery') duoc
                # _eval_bound_term giai tu HINH thuc te cua vat duoc tro den.
                # panel.items() tra theo Z-order (khong phai thu tu phu thuoc):
                # neu spring duoc xu ly TRUOC block, no doc vi tri CU cua block
                # -> luc chay lech 1 buoc (kho mat), con luc RESET (chi 1 lan
                # dispatch tai t0) spring o lai vi tri cuoi cua block luc dang
                # chay -> lo xo gian dai xuyen qua khoi va khong tu ve. Danh
                # gia LAI cac vat co term tham chieu cho den khi hinh hoc on
                # dinh (toi da 3 vong de xuoi chuoi phu thuoc dai).
                referrers = self._get_referrers(items)
                for _ in range(3):
                    changed = False
                    for item in referrers:
                        before = self._geometry_key(item)
                        item.apply_simulation_step(t, state)
                        if self._geometry_key(item) != before:
                            changed = True
                    if not changed:
                        break

        # 2. Cập nhật Tab Mô hình (Model Tab - PMView)
        if self.main_view and hasattr(self.main_view, "pm_view"):
            pv = self.main_view.pm_view
            panel = getattr(pv, "panel", None) or getattr(pv, "widget_panel", None) or getattr(pv, "canvas_scene", None)
            if panel:
                for item in panel.items():
                    if hasattr(item, "set_current_value") and hasattr(item, "name"):
                        if item.name in state:
                            item.set_current_value(state[item.name])

    def clear_canvas_stamps(self):
        """Xóa sạch các vệt quỹ đạo Stamping trên Canvas."""
        if self.main_view and hasattr(self.main_view, "graph_view"):
            gv = self.main_view.graph_view
            if hasattr(gv, "clear_canvas_trails"):
                gv.clear_canvas_trails()
            elif hasattr(gv, "clear_stamped_canvas"):
                gv.clear_stamped_canvas()
