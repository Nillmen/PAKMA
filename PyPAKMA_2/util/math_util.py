"""
Hỗ trợ tính toán và đánh giá biểu thức toán học an toàn cho mô phỏng vật lý và đồ thị.
Hỗ trợ các hàm chuẩn: sin, cos, tan, exp, sqrt, abs, log, min, max, pi, e.
"""
import ast
import math
import re
from typing import Dict, Any, Iterable, Optional, Tuple

# Danh mục hàm toán học an toàn được phép sử dụng trong biểu thức
# Đồng bộ 100% với MATH_FUNCTIONS / MATH_CONSTANTS (dialog_constants.py) và PASCL built_in_math.
SAFE_MATH_FUNCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "arcsin": math.asin,
    "acos": math.acos,
    "arccos": math.acos,
    "atan": math.atan,
    "arctan": math.atan,
    "atan2": math.atan2,
    "arctan2": math.atan2,
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "sqrt": math.sqrt,
    "sqr": lambda x: x * x,
    "exp": math.exp,
    "log": math.log,
    "ln": math.log,
    "log10": math.log10,
    "abs": abs,
    "sgn": lambda x: (1.0 if x > 0 else (-1.0 if x < 0 else 0.0)),
    "floor": math.floor,
    "ceil": math.ceil,
    "rad": math.radians,
    "deg": math.degrees,
    "min": min,
    "max": max,
    "pow": pow,
    "pi": math.pi,
    "PI": math.pi,
    "Pi": math.pi,
    "e": math.e,
    "E": math.e,
    "format": lambda val, fmt="": (fmt % val if "%" in fmt else f"{val:{fmt}}") if fmt else str(val),
    "str": str,
    "round": round,
    "int": int,
    "float": float,
}

# --- Cache biên dịch biểu thức --------------------------------------------
# Mỗi khung hình có thể giải hàng nghìn term; compile() lặp lặp lại là chi phí
# lớn nhất trong eval_math_term. Cache mã byte theo đúng chuỗi biểu thức.
_COMPILE_CACHE: Dict[str, Any] = {}
_COMPILE_CACHE_MAX = 4096
_COMPILE_ERROR = object()

# Bảng tra cứu dùng lại giữa các lần gọi (không chứa biến người dùng) -> không
# phải copy toàn bộ SAFE_MATH_FUNCTIONS ở mỗi lần gọi.
_SAFE_LOCALS: Dict[str, Any] = dict(SAFE_MATH_FUNCTIONS)
_SAFE_GLOBALS: Dict[str, Any] = {"__builtins__": None, **SAFE_MATH_FUNCTIONS}


def _compile_term(expr: str):
    """Biên dịch (có cache theo chuỗi gốc, kể cả kết quả lỗi) biểu thức; trả None nếu cú pháp sai."""
    code = _COMPILE_CACHE.get(expr)
    if code is not None:
        return None if code is _COMPILE_ERROR else code
    compiled_expr = normalize_power_operator(expr) if "^" in expr else expr
    try:
        code = compile(compiled_expr, "<formula>", "eval")
    except (SyntaxError, ValueError, TypeError):
        if len(_COMPILE_CACHE) >= _COMPILE_CACHE_MAX:
            _COMPILE_CACHE.clear()
        _COMPILE_CACHE[expr] = _COMPILE_ERROR
        return None
    if len(_COMPILE_CACHE) >= _COMPILE_CACHE_MAX:
        _COMPILE_CACHE.clear()
    _COMPILE_CACHE[expr] = code
    return code


def clear_math_cache():
    """Xóa cache biên dịch (dùng khi nạp tài liệu mới hoặc trong kiểm thử)."""
    _COMPILE_CACHE.clear()


