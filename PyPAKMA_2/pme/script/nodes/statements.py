"""
Các nút câu lệnh (Statement Nodes) trong cây cú pháp AST của ngôn ngữ PASCL.
Bao gồm các cấu trúc điều khiển, khai báo biến/hằng, gán mảng/tập hợp và đồng bộ.
"""
from typing import Any, List, Optional
from pme.script.nodes.base import ASTNode, StatementNode


class ProgramNode(ASTNode):
    """Nút gốc chứa toàn bộ các câu lệnh của kịch bản."""
    def __init__(self, statements: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.statements = statements

    def __repr__(self) -> str:
        return f"ProgramNode(statements={len(self.statements)})"


class BlockNode(StatementNode):
    """Khối lệnh begin ... end."""
    def __init__(self, statements: List[ASTNode], is_locked: bool = False, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.statements = statements
        self.is_locked = is_locked


class ConstDefNode(StatementNode):
    """Định nghĩa hằng số: const N := 16;"""
    def __init__(self, name: str, expr: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name
        self.expr = expr


class LocalVarDeclNode(StatementNode):
    """Khai báo biến cục bộ: local a := 1, b, c;"""
    def __init__(self, declarations: Any, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.declarations = declarations
        if declarations and isinstance(declarations[0], tuple):
            self.names = [d[0] for d in declarations]
        else:
            self.names = list(declarations)


class AssignNode(StatementNode):
    """Lệnh gán biến x := expr hoặc gán gộp +=, -=, *=, /=."""
    def __init__(self, target: Any, expr: ASTNode, op: str = ":=", line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.expr = expr
        self.op = op


class ArrayAssignNode(StatementNode):
    """Gán phần tử mảng 1D hoặc đa chiều: a[i] := expr hoặc a[x][y] := expr."""
    def __init__(self, target: str, indices: List[ASTNode], expr: ASTNode, op: str = ":=", line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.indices = indices
        self.expr = expr
        self.op = op


class SetAssignNode(StatementNode):
    """Lệnh gán tập hợp widget: g := { <w1>, <w2> }."""
    def __init__(self, target: str, items: List[Any], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.items = items


class MultiAssignNode(StatementNode):
    """Gán phân rã danh sách đích: { a, b } := expr.

    Ánh xạ AssignFunctionNode.java khi vế trái là ArrayScriptNode: biểu thức
    bên phải được đánh giá MỘT lần, sau đó từng phần tử được ghi vào từng đích
    (mảng bên phải thì chia theo chỉ số, còn trị vô hướng thì gán cho tất cả).
    """
    def __init__(self, targets: List[ASTNode], expr: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.targets = targets
        self.expr = expr


class IfNode(StatementNode):
    """Cấu trúc điều kiện: if condition then then_branch [else else_branch]."""
    def __init__(self, condition: ASTNode, then_branch: ASTNode, else_branch: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch


class WhileNode(StatementNode):
    """Vòng lặp while [timed(delay)] condition do body."""
    def __init__(self, condition: ASTNode, body: ASTNode, timed_delay: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.condition = condition
        self.body = body
        self.timed_delay = timed_delay


class ForNode(StatementNode):
    """Vòng lặp for var := start to/downto end [timed(delay)] do body."""
    def __init__(self, var_name: str, start_expr: ASTNode, end_expr: ASTNode, body: ASTNode,
                 is_downto: bool = False, timed_delay: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.var_name = var_name
        self.start_expr = start_expr
        self.end_expr = end_expr
        self.body = body
        self.is_downto = is_downto
        self.timed_delay = timed_delay


class LoopNode(StatementNode):
    """Vòng lặp vô tận: loop [timed(delay)] body."""
    def __init__(self, body: ASTNode, timed_delay: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.body = body
        self.timed_delay = timed_delay


class RepeatNode(StatementNode):
    """Vòng lặp repeat statements until condition;"""
    def __init__(self, statements: List[ASTNode], condition: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.statements = statements
        self.condition = condition


class CaseNode(StatementNode):
    """Cấu trúc rẽ nhánh case expr of val: stmt; ... [else stmt;] end;"""
    def __init__(self, expr: ASTNode, cases: List[Any], else_branch: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.expr = expr
        self.cases = cases
        self.else_branch = else_branch


class SubDefNode(StatementNode):
    """Định nghĩa hàm/thủ tục người dùng: sub name(p1, p2) body."""
    def __init__(self, name: str, params: List[str], body: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name
        self.params = params
        self.body = body


class ReturnNode(StatementNode):
    """Lệnh return [expr];"""
    def __init__(self, expr: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.expr = expr


class BreakNode(StatementNode):
    """Lệnh break thoát vòng lặp."""
    pass


class ContinueNode(StatementNode):
    """Lệnh continue tiếp tục vòng lặp."""
    pass


class TimedNode(StatementNode):
    """Lệnh/khối định thời: timed [ (delay) ] statement."""
    def __init__(self, body: ASTNode, delay_expr: Optional[ASTNode] = None, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.body = body
        self.delay_expr = delay_expr


class LockedNode(StatementNode):
    """Khối đồng bộ an toàn luồng: locked statement."""
    def __init__(self, body: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.body = body


class IncludeNode(StatementNode):
    """Chỉ thị include "filename.inc";"""
    def __init__(self, path: str, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.path = path


class ExprStmtNode(StatementNode):
    """Câu lệnh là một biểu thức (ví dụ gọi hàm hoặc phương thức độc lập)."""
    def __init__(self, expr: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.expr = expr
