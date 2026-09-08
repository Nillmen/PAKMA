"""
Ánh xạ từ ScriptNode.java, StatementNode.java & FunctionNode.java.
Các nút của Cây Cú pháp Trừu tượng (Abstract Syntax Tree - AST) biểu diễn cấu trúc ngữ nghĩa PASCL.
"""
from abc import ABC, abstractmethod
from typing import Any


class ASTNode(ABC):
    """Lớp cơ sở cho mọi nút trong cây cú pháp AST."""
    @abstractmethod
    def evaluate(self, context: dict[str, Any]) -> Any:
        pass


class StatementNode(ASTNode):
    """Nút đại diện cho một câu lệnh."""
    pass


class ExpressionNode(ASTNode):
    """Nút đại diện cho một biểu thức tính toán trả về giá trị."""
    pass
