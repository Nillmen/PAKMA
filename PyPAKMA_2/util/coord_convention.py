"""
Quy ước hiển thị trục Y của workspace (0.8.11).

Model và file .pap GIỮ NGUYÊN quy ước JPAKMA: gốc ở trên-trái, Y hướng XUỐNG
(mọi ô số trong file, công thức xterm/yterm và kịch bản PASCL đều tính theo
hệ này — engine không đổi). Riêng lớp NHẬP LIỆU/HIỂN THỊ dùng quy ước vật lý:
Y hướng LÊN (số dương = đi lên).

Phép lật dấu đặt tại ĐÚNG MỘT module này để hộp thoại Position, dòng tọa độ
bám chuột và test luôn dùng chung một nguồn sự thật. Công thức/script KHÔNG bị
lật (không thể lật dấu biểu thức tùy ý một cách an toàn).
"""

# Bật/tắt quy ước Y-hướng-lên ở lớp hiển thị (đặt False = quay về Y-xuống
# giống hệt JPAKMA tại mọi ô nhập).
Y_UP = True


def y_scene_to_user(value: float) -> float:
    """Tọa độ scene/model (Y xuống) -> số người dùng thấy (Y lên)."""
    return -value if Y_UP else value


def y_user_to_scene(value: float) -> float:
    """Số người dùng nhập (Y lên) -> tọa độ scene/model (Y xuống)."""
    return -value if Y_UP else value
