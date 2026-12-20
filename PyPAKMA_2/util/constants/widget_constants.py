"""
Cấu hình đối tượng Widget cơ sở và các khối mô hình PM (Physical Modeling) Widgets.
"""

# --- Base Widget Metrics ---
WIDGET_ICON_WIDTH = 32            # Chiều rộng icon hiển thị trên Widget
WIDGET_ICON_HEIGHT = 32           # Chiều cao icon hiển thị trên Widget
WIDGET_PADDING = 4                # Khoảng đệm xung quanh Widget
WIDGET_LABEL_HEIGHT = 16          # Chiều cao vùng vẽ nhãn tên
WIDGET_MIN_WIDTH = 60             # Chiều rộng tối thiểu của khung Widget
WIDGET_LABEL_FONT_FAMILY = "Consolas"
WIDGET_LABEL_FONT_SIZE = 9
WIDGET_LABEL_COLOR = "#1E1E1E"

# Màu sắc viền chọn đối tượng (Selection Highlight)
COLOR_SELECTION_BORDER = "#3399FF"
COLOR_SELECTION_FILL = "#3399FF"
SELECTION_FILL_ALPHA = 30         # Độ trong suốt nền chọn (0-255)

# --- Tiền tố tên tự sinh cho các Widget mô hình (PM Prefixes) ---
PM_PREFIX_CONSTANT = "c"
PM_PREFIX_FUNCTION = "f"
PM_PREFIX_ACCUMULATE = "a"
PM_PREFIX_VARIATION = "v"
PM_PREFIX_MEASURE = "m"
PM_PREFIX_ADOPT = "ad"
PM_PREFIX_STEER = "st"
PM_PREFIX_TRIGGER = "tr"

# Giá trị thuộc tính mặc định của các Widget mô hình
# FORMULA mặc định là "0" (số) theo đúng PMWidget.initializeModel() trong
# PMWidget.java — không dùng biến mẫu "x" vì "x" chưa khai báo sẽ bị
# validator báo đỏ ngay khi mở hộp thoại và chặn nút OK.
DEFAULT_CONSTANT_VALUE = 1.0
DEFAULT_FUNCTION_FORMULA = "0"
DEFAULT_ACCUMULATE_INITIAL = 0.0

# Định dạng đồ họa vector cho khối Node mô hình (PM Widgets Authentic Vector - JPAKMA)
PM_COLOR_FILL = "#FFFFFF"            # Nền trắng sạch tinh tế chuẩn JPAKMA
PM_COLOR_BORDER = "#0066CC"          # Viền xanh kỹ thuật chuẩn
PM_BORDER_WIDTH = 2.0                # Độ dày nét vẽ viền khối 2px
PM_TERMINAL_COLOR_IN = "#EF4444"     # Cổng vào (Input Terminal) màu đỏ
PM_TERMINAL_COLOR_OUT = "#10B981"    # Cổng ra (Output Terminal) màu xanh lá
PM_TERMINAL_RADIUS = 3.5             # Bán kính điểm chốt cổng kết nối

# Kích thước chuẩn các khối PM (Size 1 - Medium mặc định)
PM_CONSTANT_SIZE = 36.0              # Đường kính hình tròn Constant
PM_FUNCTION_WIDTH = 54.0             # Chiều rộng khối Function
PM_FUNCTION_HEIGHT = 36.0            # Chiều cao khối Function
PM_CUMULATE_WIDTH = 102.0            # Chiều rộng khối Tích phân (Cumulate - Medium)
PM_CUMULATE_HEIGHT = 54.0            # Chiều cao khối Tích phân (Cumulate - Medium)
PM_VARIATION_WIDTH = 95.0            # Chiều rộng khối Biến thiên (Variation - Medium)
PM_VARIATION_HEIGHT = 36.0           # Chiều cao khối Biến thiên (Variation - Medium)
PM_GENERIC_WIDTH = 36.0              # Chiều rộng khối Generic (Measure, Adopt, Steer, Trigger - Medium)
PM_GENERIC_HEIGHT = 36.0             # Chiều cao khối Generic (Measure, Adopt, Steer, Trigger - Medium)
PM_GENERIC_SIZE = 36.0               # Kích thước khối mặc định (36x36 cho Medium)

# Nhãn tên thông minh di động (Smart Draggable Label - PMLabelItem)
LABEL_FONT_FAMILY = "Segoe UI"
LABEL_FONT_SIZE = 8
LABEL_COLOR_TEXT = "#0F172A"
LABEL_COLOR_BG = "#FFFFFF"
LABEL_COLOR_BORDER = "#CBD5E1"
LABEL_COLOR_SELECTED = "#0078D7"
LABEL_TETHER_COLOR = "#64748B"
COLOR_PM_LABEL_BG = "#EFF6FF"
COLOR_PM_LABEL_BORDER = "#38BDF8"
COLOR_CHECK_ACTIVE = "#2563EB"

