"""
Quy ước trục Y thống nhất toàn hệ thống (Y hướng LÊN, số dương = đi lên).

Toàn bộ lớp giao tiếp với người dùng — bao gồm:
  - Ô nhập tọa độ (OrtSheet, FusspunktSheet, EndpunktSheet, PinDialogSheet, SimpleLocationPanel)
  - Dòng tọa độ bám chuột trên thanh trạng thái
  - Biểu thức công thức trục Y (yterm, ystartterm, yendterm)
  - Token tham chiếu đối tượng trên trục Y (<vat>.centery, .topy, .bottomy, .starty, .endy, .y...)
  - Kịch bản PASCL (moveTo, moveCenterTo, moveStart, moveEnd, moveVector, getY, getCenterY...)
đều dùng thống nhất hệ tọa độ Đề-các vật lý: trục Y hướng LÊN (Y_UP = True).

Riêng hệ tọa độ nội bộ của QGraphicsScene và các thuộc tính hình học tĩnh lưu
trong model / file .pap (x, y, from, to, xbase, ybase) giữ quy ước màn hình Qt/Java
(Y hướng xuống). Mọi phép chuyển đổi giữa Scene (Y xuống) và User/Formula/Script
(Y lên) đều đi qua hai hàm `y_scene_to_user` và `y_user_to_scene` tại module này.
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
