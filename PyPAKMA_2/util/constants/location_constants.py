"""
Chế độ nhập vị trí ở tab Geometry: Đơn giản / Công thức.

Hai cách nhập ghi vào CÙNG cặp thuộc tính ``xterm``/``yterm`` của model:

  - Đơn giản: chọn vật để bám theo + điểm neo + khoảng dời, giao diện tự sinh
    chuỗi ``<Ten>.centerx + 10`` (xem util/location_term.py).
  - Công thức: gõ tay như bản JPAKMA.

Mỗi ô X/Y chỉ giải MỘT thành phần toạ độ, nên mỗi trục chỉ có 3 điểm neo -
đúng các token trục đã có trong BLOCK_ANCHORS (arrow_constants): leftx/
centerx/rightx cho X, topy/centery/bottomy cho Y. Các token của vật 2 điểm
(startx/endx...) không đưa vào chế độ Đơn giản; người dùng dùng Công thức.
"""

LOCATION_MODE_SIMPLE = "simple"
LOCATION_MODE_FORMULA = "formula"

# Nguon dieu khien hinh hoc duy nhat (Single Source of Truth) giua:
#   - "points"   : da diem P1/P2/P3/Points kieu PAKMA (mac dinh cho hinh animation moi)
#   - "location" : 1 diem neo + kich thuoc W/H + cong thuc kieu JPAKMA
ATTR_POS_SOURCE = "possource"
POS_SOURCE_POINTS = "points"
POS_SOURCE_LOCATION = "location"

# Lưu chế độ nhập vị trí đang chọn vào model (tầng dữ liệu) để mở lại hộp thoại
# khôi phục đúng chế độ; giá trị thực thi vẫn là xterm/yterm nên .pap không đổi schema.
ATTR_LOCATION_MODE = "locationmode"

# Cờ "Display in background" kiểu PAKMA (in_hintergrund_zeichnen): vẽ phần tử
# phía sau các phần tử khác. Lưu trong property bag, không đổi schema .pap.
ATTR_DRAW_BACKGROUND = "bgdraw"

# Mốc quy chiếu (Null point) kiểu PAKMA cho chế độ Displace: phần tử có thể đặt
# một mốc tuyệt đối hoặc tương đối theo điểm P1/P2 của vật khác.
ATTR_NULL_MODE = "null_mode"       # "none" | "absolute" | "relative"
ATTR_NULL_X = "null_x"
ATTR_NULL_Y = "null_y"
ATTR_NULL_TARGET = "null_target"
ATTR_NULL_POINT = "null_point"

# Token neo hợp lệ cho từng trục (thứ tự = thứ tự trong combo).
LOCATION_AXIS_ANCHORS = {
    "x": ("leftx", "centerx", "rightx"),
    "y": ("topy", "centery", "bottomy"),
}

# Mốc mặc định khi bám theo vật: điểm giữa của vật.
LOCATION_DEFAULT_ANCHOR = {
    "x": "centerx",
    "y": "centery",
}

# Vật khối (RectWidget...): thêm 2 neo GÓC P1 (góc trên-trái) / P2 (góc dưới-phải)
# như PAKMA. Chỉ dùng khi widget khai báo `uses_corner_location_anchors = True`
# (xem Widget/RectWidget). Token góc lấy từ CORNER_ANCHORS (arrow_constants) và
# đã được engine giải trong Widget.get_anchor_scene_pos.
LOCATION_AXIS_ANCHORS_CORNERS = {
    "x": ("leftx", "centerx", "rightx", "topleftx", "bottomrightx"),
    "y": ("topy", "centery", "bottomy", "toplefty", "bottomrighty"),
}
