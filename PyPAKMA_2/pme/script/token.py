"""
Ánh xạ từ Token.java.
Định nghĩa cấu trúc Token (Loại Token, Giá trị, Dòng, Cột) phục vụ bộ phân tích từ vựng PASCL.
"""
from enum import Enum, auto


class TokenType(Enum):
    EOF = auto()
    IDENTIFIER = auto()
    NUMBER = auto()
    STRING = auto()
    
    # Từ khóa
    SETUP = auto()
    UPDATE = auto()
    TIDYUP = auto()
    IF = auto()
    THEN = auto()
    ELSE = auto()
    WHILE = auto()
    DO = auto()
    FOR = auto()
    TO = auto()
    
    # Phép toán & Dấu phân cách
    ASSIGN = auto()      # :=
    PLUS = auto()        # +
    MINUS = auto()       # -
    MUL = auto()         # *
    DIV = auto()         # /
    POW = auto()         # ^
    SEMICOLON = auto()   # ;
    COLON = auto()       # :
    COMMA = auto()       # ,
    LPAREN = auto()      # (
    RPAREN = auto()      # )


class Token:
    """
    Từ tố (Token) trong ngôn ngữ kịch bản PASCL (Ánh xạ từ Token.java).
    """
    def __init__(self, token_type: TokenType, value: any, line: int = 1, col: int = 1):
        self.type = token_type
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:C{self.col})"
