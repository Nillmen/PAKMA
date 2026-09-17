"""
Bộ chuyển đổi nét vẽ đứt đoạn (Dash Pattern) chuẩn 1:1 từ DashStroke.java trong JPAKMA.
"""
from typing import List


def parse_dash_pattern(dashes: str) -> List[float]:
    """
    Chuyển đổi chuỗi dashes (ví dụ '- ', '- -  ', '- . ') sang danh sách dash pattern cho QPen.
    Ánh xạ chính xác từ DashStroke.java:convertDashes().
    """
    if not dashes or len(dashes) < 2:
        return []

    v: List[float] = []
    dashes_ext = dashes + '!'
    prev = ''
    length = 0

    for ch in dashes_ext:
        if ch != prev:
            if prev != '':
                if prev == ' ' and len(v) == 0:
                    v.append(0.0)
                v.append(float(length * 1.5))
            length = 0
        length += 2 if ch == '-' else 1
        prev = ch

    # Qt yêu cầu danh sách có độ dài chẵn nếu số phần tử là lẻ
    if len(v) % 2 != 0:
        v.append(v[-1])

    return v
