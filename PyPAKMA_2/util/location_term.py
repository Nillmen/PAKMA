"""
Chuyển đổi giữa cách nhập vị trí "đơn giản" và chuỗi công thức xterm/yterm.

Chế độ Đơn giản ở tab Geometry cho người dùng chọn: bám theo một vật khác,
chọn điểm neo của vật đó, rồi nhập khoảng dời. Kết quả vẫn là MỘT chuỗi công
thức đúng như engine animation đang giải (``<Ten>.centerx + 10``), nên:

  - file .pap không có thuộc tính mới (vẫn chỉ xterm/yterm);
  - live preview, Save Guard, chống vòng tham chiếu và script PASCL giữ nguyên;
  - đổi qua lại Đơn giản <-> Công thức chỉ là đổi cách HIỂN THỊ cùng một giá trị.

Module THUẦN Python (không import Qt) để gui.dlg và test headless dùng chung.
"""
import re
from dataclasses import dataclass
from typing import Iterable, Optional

from util.math_util import format_number

# Số thuần: "100", "-12.5", "0,75" (người dùng Việt quen dấu phẩy thập phân).
_NUMBER_RE = re.compile(r"^[+-]?\d+(?:[.,]\d+)?$")

# Tham chiếu MỘT trục: "<Cau>.centerx", "Cau.leftx - 2.5", "<Cầu>.topy+10".
# Nhận bộ token neo trục của engine (BLOCK_ANCHORS) và thêm 2 neo GÓC P1/P2 của
# vật khối (CORNER_ANCHORS: topleft*/bottomright* - như PAKMA). Token của vật 2
# điểm (startx/endx...) vẫn không dùng ở chế độ Đơn giản.
_REF_RE = re.compile(
    r"^(?:<\s*(?P<bracket>[^<>]+?)\s*>|(?P<dotted>[A-Za-z_]\w*))\s*\.\s*"
    r"(?P<prop>centerx|centery|leftx|lefty|rightx|righty|topx|topy|"
    r"bottomx|bottomy|topleftx|toplefty|toprightx|toprighty|"
    r"bottomleftx|bottomlefty|bottomrightx|bottomrighty)"
    r"(?:\s*(?P<sign>[+-])\s*(?P<offset>\d+(?:[.,]\d+)?))?$"
)


@dataclass(frozen=True)
class AxisTerm:
    """Một trục của vị trí, ở dạng mà chế độ Đơn giản hiểu được.

    - ``object_name is None``: ``offset`` là TOẠ ĐỘ TUYỆT ĐỐI (số thuần).
    - ``object_name`` khác None: ``offset`` là KHOẢNG DỜI so với điểm neo
      ``prop`` của vật đó.
    """

    object_name: Optional[str] = None
    prop: str = ""
    offset: float = 0.0

    @property
    def is_absolute(self) -> bool:
        """True nếu trục đang là một con số tuyệt đối, không bám vật nào."""
        return not self.object_name


def _to_float(text: str) -> float:
    """Đọc số, chấp nhận cả dấu chấm và dấu phẩy thập phân."""
    return float(str(text).strip().replace(",", "."))


def build_axis_term(term: AxisTerm) -> str:
    """Sinh chuỗi công thức cho một trục.

    Tuyệt đối -> ``"120"``; bám vật -> ``"<Cau>.centerx"`` hoặc
    ``"<Cau>.centerx + 10"`` / ``"<Cau>.centerx - 10"`` (dời bằng 0 thì bỏ
    hẳn phần cộng để chuỗi gọn).
    """
    if term.is_absolute:
        return format_number(term.offset)

    text = f"<{term.object_name}>.{term.prop}"
    if abs(term.offset) < 1e-9:
        return text
    sign = "+" if term.offset > 0 else "-"
    return f"{text} {sign} {format_number(abs(term.offset))}"


def parse_axis_term(term: str, known_names: Iterable[str]) -> Optional[AxisTerm]:
    """Đọc ngược một trục từ chuỗi công thức; ``None`` nếu không rút gọn được.

    Chỉ nhận đúng hai dạng mà chế độ Đơn giản sinh ra (số thuần, hoặc một
    tham chiếu vật + hằng số cộng/trừ). Công thức phức tạp (nhiều vật, nhân
    chia, hàm...) trả ``None`` để giao diện giữ nguyên chế độ Công thức -
    không bao giờ tự sửa công thức người dùng đã gõ.

    ``known_names`` là tên các vật đang có trong scene; tham chiếu tới vật đã
    bị xoá cũng trả ``None`` (không chọn được trong danh sách).
    """
    text = (term or "").strip()
    if not text:
        return None
    if _NUMBER_RE.match(text):
        return AxisTerm(None, "", _to_float(text))

    match = _REF_RE.match(text)
    if match is None:
        return None
    name = (match.group("bracket") or match.group("dotted") or "").strip()
    known = {str(n).strip().lower() for n in known_names if str(n).strip()}
    if name.lower() not in known:
        return None

    offset = 0.0
    if match.group("offset"):
        offset = _to_float(match.group("offset"))
        if match.group("sign") == "-":
            offset = -offset
    return AxisTerm(name, match.group("prop").lower(), offset)
