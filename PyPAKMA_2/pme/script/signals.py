"""
Tín hiệu điều khiển luồng (Control Flow Signals & Exceptions) cho Máy ảo PASCL.
Tương ứng với ExecutionStoppedException.java và PASCLRuntimeException.java trong JPAKMA.
"""


class ReturnSignal(Exception):
    """Tín hiệu trả về từ lời gọi hàm/thủ tục (sub)."""
    def __init__(self, value=None):
        super().__init__()
        self.value = value


class BreakSignal(Exception):
    """Tín hiệu ngắt vòng lặp (break)."""
    pass


class ContinueSignal(Exception):
    """Tín hiệu chuyển tiếp bước lặp (continue)."""
    pass


class ScriptExecutionError(Exception):
    """Ngoại lệ xảy ra trong quá trình thực thi kịch bản PASCL."""
    def __init__(self, message: str, line: int = -1, col: int = -1):
        super().__init__(f"Runtime error at line {line}:{col}: {message}" if line > 0 else f"Runtime error: {message}")
        self.message = message
        self.line = line
        self.col = col
