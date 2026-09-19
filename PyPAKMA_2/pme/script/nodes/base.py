"""
Lớp cơ sở cho các nút trong cây cú pháp trừu tượng AST (ScriptNode).
Tương ứng với ScriptNode.java và StatementNode.java trong JPAKMA.
"""
from typing import Any


class ASTNode:
    """Lớp cơ sở cho toàn bộ các nút trong cây cú pháp AST."""
    def __init__(self, line: int = 1, col: int = 1):
        self.line = line
        self.col = col

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(L{self.line}:C{self.col})"


class StatementNode(ASTNode):
    """Lớp cơ sở cho các nút câu lệnh (Statement)."""
    pass


class ExpressionNode(ASTNode):
    """Lớp cơ sở cho các nút biểu thức (Expression)."""
    pass