def normalize_power_operator(expr: str) -> str:
    """Chuyển toán tử lũy thừa '^' thành '**' ngoài chuỗi trích dẫn (tránh XOR bitwise của Python)."""
    if "^" not in expr:
        return expr
    out = []
    quote = None
    escaped = False
    for ch in expr:
        if escaped:
            out.append(ch)
            escaped = False
            continue
        if quote is not None:
            out.append(ch)
            if ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
            out.append(ch)
        elif ch == "^":
            out.append("**")
        else:
            out.append(ch)
    return "".join(out)


_INVALID_CONSECUTIVE_OPS_RE = re.compile(r"\+\+|-{2,}|//|[-+/][*]|[+*/][/]|[*][/+]")
_MATH_BUILTIN_NAMES = frozenset(SAFE_MATH_FUNCTIONS.keys()) | frozenset({
    "t", "dt", "t0", "t_start", "t_end", "True", "False",
})


def validate_math_expression(
    expr: str,
    known_vars: Optional[Iterable[str]] = None,
) -> Tuple[str, str, str]:
    """Kiểm tra cú pháp biểu thức toán học thuần Python (0 phụ thuộc Qt/GUI).

    Trả về ``(severity, code, detail)`` với ``severity`` thuộc ``{"ok", "warn", "block"}``:
      - ``block``: rỗng, thiếu/thừa ngoặc, toán tử liên tiếp sai, lỗi cú pháp AST.
      - ``warn`` : cú pháp đúng nhưng gọi hàm lạ hoặc dùng biến chưa có trong ``known_vars``.
      - ``ok``   : biểu thức hợp lệ hoàn toàn.
    """
    clean = (expr or "").strip()
    if not clean:
        return ("block", "empty_formula", "Expression cannot be empty.")

    open_p = clean.count("(")
    close_p = clean.count(")")
    if open_p > close_p:
        return ("block", "paren_mismatch", f"Missing {open_p - close_p} closing parenthesis ')'.")
    if close_p > open_p:
        return ("block", "paren_mismatch", f"Extra {close_p - open_p} closing parenthesis ')'.")

    if _INVALID_CONSECUTIVE_OPS_RE.search(clean):
        return ("block", "invalid_formula", "Invalid consecutive operators.")

    if re.search(r"<[A-Za-z_]\w*>\s*\.|(?:^|[+\-*/(,=])\s*<[A-Za-z_]\w*>", clean):
        return ("block", "invalid_formula", "Object references are not supported in this formula.")

    norm = normalize_power_operator(clean)
    try:
        tree = ast.parse(norm, mode="eval")
    except SyntaxError as exc:
        msg = exc.msg or "Invalid syntax"
        return ("block", "invalid_formula", f"Syntax error: {msg}")
    except Exception as exc:
        return ("block", "invalid_formula", f"Syntax error: {exc}")

    # Khong cho phep thuoc tinh/tham chieu vat the <obj>.prop trong bieu thuc tinh toan thuan
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            return ("block", "invalid_formula", "Object attribute references are not supported in this formula.")

    called = {
        n.func.id for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
    }
    names = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name)]
    known_low = (
        {str(v).strip().lower() for v in known_vars if str(v).strip()}
        if known_vars is not None
        else None
    )
    builtins_low = {b.lower() for b in _MATH_BUILTIN_NAMES}

    unknown_funcs = []
    unknown_vars = []
    for name in names:
        low = name.lower()
        if low in builtins_low:
            continue
        if name in called:
            if name not in unknown_funcs:
                unknown_funcs.append(name)
            continue
        if known_low is not None and low not in known_low:
            if name not in unknown_vars:
                unknown_vars.append(name)

    if unknown_funcs:
        return ("warn", "unknown_func", f"Unknown function(s): {', '.join(unknown_funcs)}")
    if unknown_vars:
        return ("warn", "unknown_var", f"Undefined variable(s): {', '.join(unknown_vars)}")
    return ("ok", "", "")


