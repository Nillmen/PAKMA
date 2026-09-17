"""
Ánh xạ 1:1 từ PASCLInterpreter.java, ScriptThread.java và RunScriptAction.java.
Trình thông dịch và thực thi kịch bản PASCL thời gian thực (Live PASCL Interpreter & Runtime).
Hỗ trợ:
  - Cú pháp đặc thù PAKMA: <WidgetName>, { <w1>, <w2> }, :=, timed(ms), locked begin...end
  - Điều khiển Widget trực tiếp: setAttr, getAttr, setColor, clearGraph, addGraphPoint...
  - Luồng chạy nền QThread không khóa GUI, điều phối an toàn Play / Pause / Resume / Stop qua Qt Signals.
"""
import re
import math
import time
from typing import Optional, Any, List, Set
from PyQt6.QtCore import QObject, QThread, pyqtSignal, Qt


class WidgetWrapper:
    """Lớp bọc đối tượng đồ họa Widget cho kịch bản tương tác."""
    def __init__(self, widget, scene, context: 'ScriptContext'):
        self._widget = widget
        self._scene = scene
        self._context = context

    def setAttr(self, key: str, value: Any):
        """Thiết lập thuộc tính mô hình và đánh dấu cần làm mới."""
        try:
            if hasattr(self._widget, "model") and self._widget.model:
                self._widget.model.put(key, value)
                self._context.mark_widget_dirty(self._widget)
        except RuntimeError:
            pass

    def getAttr(self, key: str, default: Any = 0) -> Any:
        """Lấy giá trị thuộc tính hiện tại từ mô hình widget."""
        try:
            if hasattr(self._widget, "model") and self._widget.model:
                val = self._widget.model.get(key, default)
                if isinstance(val, (int, float)):
                    return val
                try:
                    if isinstance(val, str) and ("." in val or "e" in val.lower()):
                        return float(val)
                    elif isinstance(val, str):
                        return int(val)
                except Exception:
                    pass
                return val
        except RuntimeError:
            pass
        return default

    def setColor(self, *args):
        """
        Hỗ trợ các dạng gọi setColor:
        - setColor(color_val)
        - setColor(r, g, b)
        - setColor(r, g, b, a)
        - setColor(r, g, b, attr_name)
        - setColor(r, g, b, a, attr_name)
        """
        if not args:
            return
        attr_name = "color"
        a = 255
        if len(args) == 1:
            self.setAttr(attr_name, args[0])
            return
        elif len(args) == 3:
            r, g, b = args
        elif len(args) == 4:
            if isinstance(args[3], str):
                r, g, b, attr_name = args
            else:
                r, g, b, a = args
        elif len(args) >= 5:
            r, g, b, a, attr_name = args[:5]
        else:
            return

        color_int = ((int(a) & 0xFF) << 24) | ((int(r) & 0xFF) << 16) | ((int(g) & 0xFF) << 8) | (int(b) & 0xFF)
        self.setAttr(str(attr_name), color_int)

    def setFgColor(self, color: Any):
        self.setAttr("fgColor", color)

    def setBgColor(self, color: Any):
        self.setAttr("bgColor", color)

    def clearGraph(self):
        try:
            if hasattr(self._widget, "clear_graph"):
                self._widget.clear_graph()
        except RuntimeError:
            pass

    def addGraphPoint(self, curve_idx: int, x: float, y: float):
        try:
            if hasattr(self._widget, "add_point"):
                self._widget.add_point(curve_idx, x, y)
        except RuntimeError:
            pass


class WidgetGroupWrapper:
    """Lớp bọc nhóm nhiều widget (ví dụ: arrows := { <w1>, <w2> })."""
    def __init__(self, wrappers: List[WidgetWrapper]):
        self._wrappers = [w for w in wrappers if w is not None]

    def setAttr(self, key: str, value: Any):
        for w in self._wrappers:
            w.setAttr(key, value)

    def setColor(self, *args, **kwargs):
        for w in self._wrappers:
            w.setColor(*args, **kwargs)

    def __iter__(self):
        return iter(self._wrappers)


