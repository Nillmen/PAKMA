"""
Thông số khung vẽ Canvas, lưới tọa độ Grid và điều khiển Camera/Zoom.
"""

ANIMATION_CANVAS_WIDTH = 500
ANIMATION_CANVAS_HEIGHT = 600
MODEL_CANVAS_WIDTH = 400
MODEL_CANVAS_HEIGHT = 400

# Lưới tọa độ (Grid)
DEFAULT_GRID_SIZE = 20            # Kích thước mỗi ô lưới tọa độ nhỏ (pixel)
CANVAS_MAJOR_GRID_MULTIPLE = 5    # Cứ 5 ô nhỏ (20px) thì có 1 đường lưới chính (100px)
CANVAS_MIN_SCREEN_GRID = 8        # Khoảng cách tối thiểu (pixel) trên màn hình để vẽ lưới phụ

CANVAS_BG_COLOR = "#FFFFFF"       # Màu nền Canvas
CANVAS_GRID_COLOR = "#F2F2F2"     # Màu đường kẻ lưới phụ
CANVAS_MAJOR_GRID_COLOR = "#E0E0E0"# Màu đường kẻ lưới chính

# Không gian làm việc ảo vô cực (Virtual Infinite Workspace)
CANVAS_VIRTUAL_WIDTH = 40000
CANVAS_VIRTUAL_HEIGHT = 40000

# Điều khiển Camera & Zoom
ZOOM_DEFAULT = 1.0                # Mức zoom mặc định (100%)
ZOOM_MIN = 0.2                    # Mức thu nhỏ tối đa (20%)
ZOOM_MAX = 5.0                    # Mức phóng to tối đa (500%)
ZOOM_STEP_FACTOR = 1.15           # Hệ số phóng to/thu nhỏ mỗi nấc lăn chuột

# --- Thanh điều khiển Zoom nổi (ZoomControlBar, dùng chung Animation & Model) ---
ZOOM_BAR_OBJECT_NAME = "ZoomControlBar"      # objectName để QSS định danh khung
ZOOM_BAR_MARGIN = 8                            # Lệ từ cạnh dưới-trái của viewport
ZOOM_BAR_SLIDER_WIDTH = 130                    # Chiều dài thanh trượt phần trăm zoom
ZOOM_BAR_BTN_SIZE = 22                         # Kích thước vuông của nút [-] và [+]
ZOOM_BAR_PERCENT_MIN = int(ZOOM_MIN * 100)     # Giới dưới thanh trượt (20%)
ZOOM_BAR_PERCENT_MAX = int(ZOOM_MAX * 100)     # Giới trên thanh trượt (500%)
