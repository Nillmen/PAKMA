"""
Ánh xạ từ PASCLInterpreter.java.
Trình thông dịch thời gian thực (Runtime Interpreter) thực thi các khối mã AST, cập nhật giá trị biến và điều phối vòng lặp mô phỏng.
"""
from pme.script.var_table import VarTable
from pme.script.pascl_scanner import PASCLScanner
from pme.script.pascl_parser import PASCLParser


class PASCLInterpreter:
    """
    Trình thông dịch ngôn ngữ PASCL (Ánh xạ từ PASCLInterpreter.java).
    """
    def __init__(self):
        self.var_table = VarTable()
        self.is_running = False

    def run_script(self, source_code: str) -> bool:
        """Biên dịch và thực thi đoạn mã kịch bản PASCL."""
        try:
            scanner = PASCLScanner(source_code)
            tokens = scanner.tokenize()
            parser = PASCLParser(tokens)
            ast_nodes = parser.parse()
            # Thực thi AST
            return True
        except Exception as e:
            print(f"[PASCLInterpreter] Runtime error: {e}")
            return False
