"""
Ánh xạ từ PASCLScanner.java & Tokenizer.java.
Bộ phân tích từ vựng (Lexer / Scanner) đọc chuỗi ký tự mã nguồn PASCL và tách thành luồng Token.
"""
from pme.script.token import Token, TokenType


class PASCLScanner:
    """
    Bộ quét từ vựng ngôn ngữ PASCL (Ánh xạ từ PASCLScanner.java).
    """
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.col = 1

    def tokenize(self) -> list[Token]:
        """Quét toàn bộ mã nguồn và trả về danh sách các Token."""
        tokens = []
        # Triển khai thuật toán quét từ vựng chi tiết ở giai đoạn Script PASCL
        tokens.append(Token(TokenType.EOF, "", self.line, self.col))
        return tokens
