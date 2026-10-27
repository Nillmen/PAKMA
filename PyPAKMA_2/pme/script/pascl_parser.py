"""
Ánh xạ từ PASCLParser.java trong de.uniwuerzburg.physik.pakma.pme.script.
Bộ phân tích cú pháp (Parser) chuyển đổi luồng Token thành Cây cú pháp trừu tượng AST.
Hỗ trợ đầy đủ:
  - Cấu trúc chương trình: sub, include, locked, timed.
  - Các câu lệnh: local, const, assign (:=, +=, -=, *=, /=), if..then..else,
                  while..do, for..to/downto..do, loop, repeat..until, case..of,
                  break, continue, return, khối begin..end.
  - Biểu thức đa cấp với thang ưu tiên toán tử chuẩn:
    Logic (or, and, xor) < So sánh (=, <>, <, <=, >, >=) < Bitwise (&, |, ^, shl, shr)
    < Cộng trừ (+, -) < Nhân chia (*, /, div, mod) < Toán tử 1 ngôi (+, -, not, ~)
    < Lũy thừa (^, **) < Truy xuất mảng đa chiều a[x][y] & phương thức w.method(args).
  - Đối tượng Widget <WidgetName>, tập hợp { ... }, gọi hàm và xử lý tệp include.
"""
import os
from typing import List, Optional, Any
from pme.script.token import Token, TokenType
from pme.script.pascl_scanner import PASCLScanner
from pme.script.ast_nodes import (
    ASTNode, ProgramNode, BlockNode, ConstDefNode, LocalVarDeclNode,
    AssignNode, ArrayAssignNode, SetAssignNode, MultiAssignNode, IfNode, WhileNode,
    ForNode, LoopNode, RepeatNode, CaseNode, SubDefNode, ReturnNode,
    BreakNode, ContinueNode, TimedNode, LockedNode, IncludeNode,
    ExprStmtNode, ConstantNode, VarNode, WidgetRefNode, ArrayAccessNode,
    BinaryOpNode, UnaryOpNode, FuncCallNode, MethodCallNode, SetLiteralNode
)


class ParseError(Exception):
    """Ngoại lệ khi xảy ra lỗi cú pháp trong quá trình phân tích."""
    def __init__(self, message: str, token: Optional[Token] = None):
        self.token = token
        if token:
            super().__init__(f"Syntax Error at line {token.line}, col {token.col}: {message} (got {token.value!r})")
        else:
            super().__init__(f"Syntax Error: {message}")