def eval_math_term(expr: str, context: Optional[Dict[str, Any]] = None) -> Any:
    """
    Đánh giá an toàn biểu thức toán học hoặc định dạng chuỗi với các biến số trong context.
    Hỗ trợ tính số học: eval_math_term("100 + 50*sin(t)", {"t": 1.57}) -> 150.0
    Hỗ trợ chuỗi & màu sắc: eval_math_term("'#ff0000'") -> '#ff0000'

    Hiệu năng: mã byte của biểu thức được CACHE theo chuỗi (không compile lại ở
    mỗi bước mô phỏng) và bảng hàm an toàn được dùng lại thay vì copy mỗi lần gọi.
    """
    if not expr or not isinstance(expr, str):
        return None

    clean_expr = expr.strip()
    if not clean_expr:
        return None

    # Đường nhanh cho tên biến đơn có sẵn trong context (tránh compile/eval hoàn toàn).
    if context and clean_expr in context:
        val = context[clean_expr]
        if isinstance(val, (int, float)):
            return float(val)
        if isinstance(val, str):
            return val
        return None

    code = _compile_term(clean_expr)
    if code is None:
        # Mã màu hex / tên màu không có dấu nháy đơn vẫn được giữ nguyên.
        return clean_expr if clean_expr.startswith("#") else None

    try:
        # Truyền _SAFE_GLOBALS làm globals và context làm locals (Python tra locals trước globals)
        # để không phải copy 39 hàm toán học ở mỗi lần gọi. Khi không có context dùng dict rỗng
        # cho locals để tránh walrus (:=) ghi vào _SAFE_GLOBALS.
        result = eval(code, _SAFE_GLOBALS, context if context else {})
        if isinstance(result, (int, float)):
            return float(result)
        if isinstance(result, str):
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
    return "0" if s in ("", "-", "-0") else s


# Giới hạn góc xiên (shear) để hệ số tan() hữu hạn, tránh suy biến gần 90°.
SHEAR_MAX_DEG = 80.0


def wrap_shear_deg(beta_deg: float) -> float:
    """Quy một góc xiên (ĐỘ) về giá trị tương đương trong (-90, 90] rồi kẹp
    |beta| <= SHEAR_MAX_DEG. Đây là MỘT định nghĩa duy nhất cho phép gói góc
    xiên, được DÙNG CHUNG ở cả hai tầng để số hiển thị và hình thực vẽ không
    bao giờ lệch nhau:
      - gui/widget/widget.py (Widget.set_shear_deg) -> quyết định HÌNH NGHIÊNG.
      - gui/dlg/ort_sheet.py  (AngleControls._normalize_shear_display) -> quyết
        định CON SỐ hiện lại trong ô khi rời textbox.
    tan() có chu kỳ 180° nên (beta + 90) % 180 - 90 đưa về (-90, 90]; ví dụ
    100° -> -80° (tan(100°) == tan(-80°)), 9999999999° -> -80° sau khi kẹp.
    """
    beta = (float(beta_deg) + 90.0) % 180.0 - 90.0
    return max(-SHEAR_MAX_DEG, min(SHEAR_MAX_DEG, beta))


def wrap_angle(value: float, in_degrees: bool) -> float:
    """Quy một góc về giá trị tương đương gọn nhất (khong lam doi hinh dang).

    - `in_degrees=True`  -> [0, 360).  - `in_degrees=False` -> [0, 2π).
    Dung cho moi o nhap GOC (xoay, phieu cuc, huong vector): sin/cos co chu ky
    nen goi 9999999999 cung quay den mot huong nhu 279; ham nay chi giup con so
    trong o khop voi dieu nguoi dung nhin thay tren canvas.
    """
    period = 360.0 if in_degrees else (2.0 * math.pi)
    return float(value) % period