# Điểm neo resize (Resize Handles)
RESIZE_HANDLE_SIZE = 7.0           # Kích thước ô vuông điểm neo resize
RESIZE_HANDLE_MARGIN = 4.0         # Khoảng lề mở rộng boundingRect chống bóng vệt mờ
POINT_MARKER_MARGIN = 34.0         # Lề tối thiểu bao trọn pill nhãn điểm P1/P2/P3/PN (cả 2 chữ số) chống vệt hằn khi kéo/xoay
POINT_MARKER_FONT_SIZE = 8
POINT_MARKER_FONT_SIZE_COMPACT = 7
POINT_MARKER_PAD_X = 3.5
POINT_MARKER_PAD_Y = 1.0
POINT_MARKER_CORNER_RADIUS = 3.5
POINT_MARKER_GAP = 6.5
POINT_MARKER_BG = (255, 255, 255, 238)
POINT_MARKER_BORDER_ALPHA = 200
POINT_MARKER_LEADER_ALPHA = 175
POINT_MARKER_DOT_RADIUS = 2.6
COLOR_HANDLE_FILL = "#ffffff"      # Màu tô nền điểm neo
COLOR_HANDLE_BORDER = "#0055cc"    # Màu viền điểm neo
HANDLE_BORDER_WIDTH = 1.2          # Độ dày viền điểm neo
SHAPE_MIN_WIDTH = 24.0             # Chiều rộng tối thiểu khi co giãn hình khối
SHAPE_MIN_HEIGHT = 16.0            # Chiều cao tối thiểu khi co giãn hình khối

# Xoay (Rotation & RotateModifier)
MENU_ROTATE = "Rotate"
MENU_EXIT_ROTATE = "Exit Rotate"
HOTSPOT_NONE = 0
HOTSPOT_HAND = 1
HOTSPOT_CENTER = 2
HOTSPOT_FROM = 1
HOTSPOT_TO = 2

ROTATE_HANDLE_SIZE = 12
ROTATE_CENTER_SIZE = 12
ROTATE_ARM_DEFAULT_RADIUS = 75.0
ROTATE_ARM_WIDTH = 1.5
COLOR_ROTATE_ARM = "#424242"
COLOR_ROTATE_CENTER_FILL = "#FFFFFF"
COLOR_ROTATE_CENTER_BORDER = "#1E88E5"
COLOR_ROTATE_CENTER_DOT = "#1E88E5"
COLOR_ROTATE_HAND_FILL = "#1E88E5"
COLOR_ROTATE_HAND_BORDER = "#FFFFFF"
COLOR_ROTATE_ACTIVE = "#E53935"

# Khóa thuộc tính hình học và kiểu dáng cơ sở trong XML
ATTR_NAME = "name"
ATTR_X = "x"
ATTR_Y = "y"
ATTR_WIDTH = "width"
ATTR_HEIGHT = "height"
ATTR_ANGLE = "angle"
ATTR_COLOR = "color"
ATTR_FILL_COLOR = "fill_color"
ATTR_VALUE = "value"
ATTR_ZORDER = "zorder"

# Lớp phủ nhãn tên đối tượng nổi trên Canvas (ElementNameTagItem - Show element names)
NAME_TAG_PAD_X = 6.0
NAME_TAG_PAD_Y = 3.0
NAME_TAG_CORNER_RADIUS = 4.0
NAME_TAG_DEFAULT_GAP = 14.0
NAME_TAG_DOT_RADIUS_ACTIVE = 3.5
NAME_TAG_DOT_RADIUS_IDLE = 2.5
NAME_TAG_Z_VALUE = 99990.0
POINT_MARKER_Z_VALUE = 99950.0
NAME_TAG_FONT_SIZE = 8
NAME_TAG_LEADER_WIDTH_ACTIVE = 1.6
NAME_TAG_LEADER_WIDTH_IDLE = 1.1
NAME_TAG_LEADER_IDLE_ALPHA = 170
COLOR_NAME_TAG_ACCENT = "#2563EB"
COLOR_NAME_TAG_ACTIVE_BG = "#EFF6FF"
COLOR_NAME_TAG_WHITE = "#FFFFFF"
COLOR_NAME_TAG_IDLE_BG = (255, 255, 255, 225)
COLOR_NAME_TAG_IDLE_BORDER = (148, 163, 184, 190)
DEFAULT_ELEMENT_NAME_COLOR = "#7C3AED"   # màu tím cho tên phần tử trên canvas
DEFAULT_POINT_MARKER_COLOR = "#B45309"   # màu cam nâu cho nhãn điểm P1/P2/P3
ATTR_HIDDEN = "hidden"
ATTR_TARGET_NAME = "targetName"
ATTR_TARGET_KEY = "targetKey"
ATTR_TARGET_COUNT = "targetCount"
ATTR_CLASS = "__CLASS__"
ATTR_CLASS_NAME = "className"
ATTR_PID = "__PID__"
ATTR_LABEL_POS = "label_pos"
ATTR_TOP_LABEL = "toplabel"
ATTR_BOTTOM_LABEL = "bottomlabel"
ATTR_LEFT_LABEL = "leftlabel"
ATTR_RIGHT_LABEL = "rightlabel"
ATTR_FORMULA = "formula"
ATTR_START = "start"
ATTR_CONDITION = "condition"
ATTR_TRIGGER_CONDITION = "triggerCondition"
ATTR_RELAIS = "relais"
ATTR_RELAIS_CONDITION = "relaisCondition"
ATTR_MEASURE_TYPE = "measureType"
ATTR_GUI_ELEMENT = "guiElement"
ATTR_DESCRIPTION = "description"
ATTR_ANIMATION_VISIBLE = "animationVisible"
ATTR_SYMBOL_SIZE = "symbolSize"
ATTR_MEASURE_CHANNEL = "measleChannel"
ATTR_VOLTAGE = "voltage"
ATTR_ADOPT_IN = "adoptIn"
ATTR_ADOPT_OUT = "adoptOut"
ATTR_ADOPT_MODE = "adoptMode"
ATTR_ADOPT_TRIGGER = "adoptTrigger"
ATTR_ADOPT_CONDITION = "adoptCondition"
ATTR_TRIGGER_NUMBER = "triggerNumber"
ATTR_TRIGGER_KEY = "triggerKey"
