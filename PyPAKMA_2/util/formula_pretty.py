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


def to_pretty_html(text: str) -> str:
    """Trả về HTML (dùng cho QLabel) của công thức với ký hiệu toán học."""
    source = "" if text is None else str(text)
    escaped = html.escape(source, quote=False)
    return (
        f'<span style="font-family:{_FONT_STACK}; font-size:11pt;">'
        f"{_prettify(escaped)}</span>"
    )


def is_plain(text: str) -> bool:
    """True nếu công thức vốn đã là văn bản thường (không cần lớp phủ ký hiệu)."""
    source = "" if text is None else str(text)
    escaped = html.escape(source, quote=False)
    return _prettify(escaped) == escaped
