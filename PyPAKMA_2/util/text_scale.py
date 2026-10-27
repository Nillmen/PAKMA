"""Tiện ích tính cỡ chữ tỉ lệ theo kích thước widget.

Mục tiêu: ở ĐÚNG kích thước mặc định của widget, cỡ chữ GIỮ NGUYÊN như cũ
(không làm thay đổi giao diện sẵn có); khi người dùng phóng to / thu nhỏ
widget, chữ to / nhỏ theo tỉ lệ. Có chặn dưới (sàn) để vẫn đọc được khi thu
nhỏ, và chặn trên (hệ số tối đa) để bố cục không vỡ khi phóng quá to.

Lưu ý: đây là cải tiến vượt ngoài JPAKMA (JPAKMA giữ cỡ chữ cố định, chỉ đổi
đậm/nhạt), nhằm dễ nhìn hơn khi xem ở kích thước lớn.
"""
from typing import Union


def scaled_font_size(base_size: Union[int, float], current_dim: float,
                     default_dim: float, min_size: float = 5.0,
                     max_factor: float = 4.0) -> int:
    """Trả về cỡ chữ (point, làm tròn) tỉ lệ theo chiều dài tham chiếu của widget.

    base_size   : cỡ chữ gốc, vốn được đo/định ở kích thước mặc định.
    current_dim : chiều cao hiện tại của widget (self.rect().height()).
    default_dim : chiều cao mặc định của widget (hằng *_DEFAULT_HEIGHT).
    min_size    : sàn tối thiểu để chữ không quá bé khi thu nhỏ.
    max_factor  : hệ số phóng tối đa so với cỡ gốc.
    """
    if default_dim <= 0 or current_dim <= 0:
        return int(round(base_size))
    factor = min(max_factor, current_dim / default_dim)
    return int(round(max(min_size, base_size * factor)))