class ScriptContext(QObject):
    """
    Ngữ cảnh thực thi kịch bản (Script Execution Context).
    Cung cấp API truy cập đối tượng, điều phối cập nhật luồng GUI an toàn và xử lý độ trễ.
    """
    step_executed = pyqtSignal()

    def __init__(self, scene):
        super().__init__()
        self.scene = scene
        self._stopped = False
        self._paused = False
        self._pending_widgets: Set[Any] = set()

        from PyQt6.QtCore import QTimer
        self._flush_timer = QTimer(self)
        self._flush_timer.setInterval(25)  # 40 FPS
        self._flush_timer.timeout.connect(self._flush_dirty_widgets)
        self._flush_timer.start()

    def mark_widget_dirty(self, widget):
        """Ghi nhận widget cần cập nhật vào tập hợp."""
        self._pending_widgets.add(widget)

    def _flush_dirty_widgets(self):
        """Hàm đồng bộ chạy trên GUI thread để cập nhật giao diện nhịp nhàng."""
        if not self._pending_widgets:
            return
        to_update = list(self._pending_widgets)
        self._pending_widgets.clear()
        for widget in to_update:
            try:
                if hasattr(widget, "update_from_model"):
                    widget.update_from_model()
                elif hasattr(widget, "update"):
                    widget.update()
            except RuntimeError:
                pass

    def get_widget(self, name: str) -> Optional[WidgetWrapper]:
        """Tìm widget theo tên trong Scene và bọc trong WidgetWrapper."""
        if not self.scene:
            return None
        try:
            for item in self.scene.items():
                if getattr(item, "name", "") == name:
                    return WidgetWrapper(item, self.scene, self)
        except RuntimeError:
            pass
        return None

    def get_widget_group(self, items: list) -> WidgetGroupWrapper:
        """Tạo nhóm tập hợp các widget."""
        wrappers = []
        for it in items:
            if isinstance(it, WidgetWrapper):
                wrappers.append(it)
            elif isinstance(it, str):
                w = self.get_widget(it)
                if w:
                    wrappers.append(w)
        return WidgetGroupWrapper(wrappers)

    def should_stop(self) -> bool:
        return self._stopped

    def is_paused(self) -> bool:
        return self._paused

    def stop(self):
        self._stopped = True
        if hasattr(self, "_flush_timer") and self._flush_timer.isActive():
            self._flush_timer.stop()

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def sleep(self, ms: float):
        """Tạm dừng luồng có kiểm tra cờ dừng và cờ tạm dừng liên tục."""
        total_sec = max(0.001, float(ms) / 1000.0)
        start = time.time()
        while (time.time() - start) < total_sec:
            if self._stopped:
                return
            while self._paused and not self._stopped:
                time.sleep(0.02)
            time.sleep(min(0.015, max(0.001, total_sec - (time.time() - start))))
        self.step_executed.emit()


class PASCLTranspiler:
    """Bộ chuyển ngữ mã nguồn PASCL sang mã Python thực thi."""
    @staticmethod
    def transpile(source: str) -> str:
        lines = source.splitlines()
        py_lines = []
        indent = 0

        for line in lines:
            raw = line.strip()
            if not raw:
                continue

            # Bỏ qua chỉ thị include
            if raw.lower().startswith("include "):
                continue

            # Xử lý chú thích
            if raw.startswith("//") or raw.startswith("#"):
                py_lines.append("    " * indent + "# " + raw.lstrip("/# "))
                continue

            # Cắt chú thích phía đuôi dòng
            if "//" in raw:
                raw = raw.split("//")[0].strip()
            if "#" in raw and not ('"' in raw and raw.find('"') < raw.find('#') < raw.rfind('"')):
                raw = raw.split("#")[0].strip()

            if not raw:
                continue

            # Thay thế <WidgetName> thành ctx.get_widget("WidgetName")
            raw = re.sub(r'<([A-Za-z0-9_]+)>', r'ctx.get_widget("\1")', raw)

            # Thay thế gán nhóm { ... }
            m_set = re.match(r'([A-Za-z0-9_]+)\s*:=\s*\{\s*([^}]+)\s*\};?', raw)
            if m_set:
                var_name = m_set.group(1)
                items = [it.strip() for it in m_set.group(2).split(',')]
                py_lines.append("    " * indent + f"{var_name} = ctx.get_widget_group([{', '.join(items)}])")
                continue

            # Khai báo hằng số const
            m_const = re.match(r'const\s+([A-Za-z0-9_]+)\s*:=\s*(.+?);?$', raw, re.IGNORECASE)
            if m_const:
                c_name, c_val = m_const.groups()
                py_lines.append("    " * indent + f"{c_name} = {c_val}")
                continue

            # Vòng lặp for có timed(ms)
            m_for_timed = re.match(r'for\s+([A-Za-z0-9_]+)\s*:=\s*(.+?)\s+to\s+(.+?)\s+do\s+timed\(\s*(\d+(?:\.\d+)?)\s*\)\s+begin', raw, re.IGNORECASE)
            if m_for_timed:
                var, start, end, delay = m_for_timed.groups()
                py_lines.append("    " * indent + f"for {var} in range(int({start}), int({end}) + 1):")
                indent += 1
                py_lines.append("    " * indent + "if ctx.should_stop(): break")
                py_lines.append("    " * indent + f"ctx.sleep({delay})")
                continue

            # Vòng lặp for không có timed
            m_for = re.match(r'(?:locked\s+)?for\s+([A-Za-z0-9_]+)\s*:=\s*(.+?)\s+to\s+(.+?)\s+do\s+begin', raw, re.IGNORECASE)
            if m_for:
                var, start, end = m_for.groups()
                py_lines.append("    " * indent + f"for {var} in range(int({start}), int({end}) + 1):")
                indent += 1
                py_lines.append("    " * indent + "if ctx.should_stop(): break")
                continue

            # Vòng lặp while có timed
            m_while_timed = re.match(r'while\s+(.+?)\s+do\s+timed\(\s*(\d+(?:\.\d+)?)\s*\)\s+begin', raw, re.IGNORECASE)
            if m_while_timed:
                cond, delay = m_while_timed.groups()
                cond_py = cond.replace("=", "==").replace("<>", "!=")
                py_lines.append("    " * indent + f"while ({cond_py}) and not ctx.should_stop():")
                indent += 1
                py_lines.append("    " * indent + f"ctx.sleep({delay})")
                continue

            # Vòng lặp while thông thường
            m_while = re.match(r'while\s+(.+?)\s+do\s+begin', raw, re.IGNORECASE)
            if m_while:
                cond = m_while.group(1)
                cond_py = cond.replace("=", "==").replace("<>", "!=")
                py_lines.append("    " * indent + f"while ({cond_py}) and not ctx.should_stop():")
                indent += 1
                continue

            # Vòng lặp loop begin
            if raw.lower() == "loop begin":
                py_lines.append("    " * indent + "while not ctx.should_stop():")
                indent += 1
                continue

            # Khối begin / locked begin
            if raw.lower() in ("begin", "locked begin"):
                py_lines.append("    " * indent + "if True:")
                indent += 1
                continue

            # Khối kết thúc end
            if raw.lower() in ("end", "end;", "end."):
                indent = max(0, indent - 1)
                continue

            # Lệnh wait(ms)
            m_wait = re.match(r'wait\(\s*(.+?)\s*\);?$', raw, re.IGNORECASE)
            if m_wait:
                py_lines.append("    " * indent + f"ctx.sleep({m_wait.group(1)})")
                continue

            # Lệnh gán và gọi hàm thông thường
            stmt = raw.rstrip(";")
            stmt = re.sub(r':=', '=', stmt)
            # Chuyển đổi nối chuỗi an toàn "str" + num -> "str" + str(num)
            stmt = re.sub(r'"([^"]+)"\s*\+\s*([a-zA-Z0-9_]+)', r'"\1" + str(\2)', stmt)
            stmt = re.sub(r'([a-zA-Z0-9_]+)\s*\+\s*"([^"]+)"', r'str(\1) + "\2"', stmt)

            py_lines.append("    " * indent + stmt)

        return "\n".join(py_lines)


