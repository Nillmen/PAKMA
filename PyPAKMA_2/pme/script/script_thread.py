"""
Luồng thực thi nền (Script Thread) cho máy ảo PASCL.
Chạy máy ảo ASTEvaluator trên một QThread riêng biệt để giao diện Qt không bị giật lag.
"""
from PyQt6.QtCore import QThread, pyqtSignal

from pme.script.ast_nodes import ProgramNode
from pme.script.script_context import ScriptContext
from pme.script.ast_evaluator import ASTEvaluator


class ScriptThread(QThread):
    """Luồng nền thực thi kịch bản bằng máy ảo AST độc lập với GUI thread."""
    script_finished = pyqtSignal()
    script_error = pyqtSignal(str)

    def __init__(self, program: ProgramNode, ctx: ScriptContext, parent=None):
        super().__init__(parent)
        self.program = program
        self.ctx = ctx

    def run(self):
        self.evaluator = ASTEvaluator(self.program, self.ctx)
        try:
            self.evaluator.run()
        except RuntimeError as e:
            if "wrapped C/C++ object" in str(e) or "has been deleted" in str(e):
                pass
            else:
                try:
                    if self.ctx and not self.ctx.should_stop():
                        print(f"[ScriptThread] AST Runtime error: {e}")
                        self.script_error.emit(str(e))
                except Exception:
                    pass
        except Exception as e:
            try:
                if self.ctx and not self.ctx.should_stop():
                    print(f"[ScriptThread] AST Runtime error: {e}")
                    self.script_error.emit(str(e))
            except Exception:
                pass
        finally:
            try:
                if self.ctx and hasattr(self.ctx, "request_ui_flush"):
                    self.ctx.request_ui_flush()
            except Exception:
                pass
            try:
                self.script_finished.emit()
            except Exception:
                pass
