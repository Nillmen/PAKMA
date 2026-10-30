"""
Chuyển công thức do người dùng gõ sang dạng HIỂN THỊ có ký hiệu toán học chuẩn.

Văn bản gốc trong ô nhập vẫn giữ nguyên (để kiểm tra cú pháp và lưu vào .pap);
lớp phủ của ô chỉ vẽ lại bằng HTML cho dễ đọc:

    sqrt(x*2)  ->  √(x·2)   (có gạch trên)
    x**2 / x^2 ->  x²
    pi         ->  π
    a*b        ->  a·b
    a <= b     ->  a ≤ b

Không đụng tới chuỗi ký tự trong dấu nháy đơn ('#ff0000').
"""
import html
import re

# Lũy thừa: `**` hoặc `^` + nguyên tử (số/tên) hoặc nhóm ngoặc tròn.
_SUPERSCRIPT_ATOM = re.compile(
    r"(?:\*\*|\^)\s*(\([^()]*(?:\([^()]*\)[^()]*)*\)|[A-Za-z0-9_.]+)"
)
# Căn bậc hai: sqrt( ... ) - chỉ khớp một cấp ngoặc lồng nhau.
_SQRT_CALL = re.compile(r"\bsqrt\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)")
_SQRT_BARE = re.compile(r"\bsqrt\b")
_PI_WORD = re.compile(r"(?<![A-Za-z0-9_])pi(?![A-Za-z0-9_])")

_FONT_STACK = "'Cambria Math','Segoe UI Symbol','Segoe UI',serif"
# Phông dự phòng CHỈ cho các ký hiệu toán (√ π ≤ · ...) khi lớp phủ kế thừa
# phông của ô nhập: giữ nguyên phông/size của QLineEdit để công thức không
# "tự đổi phông" khi rời ô.
_MATH_FALLBACK = "'Segoe UI Symbol','Cambria Math','Segoe UI',serif"


def _prettify(escaped: str) -> str:
    """Biến đổi trên chuỗi ĐÃ escape HTML (đảm bảo an toàn khi đưa vào QLabel)."""
    out = _SQRT_CALL.sub(
        lambda m: "√<span style=\"text-decoration:overline\">(" + _prettify(m.group(1)) + ")</span>",
        escaped,
    )
    out = _SQRT_BARE.sub("√", out)
    out = _PI_WORD.sub("π", out)
    out = _SUPERSCRIPT_ATOM.sub(lambda m: "<sup>" + m.group(1) + "</sup>", out)
    # So sánh: sau khi escape thì '<=' đã thành '&lt;='
    out = (out.replace("&lt;=", "≤")
              .replace("&gt;=", "≥")
              .replace("!=", "≠"))
    out = out.replace("*", "·")
    return out


def to_pretty_html(text: str, font_family: str = None, font_size=None,
                   size_unit: str = "pt") -> str:
    """Trả về HTML (dùng cho QLabel) của công thức với ký hiệu toán học.

    font_family / font_size: phông và cỡ chữ của ô nhập đang hiển thị.
    Truyền vào để lớp phủ GIỐNG HỆT ô nhập (trước đây hard-code
    'Cambria Math' 11pt làm công thức tự đổi phông khi rời ô). Bỏ trống ->
    dùng phông toán mặc định như hành vi cũ.
    """
    source = "" if text is None else str(text)
    escaped = html.escape(source, quote=False)
    if not font_family and not font_size:
        # Hành vi cũ: phông toán học cố định.
        style = f"font-family:{_FONT_STACK}; font-size:11pt;"
    else:
        family = f"{font_family},{_MATH_FALLBACK}" if font_family else _MATH_FALLBACK
        style = f"font-family:{family};"
        if font_size:
            style += f" font-size:{font_size}{size_unit};"
    return f'<span style="{style}">{_prettify(escaped)}</span>'


def is_plain(text: str) -> bool:
    """True nếu công thức vốn đã là văn bản thường (không cần lớp phủ ký hiệu)."""
    source = "" if text is None else str(text)
    escaped = html.escape(source, quote=False)
    return _prettify(escaped) == escaped
