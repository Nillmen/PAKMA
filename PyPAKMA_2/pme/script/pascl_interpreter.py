"""
Trình thông dịch và điều phối vòng đời kịch bản PASCL hoàn chỉnh.
Ánh xạ từ PASCLInterpreter.java trong JPAKMA.
Điều phối quá trình biên dịch cú pháp sang AST (PASCLParser), khởi tạo luồng
thực thi nền (ScriptThread) và liên lạc cập nhật GUI Scene.
Re-export toàn bộ các thành phần máy ảo: DynamicArray, WidgetWrapper, ScriptContext,
ASTEvaluator, ScriptThread, ReturnSignal, BreakSignal, ContinueSignal.
"""
from typing import Any, Dict, List, Optional
from PyQt6.QtCore import QObject, pyqtSignal

from pme.script.ast_nodes import ProgramNode
from pme.script.pascl_parser import PASCLParser
from pme.script.signals import ReturnSignal, BreakSignal, ContinueSignal, ScriptExecutionError
from pme.script.dynamic_array import DynamicArray
from pme.script.widget_wrapper import WidgetWrapper, WidgetGroupWrapper
from pme.script.script_context import ScriptContext
from pme.script.built_in_math import get_builtin_math_funcs
from pme.script.ast_evaluator import ASTEvaluator
from pme.script.script_thread import ScriptThread

__all__ = [
    "ReturnSignal",
    "BreakSignal",
    "ContinueSignal",
    "ScriptExecutionError",
    "DynamicArray",
    "WidgetWrapper",
    "WidgetGroupWrapper",
    "ScriptContext",
    "ASTEvaluator",
    "ScriptThread",
    "PASCLInterpreter",
    "get_builtin_math_funcs",
]


class PASCLInterpreter(QObject):
    """
    Trình thông dịch và điều phối vòng đời kịch bản PASCL hoàn chỉnh.
    Ánh xạ từ PASCLInterpreter.java.
    """
    simulation_finished = pyqtSignal()
    state_changed = pyqtSignal(str)
    # Loi thuc thi PASCL (anh xa PASCLEvent.RUNTIME_ERROR_EVENT cua JPAKMA).
    runtime_error = pyqtSignal(str)
    # Mot dong output cua lenh print/println (anh xa RUNTIME_PRINTLN_EVENT,
    # ScriptView.java runtimePrintEvent -> ConsoleMsg trong msgList).
    console_output = pyqtSignal(str)
    # Phat sau moi khung wait()/sleep() cua kich ban (noi TRUOC thread.start() de khong sot khung dau).
    step_executed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.context: Optional[ScriptContext] = None
        self.thread: Optional[ScriptThread] = None
        self.ast_program: Optional[ProgramNode] = None
        self.compile_errors: List[str] = []
        self.last_error: Optional[str] = None
        self._is_running: bool = False
        self._is_paused: bool = False

    def compile(self, source_code: str, base_path: str = "") -> bool:
        """Biên dịch mã PASCL sang cây cú pháp trừu tượng AST chuẩn."""
        self.compile_errors.clear()
        try:
            parser = PASCLParser.from_source(source_code, base_path=base_path)
            self.ast_program = parser.parse()
            if parser.errors:
                self.compile_errors.extend(parser.errors)
                return False
            return True
        except Exception as e:
            self.compile_errors.append(str(e))
            return False

    def execute(self, scene, measle=None) -> bool:
        """Khởi chạy máy ảo AST trên Scene được chỉ định.

        `measle` là MeasleManager dùng cho các hàm đo lường của PASCL; None thì
        máy ảo tự lấy singleton toàn cục khi kịch bản thực sự gọi tới.
        """
        self.stop()
        if not self.ast_program:
            return False

        self.context = ScriptContext(scene, parent=self)
        self.context.measle = measle
        # Noi tiep console & step_executed cua kich ban TRUOC khi khoi chay luong nen.
        self.context.console_output.connect(self.console_output)
        self.context.step_executed.connect(self.step_executed)
        self.thread = ScriptThread(self.ast_program, self.context)
        self.thread.script_finished.connect(self._on_finished)
        self.thread.script_error.connect(self._on_script_error)
        self.last_error = None

        self._is_running = True
        self._is_paused = False
        self.thread.start()
        return True

    def pause(self):
        """Tạm dừng thực thi kịch bản."""
        if self._is_running and self.context:
            self.context.pause()
            self._is_paused = True

    def resume(self):
        """Tiếp tục chạy kịch bản sau khi tạm dừng."""
        if self._is_paused and self.context:
            self.context.resume()
            self._is_paused = False

    def stop(self):
        """Dừng hoàn toàn luồng kịch bản."""
        if self.context:
            self.context.stop()
        if self.thread and self.thread.isRunning():
            self.thread.quit()
            if not self.thread.wait(1000):
                self.thread.terminate()
                self.thread.wait(500)
        self._is_running = False
        self._is_paused = False

    def is_running(self) -> bool:
        return self._is_running

    def is_paused(self) -> bool:
        return self._is_paused

    def _on_script_error(self, message: str):
        """Chuyen loi tu luong nen sang GUI thread (ScriptThread.script_error)."""
        self.last_error = message
        self.runtime_error.emit(message)

    def _on_finished(self):
        # Xả nốt mọi cập nhật GUI còn nằm trong lô trước khi phát tín hiệu kết thúc.
        try:
            if self.context is not None and hasattr(self.context, "drain_ui_actions"):
                self.context.drain_ui_actions()
        except Exception:
            pass
        # Ánh xạ PASCLInterpreter.java case RUNTIME_STOP_EVENT:
        # script.evalEventHandler(Script.EXIT_EVENT) trước khi dọn dẹp.
        try:
            evaluator = getattr(self.thread, "evaluator", None) if self.thread else None
            if evaluator is not None:
                evaluator.fire_event("exit")
        except Exception:
            pass
        if self.context:
            self.context._flush_dirty_widgets()
            if hasattr(self.context, "_flush_timer") and self.context._flush_timer.isActive():
                self.context._flush_timer.stop()
        self._is_running = False
        self._is_paused = False
        self.simulation_finished.emit()
