"""
Ánh xạ 1:1 từ PASCLInterpreter.java, ScriptThread.java và RunScriptAction.java trong JPAKMA.
Máy ảo thực thi AST (AST In-Memory VM) và Trình thông dịch kịch bản PASCL thời gian thực.
Hỗ trợ đầy đủ:
  - Cây cú pháp AST từ PASCLParser (không dùng regex transpiler).
  - Ngăn xếp phạm vi biến cục bộ (Local Scope Stack) và biến toàn cục (Global Scope).
  - Hàm tự định nghĩa (sub name(p1, p2) begin ... end) kèm đệ quy, tham số và return.
  - Mảng đa chiều động a[x][y] (hỗ trợ mô phỏng sóng 3D welle3d.pap, chainvector, v.v.).
  - Điều khiển Widget trực tiếp: <WidgetName>, setAttr, getAttr, setColor, moveTo, resize,
    getValue, setValue, setVisible, clearGraph, addGraphPoint, stamp...
  - Luồng chạy nền QThread không khóa GUI, điều phối an toàn Play / Pause / Resume / Stop qua Qt Signals.
"""
import math
import random
import time
from typing import Optional, Any, List, Dict, Set, Union
from PyQt6.QtCore import QObject, QThread, pyqtSignal

from pme.script.ast_nodes import (
    ASTNode, ProgramNode, BlockNode, ConstDefNode, LocalVarDeclNode,
    AssignNode, ArrayAssignNode, SetAssignNode, IfNode, WhileNode,
    ForNode, LoopNode, RepeatNode, CaseNode, SubDefNode, ReturnNode,
    BreakNode, ContinueNode, TimedNode, LockedNode, IncludeNode,
    ExprStmtNode, ConstantNode, VarNode, WidgetRefNode, ArrayAccessNode,
    BinaryOpNode, UnaryOpNode, FuncCallNode, MethodCallNode, SetLiteralNode
)
from pme.script.pascl_parser import PASCLParser


# =============================================================================
# CÁC TÍN HIỆU ĐIỀU KHIỂN LUỒNG (CONTROL FLOW SIGNALS)
# =============================================================================

class ReturnSignal(Exception):
    """Tín hiệu trả về từ lệnh return [expr]."""
    def __init__(self, value: Any = None):
        self.value = value


class BreakSignal(Exception):
    """Tín hiệu ngắt vòng lặp từ lệnh break."""
    pass


class ContinueSignal(Exception):
    """Tín hiệu tiếp tục vòng lặp từ lệnh continue."""
    pass


# =============================================================================
# MẢNG ĐỘNG ĐA CHIỀU (DYNAMIC MULTI-DIMENSIONAL ARRAY)
# =============================================================================

class DynamicArray:
    """
    Cấu trúc dữ liệu mảng linh hoạt cho PASCL.
    Hỗ trợ cả chỉ mục số nguyên tự co giãn (list-like) và chỉ mục bất kỳ (dict-like),
    đồng thời hỗ trợ lồng nhau đa chiều a[x][y] tự khởi tạo khi truy xuất/gán.
    """
    def __init__(self, initial_items: Optional[List[Any]] = None):
        self._data: Dict[Any, Any] = {}
        if initial_items:
            for idx, it in enumerate(initial_items):
                self._data[idx] = it

    def __getitem__(self, key: Any) -> Any:
        try:
            k = int(key) if isinstance(key, float) and key.is_integer() else key
        except Exception:
            k = key
        if k not in self._data:
            self._data[k] = DynamicArray()
        return self._data[k]

    def __setitem__(self, key: Any, value: Any):
        try:
            k = int(key) if isinstance(key, float) and key.is_integer() else key
        except Exception:
            k = key
        self._data[k] = value

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        # Trả về các giá trị sắp xếp theo khóa nếu là số nguyên
        keys = list(self._data.keys())
        try:
            keys.sort()
        except Exception:
            pass
        for k in keys:
            yield self._data[k]

    def pop(self) -> Any:
        if not self._data:
            return None
        k = list(self._data.keys())[-1]
        return self._data.pop(k)

    def push(self, val: Any):
        keys = [k for k in self._data.keys() if isinstance(k, int)]
        next_idx = max(keys) + 1 if keys else 0
        self._data[next_idx] = val

    def to_list(self) -> list:
        keys = list(self._data.keys())
        try:
            keys.sort()
            return [self._data[k] for k in keys]
        except Exception:
            return list(self._data.values())

    def __repr__(self) -> str:
        return f"DynamicArray({self._data})"