def format_axis_label(value: float, step: float) -> str:
    """Nhãn số trên trục đồ thị / vạch chia đồng hồ.

    Chọn đủ chữ số thập phân cho bước `step` để hai nhãn kề nhau không ra
    cùng một chuỗi. Bản cũ làm tròn cứng 1 chữ số (``f"{v:.1f}"``) nên khi
    bước chia nhỏ (0.02, 0.05…) các nhãn trùng nhau — đúng góp ý "số bị
    trùng / chưa hợp lý so với đồ thị".
    """
    try:
        step_f = float(step)
        value_f = float(value)
    except (TypeError, ValueError):
        return str(value)
    if not math.isfinite(step_f) or step_f <= 0.0:
        return format_number(value_f, 2)

    decimals = 0
    while (decimals < 9
           and abs(round(step_f, decimals) - step_f) > 1e-9 * max(1.0, abs(step_f))):
        decimals += 1

    text = f"{value_f:.{decimals}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text if text not in ("", "-") else "0"


# --- Dinh dang so kieu Java DecimalFormat ---------------------------------
# JPAKMA TextAreaWidget.ATTR_NUMBER_FORMAT ("format") duoc ap bang
# `format( "<pattern>", <bieu thuc> )` -> java.text.DecimalFormat. Python khong
# co DecimalFormat, nen o day mo phong tap con dung trong TextFormatPane.java
# ("0.##", "0.###E0", "##0.#####E0", "00%", "0.00 s", "0.00 m/s") + mau
# nguoi dung tu go (ky tu 0 # . , E, hau to chu nghia nhu " s").
_PATTERN_DIGITS = "0#.,E"


def _split_decimal_pattern(pattern: str) -> Tuple[str, str, str]:
    """Tach mau thanh (tien to chu, phan so, hau to chu)."""
    start = 0
    while start < len(pattern) and pattern[start] not in _PATTERN_DIGITS:
        start += 1
    end = len(pattern) - 1
    while end >= start and pattern[end] not in _PATTERN_DIGITS:
        end -= 1
    return pattern[:start], pattern[start:end + 1], pattern[end + 1:]


def _format_fixed(number: float, min_int: int, min_frac: int, max_frac: int,
                  grouping: bool) -> str:
    """Dinh dang so thuc theo so chu so nguyen toi thieu / thap phan toi da."""
    negative = number < 0
    text = f"{abs(number):.{max_frac}f}"
    int_txt, _, frac_txt = text.partition(".")
    frac_txt = frac_txt.rstrip("0")
    if len(frac_txt) < min_frac:
        frac_txt += "0" * (min_frac - len(frac_txt))
    if min_int > 0:
        int_txt = int_txt.rjust(min_int, "0")
    elif int_txt == "0":
        # Mau chi co '#' o phan nguyen -> khong in so 0 dung truoc (Java: ".5")
        int_txt = ""
    if grouping:
        groups = []
        while len(int_txt) > 3:
            groups.insert(0, int_txt[-3:])
            int_txt = int_txt[:-3]
        groups.insert(0, int_txt)
        int_txt = ",".join(groups)
    out = int_txt + ("." + frac_txt if frac_txt else "")
    if negative and out.strip("0.,") != "":
        out = "-" + out
    return out


