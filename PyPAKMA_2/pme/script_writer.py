"""
Ánh xạ 1:1 từ ScriptWriter.java.
Quản lý bộ nhớ đệm văn bản mã nguồn PASCL, thụt lề tự động (indentation)
và các mẫu phát sinh cú pháp câu lệnh chuẩn của JPAKMA.
"""
from typing import Optional


class ScriptWriter:
    """
    Trình phát sinh mã nguồn kịch bản PASCL có căn lề tự động (Ánh xạ từ ScriptWriter.java).
    """
    def __init__(self, indent_str: str = "    "):
        self.lines: list[str] = []
        self.indent_level: int = 0
        self.indent_str: str = indent_str

    def reset(self):
        """Xóa trắng nội dung kịch bản."""
        self.lines.clear()
        self.indent_level = 0

    def indent(self):
        """Tăng 1 cấp độ thụt lề."""
        self.indent_level += 1

    def outdent(self):
        """Giảm 1 cấp độ thụt lề."""
        if self.indent_level > 0:
            self.indent_level -= 1

    def add_line(self, line: str):
        """Thêm 1 dòng mã kèm thụt lề chuẩn."""
        if line is None:
            return
        prefix = self.indent_str * self.indent_level if line.strip() else ""
        self.lines.append(f"{prefix}{line}")

    def to_string(self) -> str:
        """Xuất toàn bộ mã nguồn thành chuỗi hoàn chỉnh."""
        return "\n".join(self.lines)

    def __str__(self) -> str:
        return self.to_string()

    # --- Cú pháp các câu lệnh chuẩn của PASCL ---

    def if_line(self, cond: str, cmd: str, alter_cmd: Optional[str] = None) -> str:
        """Tạo câu lệnh If một dòng."""
        if alter_cmd is not None and alter_cmd != "":
            return f"if ({cond}) then {cmd} else {alter_cmd}"
        return f"if ({cond}) then {cmd}"

    def assign_line(self, var_name: str, expr: str) -> str:
        """Tạo câu lệnh gán giá trị: var := expr;"""
        return f"{var_name} := {expr};"

    def command_line(self, cmd: str) -> str:
        """Tạo câu lệnh gọi hàm không tham số: cmd();"""
        return f"{cmd}();"

    def include_library(self, lib_path: str) -> str:
        """Tạo câu lệnh nạp thư viện: include "lib/jpakma.inc";"""
        return f'include "{lib_path}";'

    def on_event(self, event: str, expr: str) -> str:
        """Tạo trình lắng nghe sự kiện: onEvent( "exit", tidyupAnimation() );"""
        return f'onEvent( "{event}", {expr} );'

    def sub_routine(self, name: str) -> str:
        """Khai báo tiêu đề thủ tục: sub name()"""
        return f"sub {name}()"

    def start_loop_block(self, timed: bool = True) -> str:
        """Bắt đầu khối vòng lặp: loop timed begin hoặc loop begin"""
        return "loop timed begin" if timed else "loop begin"

    def end_loop_block(self) -> str:
        """Kết thúc khối vòng lặp: end"""
        return "end"

    def start_while_block(self, cond: str) -> str:
        """Bắt đầu khối while: while (cond) do timed"""
        return f"while ({cond}) do timed"

    def end_while_block(self) -> str:
        return "end"

    def start_if_block(self, cond: str) -> str:
        """Bắt đầu khối if: if (cond) then begin"""
        return f"if ({cond}) then begin"

    def end_if_block(self) -> str:
        return "end"

    def start_block(self) -> str:
        return "begin"

    def end_block(self) -> str:
        return "end"

    def start_timed_block(self) -> str:
        return "timed begin"

    # --- Các hàm in có quản lý thụt lề tự động ---

    def print_while(self):
        self.add_line(self.start_loop_block(True))
        self.indent()

    def print_end_while(self):
        self.outdent()
        self.add_line(self.end_loop_block())

    def print_if(self, cond_str: str):
        self.add_line(self.start_if_block(cond_str))
        self.indent()

    def print_end_if(self):
        self.outdent()
        self.add_line(self.end_if_block())

    def print_begin_block(self):
        self.add_line(self.start_block())
        self.indent()

    def print_end_block(self):
        self.outdent()
        self.add_line(self.end_block())

    def print_subroutine(self, name: str):
        self.add_line("")
        self.add_line(self.sub_routine(name))
