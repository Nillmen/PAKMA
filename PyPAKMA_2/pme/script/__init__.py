"""
Package `pme.script` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.pme.script`).
Hệ thống biên dịch và thông dịch ngôn ngữ kịch bản vật lý PASCL:
- Token, TokenType: Từ tố và kiểu từ tố.
- PASCLScanner: Bộ quét từ vựng (Lexer).
- PASCLParser: Bộ phân tích cú pháp (Parser).
- ASTNode, StatementNode, ExpressionNode: Cây cú pháp trừu tượng AST.
- BuiltInFunctions: Thư viện các hàm toán học tích hợp sẵn.
- VarTable: Bảng biến biểu tượng.
- PASCLInterpreter: Trình thông dịch thời gian thực (Interpreter runtime).
"""
from pme.script.token import Token, TokenType
from pme.script.pascl_scanner import PASCLScanner
from pme.script.pascl_parser import PASCLParser
from pme.script.script_node import ASTNode, StatementNode, ExpressionNode
from pme.script.built_in_functions import BUILT_IN_FUNCS
from pme.script.var_table import VarTable
from pme.script.pascl_interpreter import PASCLInterpreter

__all__ = [
    "Token",
    "TokenType",
    "PASCLScanner",
    "PASCLParser",
    "ASTNode",
    "StatementNode",
    "ExpressionNode",
    "BUILT_IN_FUNCS",
    "VarTable",
    "PASCLInterpreter",
]
