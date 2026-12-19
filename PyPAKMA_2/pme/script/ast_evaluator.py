"""
Máy ảo thực thi AST (AST Evaluator / In-Memory VM) cho ngôn ngữ PASCL.
Duyệt trực tiếp cây cú pháp trừu tượng AST (Tree-Walking Interpreter),
quản lý phạm vi biến scope_stack cho hàm đệ quy, xử lý mảng động 2 chiều,
vòng lặp timed/locked và điều phối tương tác Widget.
"""
import math
import time
import random
from typing import Any, Dict, List, Optional, Tuple

from pme.script.ast_nodes import (
    ASTNode, ProgramNode, BlockNode, ConstDefNode, LocalVarDeclNode,
    AssignNode, ArrayAssignNode, SetAssignNode, MultiAssignNode, IfNode, WhileNode,
    ForNode, LoopNode, RepeatNode, CaseNode, SubDefNode, ReturnNode,
    BreakNode, ContinueNode, TimedNode, LockedNode, IncludeNode,
    ExprStmtNode, ConstantNode, VarNode, WidgetRefNode, ArrayAccessNode,
    BinaryOpNode, UnaryOpNode, FuncCallNode, MethodCallNode, SetLiteralNode
)
from pme.script.signals import (
    ReturnSignal, BreakSignal, ContinueSignal, ScriptExecutionError
)
from pme.script.dynamic_array import DynamicArray
from pme.script.widget_wrapper import WidgetWrapper, WidgetGroupWrapper
from pme.script.script_context import ScriptContext
from pme.script.built_in_math import get_builtin_math_funcs
from util.math_util import format_decimal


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
        # Buffer cho lenh print (in khong xuong dong): noi dung chua gap \n
        # duoc gom o day, ap dung cach consLine/StringWriter trong ScriptView.java.
        self._console_buf: str = ""
        # Number format toàn cục do lenh `format("<pattern>");` đặt (Ánh xạ
        # RealDataObj.setNumberFormat của JPAKMA). None = không format.
        self.number_format: Optional[str] = None

        # Bảng đăng ký sự kiện model (Ánh xạ ModelEventTable.java): id(widget) -> entry
        self.model_handlers: Dict[int, Dict[str, Any]] = {}
        # Bảng sự kiện kịch bản onEvent (Ánh xạ EventTable.java): ten_su_kien -> node handler
        self.event_handlers: Dict[str, ASTNode] = {}
        self._in_event_dispatch: bool = False
        self._bypass_stop: bool = False

        self._setup_builtins()
        self._hoist_subroutines(self.program)

    def _hoist_subroutines(self, node: Optional[ASTNode]):
        """Thu thập trước toàn bộ định nghĩa hàm con (Subroutines) trong cây cú pháp AST."""
        if node is None:
            return
        if isinstance(node, ProgramNode):
            for stmt in node.statements:
                self._hoist_subroutines(stmt)
        elif isinstance(node, SubDefNode):
            self.subroutines[node.name.lower()] = node
            self._hoist_subroutines(node.body)
        elif isinstance(node, BlockNode):
            for stmt in node.statements:
                self._hoist_subroutines(stmt)
        elif hasattr(node, "body") and isinstance(getattr(node, "body"), ASTNode):
            self._hoist_subroutines(node.body)
        if hasattr(node, "then_branch") and isinstance(getattr(node, "then_branch"), ASTNode):
            self._hoist_subroutines(node.then_branch)
        if hasattr(node, "else_branch") and isinstance(getattr(node, "else_branch"), ASTNode):
            self._hoist_subroutines(node.else_branch)

    def _setup_builtins(self):
        """Khởi tạo các hàm và hằng số tích hợp sẵn (Built-in Functions)."""
        self.globals["PI"] = math.pi
        self.globals["pi"] = math.pi
        self.globals["E"] = math.e
        self.globals["e"] = math.e
        self.globals["G"] = 9.81
        self.globals["NIL"] = None
        self.globals["nil"] = None

        builtins: Dict[str, Any] = get_builtin_math_funcs()
        extra_builtins: Dict[str, Any] = {
            "print": self._fn_print,
            "println": self._fn_println,
            "debug": self._fn_print,
            "debugln": self._fn_println,
            "time": lambda: time.time(),
            "setTimestep": self._fn_set_timestep,
            "yield": lambda: self.ctx.sleep(1),
            # onEvent/onChange là builtins lazy: được máy ảo xử lý đặc biệt
            # trong _eval_func_call/_eval_method_call (không đánh giá đối số sớm),
            # nên không cần đăng ký lambda tại đây (Ánh xạ OnEventFunctionNode.java).
            "eval": lambda s: None,
            "wait": self._fn_wait,
            "pop": self._fn_pop,
            "push": self._fn_push,
            "defined": lambda x: x is not None,
            "allWidgets": lambda: self.ctx.get_all_widgets(),
            "setGroupVisible": self._fn_set_group_visible,
            "clearCanvas": self._fn_clear_canvas,
            "prepare": lambda: None,
            # BuiltInFunctions.java: format() + quy ước real -> chuỗi theo
            # number_format toàn cục (RealDataObj.getStringValue).
            "format": self._fn_format,
            "str": self._to_text,
            "string": self._to_text,
            # Messfunktionen (WidgetFunctions.java:762-925) - do luong Measle.
            "setupMeasurement": self._fn_measle_setup,
            "tidyupMeasurement": self._fn_measle_tidyup,
            "openMeasurementChannels": self._fn_measle_open_channels,
            "startMeasurement": self._fn_measle_start,
            "stopMeasurement": self._fn_measle_stop,
            "getMeasurement": self._fn_measle_get,
            "getMeasurementChannels": self._fn_measle_get_channels,
            # 0.8.12 - nhom chuoi / mang / tao doi tuong (parity BuiltInFunctions.java,
            # WidgetFunctions.java): chi con thieu 3 ham nay so voi ban Java.
            "slice": self._fn_slice,          # SliceFunctionNode.java:275-316
            "sort": self._fn_sort,            # SortFunctionNode.java:661-689
            "createWidget": self._fn_create_widget,  # CreateWidgetNode.java:614-664
        }
        builtins.update(extra_builtins)
        self.globals.update(builtins)

    def _to_text(self, value: Any, pattern: Optional[str] = None) -> str:
        """Đổi giá trị sang chuỗi, áp number format toàn cục (nếu có).

        Chỉ áp cho real (float): JPAKMA format qua RealDataObj, còn IntDataObj
        (số nguyên literal, kết quả div/mod) vẫn in nguyên văn -> `"n=" + 3`
        giữ "n=3" dù đã đặt format "0.00".
        """
        if value is None:
            return ""
        if isinstance(value, DynamicArray):
            # ArrayDataObj.getStringValue() của JPAKMA: "{a, b}"
            return "{" + ", ".join(self._to_text(v) for v in value) + "}"
        fmt = (pattern if pattern is not None else self.number_format) or ""
        fmt = fmt.strip()
        if fmt and isinstance(value, float):
            return format_decimal(value, fmt)
        return str(value)

    @staticmethod
    def _coerce_number_format(pattern: Any) -> Optional[str]:
        """DecimalFormat(pattern) ném lỗi khi mẫu không có ký tự số -> để mặc định."""
        fmt = str(pattern or "").strip()
        if not fmt or not any(ch in fmt for ch in "0#"):
            return None
        return fmt

    def _fn_print(self, *args):
        """print()/debug(): noi cac doi so nhu DataObj.getStringValue() va giu
        dong open (lenh in lien ke se noi tiep tren cung mot dong, nhu JPAKMA).

        Nho vay mang in ra dang "{a, b}" (ArrayDataObj cua JPAKMA) thay vi bieu
        dien noi bo cua DynamicArray.
        """
        self._console_write("".join(self._to_text(a) for a in args), flush=False)

    def _fn_println(self, *args):
        """println()/debugln(): in xong noi dung va ket thuc dong (flush)."""
        self._console_write("".join(self._to_text(a) for a in args), flush=True)

    def _console_write(self, text: str, flush: bool):
        """ gom output vao buffer; gap \n hoac flush thi phat tung dong hoan chinh.

        Cach lam ap theo consLine/StringWriter + RUNTIME_PRINTLN_EVENT trong
        ScriptView.java: print() khong xuong dong thi noi dung chua duoc giu
        lai, println() day het dong hien tai di.
        """
        if not text and not flush:
            return
        self._console_buf += text
        if "\n" in self._console_buf:
            *lines, self._console_buf = self._console_buf.split("\n")
            for line in lines:
                self._emit_console_line(line)
        if flush and self._console_buf:
            self._emit_console_line(self._console_buf)
            self._console_buf = ""

    def _emit_console_line(self, line: str):
        """Day mot dong ra ngoai qua ScriptContext (signal ve Console GUI).

        Khong con in ra stdout: chay tu GUI (pythonw) khong co console nen
        nguoi dung khong thay gi - day chinh la loi JPAKMA khong cho phep lap lai.
        """
        console_print = getattr(self.ctx, "console_print", None)
        if callable(console_print):
            console_print(line)
        # Context khong co console_print (mode test thuan) -> lang, khong spam stdout.

    def _fn_format(self, *args) -> Any:
        """format(pattern) đặt format toàn cục; format(pattern, expr) trả chuỗi đã format.

        BuiltInFunctions.java: dạng 1 đối số trả lại mẫu TRƯỚC ĐÓ (NIL nếu chưa có);
        dạng 2 đối số chỉ format biểu thức, không đổi format toàn cục.
        """
        if not args:
            return None
        if len(args) == 1:
            previous = self.number_format
            self.number_format = self._coerce_number_format(args[0])
            return previous
        return self._to_text(args[-1], pattern=str(args[0] or ""))

    @staticmethod
    def _runtime_error(node: ASTNode, message: str) -> ScriptExecutionError:
        """Dong goi loi thuc thi PASCL kem vi tri (PASCLRuntimeException.java)."""
        return ScriptExecutionError(message, getattr(node, "line", -1), getattr(node, "col", -1))

    def _eval_inc_dec(self, node: FuncCallNode, is_dec: bool) -> Any:
        """inc(x[, step]) / dec(x[, step]): cong/tru roi GHI LAI vao bien.

        Anh xa IncFunctionNode/DecFunctionNode.java: doi so thu nhat la lvalue
        (bien hoac phan tu mang), buoc mac dinh 1, tra ve gia tri moi. Neu doi so
        khong phai lvalue thi chi tra ket qua, khong ghi (giong Java).
        """
        if not node.args:
            raise self._runtime_error(node, f"'{node.name}' requires at least one argument")
        step = self._eval_expr(node.args[1]) if len(node.args) > 1 else 1
        target = node.args[0]
        current = self._eval_expr(target)
        if current is None:
            current = 0
        try:
            new_val = (current - step) if is_dec else (current + step)
        except TypeError as e:
            raise self._runtime_error(
                node, f"'{node.name}' argument is not a number") from e

        if isinstance(target, VarNode):
            self._set_var(target.name, new_val)
        elif isinstance(target, ArrayAccessNode):
            self._exec_array_assign_node(target, new_val, ":=")
        return new_val

    def _fn_clear_canvas(self):
        if self.ctx and self.ctx.scene:
            if hasattr(self.ctx.scene, "clear_stamped_canvas"):
                if hasattr(self.ctx, "dispatch_to_gui"):
                    self.ctx.dispatch_to_gui(self.ctx.scene.clear_stamped_canvas)
                else:
                    self.ctx.scene.clear_stamped_canvas()

    def _fn_set_timestep(self, ms: float):
        self.timestep_ms = max(1.0, float(ms))

    def _fn_wait(self, ms: Any):
        """Hàm wait() tích hợp: ngủ trên luồng kịch bản rồi phân phối sự kiện model."""
        try:
            self.ctx.sleep(float(ms))
        except (TypeError, ValueError):
            return
        self._dispatch_model_events()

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

    def _fn_slice(self, data: Any, frm: Any = None,
                  count: Any = None) -> Any:
        """Cắt mảng/chuỗi con - ánh xạ SliceFunctionNode.java:275-316.

        Chữ ký Java: slice(data, from[, count]), chỉ mục 0-based (Java ArrayDataObj
        đánh số từ 0 -> Py reuse DynamicArray cũng 0-based, khớp nhau).
        Quy tắc sao chép nguyên văn từ bản gốc, KỂ CẢ hai lỗi đặc trưng của Java
        để file .pap cũ cho kết quả y hệt khi mở bằng PyPAKMA:
          1. count ÂM với mảng: tính lại from += count rồi lấy |count| phần tử
             -> đếm ngược từ phía cuối (idiom dùng phổ biến, PHẢI giữ);
          2. nhánh mảng, nếu gọi thiếu count thì Java đọc nhầm đối số 'from'
             làm số phần tử (dòng 286 `i==NULL?a.getSize():(int)c.getIntValue()`
             - nghi vấn lỗi đánh máy từ 2002). Ta tái hiện đúng điều kiện:
             chỉ khi from được cung cấp mà count vắng mặt mới lấy số đếm = from;
             còn slice(data) một đối số -> lấy cả mảng (khớp Java).
        Nhánh chuỗi: kẹp biên giới dưới/trên về [0, len] (Java dòng 299-303);
        với count vắng mặt hoặc âm, Java cắt đến hết chuỗi - giữ nguyên hành vi.
        """
        if data is None:
            return None
        # ---- Nhánh mảng (DynamicArray/List): giữ luật count-âm ----
        if isinstance(data, (DynamicArray, list)):
            if isinstance(data, DynamicArray):
                items = data.to_list()
            else:
                items = list(data)
            # from NULL -> 0; count NULL -> mặc định cả mảng.
            if frm is None:
                from_i, cnt = 0, (len(items) if count is None
                                  else int(count))
            else:
                from_i = int(frm)
                # Lỗi Java dòng 286 tái hiện có chủ đích (xem docstring):
                # count vắng mặt -> số phần tử lấy bằng chính 'from'.
                cnt = len(items) if count is None else int(count)
            if cnt < 0:
                from_i += cnt
                cnt = -cnt
            # Java getValue(vi-tri-ngoai-pham-vi) tra NULL -> padded None.
            out = [items[p] if 0 <= p < len(items) else None
                   for p in range(from_i, from_i + cnt)]
            return DynamicArray(out)
        # ---- Nhánh chuỗi: substring kèm kẹp biên ----
        # Thu tu DUNG nhu Java (SliceFunctionNode.java:297-305): ep 'from' ve 0
        # TRUOC khi tinh 'to = from + count'. Neu tinh to tu from chua ep (vi du
        # from=99) thi to sai -> cat nam duoc ca chuoi thay vi "He".
        s = self._to_text(data)
        from_i = 0 if frm is None else int(frm)
        # count vang mat -> ca chuoi (Java: str.length()); am -> tinh o buoc 'to'.
        cnt = len(s) if count is None else int(count)
        if from_i < 0 or from_i > len(s):
            from_i = 0
        to_i = from_i + cnt
        if to_i < from_i or to_i > len(s):
            # Java: to<from (xay ra khi count am) hoac to vuot dai -> cat den het.
            to_i = len(s)
        return s[from_i:to_i]

    def _fn_sort(self, *args: Any) -> Any:
        """Sắp xếp - ánh xạ SortFunctionNode.java:661-689.

        Ba nhánh theo số đối số (giữ nguyên chiều rộng đặc trưng Java, vì máy
        ảo PASCL truyền thẳng *args nên mọi arity đều đi qua đây):
          - 0 đối số      -> NULL (Java: DataObj.NULL); Python trả None.
          - 1 đối số      -> là mảng: trả BẢN SAO đã sắp xếp (không đụng mảng
                             gốc, Java `new ArrayDataObj(toArray sorted)`);
                             không phải mảng: trả nguyên văn (Java dòng 683).
          - N đối số (N>1)-> sắp xếp CHÍNH các đối số, trả về mảng mới.
        Thứ tự: số trước theo giá trị, các loại khác so theo chuỗi - đủ cho
        dùng thực tế (Java dùng compareTo của DataObj đồng hạng).
        """
        def _key(v: Any):
            # Khóa sắp xếp: (0, giá trị) cho số để so đúng thứ tự toán học;
            #       (1, chuỗi) cho phần còn lại -> mọi số luôn trước mọi phi-so.
            if isinstance(v, bool):
                return (0, float(v))
            if isinstance(v, (int, float)):
                return (0, float(v))
            return (1, str(v))

        if not args:
            return None
        if len(args) == 1:
            obj = args[0]
            if isinstance(obj, DynamicArray):
                return DynamicArray(sorted(obj.to_list(), key=_key))
            if isinstance(obj, list):
                return sorted(obj, key=_key)
            return obj  # giá trị không phải mảng: trả nguyên văn (Java dong 683)
        # Arity > 1: bản Java LUÔN đóng gói thành ArrayDataObj kể cả khi đối
        # số đầu là mảng (không làm phẳng) - tái hiện đúng: không isinstance.
        return DynamicArray(sorted(args, key=_key))

    def _fn_create_widget(self, cls_name: Any, x: Any = 0, y: Any = 0,
                          w: Any = 1, h: Any = 1) -> Any:
        """Tạo widget mới từ script - ánh xạ CreateWidgetNode.java:614-664.

        Java: WidgetFactory.getPrototype(cls) -> CreateWidgetCommand(r, doc,
        proto, panelID) -> tra ModelDataObj de script goi tiep `<new>.setValue(..)`.
        PyPAKMA: tra WidgetWrapper (ngôn ngữ wrapper nội bộ của máy ảo) để
        chuỗi lệnh `<w> := createWidget(...); <w>.resize(..)` chạy được ngay.

        Phân tầng kiến trúc: pme KHÔNG được import gui, nên không tự định nghĩa
        bảng lớp-widget. Scene (WidgetPanel phía gui) đã có sẵn
        create_widget_by_class() - ta gọi bằng duck-typing (hasattr), đúng
        cách _fn_clear_canvas/setGroupVisible đã làm với scene.
        Kẹp biên như Java dòng 640-643 nhung ap dung cho khong gian MODEL:
        script viet Y HUONG LEN (quy uoc 0.9.0) nen y bi dao dau truoc khi
        kẹp >= 0; w,h < 1 -> 1 giu nguyen.
        """
        try:
            rect = (max(0, int(float(x or 0))), max(0, int(-float(y or 0))),
                    max(1, int(float(w or 1))), max(1, int(float(h or 1))))
        except (TypeError, ValueError):
            return None
        scene = self.ctx.scene if self.ctx else None
        if scene is None or not hasattr(scene, "create_widget_by_class"):
            # Context chạy headless (test engine không có scene gui): nhất quán
            # với Java proto==null -> DataObj.NULL.
            return None
        try:
            widget = scene.create_widget_by_class(str(cls_name), *rect)
        except Exception:
            return None
        if widget is None:
            return None
        # Bọc wrapper qua context (pme tự bọc, không đụng lớp gui) - cache
        # theo tên để các lần tham chiếu <tên mới> sau này trúng luôn.
        wrap = getattr(self.ctx, "wrap_widget", None)
        if wrap:
            return wrap(widget)
        return widget

    def _fn_set_group_visible(self, group_name: str, val: Any):
        is_vis = bool(val)
        targets = []
        if self.ctx is not None and hasattr(self.ctx, "get_group_widgets"):
            targets = self.ctx.get_group_widgets(group_name)
        elif self.ctx is not None and self.ctx.scene:
            try:
                for item in self.ctx.scene.items():
                    if hasattr(item, "model") and item.model:
                        if item.model.get("group", "") == group_name:
                            targets.append(item)
            except Exception:
                pass
        for item in targets:
            try:
                if hasattr(item, "model") and item.model:
                    item.model.put("visible", 1 if is_vis else 0)
                    item.model.put("hidden", 0 if is_vis else 1)
                if hasattr(self.ctx, "dispatch_to_gui"):
                    self.ctx.dispatch_to_gui(self._apply_item_visible, item, is_vis)
                elif hasattr(item, "setVisible"):
                    item.setVisible(is_vis)
            except Exception:
                pass

    @staticmethod
    def _apply_item_visible(item, is_vis):
        try:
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

        # Nếu biến đã tồn tại trong ngăn xếp cục bộ: cập nhật scope đó
        for scope in reversed(self.scope_stack):
            if name in scope:
                scope[name] = value
                return

        # Biến chưa tồn tại ở đâu cả: tạo mới ở phạm vi TOÀN CỤC.
        # Ánh xạ VarTable.createVar() trong JPAKMA: mọi biến gán trong sub đều
        # là biến toàn cục (flat var table); biến cục bộ CHỈ sinh ra từ khai
        # báo 'local' (declare_local=True) hoặc tham số sub. Nhờ đó trạng thái
        # tích lũy như drehw/ScrollbarWidget2Value trong emotor.pap mới sống
        # sót giữa các lần gọi sub (nếu tạo ở scope_stack sẽ bị hủy khi return).
        self.globals[name] = value

    def _should_stop(self) -> bool:
        if self._bypass_stop:
            return False
        if self.ctx is None:
            return True
        try:
            return bool(self.ctx.should_stop())
        except (RuntimeError, Exception):
            return True

    def _sleep(self, ms: float):
        if self._should_stop():
            return
        try:
            if self.ctx:
                self.ctx.sleep(ms)
        except (RuntimeError, Exception):
            pass
        self._dispatch_model_events()

    # =========================================================================
    # SỰ KIỆN MODEL onChange / SỰ KIỆN KỊCH BẢN onEvent (Ánh xạ Script.java)
    # =========================================================================

    def _normalize_handler_node(self, handler_node: ASTNode) -> ASTNode:
        """Chấp nhận cả hai dạng đăng ký: onChange( subName() ) và onChange( subName )."""
        if isinstance(handler_node, VarNode):
            return FuncCallNode(name=handler_node.name, args=[], line=handler_node.line, col=handler_node.col)
        return handler_node

    @staticmethod
    def _is_nil_handler(handler_node: Any) -> bool:
        """Nhận diện đối số handler rỗng (nil) - ánh xạ ScriptNode.NULL phía Java."""
        if handler_node is None:
            return True
        if isinstance(handler_node, ConstantNode) and handler_node.value in (None, "nil", "NIL"):
            return True
        if isinstance(handler_node, VarNode) and str(handler_node.name).lower() == "nil":
            return True
        return False

    def _register_model_handler(self, wrapper: WidgetWrapper, args: List[ASTNode]):
        """Ánh xạ Script.addModelEventHandler(): lưu node handler (lazy) theo widget."""
        key = id(wrapper._widget)
        handler_node = args[0] if args else None
        if self._is_nil_handler(handler_node):
            self.model_handlers.pop(key, None)
            return
        poll_keys = ("value", "value0", "value1")
        self.model_handlers[key] = {
            "wrapper": wrapper,
            "node": self._normalize_handler_node(handler_node),
            "last": {k: wrapper.getAttr(k, None) for k in poll_keys},
        }

    def _eval_handler_node(self, handler_node: ASTNode) -> Any:
        """Thực thi một node handler đã lưu (giống ScriptNode.eval() phía Java)."""
        if isinstance(handler_node, FuncCallNode):
            return self._eval_func_call(handler_node)
        return self._eval_expr(handler_node)

    def _dispatch_model_events(self):
        """Ánh xạ Script.dispatchModelEvents(): kiểm tra value widget đổi khác
        kể từ lần polls trước (user kéo scrollbar/bấm option/chọn choice trên GUI)
        rồi gọi thủ tục handler đã đăng ký bằng onChange."""
        if not self.model_handlers or self._in_event_dispatch:
            return
        self._in_event_dispatch = True
        try:
            for key in list(self.model_handlers.keys()):
                entry = self.model_handlers.get(key)
                if entry is None:
                    continue
                wrapper = entry["wrapper"]
                changed = False
                for poll_key, prev in entry["last"].items():
                    try:
                        curr = wrapper.getAttr(poll_key, None)
                    except Exception:
                        curr = None
                    if curr != prev:
                        entry["last"][poll_key] = curr
                        changed = True
                if changed:
                    try:
                        self._eval_handler_node(entry["node"])
                    except (ReturnSignal, BreakSignal, ContinueSignal):
                        pass
                    except Exception:
                        pass
        finally:
            self._in_event_dispatch = False

    def _register_script_event(self, node: FuncCallNode) -> Any:
        """Ánh xạ OnEventFunctionNode.eval(): onEvent("exit"|"pause"|"resume", handler()).
        Đối số handler KHÔNG được đánh giá sớm mà được lưu lại để fire đúng thời điểm."""
        if not node.args:
            return None
        event_name = str(self._eval_expr(node.args[0])).strip().lower()
        if not event_name or event_name == "none":
            return None
        handler_node = node.args[1] if len(node.args) > 1 else None
        if self._is_nil_handler(handler_node):
            self.event_handlers.pop(event_name, None)
        else:
            self.event_handlers[event_name] = self._normalize_handler_node(handler_node)
        return None

    def fire_event(self, event_name: str) -> bool:
        """Ánh xạ Script.evalEventHandler(): chạy handler sự kiện với cờ dừng
        được tạm xóa (chuẩn JPAKMA: tidyup vẫn chạy dù script đang bị stop)."""
        handler_node = self.event_handlers.get(str(event_name).strip().lower())
        if handler_node is None:
            return False
        saved_bypass = self._bypass_stop
        saved_stop = self.ctx._stopped if self.ctx is not None else False
        try:
            if self.ctx is not None:
                self.ctx._stopped = False
            self._bypass_stop = True
            self._in_event_dispatch = True
            self._eval_handler_node(handler_node)
        except (ReturnSignal, BreakSignal, ContinueSignal, Exception):
            pass
        finally:
            self._in_event_dispatch = False
            self._bypass_stop = saved_bypass
            if self.ctx is not None:
                self.ctx._stopped = saved_stop
        return True

    # =========================================================================
    # ĐO LƯỜNG MEASLE (Messfunktionen - WidgetFunctions.java:762-925)
    # =========================================================================

    def _measle(self):
        """Manager đo lường dùng chung (script + PM Measure + oscilloscope).

        Ưu tiên manager do PMEEngine truyền vào qua ScriptContext; nếu chưa có
        thì lấy singleton toàn cục (mặc định thiết bị ảo SyntheticDevice).
        """
        mgr = getattr(self.ctx, "measle", None) if self.ctx is not None else None
        if mgr is not None:
            return mgr
        try:
            from measle.measle_manager import get_shared_measle_manager
            mgr = get_shared_measle_manager()
        except Exception as e:
            raise ScriptExecutionError(f"measurement device not available: {e}") from e
        try:
            self.ctx.measle = mgr
        except Exception:
            pass
        return mgr

    def _fn_measle_setup(self):
        """setupMeasurement() - chuẩn bị thiết bị đo."""
        self._measle().setup_measurement()
        return None

    def _fn_measle_tidyup(self):
        """tidyupMeasurement() - giải phóng thiết bị sau phiên đo."""
        self._measle().tidyup_measurement()
        return None

    def _fn_measle_open_channels(self, *channels):
        """openMeasurementChannels(<tên kênh>...) - khai báo tập kênh cần đọc.

        Nhận cả chuỗi rời lẫn mảng chuỗi (kết quả getMeasurementChannels()) như
        MeasleDefineChannelsNode.java: mảng thì trải phẳng từng phần tử.
        """
        names: List[str] = []
        for ch in channels:
            if isinstance(ch, DynamicArray):
                seq = ch.to_list()
            elif isinstance(ch, (list, tuple)):
                seq = list(ch)
            else:
                seq = [ch]
            for item in seq:
                if item is None:
                    continue
                names.append(item if isinstance(item, str) else self._to_text(item))
        self._measle().define_measurement(names)
        return None

    def _fn_measle_start(self, timing: Any = None, samples: Any = None):
        """startMeasurement(timing[, samples]) - bắt đầu đo (timing tính bằng ms)."""
        mgr = self._measle()
        try:
            dt_ms = float(timing) if timing is not None else 100.0
            count = int(samples) if samples is not None else None
        except (TypeError, ValueError) as e:
            raise ScriptExecutionError("startMeasurement expects numeric arguments") from e
        if count is None:
            mgr.start_measurement(dt_ms)
        else:
            mgr.start_measurement(dt_ms, count)
        return None

    def _fn_measle_stop(self):
        """stopMeasurement() - dừng phiên đo."""
        self._measle().stop_measurement()
        return None

    def _fn_measle_get(self) -> Any:
        """getMeasurement() - vector giá trị của các kênh đã khai báo."""
        values = self._measle().get_measurement()
        if values is None:
            return None
        return DynamicArray(list(values))

    def _fn_measle_get_channels(self) -> Any:
        """getMeasurementChannels() - danh sách kênh (bỏ phần tử '<off>' đầu)."""
        names = list(self._measle().get_channel_names() or [])
        if len(names) <= 1:
            return None
        return DynamicArray(names[1:])

    # =========================================================================
    # VÒNG LẶP CHÍNH THỰC THI CHƯƠNG TRÌNH
    # =========================================================================

    def run(self):
        """Bắt đầu thực thi toàn bộ kịch bản AST."""
        try:
            self._exec_program(self.program)
        except ReturnSignal:
            pass
        except RuntimeError as e:
            if "wrapped C/C++ object" in str(e) or "has been deleted" in str(e):
                return
            if not self._should_stop():
                raise e
        except Exception as e:
            if not self._should_stop():
                raise e

    def _exec_program(self, node: ProgramNode):
        for stmt in node.statements:
            if self._should_stop():
                break
            self._exec_statement(stmt)

    def _exec_statement(self, stmt: ASTNode):
        if self._should_stop():
            return

        # 1. Khối lệnh begin ... end
        if isinstance(stmt, BlockNode):
            for s in stmt.statements:
                if self._should_stop():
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

        # 6. Gán tập hợp widget group: g := { <w1>, <w2> } hoặc mảng giá trị a := { 10.0, 30.0 }
        if isinstance(stmt, SetAssignNode):
            items = []
            all_widgets = bool(stmt.items)
            for it in stmt.items:
                if isinstance(it, WidgetRefNode):
                    w = self.ctx.get_widget(it.name)
                    if w is not None:
                        items.append(w)
                elif isinstance(it, str):
                    w = self.ctx.get_widget(it)
                    if w is not None:
                        items.append(w)
                    else:
                        items.append(it)
                        all_widgets = False
                else:
                    val = self._eval_expr(it)
                    items.append(val)
                    if not isinstance(val, WidgetWrapper):
                        all_widgets = False
            if all_widgets:
                self._set_var(stmt.target, self.ctx.get_widget_group(items))
            else:
                self._set_var(stmt.target, DynamicArray(items))
            return

        # 6b. Gán phân rã { a, b } := expr (AssignFunctionNode.java: vế phải
        # đánh giá MỘT lần, sau đó chia cho từng đích).
        if isinstance(stmt, MultiAssignNode):
            val = self._eval_expr(stmt.expr)
            if isinstance(val, DynamicArray):
                values: Optional[List[Any]] = val.to_list()
            elif isinstance(val, (list, tuple)):
                values = list(val)
            else:
                values = None
            for idx, target in enumerate(stmt.targets):
                if values is None:
                    # Vế phải vô hướng -> gán cùng một giá trị cho mọi đích.
                    self._assign_destructured(target, val)
                else:
                    item = values[idx] if idx < len(values) else None
                    self._assign_destructured(target, item)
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
            while not self._should_stop():
                cond = self._eval_expr(stmt.condition)
                if not self._is_truthy(cond):
                    break
                if delay is not None:
                    self._sleep(delay)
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
            step = -1 if (stmt.is_downto or start > end) else 1

            curr = start
            while not self._should_stop():
                if (step < 0 and curr < end) or (step > 0 and curr > end):
                    break
                self._set_var(stmt.var_name, curr)
                if delay is not None:
                    self._sleep(delay)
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
            while not self._should_stop():
                if delay is not None:
                    self._sleep(delay)
                try:
                    self._exec_statement(stmt.body)
                except BreakSignal:
                    break
                except ContinueSignal:
                    continue
            return

        # 11. repeat statements until condition
        if isinstance(stmt, RepeatNode):
            while not self._should_stop():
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
            self._sleep(delay)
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

    def _assign_destructured(self, target: ASTNode, value: Any):
        """Ghi một phần tử của lệnh gán phân rã vào đích (biến / phần tử mảng).

        Đích là TÊN WIDGET (ví dụ M1 của PMMeasureWidget) thì bỏ qua: JPAKMA
        phân giải tên đó thành ModelDataObj và ModelDataObj.setValue() là rỗng.
        """
        if isinstance(target, VarNode):
            if self._widget_item(target.name) is not None:
                return
            self._set_var(target.name, value)
        elif isinstance(target, ArrayAccessNode):
            self._exec_array_assign_node(target, value, ":=")

    def _widget_item(self, name: str):
        """Tra cứu widget ĐÚNG tên (không dùng dự phòng đoán mò của Scene)."""
        scene = getattr(self.ctx, "scene", None) if self.ctx is not None else None
        if not scene or not name:
            return None
        try:
            from util import scene_index
            return scene_index.find_widget(scene, name)
        except Exception:
            return None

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
            if not isinstance(target_val, (DynamicArray, list, dict, WidgetGroupWrapper)):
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
                return self._to_text(left) + self._to_text(right)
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

        # 0. onEvent(): ánh xạ OnEventFunctionNode.java - đối số handler phải lazy,
        # xử lý TRƯỚC khi đánh giá sớm danh sách đối số.
        if func_name == "onevent":
            return self._register_script_event(node)

        # 0b. inc()/dec(): doi so dau la lvalue nen phai xu ly TRUOC khi danh gia
        # doi so, neu khong se chi con gia tri va khong ghi lai duoc.
        if func_name in ("inc", "dec"):
            return self._eval_inc_dec(node, func_name == "dec")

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
        target_fn = None
        if node.name in self.globals:
            target_fn = self.globals[node.name]
        elif func_name in self.globals:
            target_fn = self.globals[func_name]

        if callable(target_fn):
            try:
                return target_fn(*args)
            except ScriptExecutionError:
                # Loi nghiep vu cua builtin (vd thiet bi do khong san) phai noi
                # ra ngoai, khong duoc nuot thanh "return 0" im lang.
                raise
            except TypeError:
                # Giu kieu goi "tham so tuy chon" nhu truoc day; neu van sai thi
                # bao loi thay vi tra 0 im lang.
                try:
                    return target_fn(args[0]) if args else target_fn()
                except ScriptExecutionError:
                    raise
                except TypeError as e:
                    raise self._runtime_error(
                        node, f"wrong number of arguments in call to '{node.name}'") from e
                except Exception as e:
                    print(f"[ASTEvaluator] Error in function {node.name}(): {e}")
                    return 0
            except Exception as e:
                print(f"[ASTEvaluator] Error in function {node.name}(): {e}")
                return 0

        # Goi ham khong ton tai: JPAKMA bao "undefined subroutine" va dung kich ban
        # (CallFunctionNode.eval), khong con tra 0 im lang.
        raise self._runtime_error(node, f"undefined function '{node.name}'")

    def _eval_method_call(self, node: MethodCallNode) -> Any:
        m_name = node.method_name

        # 0. onChange(): ánh xạ OnChangeFunctionNode.java - node handler được lưu
        # lazy (không gọi ngay lúc đăng ký), xử lý TRƯỚC khi đánh giá sớm đối số.
        if m_name == "onChange":
            target = self._eval_expr(node.target)
            if isinstance(target, WidgetWrapper):
                self._register_model_handler(target, node.args)
                return None
            return 0

        target = self._eval_expr(node.target)
        args = [self._eval_expr(a) for a in node.args]

        if target is None:
            return 0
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
