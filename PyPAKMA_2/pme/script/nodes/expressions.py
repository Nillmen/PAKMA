"""
Các nút biểu thức (Expression Nodes) trong cây cú pháp AST của ngôn ngữ PASCL.
Bao gồm hằng số, biến số, toán tử 1/2 ngôi, tham chiếu widget, mảng và lời gọi hàm/phương thức.
Tương ứng với FunctionNode.java, BinaryFunctionNode.java, UnaryFunctionNode.java,
WidgetFunctionNode.java, VarScriptNode.java, VarArrayScriptNode.java trong JPAKMA.
"""
from typing import Any, List, Optional
from pme.script.nodes.base import ASTNode, ExpressionNode


class ConstantNode(ExpressionNode):
    """Hằng số giá trị (int, float, str, bool)."""
    def __init__(self, value: Any, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.value = value

    def __repr__(self) -> str:
        return f"ConstantNode({self.value!r})"


class VarNode(ExpressionNode):
    """Truy xuất biến số."""
    def __init__(self, name: str, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name

    def __repr__(self) -> str:
        return f"VarNode({self.name})"


class WidgetRefNode(ExpressionNode):
    """Tham chiếu đối tượng widget: <WidgetName>."""
    def __init__(self, name: str, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name

    def __repr__(self) -> str:
        return f"WidgetRefNode(<{self.name}>)"


class ArrayAccessNode(ExpressionNode):
    """Truy xuất phần tử mảng 1D hoặc đa chiều: a[x][y]."""
    def __init__(self, target: ASTNode, indices: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.indices = indices


class BinaryOpNode(ExpressionNode):
    """Toán tử 2 ngôi (+, -, *, /, ^, div, mod, =, <>, <, <=, >, >=, and, or, xor)."""
    def __init__(self, op: str, left: ASTNode, right: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.op = op
        self.left = left
        self.right = right

    def __repr__(self) -> str:
        return f"BinaryOpNode({self.left} {self.op} {self.right})"


class UnaryOpNode(ExpressionNode):
    """Toán tử 1 ngôi (+, -, not, ~, ')."""
    def __init__(self, op: str, operand: ASTNode, line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.op = op
        self.operand = operand


class FuncCallNode(ExpressionNode):
    """Gọi hàm: sin(x), sqrt(y), random(100), setTimestep(50)..."""
    def __init__(self, name: str, args: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.name = name
        self.args = args

    def __repr__(self) -> str:
        return f"FuncCallNode({self.name}({len(self.args)} args))"


class MethodCallNode(ExpressionNode):
    """Gọi phương thức trên đối tượng: target.method(arg1, arg2)..."""
    def __init__(self, target: ASTNode, method_name: str, args: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.target = target
        self.method_name = method_name
        self.args = args

    def __repr__(self) -> str:
        return f"MethodCallNode({self.target}.{self.method_name}({len(self.args)} args))"


class SetLiteralNode(ExpressionNode):
    """Khối tập hợp/mảng literal { item1, item2, ... }"""
    def __init__(self, items: List[ASTNode], line: int = 1, col: int = 1):
        super().__init__(line, col)
        self.items = items

    def __repr__(self) -> str:
        return f"SetLiteralNode({len(self.items)} items)"
