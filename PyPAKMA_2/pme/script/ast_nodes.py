"""
Hệ thống cây cú pháp trừu tượng (Abstract Syntax Tree - AST) cho ngôn ngữ PASCL.
Ánh xạ 1:1 từ ScriptNode.java và các lớp con trong de.uniwuerzburg.physik.pakma.pme.script.
"""
from typing import Any, List, Optional


class ASTNode:
    """Lớp cơ sở cho toàn bộ các nút trong cây cú pháp AST."""
    def __init__(self, line: int = 1, col: int = 1):
        self.line = line
        self.col = col

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(L{self.line}:C{self.col})"


# =============================================================================
# CÁC NÚT CÂU LỆNH (STATEMENTS)
# =============================================================================

class ProgramNode(ASTNode):
    """Nút gốc chứa toàn bộ các câu lệnh của kịch bản."""
    def __init__(self, statements: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.statements = statements

    def __repr__(self) -> str:
        return f"ProgramNode(statements={len(self.statements)})"


class BlockNode(ASTNode):
    """Khối lệnh begin ... end."""
    def __init__(self, statements: List[ASTNode], is_locked: bool = False, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.statements = statements
        self.is_locked = is_locked


class ConstDefNode(ASTNode):
    """Định nghĩa hằng số: const N := 16;"""
    def __init__(self, name: str, expr: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name
        self.expr = expr


class LocalVarDeclNode(ASTNode):
    """Khai báo biến cục bộ: local a := 1, b, c;"""
    def __init__(self, declarations: Any, line: int = 1, col: int = 1):
        super().__init__(line, col)
        # declarations can be List[str] or List[tuple[str, Optional[ASTNode]]]
        self.declarations = declarations
        # Backward compatibility for names
        if declarations and isinstance(declarations[0], tuple):
            self.names = [d[0] for d in declarations]
        else:
            self.names = list(declarations)


class AssignNode(ASTNode):
    """Lệnh gán: x := expr, x += expr, a[i] := expr..."""
    def __init__(self, target: Any, expr: ASTNode, op: str = ":=", line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.expr = expr
        self.op = op


class ArrayAssignNode(ASTNode):
    """Lệnh gán phần tử mảng 1D/2D: a[x][y] := expr;"""
    def __init__(self, target: str, indices: List[ASTNode], expr: ASTNode, op: str = ":=", line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.indices = indices
        self.expr = expr
        self.op = op


class SetAssignNode(ASTNode):
    """Lệnh gán tập hợp widget: g := { <w1>, <w2> };"""
    def __init__(self, target: str, items: List[Any], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.items = items


class IfNode(ASTNode):
    """Cấu trúc rẽ nhánh if condition then statement [else statement]."""
    def __init__(self, condition: ASTNode, then_branch: ASTNode, else_branch: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch


class WhileNode(ASTNode):
    """Vòng lặp while condition do [timed(delay)] statement."""
    def __init__(self, condition: ASTNode, body: ASTNode, timed_delay: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.condition = condition
        self.body = body
        self.timed_delay = timed_delay


class ForNode(ASTNode):
    """Vòng lặp for i := start to/downto end do [timed(delay)] statement."""
    def __init__(self, var_name: str, start_expr: ASTNode, end_expr: ASTNode, is_downto: bool,
                 body: ASTNode, timed_delay: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.var_name = var_name
        self.start_expr = start_expr
        self.end_expr = end_expr
        self.is_downto = is_downto
        self.body = body
        self.timed_delay = timed_delay


class LoopNode(ASTNode):
    """Vòng lặp vô hạn loop [timed(delay)] statement."""
    def __init__(self, body: ASTNode, timed_delay: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.body = body
        self.timed_delay = timed_delay


class RepeatNode(ASTNode):
    """Vòng lặp repeat statements until condition;"""
    def __init__(self, statements: List[ASTNode], condition: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.statements = statements
        self.condition = condition


class CaseNode(ASTNode):
    """Cấu trúc rẽ nhánh case expr of val1: stmt1; val2: stmt2; [else stmt_else;] end;"""
    def __init__(self, expr: ASTNode, cases: List[tuple[ASTNode, ASTNode]], else_branch: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.expr = expr
        self.cases = cases
        self.else_branch = else_branch


class SubDefNode(ASTNode):
    """Định nghĩa hàm/thủ tục con sub name(p1, p2) begin ... end."""
    def __init__(self, name: str, params: List[str], body: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name
        self.params = params
        self.body = body


class ReturnNode(ASTNode):
    """Lệnh return [expr];"""
    def __init__(self, expr: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.expr = expr


class BreakNode(ASTNode):
    """Lệnh break thoát vòng lặp."""
    pass


class ContinueNode(ASTNode):
    """Lệnh continue tiếp tục vòng lặp."""
    pass


class TimedNode(ASTNode):
    """Lệnh/khối định thời: timed [ (delay) ] statement."""
    def __init__(self, body: ASTNode, delay_expr: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.body = body
        self.delay_expr = delay_expr


class LockedNode(ASTNode):
    """Khối đồng bộ an toàn luồng: locked statement."""
    def __init__(self, body: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.body = body


class IncludeNode(ASTNode):
    """Chỉ thị include "filename.inc";"""
    def __init__(self, path: str, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.path = path


class ExprStmtNode(ASTNode):
    """Câu lệnh là một biểu thức (ví dụ gọi hàm hoặc phương thức độc lập)."""
    def __init__(self, expr: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.expr = expr


# =============================================================================
# CÁC NÚT BIỂU THỨC (EXPRESSIONS)
# =============================================================================

class ConstantNode(ASTNode):
    """Hằng số giá trị (int, float, str, bool)."""
    def __init__(self, value: Any, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.value = value

    def __repr__(self) -> str:
        return f"ConstantNode({self.value!r})"


class VarNode(ASTNode):
    """Truy xuất biến số."""
    def __init__(self, name: str, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name

    def __repr__(self) -> str:
        return f"VarNode({self.name})"


class WidgetRefNode(ASTNode):
    """Tham chiếu đối tượng widget: <WidgetName>."""
    def __init__(self, name: str, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name

    def __repr__(self) -> str:
        return f"WidgetRefNode(<{self.name}>)"


class ArrayAccessNode(ASTNode):
    """Truy xuất phần tử mảng 1D hoặc đa chiều: a[x][y]."""
    def __init__(self, target: ASTNode, indices: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.indices = indices


class BinaryOpNode(ASTNode):
    """Toán tử 2 ngôi (+, -, *, /, ^, div, mod, =, <>, <, <=, >, >=, and, or, xor)."""
    def __init__(self, op: str, left: ASTNode, right: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.op = op
        self.left = left
        self.right = right

    def __repr__(self) -> str:
        return f"BinaryOpNode({self.left} {self.op} {self.right})"


class UnaryOpNode(ASTNode):
    """Toán tử 1 ngôi (+, -, not)."""
    def __init__(self, op: str, operand: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.op = op
        self.operand = operand


class FuncCallNode(ASTNode):
    """Gọi hàm: sin(x), sqrt(y), random(100), setTimestep(50)..."""
    def __init__(self, name: str, args: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name
        self.args = args

    def __repr__(self) -> str:
        return f"FuncCallNode({self.name}({len(self.args)} args))"


class MethodCallNode(ASTNode):
    """Gọi phương thức trên đối tượng: target.method(arg1, arg2)..."""
    def __init__(self, target: ASTNode, method_name: str, args: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.method_name = method_name
        self.args = args

    def __repr__(self) -> str:
        return f"MethodCallNode({self.target}.{self.method_name}({len(self.args)} args))"


class SetLiteralNode(ASTNode):
    """Khối tập hợp/mảng literal { item1, item2, ... }"""
    def __init__(self, items: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.items = items

    def __repr__(self) -> str:
        return f"SetLiteralNode({len(self.items)} items)"

