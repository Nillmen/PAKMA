"""
Ánh xạ từ Token.java và TokenType trong de.uniwuerzburg.physik.pakma.pme.script.
Định nghĩa cấu trúc Token (Loại Token, Giá trị, Dòng, Cột) phục vụ bộ phân tích từ vựng và cú pháp PASCL.
"""
from enum import Enum, auto
from typing import Any


class TokenType(Enum):
    EOF = auto()
    IDENTIFIER = auto()
    NUMBER = auto()
    STRING = auto()
    WIDGET_REF = auto()       # <WidgetName>

    # Từ khóa cấu trúc & khai báo (Keywords)
    BEGIN = auto()            # begin / anfang
    END = auto()              # end / ende
    SUB = auto()              # sub (định nghĩa thủ tục/hàm)
    LOCAL = auto()            # local (khai báo biến cục bộ)
    RETURN = auto()           # return (trả về giá trị từ sub)
    CONST = auto()            # const (khai báo hằng số)
    INCLUDE = auto()          # include "..."
    LOCKED = auto()           # locked (khối đồng bộ an toàn luồng)
    TIMED = auto()            # timed (định thời nhịp lặp)

    # Điều kiện & Rẽ nhánh
    IF = auto()               # if / wenn
    THEN = auto()             # then / dann
    ELSE = auto()             # else / sonst

    # Vòng lặp
    FOR = auto()              # for / fuer
    TO = auto()               # to / bis
    DOWNTO = auto()           # downto
    DO = auto()               # do / tue
    WHILE = auto()            # while / solange
    LOOP = auto()             # loop (vòng lặp vô hạn)
    REPEAT = auto()           # repeat / wiederhole
    UNTIL = auto()            # until / bis
    BREAK = auto()            # break
    CONTINUE = auto()         # continue
    CASE = auto()             # case
    OF = auto()               # of
    IN = auto()               # in

    # Toán tử Logic & Số học dạng từ khóa
    NOT = auto()              # not / nicht
    AND = auto()              # and / und
    OR = auto()               # or / oder
    XOR = auto()              # xor
    DIV = auto()              # div (phép chia nguyên)
    MOD = auto()              # mod hoặc % (phép chia lấy dư)
    SHL = auto()              # shl (dịch trái)
    SHR = auto()              # shr (dịch phải)

    # Toán tử số học & gán
    ASSIGN = auto()           # :=
    ADD_ASSIGN = auto()       # +=
    SUB_ASSIGN = auto()       # -=
    MUL_ASSIGN = auto()       # *=
    DIV_ASSIGN = auto()       # /=
    PLUS = auto()             # +
    MINUS = auto()            # -
    MUL = auto()              # *
    DIV_FLOAT = auto()        # /
    POW = auto()              # ^ hoặc **

    # Toán tử Bitwise
    BIN_AND = auto()          # &
    BIN_OR = auto()           # |
    BIN_XOR = auto()          # ^
    BIN_NOT = auto()          # ~

    # Toán tử so sánh
    EQ = auto()               # =
    NE = auto()               # <> hoặc !=
    LT = auto()               # <
    LE = auto()               # <=
    GT = auto()               # >
    GE = auto()               # >=

    # Dấu phân cách & Dấu ngoặc
    SEMICOLON = auto()        # ;
    COLON = auto()            # :
    COMMA = auto()            # ,
    DOT = auto()              # .
    TICK = auto()             # '
    LPAREN = auto()           # (
    RPAREN = auto()           # )
    LBRACKET = auto()         # [
    RBRACKET = auto()         # ]
    LBRACE = auto()           # {
    RBRACE = auto()           # }



class Token:
    """
    Từ tố (Token) trong ngôn ngữ kịch bản PASCL (Ánh xạ từ Token.java).
    Lưu trữ kiểu, giá trị và vị trí dòng/cột để báo lỗi cú pháp chính xác.
    """
    def __init__(self, token_type: TokenType, value: Any, line: int = 1, col: int = 1):
        self.type = token_type
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:C{self.col})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Token):
            return self.type == other.type and self.value == other.value
        return False
