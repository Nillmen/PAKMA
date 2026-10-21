"""
Hỗ trợ tính toán và đánh giá biểu thức toán học an toàn cho mô phỏng vật lý và đồ thị.
Hỗ trợ các hàm chuẩn: sin, cos, tan, exp, sqrt, abs, log, min, max, pi, e.
"""
import math
from typing import Dict, Any, Optional, Tuple

# Danh mục hàm toán học an toàn được phép sử dụng trong biểu thức
SAFE_MATH_FUNCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "atan2": math.atan2,
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "sqrt": math.sqrt,
    "exp": math.exp,
    "log": math.log,
    "log10": math.log10,
    "abs": abs,
    "min": min,
    "max": max,
    "pow": pow,
    "pi": math.pi,
    "e": math.e,
    "format": lambda val, fmt="": (fmt % val if "%" in fmt else f"{val:{fmt}}") if fmt else str(val),
    "str": str,
    "round": round,
    "int": int,
    "float": float,
}


def eval_math_term(expr: str, context: Optional[Dict[str, Any]] = None) -> Any:
    """
    Đánh giá an toàn biểu thức toán học hoặc định dạng chuỗi với các biến số trong context.
    Hỗ trợ tính số học: eval_math_term("100 + 50*sin(t)", {"t": 1.57}) -> 150.0
    Hỗ trợ chuỗi & màu sắc: eval_math_term("'#ff0000'") -> '#ff0000'
    """
    if not expr or not isinstance(expr, str):
        return None

    clean_expr = expr.strip()
    if not clean_expr:
        return None

    # Tạo namespace an toàn
    safe_scope = dict(SAFE_MATH_FUNCTIONS)
    if context:
        safe_scope.update(context)

    try:
        # Sử dụng eval an toàn với __builtins__ bị vô hiệu hóa
        result = eval(clean_expr, {"__builtins__": None}, safe_scope)
        if isinstance(result, (int, float)):
            return float(result)
        if isinstance(result, (str, bool)):
            return result
        return None
    except Exception:
        # Xử lý các mã màu hex hoặc tên màu không có dấu nháy đơn
        if clean_expr.startswith("#"):
            return clean_expr
        return None


def format_number(value: Any, precision: int = 6) -> str:
    """
    Dinh dang so gon ghe cho o nhap lieu / nhan ket qua.

    - So nguyen -> khong co phan thap phan: 117.0 -> '117', -77.0 -> '-77'.
    - So thuc -> bo so 0 va dau '.' thua: 40.5 -> '40.5', 2.5 -> '2.5'.
    - Gia tri khong phai so (cong thuc, chuoi...) -> tra nguyen van str(value)
      de khong pha binh phap cua nguoi dung.

    Dung chung cho OrtSheet va cac sheet diem muc (Fusspunkt/Endpunkt/Spring)
    de giao dien hien so nhat quan (khong con lech '117' vs '117.0').
    """
    try:
        f = float(value)
    except (TypeError, ValueError):
        return str(value)
    s = f"{f:.{precision}f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-") else "0"


def eval_point_term(expr: str, context: Optional[Dict[str, Any]] = None) -> Optional[Tuple[float, float]]:
    """
    Đánh giá biểu thức điểm tọa độ dạng '(x, y)' hoặc 'x, y'.
    """
    if not expr or not isinstance(expr, str):
        return None

    clean = expr.strip().strip("()[]")
    parts = clean.split(",")
    if len(parts) == 2:
        x_val = eval_math_term(parts[0], context)
        y_val = eval_math_term(parts[1], context)
        if x_val is not None and y_val is not None:
            return (x_val, y_val)
    return None


def rewrite_object_reference(text: Any, old_name: str, new_name: str) -> Any:
    """Thay MOI tham chieu den doi tuong `old_name` thanh `new_name`.

    Dung khi doi ten mot vat tren Canvas (D-i) de lien ket cong thuc cua cac vat
    PHU THUOC khong bi treo. Chi doi HAI dang ma resolver `Widget._eval_bound_term`
    ho tro cho doi tuong:
      - `<old>`  (ngoac dai, khong phan biet hoa/thuong)          -> `<new>`
      - `old.`   (dang tran, theo sau ngay la dau `.` = thuoc tinh,
                  co word-boundary dau cuoi)                       -> `new.`
    KHONG doi ten bien tran thuong (khong co `.` theo sau) -> tranh pha ten
    ham so/bien PM trung ten. Tra ve chuoi moi; nguyen ven neu dau vao khong
    phai chuoi hoac khong co gi truyen duoc doi.
    """
    if not isinstance(text, str) or not text or not old_name or not new_name \
            or old_name == new_name:
        return text
    import re
    esc = re.escape(old_name)
    # 1. <old> -> <new> (ben trong ngoac thay bang new_name nguyen van).
    out = re.sub(rf"<\s*{esc}\s*>", "<" + new_name + ">", text, flags=re.IGNORECASE)
    # 2. bare old. -> new. (chi khi theo sau la '.', khong lien sau '\w' hoac '.').
    out = re.sub(rf"(?<![\w.]){esc}(?=\s*\.)", new_name, out)
    return out
