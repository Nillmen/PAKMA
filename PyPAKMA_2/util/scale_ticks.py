"""Tính vạch chia cho thang chia độ (ánh xạ TSkala.Get_autobreite / AdjustExponent).

Thuần Python (không import Qt) để unit-test được độc lập: bước chia "đẹp"
1 / 2 / 5 / 10 x 10^n, dải vạch chia và số mũ hiển thị kèm đơn vị.
"""
import math

from util.constants.shapes_constants import SCALE_NICE_STEPS


def nice_step(min_step: float) -> float:
    """Bước chia gần `min_step` nhất trong các mốc 1/2/5/10 x 10^n.

    Bám đúng cách TSkala làm: đưa về dạng m x 10^n với 1 <= m < 10, làm tròn m
    thành số nguyên rồi chia lô 1 -> 1, 2 -> 2, 3/4/5 -> 5, 6..10 -> 10.
    """
    try:
        min_step = float(min_step)
    except (TypeError, ValueError):
        return 1.0
    if not math.isfinite(min_step) or min_step <= 0:
        return 1.0
    exponent = math.floor(math.log10(min_step))
    base = 10.0 ** exponent
    mantissa = min_step / base
    rounded = int(math.floor(mantissa + 0.5))
    if rounded <= 1:
        factor = SCALE_NICE_STEPS[0]
    elif rounded <= 2:
        factor = SCALE_NICE_STEPS[1]
    elif rounded <= 5:
        factor = SCALE_NICE_STEPS[2]
    else:
        factor = SCALE_NICE_STEPS[3]
    return factor * base


def auto_step(vmin: float, vmax: float, span_px: float,
              min_distance: float) -> float:
    """Bước chia tự động: mỗi vạch cách nhau ít nhất `min_distance` pixel."""
    span_px = abs(float(span_px))
    if span_px <= 0 or vmax <= vmin:
        return 1.0
    values_per_px = (vmax - vmin) / span_px
    return nice_step(values_per_px * max(1.0, float(min_distance)))


def tick_values(vmin: float, vmax: float, step: float) -> list:
    """Các giá trị vạch chia bội số của `step` nằm trong [vmin, vmax]."""
    if step <= 0 or vmax < vmin:
        return []
    first = math.ceil(vmin / step - 1e-9)
    last = math.floor(vmax / step + 1e-9)
    if last < first:
        return []
    if last - first > 1000:            # chặn trường hợp step quá nhỏ
        return []
    return [i * step for i in range(first, last + 1)]


def exponent_for(vmin: float, vmax: float) -> int:
    """Số mũ hiển thị kèm đơn vị (0 = không cần).

    Chỉ dùng khi giá trị quá lớn/quá nhỏ cho nhãn thường; làm tròn về bội số 3
    để nhãn đọc theo kiểu kỹ thuật (10^3, 10^6, 10^-3 ...).
    """
    peak = max(abs(float(vmin)), abs(float(vmax)))
    if not math.isfinite(peak) or peak == 0:
        return 0
    exponent = math.floor(math.log10(peak))
    if -2 <= exponent <= 4:
        return 0
    return int(math.floor(exponent / 3.0) * 3)


def format_tick_label(value: float, exponent: int = 0) -> str:
    """Nhãn của một vạch chia, đã chia theo số mũ nếu cần."""
    from util.math_util import format_number

    try:
        scaled = float(value) / (10.0 ** exponent) if exponent else float(value)
    except (TypeError, ValueError, OverflowError):
        return ""
    if abs(scaled) < 1e-12:
        scaled = 0.0
    return format_number(scaled)