def format_decimal(value: Any, pattern: str) -> str:
    """Dinh dang so theo mau kieu DecimalFormat (Number format cua TextArea).

    - Mau rong / khong parse duoc -> `format_number()` (khong lam hong chuoi).
    - Ho tro hau to tien to chu ("0.00 m/s"), phan tram ("00%"), nhom nghin
      (dau "," o phan nguyen) va dang khoa hoc ("0.###E0").
    - Gia tri khong phai so -> giu nguyen `str(value)`.
    """
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    pattern = (pattern or "").strip()
    if not pattern or math.isnan(number) or math.isinf(number):
        return format_number(value)

    prefix, body, suffix = _split_decimal_pattern(pattern)
    if not body or ("0" not in body and "#" not in body):
        return format_number(value)
    if "%" in suffix:
        # DecimalFormat: '%' nhan 100 va giu '%' lam ky tu nghia (da nam o suffix)
        number *= 100.0

    mantissa_pat, _, exponent_pat = body.partition("E")
    int_pat, _, frac_pat = mantissa_pat.partition(".")
    min_int = int_pat.count("0")
    min_frac = frac_pat.count("0")
    max_frac = len(frac_pat)
    grouping = "," in int_pat

    if exponent_pat:
        exp_digits = max(1, exponent_pat.count("0"))
        if number == 0:
            exponent = 0
            mantissa = 0.0
        else:
            exponent = int(math.floor(math.log10(abs(number))))
            mantissa = number / (10.0 ** exponent)
            # Lam tron co the day mantissa len 10.0 -> tang so mu roi chia lai
            if abs(float(_format_fixed(mantissa, 1, 0, max_frac, False))) >= 10.0 and max_frac > 0:
                exponent += 1
                mantissa = number / (10.0 ** exponent)
        digits = _format_fixed(mantissa, min_int, min_frac, max_frac, grouping)
        sign = "-" if exponent < 0 else ""
        exp_txt = str(abs(exponent)).rjust(exp_digits, "0")
        return prefix + digits + "E" + sign + exp_txt + suffix

    return prefix + _format_fixed(number, min_int, min_frac, max_frac, grouping) + suffix


def color_channel(value: Any) -> Optional[int]:
    """
    Quy mot gia tri ve kenh mau 0..255 theo dung cach JPAKMA lam.

    JPAKMA (FarbDialogSheet.java:117-122, AnimWidgetBase.java:240-247) dung
    `Math.abs(v) % 256`: so am -> doi dau, so > 255 -> vong lap (300 -> 44).

    - So (int/float, ke ca inf/NaN) -> kenh tuong ung, `None` neu khong phai so huu han.
    - Chuoi -> chi chan khi la SO NGUYEN to (giong `Integer.parseInt` cua JPAKMA,
      khong phai `float()` cua Python): '128' -> 128, ' 12 ' -> 12, '-4' -> 4,
      con '12.5' / 'abc' / '#ff0000' -> None (FarbDialogSheet coi do la BIEU THUC).

    Dung chung cho 4 o Red/Green/Blue/Opacity trong Display tab (luc soan)
    va vong chay dong `apply_simulation_step` (luc mo phong).
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        if not math.isfinite(value):
            return None
        return abs(int(value)) % 256
    if not isinstance(value, str):
        return None
    try:
        return abs(int(value.strip())) % 256
    except (TypeError, ValueError):
        return None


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


_DEG_WRAP_RE = None


def _has_balanced_parens(expr: str) -> bool:
    depth = 0
    for ch in expr:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def wrap_deg_angle_term(expr: str) -> str:
    """Bọc biểu thức góc đơn vị Độ thành Radian cho engine mô phỏng (`({expr})*pi/180`)."""
    global _DEG_WRAP_RE
    if _DEG_WRAP_RE is None:
        import re
        _DEG_WRAP_RE = re.compile(r"^\((.+)\)\s*\*\s*pi\s*/\s*180(?:\.0*)?$")
    s = (expr or "").strip()
    if not s:
        return ""
    m = _DEG_WRAP_RE.match(s)
    if m and _has_balanced_parens(m.group(1)):
        return s
    return f"({s})*pi/180"


def unwrap_deg_angle_term(term: str) -> Tuple[str, bool]:
    """Tách lớp bọc `({expr})*pi/180` nếu có; trả `(expr_hien_thi, la_do)`."""
    global _DEG_WRAP_RE
    if _DEG_WRAP_RE is None:
        import re
        _DEG_WRAP_RE = re.compile(r"^\((.+)\)\s*\*\s*pi\s*/\s*180(?:\.0*)?$")
    s = (term or "").strip()
    m = _DEG_WRAP_RE.match(s)
    if m and _has_balanced_parens(m.group(1)):
        return m.group(1).strip(), True
    return s, False
