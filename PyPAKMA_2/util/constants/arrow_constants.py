"""
Cấu hình mũi tên liên kết (Effect Arrow, RubberBand, Pylon) và ArrowWidgetModifier.
"""

ARROW_HEAD_SIZE = 9               # Kích thước tam giác đầu mũi tên
ARROW_DEST_OFFSET = 20            # Khoảng cách lùi lại để không đè lên Node đích
ARROW_MIN_DISTANCE = 10           # Khoảng cách tối thiểu để vẽ mũi tên
ARROW_COLOR_NORMAL = "#505050"    # Màu mũi tên khi không chọn
ARROW_COLOR_SELECTED = "#3399FF"  # Màu mũi tên khi được chọn
ARROW_WIDTH_NORMAL = 1.5          # Độ dày nét vẽ bình thường
ARROW_WIDTH_SELECTED = 2.0        # Độ dày nét vẽ khi chọn

# Dây chun đàn hồi khi kéo thả nối dây (ConnectionRubberBandWidget)
RUBBERBAND_COLOR_SEARCHING = "#64748B"  # Màu xám đứt đoạn khi đang kéo tìm Node đích
RUBBERBAND_COLOR_VALID = "#10B981"      # Màu xanh lá khi rê trúng Node đích hợp lệ
RUBBERBAND_COLOR_INVALID = "#EF4444"    # Màu đỏ cảnh báo khi kéo ngược vào chính nó
RUBBERBAND_WIDTH = 2.0                  # Độ dày dây chun đàn hồi

# Chốt bẻ góc đường nối (PylonWidget)
PYLON_SIZE = 8.0                  # Kích thước hình vuông chốt bẻ góc (pixel)
PYLON_COLOR_FILL = "#1A1A1A"      # Nền đen/xám đậm kỹ thuật
PYLON_COLOR_BORDER = "#808080"    # Viền xám sáng
PYLON_COLOR_SELECTED = "#0078D7"  # Viền xanh khi được chọn
PYLON_COLOR_HOVER = "#0099FF"     # Viền sáng khi hover chuột

# Thuộc tính Serialization tương thích 100% Java JPAKMA XML (.pap / .pm)
ATTR_VIA_COUNT = "via#count"
VIA_PREFIX = "via#"
ATTR_FROM = "from"
ATTR_TO = "to"
TERM_SEP = "@"

# Thông số điểm mút ArrowWidgetModifier (2 điểm mút vector)
ARROW_HANDLE_SIZE = 12
ARROW_HANDLE_BORDER_WIDTH = 2.0
COLOR_ARROW_HANDLE_FILL = "#FFFFFF"
COLOR_ARROW_HANDLE_BORDER = "#1565C0"
COLOR_ARROW_HANDLE_ACTIVE = "#E53935"

# Chế độ liên kết đính mút đối tượng (Attachment Modes)
ATTR_ATTACH_MODE_END = "attach_mode_end"
ATTR_ATTACH_MODE_START = "attach_mode_start"
ATTACH_MODE_ELASTIC = "elastic"   # Co dãn bám dính trực tiếp
ATTACH_MODE_TETHER = "tether"     # Giữ nguyên hình dạng & hiện nét đứt chỉ báo
ATTR_ATTACH_TARGET_END = "attach_target_end"
ATTR_ATTACH_TARGET_START = "attach_target_start"
ATTR_ATTACH_ANCHOR_END = "attach_anchor_end"
ATTR_ATTACH_ANCHOR_START = "attach_anchor_start"

# --- 10 properties tọa độ tham chiếu đối tượng (Object Reference @o) ---
OBJECT_PROPERTIES = (
    "centerx", "centery", "leftx", "lefty", "rightx",
    "righty", "topx", "topy", "bottomx", "bottomy",
)

# Bộ neo trực nhật cho vật khối (Rect/Oval/Image/...): giữ nguyên 10 mục trên.
BLOCK_ANCHORS = OBJECT_PROPERTIES
# Bộ neo cho vật 2 điểm mút (Arrow/Vector/FatArrow/Spring/Bar):
# tọa độ LUÔN tách thành phần x/y riêng (không có token điểm gộp).
# middle == tâm vật 2 mút, cũng tách middlex/middley.
ENDPOINT_ANCHORS = ("startx", "starty", "endx", "endy", "middlex", "middley")
# Bộ neo mở rộng cho tam giác (3 đỉnh p0, p1, p2 và đỉnh nhọn apex):
TRIANGLE_ANCHORS = ("p0x", "p0y", "p1x", "p1y", "p2x", "p2y", "apexx", "apexy")
# Bộ neo đỉnh 1-based cho đa giác (<poly>.p1x, <poly>.p1y ... <poly>.p30x, <poly>.p30y):
POLYGON_VERTEX_ANCHORS = tuple(
    tok for i in range(1, 31) for tok in (f"p{i}x", f"p{i}y")
)
# Bộ neo GÓC hộp bao (4 góc, tách x/y). Vật khối thường neo vào 4 góc hộp bao;
# riêng CircleWidget override 4 neo này thành 4 điểm TRÊN VÀNH tại góc 45°.
CORNER_ANCHORS = (
    "topleftx", "toplefty", "toprightx", "toprighty",
    "bottomleftx", "bottomlefty", "bottomrightx", "bottomrighty",
)

# Map ten property → anchor value (backward compat + moi)
ANCHOR_TO_PROPERTY = {
    "center": "centerx", "x": "centerx", "y": "centery",
    "top": "topy", "bottom": "bottomy",
    "left": "leftx", "right": "rightx",
}

