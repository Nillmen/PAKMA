"""
Hằng số điều khiển nguồn hình học & thuộc tính vị trí cho tab Geometry (OrtSheet).
"""

# Nguon dieu khien hinh hoc duy nhat (Single Source of Truth) giua:
#   - "points"   : da diem P1/P2/P3/Points kieu PAKMA (mac dinh cho hinh animation moi)
#   - "location" : 1 diem neo + kich thuoc W/H + cong thuc kieu JPAKMA
ATTR_POS_SOURCE = "possource"
POS_SOURCE_POINTS = "points"
POS_SOURCE_LOCATION = "location"

# Khoá di sản từ bản cũ (0.7.17): giữ lại để resolve_pos_source() nhận diện
# tệp .pap cũ từng lưu chế độ Location.
ATTR_LOCATION_MODE = "locationmode"

# Chế độ phụ trong trang Location (Formula) của riêng PolygonWidget:
#   - "shape"    : điều khiển cả khối (Position X/Y theo Anchor Center/P1..PN + Size W/H)
#   - "vertices" : viết công thức tự do cho từng đỉnh P1..PN
ATTR_POLY_FORMULA_MODE = "polyformulamode"
POLY_FORMULA_SHAPE = "shape"
POLY_FORMULA_VERTICES = "vertices"

# Mốc quy chiếu (Null point) kiểu PAKMA cho chế độ Displace: phần tử có thể đặt
# một mốc tuyệt đối hoặc tương đối theo điểm P1/P2 của vật khác.
ATTR_NULL_MODE = "null_mode"       # "none" | "absolute" | "relative"
ATTR_NULL_X = "null_x"
ATTR_NULL_Y = "null_y"
ATTR_NULL_TARGET = "null_target"
ATTR_NULL_POINT = "null_point"