class PASCLParser:
    """
    Trình phân tích cú pháp đệ quy xuống (Recursive Descent Parser) cho ngôn ngữ PASCL.
    """
    def __init__(self, tokens: List[Token], base_path: str = ""):
        self.tokens = tokens
        self.cursor = 0
        self.base_path = base_path
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.included_files: set[str] = set()

    @classmethod
    def from_source(cls, source: str, base_path: str = "") -> "PASCLParser":
        """Khởi tạo Parser trực tiếp từ mã nguồn PASCL."""
        scanner = PASCLScanner(source)
        tokens = scanner.tokenize()
        return cls(tokens, base_path=base_path)

    # =========================================================================
    # CÁC HÀM TIỆN ÍCH DUYỆT TOKEN
    # =========================================================================

    def _current(self) -> Token:
        if self.cursor < len(self.tokens):
            return self.tokens[self.cursor]
        return self.tokens[-1]  # EOF

    def _peek(self, offset: int = 1) -> Token:
        idx = self.cursor + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]

    def _is_at_end(self) -> bool:
        return self._current().type == TokenType.EOF

    def _match(self, *types: TokenType) -> bool:
        if self._current().type in types:
            self._advance()
            return True
        return False

    def _check(self, *types: TokenType) -> bool:
        return self._current().type in types

    def _advance(self) -> Token:
        tok = self._current()
        if not self._is_at_end():
            self.cursor += 1
        return tok

    def _consume(self, expected_type: TokenType, error_msg: str) -> Token:
        if self._check(expected_type):
            return self._advance()
        tok = self._current()
        err = f"Line {tok.line}, col {tok.col}: {error_msg}, found '{tok.value}'"
        self.errors.append(err)
        raise ParseError(error_msg, tok)

    def _skip_semicolons(self):
        while self._match(TokenType.SEMICOLON):
            pass

    # =========================================================================
    # PHÂN TÍCH TOÀN BỘ CHƯƠNG TRÌNH (PROGRAM)
    # =========================================================================

    def parse(self) -> ProgramNode:
        """Phân tích cú pháp toàn bộ kịch bản và trả về ProgramNode."""
        statements: List[ASTNode] = []
        self._skip_semicolons()

        while not self._is_at_end():
            try:
                stmt = self._parse_top_level()
                if stmt is not None:
                    if isinstance(stmt, list):
                        statements.extend(stmt)
                    else:
                        statements.append(stmt)
            except ParseError as e:
                self.errors.append(str(e))
                self._synchronize()

            self._skip_semicolons()

        return ProgramNode(statements=statements, line=1, col=1)

    def _synchronize(self):
        """Khôi phục sau lỗi cú pháp, bỏ qua token cho đến dấu ';' hoặc đầu câu lệnh mới."""
        self._advance()
        while not self._is_at_end():
            if self.tokens[self.cursor - 1].type == TokenType.SEMICOLON:
                return
            if self._check(TokenType.BEGIN, TokenType.SUB, TokenType.IF,
                           TokenType.WHILE, TokenType.FOR, TokenType.LOOP,
                           TokenType.REPEAT, TokenType.RETURN, TokenType.LOCAL,
                           TokenType.CONST, TokenType.INCLUDE, TokenType.LOCKED,
                           TokenType.TIMED):
                return
            self._advance()

    def _parse_top_level(self) -> Any:
        """Phân tích các câu lệnh cấp cao nhất (sub, include, hoặc câu lệnh thông thường)."""
        if self._check(TokenType.SUB):
            return self._parse_sub_def()
        if self._check(TokenType.INCLUDE):
            return self._parse_include()
        return self._parse_statement()

    # =========================================================================
    # PHÂN TÍCH SUBROUTINE & INCLUDE
    # =========================================================================

    def _parse_sub_def(self) -> SubDefNode:
        """sub name(p1, p2) begin ... end"""
        tok_sub = self._consume(TokenType.SUB, "'sub' expected")
        name_tok = self._consume(TokenType.IDENTIFIER, "Subroutine name identifier expected")
        name = str(name_tok.value)

        self._consume(TokenType.LPAREN, "'(' expected after subroutine name")
        params: List[str] = []
        if not self._check(TokenType.RPAREN):
            while True:
                p_tok = self._consume(TokenType.IDENTIFIER, "Parameter identifier expected")
                params.append(str(p_tok.value))
                if self._match(TokenType.COMMA):
                    continue
                break
        self._consume(TokenType.RPAREN, "')' expected after parameter list")

        body = self._parse_statement()
        self._skip_semicolons()
        return SubDefNode(name=name, params=params, body=body, line=tok_sub.line, col=tok_sub.col)

    def _parse_include(self) -> Any:
        """include "path/file.inc";"""
        tok = self._consume(TokenType.INCLUDE, "'include' expected")
        path_tok = self._consume(TokenType.STRING, "Include file path string expected")
        inc_path = str(path_tok.value)
        self._match(TokenType.SEMICOLON)

        # Xử lý nạp nội dung include nếu có đường dẫn hợp lệ
        resolved = self._resolve_include_path(inc_path)
        if resolved and resolved not in self.included_files and os.path.isfile(resolved):
            self.included_files.add(resolved)
            try:
                with open(resolved, "r", encoding="utf-8", errors="ignore") as f:
                    inc_source = f.read()
                sub_parser = PASCLParser.from_source(inc_source, base_path=os.path.dirname(resolved))
                sub_parser.included_files = self.included_files
                sub_prog = sub_parser.parse()
                self.errors.extend(sub_parser.errors)
                self.warnings.extend(sub_parser.warnings)
                return sub_prog.statements
            except Exception as ex:
                self.warnings.append(f"Unable to read include file '{inc_path}': {ex}")

        return IncludeNode(path=inc_path, line=tok.line, col=tok.col)

    def _resolve_include_path(self, inc_path: str) -> Optional[str]:
        """Tìm đường dẫn thực tế của tệp include."""
        candidates = []
        if self.base_path:
            candidates.append(os.path.join(self.base_path, inc_path))
        # PyPAKMA_2 root / lib
        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        candidates.append(os.path.join(here, inc_path))
        candidates.append(os.path.join(here, "lib", os.path.basename(inc_path)))
        # PAKMA root / JPAKMA / lib
        pakma_root = os.path.dirname(here)
        candidates.append(os.path.join(pakma_root, inc_path))
        candidates.append(os.path.join(pakma_root, "lib", os.path.basename(inc_path)))
        candidates.append(os.path.join(pakma_root, "JPAKMA", inc_path))
        candidates.append(os.path.join(pakma_root, "JPAKMA", "lib", os.path.basename(inc_path)))

        for c in candidates:
            if os.path.isfile(c):
                return c
        return None

    # =========================================================================
    # PHÂN TÍCH CÁC CÂU LỆNH (STATEMENTS)
    # =========================================================================

    def _parse_statement(self) -> ASTNode:
        tok = self._current()

        # 1. Khối begin ... end
        if self._match(TokenType.BEGIN):
            return self._parse_block(tok.line, tok.col)

        # 2. Định nghĩa hằng số const N := 16;
        if self._match(TokenType.CONST):
            return self._parse_const_decl(tok.line, tok.col)

        # 3. Khai báo biến cục bộ local a, b := 10;
        if self._match(TokenType.LOCAL):
            return self._parse_local_decl(tok.line, tok.col)

        # 4. locked statement
        if self._match(TokenType.LOCKED):
            body = self._parse_statement()
            return LockedNode(body=body, line=tok.line, col=tok.col)

        # 5. timed [ (delay) ] statement
        if self._match(TokenType.TIMED):
            delay_expr = None
            if self._match(TokenType.LPAREN):
                delay_expr = self._parse_expression()
                self._consume(TokenType.RPAREN, "')' expected after timed delay")
            body = self._parse_statement()
            return TimedNode(body=body, delay_expr=delay_expr, line=tok.line, col=tok.col)

        # 6. if condition then statement [else statement]
        if self._match(TokenType.IF):
            return self._parse_if(tok.line, tok.col)

        # 7. while condition do statement
        if self._match(TokenType.WHILE):
            return self._parse_while(tok.line, tok.col)

        # 8. for var := start to/downto end do statement
        if self._match(TokenType.FOR):
            return self._parse_for(tok.line, tok.col)

        # 9. loop statement
        if self._match(TokenType.LOOP):
            return self._parse_loop(tok.line, tok.col)

        # 10. repeat statements until condition;
        if self._match(TokenType.REPEAT):
            return self._parse_repeat(tok.line, tok.col)

        # 11. case expr of ... end
        if self._match(TokenType.CASE):
            return self._parse_case(tok.line, tok.col)

        # 12. break / continue / return
        if self._match(TokenType.BREAK):
            self._skip_semicolons()
            return BreakNode(line=tok.line, col=tok.col)

        if self._match(TokenType.CONTINUE):
            self._skip_semicolons()
            return ContinueNode(line=tok.line, col=tok.col)

        if self._match(TokenType.RETURN):
            expr = None
            if not self._check(TokenType.SEMICOLON, TokenType.END, TokenType.EOF):
                expr = self._parse_expression()
            self._skip_semicolons()
            return ReturnNode(expr=expr, line=tok.line, col=tok.col)

        # 13. Câu lệnh gán hoặc biểu thức (Assign hoặc ExprStmt)
        return self._parse_assign_or_expr()

    def _parse_block(self, line: int, col: int) -> BlockNode:
        """begin stmt1; stmt2; ... end"""
        statements: List[ASTNode] = []
        self._skip_semicolons()

        while not self._check(TokenType.END, TokenType.EOF):
            stmt = self._parse_statement()
            if stmt is not None:
                statements.append(stmt)
            self._skip_semicolons()

        self._consume(TokenType.END, "'end' expected to close begin block")
        return BlockNode(statements=statements, line=line, col=col)

    def _parse_const_decl(self, line: int, col: int) -> ASTNode:
        """const N := 16, PI := 3.14159;"""
        defs = []
        while True:
            name_tok = self._consume(TokenType.IDENTIFIER, "Identifier expected in const declaration")
            name = str(name_tok.value)
            self._consume(TokenType.ASSIGN, "':=' expected in const definition")
            expr = self._parse_expression()
            defs.append(ConstDefNode(name=name, expr=expr, line=name_tok.line, col=name_tok.col))
            if self._match(TokenType.COMMA):
                continue
            break
        self._skip_semicolons()
        return defs[0] if len(defs) == 1 else BlockNode(statements=defs, line=line, col=col)

    def _parse_local_decl(self, line: int, col: int) -> LocalVarDeclNode:
        """local a := 1, b, c := sin(x);"""
        decls = []
        while True:
            name_tok = self._consume(TokenType.IDENTIFIER, "Identifier expected in local declaration")
            name = str(name_tok.value)
            init_expr = None
            if self._match(TokenType.ASSIGN):
                init_expr = self._parse_expression()
            decls.append((name, init_expr))
            if self._match(TokenType.COMMA):
                continue
            break
        self._skip_semicolons()
        return LocalVarDeclNode(declarations=decls, line=line, col=col)

    def _parse_if(self, line: int, col: int) -> IfNode:
        """if cond then stmt [else stmt]"""
        cond = self._parse_expression()
        self._consume(TokenType.THEN, "'then' expected after if condition")
        then_branch = self._parse_statement()
        self._skip_semicolons()
        else_branch = None

        # Kiểm tra xem có nhánh else hay không
        if self._match(TokenType.ELSE):
            else_branch = self._parse_statement()

        return IfNode(condition=cond, then_branch=then_branch, else_branch=else_branch, line=line, col=col)

    def _parse_while(self, line: int, col: int) -> WhileNode:
        """while cond do statement"""
        cond = self._parse_expression()
        self._consume(TokenType.DO, "'do' expected after while condition")
        body = self._parse_statement()
        return WhileNode(condition=cond, body=body, line=line, col=col)

    def _parse_for(self, line: int, col: int) -> ForNode:
        """for i := start to/downto end do statement"""
        var_tok = self._consume(TokenType.IDENTIFIER, "Variable name expected in for loop")
        var_name = str(var_tok.value)
        self._consume(TokenType.ASSIGN, "':=' expected in for loop initialization")
        start_expr = self._parse_expression()

        is_downto = False
        if self._match(TokenType.TO):
            is_downto = False
        elif self._match(TokenType.DOWNTO):
            is_downto = True
        else:
            tok = self._current()
            raise ParseError(f"'to' or 'downto' expected in for loop, found '{tok.value}'", tok)

        end_expr = self._parse_expression()
        self._consume(TokenType.DO, "'do' expected after for range")
        body = self._parse_statement()
        return ForNode(var_name=var_name, start_expr=start_expr, end_expr=end_expr,
                       is_downto=is_downto, body=body, line=line, col=col)

    def _parse_loop(self, line: int, col: int) -> LoopNode:
        """loop statement"""
        body = self._parse_statement()
        return LoopNode(body=body, line=line, col=col)

    def _parse_repeat(self, line: int, col: int) -> RepeatNode:
        """repeat stmts until cond;"""
        statements: List[ASTNode] = []
        self._skip_semicolons()
        while not self._check(TokenType.UNTIL, TokenType.EOF):
            stmt = self._parse_statement()
            if stmt is not None:
                statements.append(stmt)
            self._skip_semicolons()

        self._consume(TokenType.UNTIL, "'until' expected to close repeat block")
        cond = self._parse_expression()
        self._skip_semicolons()
        return RepeatNode(statements=statements, condition=cond, line=line, col=col)

    def _parse_case(self, line: int, col: int) -> CaseNode:
        """case expr of val1: stmt1; val2: stmt2; [else stmt;] end;"""
        expr = self._parse_expression()
        self._consume(TokenType.OF, "'of' expected after case expression")

        cases: List[tuple[ASTNode, ASTNode]] = []
        else_branch = None

        self._skip_semicolons()
        while not self._check(TokenType.END, TokenType.ELSE, TokenType.EOF):
            val = self._parse_expression()
            self._consume(TokenType.COLON, "':' expected after case value")
            stmt = self._parse_statement()
            cases.append((val, stmt))
            self._skip_semicolons()

        if self._match(TokenType.ELSE):
            else_branch = self._parse_statement()
            self._skip_semicolons()

        self._consume(TokenType.END, "'end' expected to close case block")
        self._skip_semicolons()
        return CaseNode(expr=expr, cases=cases, else_branch=else_branch, line=line, col=col)

    def _parse_assign_or_expr(self) -> ASTNode:
        """
        Phân tích lệnh gán (x := expr, a[i] := expr, target += expr...)
        hoặc câu lệnh biểu thức thông thường (gọi phương thức/hàm).
        """
        line = self._current().line
        col = self._current().col
        target = self._parse_expression()

        # Kiểm tra toán tử gán
        assign_tokens = {
            TokenType.ASSIGN: ":=",
            TokenType.ADD_ASSIGN: "+=",
            TokenType.SUB_ASSIGN: "-=",
            TokenType.MUL_ASSIGN: "*=",
            TokenType.DIV_ASSIGN: "/="
        }

        curr_type = self._current().type
        if curr_type in assign_tokens:
            op_str = assign_tokens[curr_type]
            self._advance()
            val_expr = self._parse_expression()
            self._skip_semicolons()

            # Phân loại gán mảng hay gán biến
            if isinstance(target, ArrayAccessNode):
                # Target dạng a[i] hoặc a[i][j]
                arr_name = target.target.name if isinstance(target.target, VarNode) else str(target.target)
                return ArrayAssignNode(target=arr_name, indices=target.indices, expr=val_expr, op=op_str, line=line, col=col)
            elif isinstance(target, VarNode):
                if isinstance(val_expr, SetLiteralNode):
                    return SetAssignNode(target=target.name, items=val_expr.items, line=line, col=col)
                return AssignNode(target=target.name, expr=val_expr, op=op_str, line=line, col=col)
            elif isinstance(target, SetLiteralNode):
                # { a, b } := expr - gán phân rã (AssignFunctionNode.java khi vế
                # trái là ArrayScriptNode). Các toán tử +=, -=... không hỗ trợ.
                if op_str != ":=":
                    raise ParseError(f"operator '{op_str}' cannot be applied to a set of targets")
                return MultiAssignNode(targets=target.items, expr=val_expr, line=line, col=col)
            else:
                return AssignNode(target=target, expr=val_expr, op=op_str, line=line, col=col)

        self._skip_semicolons()
        return ExprStmtNode(expr=target, line=line, col=col)

    # =========================================================================
    # PHÂN TÍCH BIỂU THỨC (EXPRESSIONS) - THANG ĐỘ ƯU TIÊN TOÁN TỬ
    # =========================================================================

    def _parse_expression(self) -> ASTNode:
        """Level 0: Logic OR"""
        left = self._parse_and()
        while self._match(TokenType.OR):
            op = "or"
            right = self._parse_and()
            left = BinaryOpNode(op=op, left=left, right=right, line=left.line, col=left.col)
        return left

    def _parse_and(self) -> ASTNode:
        """Level 1: Logic AND, XOR"""
        left = self._parse_comparison()
        while self._check(TokenType.AND, TokenType.XOR):
            op = "and" if self._match(TokenType.AND) else "xor"
            if op == "xor":
                self._advance()
            right = self._parse_comparison()
            left = BinaryOpNode(op=op, left=left, right=right, line=left.line, col=left.col)
        return left

    def _parse_comparison(self) -> ASTNode:
        """Level 2: Comparison (=, <>, !=, <, <=, >, >=)"""
        left = self._parse_bitwise()
        comp_tokens = {
            TokenType.EQ: "=",
            TokenType.NE: "<>",
            TokenType.LT: "<",
            TokenType.LE: "<=",
            TokenType.GT: ">",
            TokenType.GE: ">="
        }
        while self._current().type in comp_tokens:
            op = comp_tokens[self._current().type]
            self._advance()
            right = self._parse_bitwise()
            left = BinaryOpNode(op=op, left=left, right=right, line=left.line, col=left.col)
        return left

    def _parse_bitwise(self) -> ASTNode:
        """Level 3: Bitwise OR, XOR (&, |, ^, shl, shr)"""
        left = self._parse_add_sub()
        bit_tokens = {
            TokenType.BIN_OR: "|",
            TokenType.BIN_XOR: "^",
            TokenType.BIN_AND: "&",
            TokenType.SHL: "shl",
            TokenType.SHR: "shr"
        }
        while self._current().type in bit_tokens:
            op = bit_tokens[self._current().type]
            self._advance()
            right = self._parse_add_sub()
            left = BinaryOpNode(op=op, left=left, right=right, line=left.line, col=left.col)
        return left

    def _parse_add_sub(self) -> ASTNode:
        """Level 4: Add / Subtract (+, -)"""
        left = self._parse_mul_div()
        while self._check(TokenType.PLUS, TokenType.MINUS):
            if self._match(TokenType.PLUS):
                op = "+"
            else:
                self._match(TokenType.MINUS)
                op = "-"
            right = self._parse_mul_div()
            left = BinaryOpNode(op=op, left=left, right=right, line=left.line, col=left.col)
        return left

    def _parse_mul_div(self) -> ASTNode:
        """Level 5: Multiply / Divide (*, /, div, mod, %)"""
        left = self._parse_unary()
        mul_tokens = {
            TokenType.MUL: "*",
            TokenType.DIV_FLOAT: "/",
            TokenType.DIV: "div",
            TokenType.MOD: "mod"
        }
        while self._current().type in mul_tokens:
            op = mul_tokens[self._current().type]
            self._advance()
            right = self._parse_unary()
            left = BinaryOpNode(op=op, left=left, right=right, line=left.line, col=left.col)
        return left

    def _parse_unary(self) -> ASTNode:
        """Level 6: Unary (+, -, not, ~, ')"""
        tok = self._current()
        if self._match(TokenType.MINUS):
            operand = self._parse_unary()
            return UnaryOpNode(op="-", operand=operand, line=tok.line, col=tok.col)
        if self._match(TokenType.PLUS):
            operand = self._parse_unary()
            return UnaryOpNode(op="+", operand=operand, line=tok.line, col=tok.col)
        if self._match(TokenType.NOT):
            operand = self._parse_unary()
            return UnaryOpNode(op="not", operand=operand, line=tok.line, col=tok.col)
        if self._match(TokenType.BIN_NOT):
            operand = self._parse_unary()
            return UnaryOpNode(op="~", operand=operand, line=tok.line, col=tok.col)
        if self._match(TokenType.TICK):
            operand = self._parse_unary()
            return UnaryOpNode(op="'", operand=operand, line=tok.line, col=tok.col)

        return self._parse_power()

    def _parse_power(self) -> ASTNode:
        """Level 7: Power (^, **)"""
        left = self._parse_postfix()
        if self._match(TokenType.POW):
            right = self._parse_unary()  # Right associative
            return BinaryOpNode(op="^", left=left, right=right, line=left.line, col=left.col)
        return left

    def _parse_postfix(self) -> ASTNode:
        """
        Level 8: Postfix operators:
          - Array indexing: a[i] hoặc đa chiều a[i][j]
          - Method call / property: obj.method(arg1, arg2) hoặc obj.prop
        """
        expr = self._parse_primary()

        while True:
            # 1. Truy xuất phần tử mảng: [index]
            if self._match(TokenType.LBRACKET):
                idx = self._parse_expression()
                self._consume(TokenType.RBRACKET, "']' expected after array index")
                if isinstance(expr, ArrayAccessNode):
                    expr.indices.append(idx)
                else:
                    expr = ArrayAccessNode(target=expr, indices=[idx], line=expr.line, col=expr.col)
                continue

            # 2. Gọi phương thức: .method(args)
            if self._match(TokenType.DOT):
                method_tok = self._consume(TokenType.IDENTIFIER, "Method identifier expected after '.'")
                m_name = str(method_tok.value)
                args = []
                if self._match(TokenType.LPAREN):
                    if not self._check(TokenType.RPAREN):
                        while True:
                            if self._check(TokenType.COMMA):
                                args.append(ConstantNode(None, line=expr.line, col=expr.col))
                            else:
                                args.append(self._parse_expression())
                            if self._match(TokenType.COMMA):
                                continue
                            break
                    self._consume(TokenType.RPAREN, "')' expected after method arguments")
                expr = MethodCallNode(target=expr, method_name=m_name, args=args, line=expr.line, col=expr.col)
                continue

            break

        return expr

    def _parse_primary(self) -> ASTNode:
        """Level 9: Primary expressions (Hằng số, Biến, Widget, Gọi hàm, Tập hợp, Ngoặc đơn)"""
        tok = self._current()

        # Số học
        if self._match(TokenType.NUMBER):
            return ConstantNode(value=tok.value, line=tok.line, col=tok.col)

        # Chuỗi ký tự
        if self._match(TokenType.STRING):
            return ConstantNode(value=tok.value, line=tok.line, col=tok.col)

        # Tham chiếu đối tượng Widget: <WidgetName>
        if self._match(TokenType.WIDGET_REF):
            return WidgetRefNode(name=str(tok.value), line=tok.line, col=tok.col)

        # Ký hiệu tập hợp toàn bộ widget: < * >
        if self._check(TokenType.LT) and self._peek(1).type == TokenType.MUL:
            self._advance()  # Bỏ '<'
            self._advance()  # Bỏ '*'
            if self._match(TokenType.GT):
                return FuncCallNode(name="allWidgets", args=[], line=tok.line, col=tok.col)

        # Khối ngoặc đơn (expr)
        if self._match(TokenType.LPAREN):
            expr = self._parse_expression()
            self._consume(TokenType.RPAREN, "')' expected to close expression")
            return expr

        # Tập hợp hoặc mảng hằng { item1, item2, ... }
        if self._match(TokenType.LBRACE):
            items: List[ASTNode] = []
            if not self._check(TokenType.RBRACE):
                while True:
                    items.append(self._parse_expression())
                    if self._match(TokenType.COMMA):
                        continue
                    break
            self._consume(TokenType.RBRACE, "'}' expected after set literal")
            return SetLiteralNode(items=items, line=tok.line, col=tok.col)

        # Tên định danh (Biến số hoặc Gọi hàm độc lập)
        if self._match(TokenType.IDENTIFIER):
            name = str(tok.value)
            if self._match(TokenType.LPAREN):
                args: List[ASTNode] = []
                if not self._check(TokenType.RPAREN):
                    while True:
                        if self._check(TokenType.COMMA):
                            args.append(ConstantNode(None, line=tok.line, col=tok.col))
                        else:
                            args.append(self._parse_expression())
                        if self._match(TokenType.COMMA):
                            continue
                        break
                self._consume(TokenType.RPAREN, f"')' expected after function call '{name}' arguments")
                return FuncCallNode(name=name, args=args, line=tok.line, col=tok.col)
            return VarNode(name=name, line=tok.line, col=tok.col)

        # Lỗi: Không thể phân tích biểu thức
        raise ParseError(f"Unexpected token in expression: '{tok.value}' ({tok.type.name})", tok)
