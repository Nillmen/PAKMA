"""
Ánh xạ 1:1 từ PASCLScanner.java, Tokenizer.java và TokenReader.java trong JPAKMA.
Bộ phân tích từ vựng (Lexer / Scanner) đọc chuỗi ký tự mã nguồn PASCL và tách thành luồng Token chuẩn xác.
Hỗ trợ:
  - Cú pháp song ngữ Đức - Anh (Bilingual keywords).
  - Tên đối tượng đặc thù dạng <WidgetName>.
  - Hằng số số học (nguyên, thực, ký hiệu khoa học scientific notation e.g. 1e-3).
  - Chuỗi ký tự, khối gán tập hợp { ... }, chỉ thị include.
  - Chú thích dòng (//, #) và chú thích khối (/* ... */).
  - Theo dõi chính xác vị trí dòng (line) và cột (column) để báo lỗi cú pháp.
"""
from typing import List, Optional
from pme.script.token import Token, TokenType


class PASCLScanner:
    """
    Bộ quét từ vựng ngôn ngữ PASCL (Ánh xạ từ PASCLScanner.java).
    """

    # Bảng từ khóa song ngữ Anh - Đức
    KEYWORDS = {
        # Tiếng Anh
        "begin": TokenType.BEGIN,
        "end": TokenType.END,
        "sub": TokenType.SUB,
        "local": TokenType.LOCAL,
        "return": TokenType.RETURN,
        "const": TokenType.CONST,
        "include": TokenType.INCLUDE,
        "locked": TokenType.LOCKED,
        "timed": TokenType.TIMED,
        "if": TokenType.IF,
        "then": TokenType.THEN,
        "else": TokenType.ELSE,
        "for": TokenType.FOR,
        "to": TokenType.TO,
        "downto": TokenType.DOWNTO,
        "do": TokenType.DO,
        "while": TokenType.WHILE,
        "loop": TokenType.LOOP,
        "repeat": TokenType.REPEAT,
        "until": TokenType.UNTIL,
        "break": TokenType.BREAK,
        "continue": TokenType.CONTINUE,
        "case": TokenType.CASE,
        "of": TokenType.OF,
        "in": TokenType.IN,
        "not": TokenType.NOT,
        "and": TokenType.AND,
        "or": TokenType.OR,
        "xor": TokenType.XOR,
        "div": TokenType.DIV,
        "mod": TokenType.MOD,
        "shl": TokenType.SHL,
        "shr": TokenType.SHR,

        # Tiếng Đức (deutsch.spr nguyên bản từ JPAKMA / Delphi)
        "anfang": TokenType.BEGIN,
        "ende": TokenType.END,
        "funktion": TokenType.SUB,
        "prozedur": TokenType.SUB,
        "lokal": TokenType.LOCAL,
        "zurueck": TokenType.RETURN,
        "konst": TokenType.CONST,
        "einschliessen": TokenType.INCLUDE,
        "sperre": TokenType.LOCKED,
        "zeit": TokenType.TIMED,
        "wenn": TokenType.IF,
        "dann": TokenType.THEN,
        "sonst": TokenType.ELSE,
        "fuer": TokenType.FOR,
        "für": TokenType.FOR,
        "tue": TokenType.DO,
        "solange": TokenType.WHILE,
        "schleife": TokenType.LOOP,
        "wiederhole": TokenType.REPEAT,
        "abbruch": TokenType.BREAK,
        "weiter": TokenType.CONTINUE,
        "fall": TokenType.CASE,
        "von": TokenType.OF,
        "nicht": TokenType.NOT,
        "und": TokenType.AND,
        "oder": TokenType.OR,
    }

    def __init__(self, source: str):
        self.source = source or ""
        self.length = len(self.source)
        self.pos = 0
        self.line = 1
        self.col = 1

    def _peek(self, offset: int = 0) -> str:
        """Xem trước ký tự ở vị trí pos + offset mà không di chuyển con trỏ."""
        idx = self.pos + offset
        if idx < self.length:
            return self.source[idx]
        return ""

    def _advance(self) -> str:
        """Đọc ký tự hiện tại và di chuyển con trỏ sang vị trí tiếp theo."""
        if self.pos >= self.length:
            return ""
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def _peek_non_space(self) -> str:
        """Xem ký tự không phải khoảng trắng tiếp theo trên cùng dòng."""
        i = self.pos + 1
        while i < self.length and self.source[i] in (" ", "\t"):
            i += 1
        if i < self.length and self.source[i] != "\n":
            return self.source[i]
        return ""

    def _advance_to_non_space(self):
        """Tiến con trỏ qua các khoảng trắng trên cùng dòng."""
        while self.pos < self.length and self.source[self.pos] in (" ", "\t"):
            self.col += 1
            self.pos += 1

    def tokenize(self) -> List[Token]:
        """Quét toàn bộ mã nguồn và trả về danh sách các Token."""
        tokens: List[Token] = []

        while self.pos < self.length:
            ch = self._peek()

            # 1. Bỏ qua khoảng trắng
            if ch.isspace():
                self._advance()
                continue

            start_line = self.line
            start_col = self.col

            # 2. Xử lý chú thích
            # 2.1. Chú thích dòng: // hoặc #
            if ch == "#" or (ch == "/" and self._peek(1) == "/"):
                while self.pos < self.length and self._peek() != "\n":
                    self._advance()
                continue

            # 2.2. Chú thích khối: /* ... */
            if ch == "/" and self._peek(1) == "*":
                self._advance()  # Bỏ '/'
                self._advance()  # Bỏ '*'
                while self.pos < self.length:
                    if self._peek() == "*" and self._peek(1) == "/":
                        self._advance()
                        self._advance()
                        break
                    self._advance()
                continue

            # 3. Đối tượng Widget đặc thù: <WidgetName> hoặc < * >
            if ch == "<":
                # Kiểm tra xem có khớp mẫu <WidgetName> hoặc <*> trên cùng dòng hay không
                eol_idx = self.source.find("\n", self.pos)
                line_sub = self.source[self.pos:eol_idx if eol_idx != -1 else self.length]
                import re
                m_widget = re.match(r"^<([A-Za-z_][A-Za-z0-9_]*|\*)>", line_sub)
                if m_widget:
                    w_name = m_widget.group(1)
                    for _ in range(len(m_widget.group(0))):
                        self._advance()
                    tokens.append(Token(TokenType.WIDGET_REF, w_name, start_line, start_col))
                    continue

            # 4. Hằng số số học (Number: Integer, Float, Scientific)
            if ch.isdigit() or (ch == "." and self._peek(1).isdigit()):
                num_chars = []
                is_float = False
                has_exp = False

                while self.pos < self.length:
                    curr = self._peek()
                    if curr.isdigit():
                        num_chars.append(self._advance())
                    elif curr == "." and not is_float and not has_exp:
                        # Kiểm tra xem có phải phép gọi phương thức hay không (ví dụ obj.method)
                        if self._peek(1).isdigit():
                            is_float = True
                            num_chars.append(self._advance())
                        else:
                            break
                    elif curr in ("e", "E") and not has_exp:
                        has_exp = True
                        is_float = True
                        num_chars.append(self._advance())
                        if self._peek() in ("+", "-"):
                            num_chars.append(self._advance())
                    else:
                        break

                num_str = "".join(num_chars)
                try:
                    val = float(num_str) if (is_float or has_exp) else int(num_str)
                except ValueError:
                    val = float(num_str) if ("." in num_str or "e" in num_str.lower()) else int(num_str)
                tokens.append(Token(TokenType.NUMBER, val, start_line, start_col))
                continue

            # 5. Chuỗi ký tự (String literal)
            if ch in ('"', "'"):
                quote_char = self._advance()
                str_chars = []
                while self.pos < self.length:
                    curr = self._peek()
                    if curr == quote_char:
                        self._advance()
                        break
                    elif curr == "\\":
                        self._advance()  # Bỏ '\\'
                        nxt = self._peek()
                        if nxt == "\\":
                            # Xem tiếp nếu có quote phía sau: \\" -> trích xuất quote bên trong chuỗi HTML/XML
                            if self._peek(1) == quote_char:
                                self._advance()  # Bỏ '\\'
                                self._advance()  # Bỏ quote_char
                                str_chars.append(quote_char)
                            else:
                                self._advance()
                                str_chars.append("\\")
                        elif nxt == quote_char:
                            self._advance()
                            str_chars.append(quote_char)
                        elif nxt == "n":
                            self._advance()
                            str_chars.append("\n")
                        elif nxt == "t":
                            self._advance()
                            str_chars.append("\t")
                        elif nxt == "r":
                            self._advance()
                            str_chars.append("\r")
                        elif nxt:
                            str_chars.append(self._advance())
                    else:
                        str_chars.append(self._advance())
                tokens.append(Token(TokenType.STRING, "".join(str_chars), start_line, start_col))
                continue

            # 6. Từ khóa (Keywords) hoặc Tên định danh (Identifiers)
            if ch.isalpha() or ch == "_":
                ident_chars = []
                while self.pos < self.length:
                    curr = self._peek()
                    if curr.isalnum() or curr == "_":
                        ident_chars.append(self._advance())
                    else:
                        break
                ident = "".join(ident_chars)
                ident_lower = ident.lower()

                token_type = self.KEYWORDS.get(ident_lower, TokenType.IDENTIFIER)
                tokens.append(Token(token_type, ident, start_line, start_col))
                continue

            # 7. Toán tử đa ký tự & ký hiệu đặc biệt
            if ch == ":" and self._peek_non_space() == "=":
                self._advance()
                self._advance_to_non_space()
                self._advance()
                tokens.append(Token(TokenType.ASSIGN, ":=", start_line, start_col))
                continue
            if ch == "+" and self._peek_non_space() == "=":
                self._advance()
                self._advance_to_non_space()
                self._advance()
                tokens.append(Token(TokenType.ADD_ASSIGN, "+=", start_line, start_col))
                continue
            if ch == "-" and self._peek_non_space() == "=":
                self._advance()
                self._advance_to_non_space()
                self._advance()
                tokens.append(Token(TokenType.SUB_ASSIGN, "-=", start_line, start_col))
                continue
            if ch == "*" and self._peek_non_space() == "=":
                self._advance()
                self._advance_to_non_space()
                self._advance()
                tokens.append(Token(TokenType.MUL_ASSIGN, "*=", start_line, start_col))
                continue
            if ch == "/" and self._peek_non_space() == "=":
                self._advance()
                self._advance_to_non_space()
                self._advance()
                tokens.append(Token(TokenType.DIV_ASSIGN, "/=", start_line, start_col))
                continue
            if ch == "*" and self._peek(1) == "*":
                self._advance()
                self._advance()
                tokens.append(Token(TokenType.POW, "**", start_line, start_col))
                continue
            if ch == "<" and self._peek(1) == ">":
                self._advance()
                self._advance()
                tokens.append(Token(TokenType.NE, "<>", start_line, start_col))
                continue
            if ch == "!" and self._peek(1) == "=":
                self._advance()
                self._advance()
                tokens.append(Token(TokenType.NE, "!=", start_line, start_col))
                continue
            if ch == "<" and self._peek(1) == "=":
                self._advance()
                self._advance()
                tokens.append(Token(TokenType.LE, "<=", start_line, start_col))
                continue
            if ch == ">" and self._peek(1) == "=":
                self._advance()
                self._advance()
                tokens.append(Token(TokenType.GE, ">=", start_line, start_col))
                continue
            if ch == "=" and self._peek(1) == "=":
                self._advance()
                self._advance()
                tokens.append(Token(TokenType.EQ, "==", start_line, start_col))
                continue

            # 8. Toán tử & Dấu phân cách đơn ký tự
            single_tokens = {
                "+": TokenType.PLUS,
                "-": TokenType.MINUS,
                "*": TokenType.MUL,
                "/": TokenType.DIV_FLOAT,
                "%": TokenType.MOD,
                "^": TokenType.POW,
                "&": TokenType.BIN_AND,
                "|": TokenType.BIN_OR,
                "~": TokenType.BIN_NOT,
                "'": TokenType.TICK,
                "=": TokenType.EQ,
                "<": TokenType.LT,
                ">": TokenType.GT,
                ";": TokenType.SEMICOLON,
                ":": TokenType.COLON,
                ",": TokenType.COMMA,
                ".": TokenType.DOT,
                "(": TokenType.LPAREN,
                ")": TokenType.RPAREN,
                "[": TokenType.LBRACKET,
                "]": TokenType.RBRACKET,
                "{": TokenType.LBRACE,
                "}": TokenType.RBRACE,
            }

            if ch in single_tokens:
                self._advance()
                tokens.append(Token(single_tokens[ch], ch, start_line, start_col))
                continue

            # Bỏ qua ký tự không nhận dạng được và tiến tới
            self._advance()

        tokens.append(Token(TokenType.EOF, "", self.line, self.col))
        return tokens