# =============================================================================
# WIDGET WRAPPER & GROUP
# =============================================================================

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

    def moveTo(self, x: float, y: float):
        """Di chuyển tọa độ vị trí của widget."""
        self.setAttr("x", x)
        self.setAttr("y", y)
        try:
            if hasattr(self._widget, "setPos"):
                self._widget.setPos(float(x), float(y))
        except Exception:
            pass

    def resize(self, w: float, h: float):
        """Thay đổi kích thước width và height của widget."""
        self.setAttr("width", w)
        self.setAttr("height", h)

    def getValue(self) -> Any:
        """Lấy giá trị value (nút bấm, thanh trượt...)."""
        return self.getAttr("value", 0)

    def setValue(self, val: Any):
        """Đặt giá trị value."""
        self.setAttr("value", val)

    def setVisible(self, val: Any):
        """Ẩn/hiện widget trên scene."""
        is_vis = bool(val)
        self.setAttr("visible", 1 if is_vis else 0)
        try:
            if hasattr(self._widget, "setVisible"):
                self._widget.setVisible(is_vis)
        except Exception:
            pass

    def clearGraph(self):
        """Xóa trắng đồ thị đối với Plot/Graph Widget."""
        try:
            if hasattr(self._widget, "clear_graph"):
                self._widget.clear_graph()
        except RuntimeError:
            pass

    def addGraphPoint(self, curve_idx: int, x: float, y: float):
        """Thêm điểm vẽ vào đường cong đồ thị."""
        try:
            if hasattr(self._widget, "add_point"):
                self._widget.add_point(curve_idx, x, y)
        except RuntimeError:
            pass

    def stamp(self):
        """Vẽ dấu vết tia sáng hoặc điểm quét (Raytrace/Plotting)."""
        self._context.mark_widget_dirty(self._widget)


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

    def moveTo(self, x: float, y: float):
        for w in self._wrappers:
            w.moveTo(x, y)

    def setVisible(self, val: Any):
        for w in self._wrappers:
            w.setVisible(val)

    def __iter__(self):
        return iter(self._wrappers)

    def __len__(self):
        return len(self._wrappers)


# =============================================================================
# SCRIPT CONTEXT
# =============================================================================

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

    def get_all_widgets(self) -> WidgetGroupWrapper:
        """Lấy toàn bộ các widget trong Scene (< * >)."""
        wrappers = []
        if self.scene:
            try:
                for item in self.scene.items():
                    if hasattr(item, "model") and item.model:
                        wrappers.append(WidgetWrapper(item, self.scene, self))
            except Exception:
                pass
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
        total_sec = max(0.0005, float(ms) / 1000.0)
        start = time.time()
        while (time.time() - start) < total_sec:
            if self._stopped:
                return
            while self._paused and not self._stopped:
                time.sleep(0.02)
            time.sleep(min(0.015, max(0.0005, total_sec - (time.time() - start))))
        self.step_executed.emit()


# =============================================================================
# MÁY ẢO THỰC THI AST (AST EVALUATOR / IN-MEMORY VM)
# =============================================================================