class ScriptThread(QThread):
    """Luồng nền thực thi kịch bản độc lập với GUI thread."""
    script_finished = pyqtSignal()
    script_error = pyqtSignal(str)

    def __init__(self, py_code: str, ctx: ScriptContext, parent=None):
        super().__init__(parent)
        self.py_code = py_code
        self.ctx = ctx

    def run(self):
        scope = {
            'ctx': self.ctx,
            'wait': self.ctx.sleep,
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'asin': math.asin,
            'acos': math.acos,
            'atan': math.atan,
            'sqrt': math.sqrt,
            'exp': math.exp,
            'log': math.log,
            'abs': abs,
            'min': min,
            'max': max,
            'pi': math.pi,
            'round': round,
            'floor': math.floor,
            'ceil': math.ceil,
            'println': print,
            'print': print,
        }
        try:
            exec(self.py_code, scope)
            self.script_finished.emit()
        except Exception as e:
            if not self.ctx.should_stop():
                print(f"[ScriptThread] Execution error: {e}")
                self.script_error.emit(str(e))
            self.script_finished.emit()


class PASCLInterpreter(QObject):
    """
    Trình thông dịch và điều phối vòng đời kịch bản PASCL hoàn chỉnh.
    Ánh xạ từ PASCLInterpreter.java.
    """
    simulation_finished = pyqtSignal()
    state_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.transpiler = PASCLTranspiler()
        self.context: Optional[ScriptContext] = None
        self.thread: Optional[ScriptThread] = None
        self.compiled_code: str = ""
        self._is_running: bool = False
        self._is_paused: bool = False

    def compile(self, source_code: str) -> bool:
        """Biên dịch mã PASCL sang mã Python thực thi."""
        try:
            self.compiled_code = self.transpiler.transpile(source_code)
            return True
        except Exception as e:
            print(f"[PASCLInterpreter] Compile error: {e}")
            return False

    def execute(self, scene) -> bool:
        """Khởi chạy kịch bản trên Scene được chỉ định."""
        self.stop()
        if not self.compiled_code:
            return False

        self.context = ScriptContext(scene)
        self.thread = ScriptThread(self.compiled_code, self.context)
        self.thread.script_finished.connect(self._on_finished)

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
            if not self.thread.wait(500):
                self.thread.terminate()
                self.thread.wait(200)
        self._is_running = False
        self._is_paused = False

    def is_running(self) -> bool:
        return self._is_running

    def is_paused(self) -> bool:
        return self._is_paused

    def _on_finished(self):
        if self.context:
            self.context._flush_dirty_widgets()
            if hasattr(self.context, "_flush_timer") and self.context._flush_timer.isActive():
                self.context._flush_timer.stop()
        self._is_running = False
        self._is_paused = False
        self.simulation_finished.emit()