class ASTEvaluator:
    """
    Máy ảo duyệt cây cú pháp AST (Tree-Walking Interpreter).
    Thực thi trực tiếp mã kịch bản PASCL mà không cần sinh mã trung gian.
    """
    def __init__(self, program: ProgramNode, context: ScriptContext):
        self.program = program
        self.ctx = context

        # Bảng phạm vi biến
        self.globals: Dict[str, Any] = {}
        self.constants: Dict[str, Any] = {}
        self.scope_stack: List[Dict[str, Any]] = []
        self.subroutines: Dict[str, SubDefNode] = {}

        self.timestep_ms: float = 20.0  # Mặc định 20ms = 50 FPS

        self._setup_builtins()

    def _setup_builtins(self):
        """Khởi tạo các hàm và hằng số tích hợp sẵn (Built-in Functions)."""
        self.globals["PI"] = math.pi
        self.globals["pi"] = math.pi
        self.globals["E"] = math.e
        self.globals["e"] = math.e
        self.globals["G"] = 9.81
        self.globals["NIL"] = None
        self.globals["nil"] = None

        builtins: Dict[str, Any] = {
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "asin": math.asin,
            "arcsin": math.asin,
            "acos": math.acos,
            "arccos": math.acos,
            "atan": math.atan,
            "arctan": math.atan,
            "atan2": math.atan2,
            "arctan2": math.atan2,
            "sqrt": math.sqrt,
            "exp": math.exp,
            "log": math.log,
            "log10": math.log10,
            "abs": abs,
            "sgn": lambda x: (1 if x > 0 else (-1 if x < 0 else 0)),
            "round": round,
            "floor": math.floor,
            "ceil": math.ceil,
            "min": min,
            "max": max,
            "int": int,
            "real": float,
            "str": str,
            "string": str,
            "typeof": lambda x: type(x).__name__,
            "length": lambda x: len(x) if hasattr(x, "__len__") else 0,
            "len": lambda x: len(x) if hasattr(x, "__len__") else 0,
            "random": lambda n=1.0: random.random() * n if isinstance(n, (int, float)) else random.random(),
            "randomize": lambda: random.seed(),
            "print": print,
            "println": print,
            "debug": print,
            "debugln": print,
            "time": lambda: time.time(),
            "wait": lambda ms: self.ctx.sleep(ms),
            "setTimestep": self._fn_set_timestep,
            "yield": lambda: self.ctx.sleep(1),
            "onEvent": lambda *args: None,
            "eval": lambda s: None,
            "pop": self._fn_pop,
            "push": self._fn_push,
            "defined": lambda x: x is not None,
            "allWidgets": lambda: self.ctx.get_all_widgets(),
            "setGroupVisible": self._fn_set_group_visible,
            "clearCanvas": lambda: None,
            "prepare": lambda: None,
        }
        self.globals.update(builtins)

    def _fn_set_timestep(self, ms: float):
        self.timestep_ms = max(1.0, float(ms))

    def _fn_pop(self, obj: Any) -> Any:
        if isinstance(obj, DynamicArray):
            return obj.pop()
        if isinstance(obj, list) and obj:
            return obj.pop()
        return None

    def _fn_push(self, obj: Any, val: Any):
        if isinstance(obj, DynamicArray):
            obj.push(val)
        elif isinstance(obj, list):
            obj.append(val)

    def _fn_set_group_visible(self, group_name: str, val: Any):
        is_vis = bool(val)
        if self.ctx.scene:
            try:
                for item in self.ctx.scene.items():
                    if hasattr(item, "model") and item.model:
                        if item.model.get("group", "") == group_name:
                            item.model.put("visible", 1 if is_vis else 0)
                            if hasattr(item, "setVisible"):
                                item.setVisible(is_vis)
            except Exception:
                pass

    # =========================================================================
    # QUẢN LÝ BIẾN VÀ PHẠM VI (SCOPE MANAGEMENT)
    # =========================================================================

    def _get_var(self, name: str) -> Any:
        """Tìm giá trị biến từ phạm vi cục bộ lên phạm vi toàn cục."""
        # 1. Kiểm tra ngăn xếp cục bộ (từ trên cùng xuống)
        for scope in reversed(self.scope_stack):
            if name in scope:
                return scope[name]

        # 2. Kiểm tra phạm vi toàn cục
        if name in self.globals:
            return self.globals[name]

        # 3. Kiểm tra hằng số
        if name in self.constants:
            return self.constants[name]

        # 4. Trả về 0 mặc định cho biến số học chưa khởi tạo (chuẩn PASCL)
        return 0

    def _set_var(self, name: str, value: Any, declare_local: bool = False):
        """Gán giá trị cho biến theo đúng phạm vi."""
        # Nếu khai báo cục bộ rõ ràng: gán vào scope hiện tại
        if declare_local and self.scope_stack:
            self.scope_stack[-1][name] = value
            return

        # Nếu biến đã tồn tại trong bất kỳ local scope nào: cập nhật tại đó
        for scope in reversed(self.scope_stack):
            if name in scope:
                scope[name] = value
                return

        # Nếu đang trong hàm con sub nhưng biến chưa có trong scope:
        # Nếu đã có ở globals thì cập nhật globals, ngược lại tạo mới ở local scope
        if self.scope_stack:
            if name in self.globals:
                self.globals[name] = value
            else:
                self.scope_stack[-1][name] = value
            return

        # Mặc định: Gán vào toàn cục
        self.globals[name] = value

    # =========================================================================
    # VÒNG LẶP CHÍNH THỰC THI CHƯƠNG TRÌNH
    # =========================================================================

    def run(self):
        """Bắt đầu thực thi toàn bộ kịch bản AST."""
        try:
            self._exec_program(self.program)
        except ReturnSignal:
            pass
        except Exception as e:
            if not self.ctx.should_stop():
                raise e

    def _exec_program(self, node: ProgramNode):
        for stmt in node.statements:
            if self.ctx.should_stop():
                break
            self._exec_statement(stmt)

    def _exec_statement(self, stmt: ASTNode):
        if self.ctx.should_stop():
            return

        # 1. Khối lệnh begin ... end
        if isinstance(stmt, BlockNode):
            for s in stmt.statements:
                if self.ctx.should_stop():
                    break
                self._exec_statement(s)
            return

        # 2. Khai báo hằng số const
        if isinstance(stmt, ConstDefNode):
            val = self._eval_expr(stmt.expr)
            self.constants[stmt.name] = val
            self.globals[stmt.name] = val
            return

        # 3. Khai báo biến cục bộ local
        if isinstance(stmt, LocalVarDeclNode):
            for item in stmt.declarations:
                if isinstance(item, tuple):
                    var_name, init_expr = item
                    val = self._eval_expr(init_expr) if init_expr is not None else 0
                    self._set_var(var_name, val, declare_local=True)
                else:
                    self._set_var(str(item), 0, declare_local=True)
            return

        # 4. Lệnh gán biến x := expr, x += expr
        if isinstance(stmt, AssignNode):
            val = self._eval_expr(stmt.expr)
            target = stmt.target

            if isinstance(target, str):
                if stmt.op == ":=":
                    self._set_var(target, val)
                elif stmt.op == "+=":
                    curr = self._get_var(target)
                    self._set_var(target, (curr if curr is not None else 0) + val)
                elif stmt.op == "-=":
                    curr = self._get_var(target)
                    self._set_var(target, (curr if curr is not None else 0) - val)
                elif stmt.op == "*=":
                    curr = self._get_var(target)
                    self._set_var(target, (curr if curr is not None else 0) * val)
                elif stmt.op == "/=":
                    curr = self._get_var(target)
                    self._set_var(target, (curr if curr is not None else 0) / (val if val != 0 else 1e-12))
            elif isinstance(target, VarNode):
                self._set_var(target.name, val)
            elif isinstance(target, ArrayAccessNode):
                # Gán vào mảng qua target node
                self._exec_array_assign_node(target, val, stmt.op)
            return

        # 5. Gán phần tử mảng a[x][y] := expr
        if isinstance(stmt, ArrayAssignNode):
            val = self._eval_expr(stmt.expr)
            arr = self._get_var(stmt.target)
            if not isinstance(arr, DynamicArray):
                arr = DynamicArray()
                self._set_var(stmt.target, arr)

            indices = [self._eval_expr(idx) for idx in stmt.indices]
            curr = arr
            for idx in indices[:-1]:
                curr = curr[idx]

            last_idx = indices[-1]
            if stmt.op == ":=":
                curr[last_idx] = val
            elif stmt.op == "+=":
                curr[last_idx] = (curr[last_idx] if curr[last_idx] is not None else 0) + val
            elif stmt.op == "-=":
                curr[last_idx] = (curr[last_idx] if curr[last_idx] is not None else 0) - val
            elif stmt.op == "*=":
                curr[last_idx] = (curr[last_idx] if curr[last_idx] is not None else 0) * val
            elif stmt.op == "/=":
                curr[last_idx] = (curr[last_idx] if curr[last_idx] is not None else 0) / (val if val != 0 else 1e-12)
            return

        # 6. Gán tập hợp widget group: g := { <w1>, <w2> }
        if isinstance(stmt, SetAssignNode):
            items = []
            for it in stmt.items:
                if isinstance(it, WidgetRefNode):
                    w = self.ctx.get_widget(it.name)
                    if w:
                        items.append(w)
                elif isinstance(it, str):
                    w = self.ctx.get_widget(it)
                    if w:
                        items.append(w)
                else:
                    val = self._eval_expr(it)
                    items.append(val)
            group = self.ctx.get_widget_group(items)
            self._set_var(stmt.target, group)
            return

        # 7. if condition then statement [else statement]
        if isinstance(stmt, IfNode):
            cond = self._eval_expr(stmt.condition)
            if self._is_truthy(cond):
                self._exec_statement(stmt.then_branch)
            elif stmt.else_branch is not None:
                self._exec_statement(stmt.else_branch)
            return

        # 8. while condition do statement
        if isinstance(stmt, WhileNode):
            delay = self._eval_expr(stmt.timed_delay) if stmt.timed_delay else None
            while not self.ctx.should_stop():
                cond = self._eval_expr(stmt.condition)
                if not self._is_truthy(cond):
                    break
                if delay is not None:
                    self.ctx.sleep(delay)
                try:
                    self._exec_statement(stmt.body)
                except BreakSignal:
                    break
                except ContinueSignal:
                    continue
            return

        # 9. for var := start to/downto end do statement
        if isinstance(stmt, ForNode):
            start = int(self._eval_expr(stmt.start_expr))
            end = int(self._eval_expr(stmt.end_expr))
            delay = self._eval_expr(stmt.timed_delay) if stmt.timed_delay else None
            step = -1 if stmt.is_downto else 1

            curr = start
            while not self.ctx.should_stop():
                if (stmt.is_downto and curr < end) or (not stmt.is_downto and curr > end):
                    break
                self._set_var(stmt.var_name, curr)
                if delay is not None:
                    self.ctx.sleep(delay)
                try:
                    self._exec_statement(stmt.body)
                except BreakSignal:
                    break
                except ContinueSignal:
                    pass
                curr += step
            return

        # 10. loop statement
        if isinstance(stmt, LoopNode):
            delay = self._eval_expr(stmt.timed_delay) if stmt.timed_delay else None
            while not self.ctx.should_stop():
                if delay is not None:
                    self.ctx.sleep(delay)
                try:
                    self._exec_statement(stmt.body)
                except BreakSignal:
                    break
                except ContinueSignal:
                    continue
            return

        # 11. repeat statements until condition
        if isinstance(stmt, RepeatNode):
            while not self.ctx.should_stop():
                try:
                    for s in stmt.statements:
                        self._exec_statement(s)
                except BreakSignal:
                    break
                except ContinueSignal:
                    pass
                cond = self._eval_expr(stmt.condition)
                if self._is_truthy(cond):
                    break
            return

        # 12. case expr of ... end
        if isinstance(stmt, CaseNode):
            val = self._eval_expr(stmt.expr)
            matched = False
            for case_val_node, case_stmt in stmt.cases:
                c_val = self._eval_expr(case_val_node)
                if val == c_val:
                    self._exec_statement(case_stmt)
                    matched = True
                    break
            if not matched and stmt.else_branch is not None:
                self._exec_statement(stmt.else_branch)
            return

        # 13. sub def
        if isinstance(stmt, SubDefNode):
            self.subroutines[stmt.name.lower()] = stmt
            return

        # 14. timed statement
        if isinstance(stmt, TimedNode):
            delay = self._eval_expr(stmt.delay_expr) if stmt.delay_expr else self.timestep_ms
            self.ctx.sleep(delay)
            self._exec_statement(stmt.body)
            return

        # 15. locked statement
        if isinstance(stmt, LockedNode):
            self._exec_statement(stmt.body)
            return

        # 16. break, continue, return
        if isinstance(stmt, BreakNode):
            raise BreakSignal()

        if isinstance(stmt, ContinueNode):
            raise ContinueSignal()

        if isinstance(stmt, ReturnNode):
            val = self._eval_expr(stmt.expr) if stmt.expr is not None else None
            raise ReturnSignal(val)

        # 17. Câu lệnh biểu thức độc lập (ví dụ gọi hàm hoặc phương thức)
        if isinstance(stmt, ExprStmtNode):
            self._eval_expr(stmt.expr)
            return

    def _exec_array_assign_node(self, target: ArrayAccessNode, val: Any, op: str):
        """Gán phần tử mảng khi target là một ArrayAccessNode."""
        indices = [self._eval_expr(i) for i in target.indices]
        root = self._eval_expr(target.target)
        if not isinstance(root, DynamicArray):
            if isinstance(target.target, VarNode):
                root = DynamicArray()
                self._set_var(target.target.name, root)
            else:
                return

        curr = root
        for idx in indices[:-1]:
            curr = curr[idx]
        curr[indices[-1]] = val

    # =========================================================================
    # TÍNH TOÁN BIỂU THỨC (EXPRESSION EVALUATION)
    # =========================================================================

    def _eval_expr(self, expr: Optional[ASTNode]) -> Any:
        if expr is None:
            return None

        # 1. Hằng số (Constant)
        if isinstance(expr, ConstantNode):
            return expr.value

        # 2. Biến số (Variable)
        if isinstance(expr, VarNode):
            return self._get_var(expr.name)

        # 3. Tham chiếu Widget <WidgetName>
        if isinstance(expr, WidgetRefNode):
            if expr.name == "*":
                return self.ctx.get_all_widgets()
            return self.ctx.get_widget(expr.name)

        # 4. Tập hợp { item1, item2, ... }
        if isinstance(expr, SetLiteralNode):
            items = [self._eval_expr(it) for it in expr.items]
            return DynamicArray(items)

        # 5. Truy xuất mảng a[x] hoặc a[x][y]
        if isinstance(expr, ArrayAccessNode):
            target_val = self._eval_expr(expr.target)
            if not isinstance(target_val, (DynamicArray, list, dict)):
                if isinstance(expr.target, VarNode):
                    target_val = DynamicArray()
                    self._set_var(expr.target.name, target_val)
                else:
                    return 0

            curr = target_val
            for idx_expr in expr.indices:
                idx = self._eval_expr(idx_expr)
                try:
                    curr = curr[idx]
                except Exception:
                    return 0
            return curr

        # 6. Toán tử 1 ngôi (+, -, not, ~, ')
        if isinstance(expr, UnaryOpNode):
            val = self._eval_expr(expr.operand)
            if expr.op == "-":
                return -(val if val is not None else 0)
            elif expr.op == "+":
                return +(val if val is not None else 0)
            elif expr.op == "not":
                return 1 if not self._is_truthy(val) else 0
            elif expr.op == "~":
                return ~int(val if val is not None else 0)
            elif expr.op == "'":
                # Bản sao clone
                return val
            return val

        # 7. Toán tử 2 ngôi (+, -, *, /, ^, div, mod, =, <>, <, <=, >, >=, and, or, xor)
        if isinstance(expr, BinaryOpNode):
            return self._eval_binary_op(expr)

        # 8. Gọi hàm tích hợp hoặc hàm con (Function Call)
        if isinstance(expr, FuncCallNode):
            return self._eval_func_call(expr)

        # 9. Gọi phương thức đối tượng (Method Call: target.method(args))
        if isinstance(expr, MethodCallNode):
            return self._eval_method_call(expr)

        return None

    def _eval_binary_op(self, node: BinaryOpNode) -> Any:
        left = self._eval_expr(node.left)
        op = node.op

        # Tối ưu đoản mạch cho logic AND / OR
        if op == "and":
            if not self._is_truthy(left):
                return 0
            right = self._eval_expr(node.right)
            return 1 if self._is_truthy(right) else 0

        if op == "or":
            if self._is_truthy(left):
                return 1
            right = self._eval_expr(node.right)
            return 1 if self._is_truthy(right) else 0

        right = self._eval_expr(node.right)

        if op == "+":
            # Nối chuỗi nếu có ít nhất 1 toán hạng là chuỗi
            if isinstance(left, str) or isinstance(right, str):
                return str(left if left is not None else "") + str(right if right is not None else "")
            return (left or 0) + (right or 0)

        if op == "-":
            return (left or 0) - (right or 0)

        if op == "*":
            return (left or 0) * (right or 0)

        if op == "/":
            denom = right if right != 0 else 1e-12
            return (left or 0) / denom

        if op == "div":
            denom = int(right) if right != 0 else 1
            return int(left or 0) // denom

        if op == "mod" or op == "%":
            denom = int(right) if right != 0 else 1
            return int(left or 0) % denom

        if op == "^" or op == "**":
            try:
                return (left or 0) ** (right or 0)
            except Exception:
                return 0

        # Toán tử so sánh
        if op == "=":
            return 1 if left == right else 0
        if op == "<>" or op == "!=":
            return 1 if left != right else 0
        if op == "<":
            return 1 if (left or 0) < (right or 0) else 0
        if op == "<=":
            return 1 if (left or 0) <= (right or 0) else 0
        if op == ">":
            return 1 if (left or 0) > (right or 0) else 0
        if op == ">=":
            return 1 if (left or 0) >= (right or 0) else 0

        # Toán tử bitwise
        if op == "&":
            return int(left or 0) & int(right or 0)
        if op == "|":
            return int(left or 0) | int(right or 0)
        if op == "xor" or op == "^":
            return int(left or 0) ^ int(right or 0)
        if op == "shl":
            return int(left or 0) << int(right or 0)
        if op == "shr":
            return int(left or 0) >> int(right or 0)

        return 0

    def _eval_func_call(self, node: FuncCallNode) -> Any:
        func_name = node.name.lower()
        args = [self._eval_expr(a) for a in node.args]

        # 1. Kiểm tra hàm con người dùng định nghĩa (Subroutine)
        if func_name in self.subroutines:
            sub = self.subroutines[func_name]
            # Tạo frame ngăn xếp mới
            local_frame = {}
            for param_name, arg_val in zip(sub.params, args):
                local_frame[param_name] = arg_val

            self.scope_stack.append(local_frame)
            try:
                self._exec_statement(sub.body)
            except ReturnSignal as ret:
                return ret.value
            finally:
                self.scope_stack.pop()
            return None

        # 2. Kiểm tra hàm tích hợp sẵn (Globals / Builtins)
        # Hỗ trợ cả chữ hoa chữ thường
        target_fn = None
        if node.name in self.globals:
            target_fn = self.globals[node.name]
        elif func_name in self.globals:
            target_fn = self.globals[func_name]

        if callable(target_fn):
            try:
                return target_fn(*args)
            except TypeError:
                # Nếu thiếu hoặc thừa tham số, thử gọi với số lượng phù hợp
                try:
                    return target_fn(args[0]) if args else target_fn()
                except Exception:
                    pass
            except Exception as e:
                print(f"[ASTEvaluator] Error in function {node.name}(): {e}")
                return 0

        return 0

    def _eval_method_call(self, node: MethodCallNode) -> Any:
        target = self._eval_expr(node.target)
        args = [self._eval_expr(a) for a in node.args]

        if target is None:
            return 0

        m_name = node.method_name
        # Tìm phương thức trên đối tượng (WidgetWrapper hoặc WidgetGroupWrapper)
        if hasattr(target, m_name):
            method = getattr(target, m_name)
            if callable(method):
                try:
                    return method(*args)
                except Exception as e:
                    print(f"[ASTEvaluator] Error invoking method {m_name}(): {e}")
                    return 0

        # Nếu là thuộc tính đối tượng Widget
        if isinstance(target, WidgetWrapper):
            if len(args) == 0:
                return target.getAttr(m_name)
            elif len(args) == 1:
                target.setAttr(m_name, args[0])
                return 0

        return 0

    def _is_truthy(self, val: Any) -> bool:
        """Quy tắc kiểm tra điều kiện chân trị trong PASCL."""
        if val is None:
            return False
        if isinstance(val, bool):
            return val
        if isinstance(val, (int, float)):
            return val != 0
        if isinstance(val, str):
            return len(val) > 0 and val != "0"
        return bool(val)


# =============================================================================
# LUỒNG THỰC THI NỀN (SCRIPT THREAD)
# =============================================================================

class ScriptThread(QThread):
    """Luồng nền thực thi kịch bản bằng máy ảo AST độc lập với GUI thread."""
    script_finished = pyqtSignal()
    script_error = pyqtSignal(str)

    def __init__(self, program: ProgramNode, ctx: ScriptContext, parent=None):
        super().__init__(parent)
        self.program = program
        self.ctx = ctx

    def run(self):
        evaluator = ASTEvaluator(self.program, self.ctx)
        try:
            evaluator.run()
            self.script_finished.emit()
        except Exception as e:
            if not self.ctx.should_stop():
                print(f"[ScriptThread] AST Runtime error: {e}")
                self.script_error.emit(str(e))
            self.script_finished.emit()


# =============================================================================
# TRÌNH THÔNG DỊCH ĐIỀU PHỐI (PASCL INTERPRETER)
# =============================================================================

class PASCLInterpreter(QObject):
    """
    Trình thông dịch và điều phối vòng đời kịch bản PASCL hoàn chỉnh.
    Ánh xạ từ PASCLInterpreter.java.
    """
    simulation_finished = pyqtSignal()
    state_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.context: Optional[ScriptContext] = None
        self.thread: Optional[ScriptThread] = None
        self.ast_program: Optional[ProgramNode] = None
        self.compile_errors: List[str] = []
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

    def execute(self, scene) -> bool:
        """Khởi chạy máy ảo AST trên Scene được chỉ định."""
        self.stop()
        if not self.ast_program:
            return False

        self.context = ScriptContext(scene)
        self.thread = ScriptThread(self.ast_program, self.context)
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
