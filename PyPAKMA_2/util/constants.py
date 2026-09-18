"""
Tập hợp toàn bộ các hằng số, thông số kích thước, cấu hình và TÊN FILE/THƯ MỤC của PyPAKMA_2.
Đây là Single Source of Truth cho toàn bộ hằng số trong dự án (gui, model, pme, util).
"""

# ========== 1. TÊN THƯ MỤC VÀ TÀI NGUYÊN (RESOURCES & DIRECTORIES) ==========
DIR_RESOURCES = "resources"
DIR_IMAGES = "images"
DIR_STYLE = "style"

# Tên các file stylesheet QSS
FILE_MAIN_QSS = "main.qss"
FILE_DIALOG_QSS = "dialog.qss"
FILE_SIMULATION_QSS = "simulation.qss"
EXT_QSS = ".qss"
FILE_DIALOG_FILTER_PROJECTS = "PAKMA Projects (*.pap *.pm *.xml);;All Files (*)"
FILE_DIALOG_FILTER_SAVE = "PAKMA Compressed Project (*.pap);;PAKMA XML File (*.xml);;All Files (*)"

# ========== 2. DANH MỤC HẰNG SỐ TÊN FILE ICON (ICON FILE CONSTANTS) ==========
class Icons:
    """
    Toàn bộ hằng số định danh file hình ảnh/icon trong resources/images/.
    Tập trung tại constants.py để tuyệt đối không có magic string ở bất cứ file logic nào.
    """

    # --- Main Toolbar ---
    EXIT = "exit.gif"
    LOCKED = "locked.gif"
    UNLOCKED = "unlocked.gif"
    NEW = "new.gif"
    LOAD = "load.gif"
    SAVE = "save.gif"
    COMPILE = "ed_Compile.gif"
    FONT = "ed_Font.gif"
    PRJ_OPTIONS = "prjoptions.gif"
    MEASLE_SETUP = "measlesetup.gif"
    EVENT_LOG = "eventlog.gif"
    SNAPSHOT = "snapshot.gif"
    RUN = "run.gif"
    PAUSE = "pause.gif"
    PAUSED = "paused.gif"
    STOP = "stop.gif"
    COPY = "ed_Copy.gif"
    CUT = "ed_Cut.gif"
    PASTE = "ed_Paste.gif"
    UNDO = "ed_Undo.gif"
    REDO = "ed_Redo.gif"
    HELP = "help.gif"

    # --- Main Tabs ---
    TAB_ANIMATION = "graphview.gif"
    TAB_MODEL = "modelview.gif"
    TAB_SCRIPT = "scriptview.gif"

    # --- Horizontal Button Bar (btnbar) ---
    TRASH = "trash.gif"
    GRID = "grid.gif"
    WC_CENTER = "wccenter.gif"
    GROUPS = "groups.gif"
    CLEAR_CANVAS = "clearcanvas.gif"

    # --- Collapse Buttons (Collapsor) ---
    COLLAPSE_V_CLOSED = "collapse0.gif"
    COLLAPSE_V_OPENED = "collapse1.gif"
    COLLAPSE_H_CLOSED = "collapse2.gif"
    COLLAPSE_H_OPENED = "collapse3.gif"

    # --- General Selection & Connect Tools ---
    POINTER = "pointer.gif"
    PM_EFFECT_ARROW = "pm_effectarrow.gif"

    # --- Animation Palette: Input Controls ---
    INPUT_BUTTON = "button.gif"
    INPUT_CHOICE = "choice.gif"
    INPUT_OPTION = "option.gif"
    INPUT_SCROLLBAR = "scrollbar.gif"
    INPUT_TOUCHPAD = "touchpad.gif"
    INPUT_EDITFIELD = "editfield.gif"

    # --- Animation Palette: Shapes & Drawing ---
    SHAPE_RECT = "rect.gif"
    SHAPE_OVAL = "oval.gif"
    SHAPE_LABEL_RECT = "labelrect.gif"
    SHAPE_BAR = "bar.gif"
    SHAPE_SPRING = "spring.gif"
    SHAPE_ARROW = "fatarrow.gif"
    SHAPE_VECTOR = "simplearrow.gif"
    SHAPE_CHAIN_VECTOR = "chainarrow.gif"
    SHAPE_MULTI_VECTOR = "multiarrow.gif"
    SHAPE_POLYGON = "poly.gif"
    SHAPE_TEXT = "text.gif"
    SHAPE_TEXTAREA = "textarea.gif"

    # --- Animation Palette: Gauges & Measurement ---
    GAUGE_PIN = "pinpoint.gif"
    GAUGE_GRAPH = "graph.gif"
    GAUGE_ANALOG = "anagauge.gif"
    GAUGE_LINEAR = "lingauge.gif"
    GAUGE_DIGITAL = "diggauge.gif"
    GAUGE_THERMOMETER = "thermgauge.gif"
    GAUGE_MOUSE = "mouse.gif"
    GAUGE_COORDINATE = "coordinate.gif"
    GAUGE_PLOTTER3D = "plotter3d.gif"
    GAUGE_IMAGE_MATRIX = "imagematrix.gif"

    # --- Model Palette: PM Widgets ---
    PM_CONSTANT = "pm_constant.gif"
    PM_FUNCTION = "pm_function.gif"
    PM_ACCUMULATE = "pm_accumulate.gif"
    PM_VARIATION = "pm_variation.gif"
    PM_MEASURE = "pm_measure.gif"
    PM_ADOPT = "pm_adopt.gif"
    PM_STEER = "pm_steer.gif"
    PM_TRIGGER = "pm_trigger.gif"

    # --- Hardware & Logo ---
    DEV_OK = "dev_ok.gif"
    DEV_ERROR = "dev_error.gif"
    LOGO = "jpakma-logo.png"


# ========== 3. THÔNG SỐ CỬA SỔ CHÍNH (MAIN FRAME) ==========
APP_TITLE = "PyPAKMA 2"
DEFAULT_WINDOW_WIDTH = 1024
DEFAULT_WINDOW_HEIGHT = 768
MIN_WINDOW_WIDTH = 640
MIN_WINDOW_HEIGHT = 480

# ========== 4. KÍCH THƯỚC ICON & NÚT TRÊN THANH CÔNG CỤ ==========
MAIN_TOOLBAR_ICON_SIZE = 24       # Kích thước icon thanh công cụ chính trên cùng
BUTTONBAR_ICON_SIZE = 20          # Kích thước icon thanh nút ngang (btnbar) trong Animation & Model

# ========== 5. KÍCH THƯỚC THANH CÔNG CỤ DỌC (PALETTE) ==========
PALETTE_ICON_SIZE = 24            # Icon bên trong các nút palette
PALETTE_BTN_SIZE = 30             # Nút bấm hình vuông bao quanh icon
PALETTE_WIDTH = 36                # Chiều rộng cố định của dải palette bên trái
PALETTE_SCROLL_WIDTH = 38         # Chiều rộng khung cuộn Palette trong Animation (PALETTE_WIDTH + 2)
PALETTE_SCROLL_MAX_WIDTH = 42     # Chiều rộng tối đa của khung cuộn Palette trong Model
COLLAPSE_BTN_HEIGHT = 14          # Chiều cao của nút mũi tên thu gọn/mở rộng nhóm
COLLAPSE_ICON_WIDTH = 32          # Chiều rộng icon mũi tên thu gọn (PALETTE_WIDTH - 4)
COLLAPSE_ICON_HEIGHT = 8          # Chiều cao icon mũi tên thu gọn

# ========== 6. CẤU HÌNH SOẠN THẢO VÀ CONSOLE (SCRIPT TAB) ==========
SCRIPT_FONT_FAMILY = "Consolas"
SCRIPT_FONT_SIZE = 12
CONSOLE_FONT_FAMILY = "Consolas"
CONSOLE_FONT_SIZE = 10
SCRIPT_SPLITTER_SIZES = [850, 150]  # Tỉ lệ phân chia 85% Editor / 15% Console

# ========== 7. KÍCH THƯỚC KHUNG CANVAS (GRAPHICS SCENE) ==========
ANIMATION_CANVAS_WIDTH = 500
ANIMATION_CANVAS_HEIGHT = 600
MODEL_CANVAS_WIDTH = 400
MODEL_CANVAS_HEIGHT = 400

# ========== 8. CẤU HÌNH WORKSPACE & CANVAS (SCENE & VIEWPORT) ==========
DEFAULT_GRID_SIZE = 20            # Kích thước mỗi ô lưới tọa độ nhỏ (pixel)
CANVAS_MAJOR_GRID_MULTIPLE = 5    # Cứ 5 ô nhỏ (20px) thì có 1 đường lưới chính (100px)
CANVAS_MIN_SCREEN_GRID = 8        # Khoảng cách tối thiểu (pixel) trên màn hình để vẽ lưới phụ (chống lag/moire khi zoom out)

CANVAS_BG_COLOR = "#FFFFFF"       # Màu nền Canvas
CANVAS_GRID_COLOR = "#F2F2F2"     # Màu đường kẻ lưới phụ
CANVAS_MAJOR_GRID_COLOR = "#E0E0E0"# Màu đường kẻ lưới chính

# Kích thước không gian làm việc ảo vô cực (Virtual Infinite Workspace)
CANVAS_VIRTUAL_WIDTH = 40000
CANVAS_VIRTUAL_HEIGHT = 40000

# Thông số điều khiển Camera & Phóng đại (Zoom)
ZOOM_DEFAULT = 1.0                # Mức zoom mặc định (100%)
ZOOM_MIN = 0.2                    # Mức thu nhỏ tối đa (20%)
ZOOM_MAX = 5.0                    # Mức phóng to tối đa (500%)
ZOOM_STEP_FACTOR = 1.15           # Hệ số phóng to/thu nhỏ mỗi nấc lăn chuột

# ========== 9. CẤU HÌNH ĐỐI TƯỢNG WIDGET (BASE & PM WIDGETS) ==========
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

# Tiền tố tên tự sinh cho các Widget mô hình (PM Prefixes)
PM_PREFIX_CONSTANT = "c"
PM_PREFIX_FUNCTION = "f"
PM_PREFIX_ACCUMULATE = "a"
PM_PREFIX_VARIATION = "v"
PM_PREFIX_MEASURE = "m"
PM_PREFIX_ADOPT = "ad"
PM_PREFIX_STEER = "st"
PM_PREFIX_TRIGGER = "tr"

# Giá trị thuộc tính mặc định của các Widget mô hình
DEFAULT_CONSTANT_VALUE = 1.0
DEFAULT_FUNCTION_FORMULA = "x"
DEFAULT_ACCUMULATE_INITIAL = 0.0

# Định dạng đồ họa vector cho khối Node mô hình (PM Widgets Authentic Vector - JPAKMA)
PM_COLOR_FILL = "#FFFFFF"            # Nền trắng sạch tinh tế chuẩn JPAKMA
PM_COLOR_BORDER = "#0066CC"          # Viền xanh kỹ thuật chuẩn
PM_BORDER_WIDTH = 2.0                # Độ dày nét vẽ viền khối 2px
PM_TERMINAL_COLOR_IN = "#EF4444"     # Cổng vào (Input Terminal) màu đỏ
PM_TERMINAL_COLOR_OUT = "#10B981"    # Cổng ra (Output Terminal) màu xanh lá
PM_TERMINAL_RADIUS = 3.5             # Bán kính điểm chốt cổng kết nối

# Kích thước chuẩn các khối PM (Size 1)
PM_CONSTANT_SIZE = 36.0              # Đường kính hình tròn Constant
PM_FUNCTION_WIDTH = 54.0             # Chiều rộng khối Function
PM_FUNCTION_HEIGHT = 36.0            # Chiều cao khối Function
PM_CUMULATE_WIDTH = 68.0             # Chiều rộng khối Tích phân (Cumulate)
PM_CUMULATE_HEIGHT = 36.0            # Chiều cao khối Tích phân
PM_VARIATION_WIDTH = 64.0            # Chiều rộng khối Biến thiên
PM_VARIATION_HEIGHT = 36.0           # Chiều cao khối Biến thiên
PM_GENERIC_SIZE = 36.0               # Kích thước khối mặc định (Measure, Adopt, Steer, Trigger)

# ========== 10. CẤU HÌNH MŨI TÊN LIÊN KẾT (EFFECT ARROW & RUBBERBAND) ==========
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

# Chốt bẻ góc đường nối (PylonWidget - Ánh xạ chuẩn từ PylonWidget.java)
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

# Cấu hình Nhãn tên thông minh di động (Smart Draggable Label - PMLabelItem)
LABEL_FONT_FAMILY = "Segoe UI"
LABEL_FONT_SIZE = 8
LABEL_COLOR_TEXT = "#0F172A"
LABEL_COLOR_BG = "#FFFFFF"
LABEL_COLOR_BORDER = "#CBD5E1"
LABEL_COLOR_SELECTED = "#0078D7"
LABEL_TETHER_COLOR = "#64748B"
ATTR_LABEL_POS = "label_pos"
ATTR_TOP_LABEL = "toplabel"
ATTR_BOTTOM_LABEL = "bottomlabel"
ATTR_LEFT_LABEL = "leftlabel"
ATTR_RIGHT_LABEL = "rightlabel"
ATTR_VALUE = "value"
ATTR_COLOR = "color"
ATTR_FILL_COLOR = "fill_color"

# ========== 11. CẤU HÌNH HỘP THOẠI THUỘC TÍNH (PROPERTIES DIALOGS) ==========
DLG_DEFAULT_WIDTH = 450           # Chiều rộng mặc định của hộp thoại thuộc tính
DLG_DEFAULT_HEIGHT = 400          # Chiều cao mặc định của hộp thoại thuộc tính
DLG_HEADER_ICON_SIZE = 32         # Kích thước icon hiển thị ở tiêu đề dialog

# Nhãn nút bấm chuẩn trong Dialog
BTN_OK = "OK"
BTN_CANCEL = "Cancel"
BTN_HELP = "Help"

# Kiểu dáng CSS chuẩn cho Dialog (Khuyến nghị chuyển sang dùng resources/style/dialog.qss)
DLG_STYLE_TYPE_LABEL = ""  # Sử dụng QLabel#dialogTypeLabel trong dialog.qss
DLG_STYLE_DEP_LABEL = ""   # Sử dụng QLabel#dialogDepLabel trong dialog.qss

# Nhãn các nhóm thông tin (Group Titles)
GRP_GENERAL = "General"
GRP_PARAMETERS = "Parameters"
GRP_CONNECTED_INPUTS = "Connected Inputs"

# Nhãn các trường nhập liệu chuẩn
LBL_OBJECT = "Object:"
LBL_TYPE = "Type:"
LBL_NAME = "Name:"
LBL_DESCRIPTION = "Description:"
LBL_VALUE = "Value:"
LBL_UNIT = "Unit:"
LBL_FORMULA = "Formula:"
LBL_OUTPUT_ANIMATION = "Output in animation"
LBL_INPUTS_DEPENDENCIES = "Connected Inputs (Dependencies):"
LBL_AVAILABLE_INPUTS = "Available input variables:"
LBL_NO_INPUTS = "None (No inputs connected)"

# Nhãn chuyên biệt cho từng loại PMDialog
LBL_RATE_OF_CHANGE = "Rate of change (dx/dt):"
LBL_INITIAL_VALUE = "Initial value (x₀):"
LBL_VARIATION_NAME = "Variation variable name:"
LBL_SENSOR_INPUT = "Sensor Input:"
LBL_ADOPT_VARIABLE = "Adopt Variable:"
LBL_CONTROL_SIGNAL = "Control Signal:"
LBL_TRIGGER_CONDITION = "Trigger Condition:"
LBL_ACTION_SCRIPT = "Action Script:"

# Danh sách cổng cảm biến đầu vào (PMMeasureWidget)
MEASURE_CHANNELS = [
    "Channel 1 (Analog)",
    "Channel 2 (Analog)",
    "DIG/SONIC 1 (Motion)",
    "DIG/SONIC 2 (Photogate)",
    "Internal Timer (Clock)"
]

# Hộp thoại Kiểm tra Tính Nhất quán (PMConsistencyDialog)
TITLE_CONSISTENCY_FAILED = "Consistency test failed"
TITLE_CONSISTENCY_HELP = "Consistency Test Help"
LBL_CONSISTENCY_CIRCULAR = "Circular statements:"
LBL_CONSISTENCY_TIME = "Time inconsistencies:"
LBL_CONSISTENCY_SYNTAX = "Syntax errors:"
LBL_CONSISTENCY_ADOPT = "Value adoption error:"
MSG_CONSISTENCY_HELP = (
    "<b>Consistency Test Details:</b><br><br>"
    "• <b>Circular statements</b>: Algebraic feedback loops between functions without an accumulator/integrator.<br>"
    "• <b>Time inconsistencies</b>: Inconsistent time indexes across connected differential variables.<br>"
    "• <b>Syntax errors</b>: Formula parse errors in functions or accumulator rates.<br>"
    "• <b>Value adoption error</b>: Mismatched source/target data connections in Adopt widgets."
)

# Menu ngữ cảnh chuẩn cho Widget
MENU_PROPERTIES = "Properties..."
MENU_DELETE = "Delete"

# ========== 12. CẤU HÌNH ĐIỂM NEO RESIZE (RESIZE HANDLES) ==========
RESIZE_HANDLE_SIZE = 7.0           # Kích thước ô vuông điểm neo resize
RESIZE_HANDLE_MARGIN = 4.0         # Khoảng lề mở rộng boundingRect chống bóng vệt mờ
COLOR_HANDLE_FILL = "#ffffff"      # Màu tô nền điểm neo
COLOR_HANDLE_BORDER = "#0055cc"    # Màu viền điểm neo
HANDLE_BORDER_WIDTH = 1.2          # Độ dày viền điểm neo
SHAPE_MIN_WIDTH = 24.0             # Chiều rộng tối thiểu khi co giãn hình khối
SHAPE_MIN_HEIGHT = 16.0            # Chiều cao tối thiểu khi co giãn hình khối

# ========== 13. CẤU HÌNH HÌNH KHỐI HOẠT HỌA (ANIMATION SHAPES) ==========
# Phông chữ chuẩn cho các Shape
SHAPE_FONT_FAMILY = "Segoe UI"
SHAPE_FONT_SIZE_BOLD = 8
SHAPE_FONT_SIZE_TITLE = 9

# Tiền tố tên tự sinh cho Shapes
SHAPE_PREFIX_RECT = "rect"
SHAPE_PREFIX_OVAL = "ball"
SHAPE_PREFIX_SPRING = "spring"
SHAPE_PREFIX_ARROW = "arrow"
SHAPE_PREFIX_VECTOR = "v"
SHAPE_PREFIX_BAR = "bar"
SHAPE_PREFIX_TEXT = "text"

# RectWidget
RECT_DEFAULT_WIDTH = 100.0
RECT_DEFAULT_HEIGHT = 60.0
RECT_COLOR_FILL = "#EEF2FC"
RECT_COLOR_BORDER = "#3366CC"
RECT_BORDER_WIDTH = 1.5
RECT_CORNER_RADIUS = 4.0

# OvalWidget
OVAL_DEFAULT_WIDTH = 80.0
OVAL_DEFAULT_HEIGHT = 80.0
OVAL_COLOR_FILL = "#E8F5E9"
OVAL_COLOR_BORDER = "#2E7D32"
OVAL_BORDER_WIDTH = 1.5

# SpringWidget
SPRING_DEFAULT_WIDTH = 120.0
SPRING_DEFAULT_HEIGHT = 40.0
SPRING_COLOR = "#D97706"
SPRING_WIDTH = 2.2
SPRING_DEFAULT_COILS = 6
SPRING_LEAD_OFFSET = 12.0

# ArrowWidget (Fat block arrow - fatarrow.gif)
ARROW_DEFAULT_WIDTH = 110.0
ARROW_DEFAULT_HEIGHT = 36.0
ARROW_SHAPE_COLOR_FILL = "#4F46E5"
ARROW_SHAPE_COLOR_BORDER = "#312E81"
ARROW_SHAPE_BORDER_WIDTH = 1.5
ARROW_HEAD_MAX_LEN = 28.0

# VectorWidget (Thin force/velocity vector - simplearrow.gif)
VECTOR_DEFAULT_WIDTH = 110.0
VECTOR_DEFAULT_HEIGHT = 28.0
VECTOR_COLOR_LINE = "#2563EB"
VECTOR_COLOR_HEAD = "#1D4ED8"
VECTOR_LINE_WIDTH = 2.4
VECTOR_HEAD_SIZE = 11.0

# BarWidget (Solid bar / ruler - bar.gif)
BAR_DEFAULT_WIDTH = 120.0
BAR_DEFAULT_HEIGHT = 20.0
BAR_COLOR_FILL = "#F1F5F9"
BAR_COLOR_BORDER = "#475569"
BAR_BORDER_WIDTH = 1.5

# TextWidget (Note text on canvas - text.gif & textarea.gif)
TEXT_DEFAULT_WIDTH = 120.0
TEXT_DEFAULT_HEIGHT = 32.0
TEXT_COLOR_BG = "#FFFFFF"
TEXT_COLOR_BORDER = "#94A3B8"
TEXT_COLOR_TEXT = "#0F172A"
TEXT_DEFAULT_CONTENT = "Text Note"

# ========== 14. CẤU HÌNH ĐỒNG HỒ ĐO LƯỜNG (ANIMATION GAUGES) ==========
# Tiền tố tên tự sinh cho Gauges
GAUGE_PREFIX_ANALOG = "gauge"
GAUGE_PREFIX_DIGITAL = "dig"
GAUGE_PREFIX_THERM = "therm"

# AnalogGaugeWidget
ANALOG_DEFAULT_WIDTH = 130.0
ANALOG_DEFAULT_HEIGHT = 100.0
ANALOG_DEFAULT_VALUE = 25.0
ANALOG_DEFAULT_MIN = 0.0
ANALOG_DEFAULT_MAX = 100.0
ANALOG_DEFAULT_UNIT = "V"
ANALOG_DEFAULT_TICK_SPACING = 10.0
ANALOG_DEFAULT_MAJOR_TICKS = 2
ANALOG_SPAN_ANGLE = 120.0
ANALOG_START_ANGLE = 150.0
ANALOG_COLOR_BG = "#F8FAFC"
ANALOG_COLOR_BORDER = "#CBD5E1"
ANALOG_COLOR_NEEDLE = "#DC2626"
ANALOG_COLOR_PIVOT = "#1E293B"
ANALOG_COLOR_TICK_MAJOR = "#1E293B"
ANALOG_COLOR_TICK_MINOR = "#64748B"
ANALOG_COLOR_TEXT = "#334155"
ANALOG_COLOR_LABEL = "#0F172A"
ANALOG_FONT_FAMILY = "Segoe UI"
ANALOG_FONT_SIZE_TICK = 7
ANALOG_FONT_SIZE_LABEL = 8

# DigitGaugeWidget
DIGIT_DEFAULT_WIDTH = 110.0
DIGIT_DEFAULT_HEIGHT = 48.0
DIGIT_DEFAULT_VALUE = 24.50
DIGIT_DEFAULT_UNIT = "m/s"
DIGIT_COLOR_BG = "#0F172A"
DIGIT_COLOR_BORDER = "#334155"
DIGIT_COLOR_SCREEN = "#020617"
DIGIT_COLOR_TEXT = "#10B981"
DIGIT_COLOR_INNER_BORDER = "#1E293B"
DIGIT_COLOR_LABEL = "#94A3B8"
DIGIT_FONT_FAMILY = "Consolas"
DIGIT_FONT_SIZE = 15
DIGIT_FONT_FAMILY_LABEL = "Segoe UI"
DIGIT_FONT_SIZE_LABEL = 7

# ThermometerWidget
THERM_DEFAULT_WIDTH = 64.0
THERM_DEFAULT_HEIGHT = 130.0
THERM_DEFAULT_VALUE = 37.0
THERM_DEFAULT_MIN = 0.0
THERM_DEFAULT_MAX = 100.0
THERM_DEFAULT_UNIT = "°C"
THERM_COLOR_BG = "#F8FAFC"
THERM_COLOR_BORDER = "#CBD5E1"
THERM_COLOR_TUBE = "#E2E8F0"
THERM_COLOR_TUBE_BORDER = "#94A3B8"
THERM_COLOR_MERCURY = "#E11D48"
THERM_COLOR_BULB_BORDER = "#BE123C"
THERM_COLOR_TICK = "#475569"
THERM_COLOR_TICK_TEXT = "#1E293B"
THERM_COLOR_HEADER = "#0F172A"
THERM_TUBE_WIDTH = 6.0
THERM_BULB_RADIUS = 8.0
THERM_NUM_TICKS = 5
THERM_FONT_FAMILY = "Segoe UI"
THERM_FONT_SIZE_TICK = 7
THERM_FONT_SIZE_HEADER = 7

# ========== 15. CẤU HÌNH CÁC ĐIỀU KHIỂN NHẬP LIỆU (INPUT CONTROLS) ==========
INPUT_PREFIX_BUTTON = "btn"
BUTTON_DEFAULT_WIDTH = 90.0
BUTTON_DEFAULT_HEIGHT = 32.0
BUTTON_COLOR_BG = "#F1F5F9"
BUTTON_COLOR_BORDER = "#64748B"
BUTTON_COLOR_TEXT = "#0F172A"
BUTTON_GRADIENT_TOP = "#FFFFFF"
BUTTON_GRADIENT_MID = "#F8FAFC"
BUTTON_GRADIENT_BOT = "#E2E8F0"
BUTTON_PRESSED_TOP = "#CBD5E1"
BUTTON_PRESSED_BOT = "#F1F5F9"
BUTTON_BEVEL_LIGHT = "#FFFFFF"
BUTTON_BEVEL_SHADOW = "#94A3B8"
BUTTON_CORNER_RADIUS = 4.0

INPUT_PREFIX_SCROLLBAR = "scroll"
SCROLLBAR_DEFAULT_WIDTH = 36.0
SCROLLBAR_DEFAULT_HEIGHT = 64.0
SCROLLBAR_COLOR_TRACK = "#F1F5F9"
SCROLLBAR_COLOR_THUMB_TOP = "#EAF2FA"
SCROLLBAR_COLOR_THUMB_MID = "#DBEAF8"
SCROLLBAR_COLOR_THUMB_BOT = "#C2DAF2"
SCROLLBAR_COLOR_THUMB_BORDER = "#6B94C2"
SCROLLBAR_COLOR_GRIP = "#5A81B2"
SCROLLBAR_COLOR_BORDER = "#64748B"
SCROLLBAR_COLOR_ARROW = "#0F172A"

# --- ScrollBar Dialog & Attributes (Ánh xạ từ ScrollBarDialogSheet.java & ScrollbarWidget.java) ---
ATTR_SB_MIN = "min"
ATTR_SB_MAX = "max"
ATTR_SB_INC = "increment"
ATTR_SB_MIN_LABEL = "minlabel"
ATTR_SB_MAX_LABEL = "maxlabel"
ATTR_SB_VALUE_LABEL = "valuelabel"
ATTR_SB_MIN_LABEL_PRE = "minlabelpre"
ATTR_SB_MIN_LABEL_POST = "minlabelpost"
ATTR_SB_MAX_LABEL_PRE = "maxlabelpre"
ATTR_SB_MAX_LABEL_POST = "maxlabelpost"
ATTR_SB_VALUE_LABEL_PRE = "valuelabelpre"
ATTR_SB_VALUE_LABEL_POST = "valuelabelpost"
ATTR_SB_INTVALUE = "intvalue"
ATTR_SB_RANGE_FORMAT = "rangeformat"
ATTR_VALUE = "value"
ATTR_VALUE_0 = "value0"
ATTR_VALUE_1 = "value1"
ATTR_TARGET_0 = "target0"
ATTR_TARGET_1 = "target1"
ATTR_TARGET_VAR = "targetVar"

TAB_SCROLLBAR_RANGE = "Range"
LBL_SB_MIN = "Minimum:"
LBL_SB_MAX = "Maximum:"
LBL_SB_INC = "Increment:"
GRP_SB_RANGE = "Dải giá trị (Range)"
GRP_SB_LABELS = "Nhãn hiển thị (Labels)"
CHK_SB_MIN_LABEL = "Minimum"
CHK_SB_MAX_LABEL = "Maximum"
CHK_SB_VALUE_LABEL = "Value"
LBL_SB_PRE = "Tiền tố:"
LBL_SB_POST = "Hậu tố:"

# --- Button Group Dialog & Attributes (Ánh xạ từ ButtonGroupSheet.java & ButtonGroupWidget.java) ---
TAB_BUTTON_GROUP = "Options"
GRP_BG_ITEMS = "Danh sách tùy chọn (Options)"
GRP_BG_EDIT = "Nội dung tùy chọn đang chọn"
BTN_BG_CREATE = "+ Thêm mục"
BTN_BG_REMOVE = "- Xóa mục"
BTN_BG_UP = "▲ Lên"
BTN_BG_DOWN = "▼ Xuống"
LBL_BG_ITEM_TEXT = "Nhãn tùy chọn:"

# ========== 16. CẤU HÌNH ĐỒ THỊ VÀ 3D (GRAPH & PLOTTER3D) ==========
GRAPH_PREFIX = "graph"
GRAPH_DEFAULT_WIDTH = 220.0
GRAPH_DEFAULT_HEIGHT = 150.0
GRAPH_DEFAULT_CURVE_COLOR = "#0055CC"


# XML keys và cấu hình chi tiết cho GraphScale & GraphCurve (Ánh xạ từ GraphWidget.java, GraphScale.java, GraphCurve.java)
ATTR_NUM_SCALES = "numscales"
ATTR_NUM_CURVES = "numcurves"
ATTR_SCALE_PREFIX = "scale"
ATTR_CURVE_PREFIX = "curve"

ATTR_SCALE_ANAME = "aname"
ATTR_SCALE_XMIN = "xmin"
ATTR_SCALE_XMAX = "xmax"
ATTR_SCALE_XSTEP = "xstep"
ATTR_SCALE_YMIN = "ymin"
ATTR_SCALE_YMAX = "ymax"
ATTR_SCALE_YSTEP = "ystep"
ATTR_SCALE_POS_X_AXIS = "posxachse"
ATTR_SCALE_POS_Y_AXIS = "posyachse"
ATTR_SCALE_LABEL_X = "textx"
ATTR_SCALE_LABEL_Y = "texty"
ATTR_SCALE_SCHRIFT_X = "schriftxachse"
ATTR_SCALE_SCHRIFT_Y = "schriftyachse"
ATTR_SCALE_GRID_X = "gridx"
ATTR_SCALE_GRID_Y = "gridy"
ATTR_SCALE_GENTLE_GRID = "gentlegridon"
ATTR_SCALE_AUTOSCALING = "autoscaling"
ATTR_SCALE_AXES_COLOR = "axescolor"
ATTR_SCALE_GRID_COLOR = "gridcolor"
ATTR_SCALE_TEXT_COLOR = "textcolor"

ATTR_CURVE_ANAME = "aname"
ATTR_CURVE_ATTACHED_SCALE = "attachedscale"
ATTR_CURVE_LINES_ON = "lineson"
ATTR_CURVE_LINE_COLOR = "linecolor"
ATTR_CURVE_LINE_WIDTH = "linewidth"
ATTR_CURVE_DOT_SHAPE = "dotshape"
ATTR_CURVE_DOT_COLOR = "dotcolor"
ATTR_CURVE_DOT_SIZE = "dotsize"
ATTR_CURVE_TERM_X = "termxfunc"
ATTR_CURVE_TERM_Y = "termyfunc"

# Danh mục hình dạng điểm (Dot Shapes)
DOT_SHAPE_CIRCLE = 0
DOT_SHAPE_SQUARE = 1
DOT_SHAPE_CROSS = 2
DOT_SHAPE_PLUS = 3
DOT_SHAPE_STAR = 4
DOT_SHAPE_NAMES = ["Circle", "Square", "Cross", "Plus", "Star"]

# Cấu hình 3D Plotter (Plotter3DWidget.java & Engine3D.java)
PLOTTER3D_PREFIX = "plot3d"
PLOTTER3D_DEFAULT_WIDTH = 220.0
PLOTTER3D_DEFAULT_HEIGHT = 180.0
PLOTTER3D_MESH_SIZE = 1000
PLOTTER3D_DEFAULT_APERTURE = 1000.0
PLOTTER3D_DEFAULT_TICKS = 10
PLOTTER3D_DEFAULT_X = 10
PLOTTER3D_DEFAULT_Y = 10
PLOTTER3D_ORBIT_BTN_SIZE = 22.0
PLOTTER3D_ORBIT_BTN_MARGIN = 6.0
PLOTTER3D_ORBIT_BTN_RADIUS = 4.0
PLOTTER3D_ORBIT_BTN_TEXT = "3D"

# Chế độ vẽ đồ họa 3D (Engine3D.java)
ENGINE3D_WIREFRAME = 1
ENGINE3D_HIDDEN_LINE_REMOVAL = 2
ENGINE3D_FLAT_SHADING = 3

ATTR_PLOT3D_NUM_X = "numx"
ATTR_PLOT3D_NUM_Y = "numy"
ATTR_PLOT3D_PTARRAY_PREFIX = "ptarray"
ATTR_PLOT3D_DRAW_MODE = "drawmode"
PLOTTER3D_MODE_WIREFRAME = 0
PLOTTER3D_MODE_SURFACE = 1
PLOTTER3D_DEFAULT_NUM_X = 16
PLOTTER3D_DEFAULT_NUM_Y = 16
PLOTTER3D_ROT_X_DEFAULT = -35.0
PLOTTER3D_ROT_Z_DEFAULT = 35.0

# Màu sắc chiếu sáng và khung tọa độ 3D (Scale3D.java & Engine3D.java)
PLOTTER3D_COLOR_DARK_DEFAULT = "#1a1a1a"
PLOTTER3D_COLOR_LIGHT_DEFAULT = "#e6e6e6"
PLOTTER3D_COLOR_SCALE_DEFAULT = "#404040"

# Tiêu đề và nhãn hộp thoại Graph & Scale (GraphenPlotterSheet.java, SkalenProperties.java, GraphenProperties.java)
TAB_GRAPH_TITLE = "Graph"
TITLE_SCALE_PROPERTIES = "Properties of scale"
TITLE_GRAPH_PROPERTIES = "Properties of graph"
LBL_ATTACHED_SCALE = "Attached scale"
LBL_AUTOSCALING = "Autoscaling"
LBL_SHOW_GRID = "Show grid"
LBL_GENTLE_GRID = "Gentle grid"
LBL_SHOW_LINES = "Show lines"
LBL_DOT_SHAPE = "Dot shape"
LBL_DOT_SIZE = "Dot size"
LBL_LINE_WIDTH = "Line width"
LBL_FUNCTION_X = "Function x"
LBL_FUNCTION_Y = "Function y"
LBL_X_MIN = "x Minimum"
LBL_X_MAX = "x Maximum"
LBL_X_STEP = "x increment"
LBL_Y_MIN = "y Minimum"
LBL_Y_MAX = "y Maximum"
LBL_Y_STEP = "y increment"
LBL_AXES_COLOR = "Axes color"
LBL_GRID_COLOR = "Grid color"
LBL_TEXT_COLOR = "Text color"
LBL_NAME_SCALE = "Name of this scale"
LBL_NAME_GRAPH = "Name of graph"
LBL_SCALE_BOX = "Scale"
LBL_GRAPH_BOX = "Graph"
LBL_IDLE = "idle"


# ========== 17. CẤU HÌNH THIẾT LẬP DỰ ÁN & MÔ PHỎNG (SETTINGS MODEL) ==========
MODEL_SETTINGS = "__SETTINGS__"

# Tên các thuộc tính cấu hình trong XML/SettingsModel (Ánh xạ 1:1 SettingsModel.java)
ATTR_CORE_PROGRAM_OPTION = "coreProgramOption"  # 0: Euler, 1: Runge-Kutta 4
ATTR_TIME_STEP = "coreTimeStep"
ATTR_START_TIME = "coreStartTime"
ATTR_END_TIME = "coreEndTime"
ATTR_CORE_TIME_SPEED_UP = "coreTimeSpeedUp"
ATTR_PSEUDO_OPTION = "corePseudoOption"
ATTR_STEPS_OPTION = "coreStepsOption"
ATTR_STEPS = "coreSteps"
ATTR_BREAK_OPTION = "coreBreakOption"
ATTR_BREAK_CONDITION = "coreBreakCondition"
ATTR_IMPLICIT_VARIABLE = "implicitVariable"

ATTR_STAMP_STEP = "stampStep"
ATTR_STAMP_CLEAR = "stampClear"
ATTR_AUTO_SCRIPT = "autoScript"
ATTR_AUTO_START = "autoRun"

ATTR_SETUP_SCRIPT = "setupScript"
ATTR_UPDATE_SCRIPT = "updateScript"
ATTR_TIDYUP_SCRIPT = "tidyupScript"
ATTR_SUBS_SCRIPT = "subsScript"

ATTR_CANVAS_SIZE = "canvasSize"
ATTR_FRAME_SIZE = "frameSize"
ATTR_RESTORE_FRAME_SIZE = "restoreFrameSize"

ATTR_RUN_LOOP = "loopMode"
ATTR_MODEL_IN_ANIMATION = "modelInAnimation"

# Giá trị mặc định chuẩn Java JPAKMA
DEFAULT_SIM_PROGRAM_OPTION = 0       # 0: Euler, 1: Runge-Kutta 4
DEFAULT_SIM_START_TIME = "0.0"
DEFAULT_SIM_TIME_STEP = "0.1"
DEFAULT_SIM_END_TIME = "20.0"
DEFAULT_SIM_SPEED_UP = "1.0"
DEFAULT_SIM_IMPLICIT_VAR = "t"
DEFAULT_SIM_STAMP_STEP = 10

# ========== 18. HỘP THOẠI THUỘC TÍNH HOẠT HỌA (PROPERTY DIALOG & SHEETS) ==========
# Tiêu đề và nút bấm
BTN_INPUT_ASSISTANCE = "Input assistance"
TITLE_PROPERTIES_OF = "Properties of "

# Tên các Tab thuộc tính (Property Sheets)
TAB_LOCATION = "Location"
TAB_ANGLE = "Angle"
TAB_COLOR = "Color"
TAB_TEXT = "Text"
TAB_VECTOR_TAIL = "Vector tail"
TAB_VECTOR_TIP = "Vector tip"
TAB_SPRING = "Spring"
TAB_COORDINATE_SYSTEM = "Coordinate system"

# Nhãn và trường dữ liệu
LBL_LOCATION = "Location"
LBL_SIZE = "Size"
LBL_COORD_X = "X"
LBL_COORD_Y = "Y"
LBL_WIDTH = "Width"
LBL_HEIGHT = "Height"
LBL_ANGLE_ROTATION = "Angle of rotation"
LBL_ANGLE_SHEAR = "Angle of shear"
LBL_SCALE_UNIT = "Scale Unit"
LBL_DEGREES = "Degrees"
LBL_RADIANS = "Radians"
LBL_FILL_COLOR = "Fill Color"
LBL_BORDER_COLOR = "Border Color"
LBL_OPACITY = "Opacity (Alpha)"
LBL_LINE_STYLE = "Line Style"
LINE_STYLE_SOLID = "Solid"
LINE_STYLE_DASH = "Dash"
LINE_STYLE_DOT = "Dot"
LBL_TEXT_CONTENT = "Text:"
LBL_SCRIPT_MODE = "Script mode"
LBL_SEGMENTS = "Segments"
LBL_COIL_WIDTH = "Coil Width"
LBL_MORE_PROPERTIES = "More properties:"

# Thuộc tính XML động học trong WidgetModel (Ánh xạ 1:1 Java JPAKMA)
ATTR_TERM_X = "xterm"
ATTR_TERM_Y = "yterm"
ATTR_TERM_WIDTH = "widthterm"
ATTR_TERM_HEIGHT = "heightterm"
ATTR_TERM_ANGLE = "angleterm"
ATTR_TERM_SHEAR_ANGLE = "shearterm"
ATTR_SHEAR_ANGLE = "shearangle"
ATTR_ROTATE_POINT = "RotatePoint"

ATTR_START_X_TERM = "xstartterm"
ATTR_START_Y_TERM = "ystartterm"
ATTR_END_X_TERM = "xendterm"
ATTR_END_Y_TERM = "yendterm"
ATTR_TERM_X_START = "xstartterm"
ATTR_TERM_Y_START = "ystartterm"
ATTR_TERM_X_END = "xendterm"
ATTR_TERM_Y_END = "yendterm"
ATTR_TERM_LENGTH = "lengthterm"
ATTR_TERM_VALUE = "valueterm"
ATTR_COORDSYS = "coordsys"
ATTR_IS_POLAR = "ispolarused"
ATTR_FROM = "from"
ATTR_TO = "to"
TARGET_CENTER = "$center$"

ATTR_BREADTH = "breadth"
ATTR_SEGMENTS = "segments"
ATTR_BORDER = "border"
ATTR_BORDER_COLOR = "bordercolor"
ATTR_TEXT = "text"
ATTR_TEXT_SCRIPT = "text-script"
ATTR_TEXT_TERM = "textterm"
ATTR_COLOR_SCRIPT = "color-script"
ATTR_COLOR_TERM = "colorterm"
ATTR_COLOR_R_SCRIPT = "colorr-script"
ATTR_COLOR_G_SCRIPT = "colorg-script"
ATTR_COLOR_B_SCRIPT = "colorb-script"
ATTR_RIGID_CONNECTION = "rigidconnection"
ATTR_DASHES = "dashes"
ATTR_ALPHA = "alpha"

# Các khóa thuộc tính hình học và kiểu dáng cơ sở
ATTR_NAME = "name"
ATTR_X = "x"
ATTR_Y = "y"
ATTR_WIDTH = "width"
ATTR_HEIGHT = "height"
ATTR_ANGLE = "angle"
ATTR_COLOR = "color"
ATTR_ZORDER = "zorder"
ATTR_HIDDEN = "hidden"
ATTR_TARGET_NAME = "targetName"
ATTR_TARGET_KEY = "targetKey"
ATTR_TARGET_COUNT = "targetCount"
ATTR_CLASS = "__CLASS__"
ATTR_CLASS_NAME = "className"
ATTR_PID = "__PID__"

# ========== 19. HẰNG SỐ XOAY VÀ ĐIỂM MÚT VECTOR (ROTATION & ARROW MODIFIER) ==========
MENU_ROTATE = "Rotate"
MENU_EXIT_ROTATE = "Exit Rotate"

# Điểm nóng tương tác (Hotspots - Ánh xạ 1:1 từ Java RotateModifier & ArrowWidgetModifier)
HOTSPOT_NONE = 0
HOTSPOT_HAND = 1
HOTSPOT_CENTER = 2
HOTSPOT_FROM = 1
HOTSPOT_TO = 2

# Thông số hình học và thẩm mỹ RotateModifier (Drehzentrum & Anfasser)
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

# Thông số hình học và thẩm mỹ ArrowWidgetModifier (2 điểm mút vector)
ARROW_HANDLE_SIZE = 12
ARROW_HANDLE_BORDER_WIDTH = 2.0
COLOR_ARROW_HANDLE_FILL = "#FFFFFF"
COLOR_ARROW_HANDLE_BORDER = "#1565C0"
COLOR_ARROW_HANDLE_ACTIVE = "#E53935"

# ========== 20. HẰNG SỐ 14 WIDGETS HOẠT HỌA CHUYÊN BIỆT (ANIMATION WIDGETS) ==========
# --- Tiền tố tên tự sinh (Widget Prefixes) ---
INPUT_PREFIX_CHOICE = "choice"
INPUT_PREFIX_OPTION = "opt"
INPUT_PREFIX_TOUCHPAD = "pad"
INPUT_PREFIX_EDIT = "edit"

SHAPE_PREFIX_LABEL_RECT = "lrect"
SHAPE_PREFIX_POLYGON = "poly"
SHAPE_PREFIX_CHAIN_VECTOR = "cvector"
SHAPE_PREFIX_MULTI_VECTOR = "mvector"
SHAPE_PREFIX_TEXTAREA = "textarea"

GAUGE_PREFIX_PIN = "pin"
GAUGE_PREFIX_LINEAR = "lingauge"
GAUGE_PREFIX_COORD = "coord"
GAUGE_PREFIX_MOUSE = "mouse"
GAUGE_PREFIX_IMAGE = "img"

# --- Nhóm 1: Input Controls ---
CHOICE_DEFAULT_WIDTH = 130.0
CHOICE_DEFAULT_HEIGHT = 80.0
CHOICE_COLOR_BG = "#F8FAFC"
CHOICE_COLOR_BORDER = "#CBD5E1"
CHOICE_COLOR_TEXT = "#0F172A"

OPTION_DEFAULT_WIDTH = 130.0
OPTION_DEFAULT_HEIGHT = 80.0
OPTION_COLOR_BG = "#F8FAFC"
OPTION_COLOR_BORDER = "#CBD5E1"
OPTION_COLOR_TEXT = "#0F172A"

TOUCHPAD_DEFAULT_WIDTH = 120.0
TOUCHPAD_DEFAULT_HEIGHT = 120.0
TOUCHPAD_MIN_X = -1.0
TOUCHPAD_MAX_X = 1.0
TOUCHPAD_MIN_Y = -1.0
TOUCHPAD_MAX_Y = 1.0
TOUCHPAD_COLOR_BG = "#F1F5F9"
TOUCHPAD_COLOR_BORDER = "#64748B"
TOUCHPAD_COLOR_GRID = "#CBD5E1"
TOUCHPAD_COLOR_CROSS = "#DC2626"

EDIT_DEFAULT_WIDTH = 110.0
EDIT_DEFAULT_HEIGHT = 28.0
EDIT_COLOR_BG = "#FFFFFF"
EDIT_COLOR_BORDER = "#94A3B8"
EDIT_COLOR_TEXT = "#0F172A"

# Các thuộc tính Input Controls
ATTR_BUTTON = "button"
ATTR_XMIN = "xmin"
ATTR_XMAX = "xmax"
ATTR_YMIN = "ymin"
ATTR_YMAX = "ymax"
ATTR_XINC = "xinc"
ATTR_YINC = "yinc"
ATTR_GRID = "grid"
ATTR_FETCHED = "fetched"

# --- Nhóm 2: Advanced Shapes ---
LABEL_RECT_DEFAULT_WIDTH = 100.0
LABEL_RECT_DEFAULT_HEIGHT = 60.0
ATTR_LEFT_LABEL = "leftlabel"
ATTR_RIGHT_LABEL = "rightlabel"

POLYGON_DEFAULT_WIDTH = 100.0
POLYGON_DEFAULT_HEIGHT = 80.0
POLYGON_COLOR_FILL = "#EFF6FF"
POLYGON_COLOR_BORDER = "#2563EB"
POLYGON_BORDER_WIDTH = 1.8
ATTR_POINTS_COUNT = "pointsCount"
ATTR_IS_CLOSED = "isclosed"

CHAIN_VECTOR_DEFAULT_WIDTH = 120.0
CHAIN_VECTOR_DEFAULT_HEIGHT = 60.0
ATTR_SUM_VECTOR = "sumVector"
ATTR_SUM_COLOR = "sumColor"
CHAIN_VECTOR_SUM_COLOR = "#DC2626"

MULTI_VECTOR_DEFAULT_WIDTH = 140.0
MULTI_VECTOR_DEFAULT_HEIGHT = 50.0
ATTR_FROM_X = "x1"
ATTR_FROM_Y = "y1"
ATTR_TO_X = "x2"
ATTR_TO_Y = "y2"
ATTR_ALIGNMENT = "alignment"
ATTR_REL_ANGLES = "relativeAngles"
ATTR_RELATIVE = "relative"
ATTR_FOOT_LINE = "footLine"
ATTR_HEAD_LINE = "headLine"
ATTR_FOOT_COLOR = "footColor"
ATTR_HEAD_COLOR = "headColor"
MULTI_VECTOR_FOOT_COLOR = "#0F172A"
MULTI_VECTOR_HEAD_COLOR = "#DC2626"
ATTR_COUNT = "count"
ATTR_WEIGHT = "weight"
ATTR_STYLE = "style"
MULTI_VECTOR_STYLE_PLAIN = 0
MULTI_VECTOR_STYLE_ARROW = 1
MULTI_VECTOR_STYLE_BALL = 2

TEXTAREA_DEFAULT_WIDTH = 140.0
TEXTAREA_DEFAULT_HEIGHT = 80.0
TEXTAREA_COLOR_BG = "#FFFFFF"
TEXTAREA_COLOR_BORDER = "#CBD5E1"
TEXTAREA_COLOR_TEXT = "#0F172A"
ATTR_HTML = "html"
ATTR_ALIGN = "align"

# --- Nhóm 3: Gauges & Measurement ---
PIN_DIAMETER = 18.0
PIN_COLOR_DEFAULT = "#ECBE12"
PIN_COLOR_BORDER = "#000000"
PIN_COLOR_CENTER = "#1E293B"
ATTR_RIGID_CONNECTION = "rigidconnection"

LINEAR_GAUGE_DEFAULT_WIDTH = 150.0
LINEAR_GAUGE_DEFAULT_HEIGHT = 50.0
LINEAR_GAUGE_MIN = 0.0
LINEAR_GAUGE_MAX = 100.0
LINEAR_GAUGE_COLOR_BG = "#F8FAFC"
LINEAR_GAUGE_COLOR_BORDER = "#CBD5E1"
LINEAR_GAUGE_COLOR_BAR = "#3B82F6"
LINEAR_GAUGE_COLOR_NEEDLE = "#DC2626"

COORD_DEFAULT_WIDTH = 120.0
COORD_DEFAULT_HEIGHT = 120.0
COORD_COLOR_AXIS = "#16A34A"
COORD_COLOR_BG = "#FFFFFF"
COORD_COLOR_BORDER = "#94A3B8"
ATTR_XRANGE = "xrange"
ATTR_YRANGE = "yrange"
ATTR_XDIRECTION = "xdirection"
ATTR_YDIRECTION = "ydirection"

MOUSE_MEASURE_DEFAULT_SIZE = 32.0
MOUSE_MEASURE_COLOR_BG = "#F1F5F9"
MOUSE_MEASURE_COLOR_BORDER = "#64748B"

IMAGE_DEFAULT_WIDTH = 120.0
IMAGE_DEFAULT_HEIGHT = 90.0
IMAGE_COLOR_DUMMY_CROSS = "#DC2626"
IMAGE_COLOR_DUMMY_BG = "#F8FAFC"
IMAGE_COLOR_DUMMY_BORDER = "#EF4444"
ATTR_IMAGE_URL = "image"
ATTR_IMAGE_DATA = "embedded"
ATTR_ZIP_URL = "ziparchive"
ATTR_IMAGE_SIG_INDEX = "index"

# ========== 21. HẰNG SỐ CỬA SỔ PHỤ TRỢ & CẤU HÌNH DỰ ÁN (WCC, GROUPS, PROJECT OPTIONS) ==========
# --- WidgetControlFrame (Object Control Center) ---
WCC_FRAME_TITLE = "Object Control Center"
WCC_DEFAULT_WIDTH = 460
WCC_DEFAULT_HEIGHT = 320
WCC_COLUMNS = ["Object", "Class", "Visible", "Locked", "Z-Order"]
WCC_COL_WIDTH_VIS = 60
WCC_COL_WIDTH_LOCK = 60
WCC_COL_WIDTH_Z = 60
WCC_COLOR_CLASS_TEXT = "#64748B"
WCC_BTN_BRING_FRONT = "▲ Bring Front"
WCC_BTN_SEND_BACK = "▼ Send Back"
WCC_BTN_TOGGLE_VIS = "Visible"
WCC_BTN_TOGGLE_LOCK = "Lock"
WCC_BTN_PROPS = "Props"
WCC_TIP_BRING_FRONT = "Đưa đối tượng lên lớp trên cùng (Bring to Front)"
WCC_TIP_SEND_BACK = "Đưa đối tượng xuống lớp dưới cùng (Send to Back)"
WCC_TIP_TOGGLE_VIS = "Bật / tắt hiển thị đối tượng đang chọn"
WCC_TIP_TOGGLE_LOCK = "Khóa / mở khóa di chuyển đối tượng đang chọn"
WCC_TIP_PROPS = "Mở hộp thoại thuộc tính của đối tượng đang chọn"

# --- GroupFrame (Group List) ---
GROUP_FRAME_TITLE = "Group List"
GROUP_DEFAULT_WIDTH = 420
GROUP_DEFAULT_HEIGHT = 300
GROUP_COLUMNS = ["Group Name", "Items", "Visible", "Locked"]
GROUP_COL_WIDTH_VIS = 60
GROUP_COL_WIDTH_LOCK = 60
GROUP_DEFAULT_PREFIX = "Group "
GROUP_BTN_ADD = "+ Add Group"
GROUP_BTN_REMOVE = "- Ungroup"
GROUP_BTN_SELECT_MEMBERS = "Select Members"
GROUP_TIP_ADD = "Tạo nhóm mới từ các đối tượng đang được chọn trên Canvas"
GROUP_TIP_REMOVE = "Xóa nhóm đang chọn (không xóa đối tượng)"
GROUP_TIP_SELECT_MEMBERS = "Chọn đồng loạt tất cả đối tượng trong nhóm này trên Canvas"

# --- ProjectOptionsDialog ---
PROJECT_OPTIONS_TITLE = "Project options"
PROJECT_OPTIONS_MIN_WIDTH = 480
PROJECT_OPTIONS_TAB_GENERAL = "General"
PROJECT_OPTIONS_TAB_CALC = "Calculation"

GRP_LOADING = "Loading"
LBL_RUN_IMMEDIATELY = "Start script on load"
LBL_REMEMBER_SIZE = "Restore window size"

GRP_SCRIPT = "Script"
LBL_AUTO_SCRIPT = "Model-based script generation"
LBL_LOOPED_EXECUTION = "Looped execution:"
LOOP_MODE_SINGLE = "single run"
LOOP_MODE_ENDLESS = "endless"

GRP_STAMPING = "Stamping"
LBL_EVERY = "every"
LBL_STEPS = "steps"
LBL_STAMP_CLEAR = "Clear on start"

GRP_MODELING = "Modeling"
LBL_MODEL_IN_ANIMATION = "Model in animation panel"
TIP_MODEL_IN_ANIMATION = "Show PM Model nodes palette in Tab Animation"

GRP_SOLVER_METHOD = "Integration method"
SOLVER_EULER = "Euler"
SOLVER_EULER_ENHANCED = "Euler, enhanced"
SOLVER_RUNGE_KUTTA = "Runge-Kutta"

GRP_TIME_SETTINGS = "Time settings"
LBL_START_TIME = "Start value t0:"
LBL_TIME_STEP = "Increment dt:"
LBL_END_TIME = "tEnde:"
LBL_TIME_SPEED_UP = "Time speed-up:"

GRP_BREAK_CONDITION = "Break condition"
LBL_BREAK_END = "t > tEnde"
LBL_BREAK_COND = "Condition"

GRP_IMPLICIT_VAR = "Implicit variable"
LBL_TIME_VAR = "Time variable:"

# --- FarbSheet & PropertyDialog Constants ---
SWATCH_PALETTE_COLORS = [
    "#FFFFFF", "#E2E8F0", "#94A3B8", "#1E293B",
    "#EF4444", "#F97316", "#FBBF24", "#10B981",
    "#06B6D4", "#3B82F6", "#8B5CF6", "#EC4899"
]
DEFAULT_FILL_COLOR = "#3B82F6"
DEFAULT_BORDER_COLOR = "#1D4ED8"
LINE_STYLE_SOLID = "Solid"
LINE_STYLE_DASH = "Dash"
LINE_STYLE_DOT = "Dot"
LINE_STYLE_DASHDOT = "DashDot"
LINE_STYLES = [LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT, LINE_STYLE_DASHDOT]

PROPERTY_DIALOG_FRONT = 1
PROPERTY_DIALOG_BACK = 0
ATTR_SCRIPT_SUFFIX = "-script"

# ========== 22. HẰNG SỐ MÀU SẮC ĐỒ HỌA BỔ SUNG (EXTENDED GRAPHICS COLORS) ==========
GRAPH_COLOR_BG = "#F8FAFC"
GRAPH_COLOR_BORDER = "#CBD5E1"
GRAPH_COLOR_GRID = "#E2E8F0"
GRAPH_COLOR_AXIS = "#475569"
GRAPH_COLOR_TEXT = "#64748B"
GRAPH_COLOR_CURVE_DEFAULT = "#0055CC"

PLOTTER3D_COLOR_BG = "#F8FAFC"
PLOTTER3D_COLOR_BORDER = "#CBD5E1"
PLOTTER3D_COLOR_GRID = "#E2E8F0"
PLOTTER3D_COLOR_AXIS_X = "#EF4444"
PLOTTER3D_COLOR_AXIS_Y = "#10B981"
PLOTTER3D_COLOR_AXIS_Z = "#3B82F6"
PLOTTER3D_COLOR_CURVE_DEFAULT = "#8B5CF6"
PLOTTER3D_COLOR_MARKER_BG = "#EC4899"
PLOTTER3D_COLOR_MARKER_BORDER = "#FFFFFF"
PLOTTER3D_COLOR_TITLE = "#6366F1"
PLOTTER3D_ORBIT_BTN_BG_ACTIVE = "#0284C7"
PLOTTER3D_ORBIT_BTN_TEXT_ACTIVE = "#FFFFFF"
PLOTTER3D_ORBIT_BTN_BORDER_ACTIVE = "#38BDF8"
PLOTTER3D_ORBIT_BTN_BG_INACTIVE = "#F1F5F9"
PLOTTER3D_ORBIT_BTN_TEXT_INACTIVE = "#475569"
PLOTTER3D_ORBIT_BTN_BORDER_INACTIVE = "#CBD5E1"

COLOR_PM_LABEL_BG = "#EFF6FF"
COLOR_PM_LABEL_BORDER = "#38BDF8"
COLOR_CHECK_ACTIVE = "#2563EB"

LINEAR_GAUGE_COLOR_TICK_MAJOR = "#1E293B"
LINEAR_GAUGE_COLOR_TICK_MINOR = "#94A3B8"
LINEAR_GAUGE_COLOR_VALUE_BAR = "#991B1B"
LINEAR_GAUGE_COLOR_TEXT = "#0F172A"

COLOR_TEXT_WHITE = "#FFFFFF"
COLOR_TEXT_BLACK = "#000000"

# ========== 23. HẰNG SỐ HỘP THOẠI ĐỒ THỊ & THUỘC TÍNH (GRAPH & DIALOG CONSTANTS) ==========
GRP_X_AXIS = "X-Axis"
GRP_Y_AXIS = "Y-Axis"
GRP_OPTIONS_COLORS = "Options & Colors"
LBL_LABEL_X = "Label x:"
LBL_LABEL_Y = "Label y:"
DLG_CHOOSE_AXES_COLOR = "Choose Axes Color"
DLG_CHOOSE_GRID_COLOR = "Choose Grid Color"
DLG_CHOOSE_TEXT_COLOR = "Choose Text Color"

GRP_FUNCTIONS_VARIABLES = "Functions / Variables"
GRP_LINE_APPEARANCE = "Line Appearance"
GRP_DOT_APPEARANCE = "Dot / Marker Appearance"
LBL_COLOR_COLON = "Color:"
LBL_LINE_COLOR = "Line Color"
LBL_DOT_COLOR = "Dot Color"
DLG_CHOOSE_LINE_COLOR = "Choose Line Color"
DLG_CHOOSE_DOT_COLOR = "Choose Dot Color"
DEFAULT_SCALE_NAME = "Default scale"

BTN_NEW_ELLIPSIS = "New..."
BTN_EDIT_ELLIPSIS = "Edit..."
BTN_DELETE = "Delete"
BTN_CUSTOM_COLOR = "Tùy chọn màu..."
BTN_CHOOSE_BORDER_COLOR = "Chọn màu viền..."
DLG_TITLE_CHOOSE_FILL_COLOR = "Chọn màu nền"
DLG_TITLE_CHOOSE_BORDER_COLOR = "Chọn màu viền"
MSG_CANNOT_DELETE_SCALE = "Cannot Delete Scale"

COLOR_FALLBACK_GRAY = "#DCDCDC"
COLOR_CHECKER_LIGHT = "#F0F0F0"
COLOR_CHECKER_DARK = "#C8C8C8"

# ========== 24. HẰNG SỐ LỆNH VÀ HÀNH ĐỘNG (COMMAND & ACTION CONSTANTS) ==========
CMD_CREATE_WIDGET = "Create Widget"
CMD_DELETE_WIDGET = "Delete Widget"
CMD_MOVE_WIDGET = "Move Widget"
CMD_RESIZE_WIDGET = "Resize Widget"
CMD_ROTATE_WIDGET = "Rotate Widget"
CMD_CHANGE_ENDPOINTS = "Change Endpoints"
CMD_COLOR_WIDGET = "Change Color"
CMD_CREATE_CONNECTION = "Create Connection"
CMD_DELETE_CONNECTION = "Delete Connection"
CMD_INSERT_PYLON = "Insert Pylon"
CMD_REMOVE_PYLON = "Remove Pylon"
CMD_MOVE_PYLON = "Move Pylon"
CMD_EDIT_TEXT = "Edit Text"
CMD_SET_LABEL = "Set Widget Label"
CMD_ZORDER = "Change Z-Order"
CMD_CHANGE_PROPERTY = "Change Properties"
CMD_PASTE = "Paste Widgets"
CMD_COMPOUND = "Compound Action"

ACTION_UNDO = "Undo"
ACTION_REDO = "Redo"
ACTION_CUT = "Cut"
ACTION_COPY = "Copy"
ACTION_PASTE = "Paste"
ACTION_DUPLICATE = "Duplicate"
ACTION_DELETE = "Delete"
ACTION_SELECT_ALL = "Select All"
ACTION_BRING_TO_FRONT = "Bring to Front"
ACTION_SEND_TO_BACK = "Send to Back"
ACTION_BRING_FORWARD = "Bring Forward"
ACTION_SEND_BACKWARD = "Send Backward"
ACTION_CHANGE_COLOR = "Color..."
ACTION_ROTATE = "Rotate"
ACTION_LABELS = "Labels..."

ACTION_GRID = "Toggle Grid"
ACTION_CLEAR_CANVAS = "Clear Canvas"

# Menu ngữ cảnh chuẩn hóa phân cấp (Ánh xạ getContextMenu() từ JPAKMA)
MENU_COPY_PASTE = "Copy&Paste"
MENU_Z_ORDER = "Z-Order"
MENU_STAMP_IT = "Stamp it"
MENU_SHEAR = "Shear..."
MENU_EDIT_PATH = "Edit path..."
MENU_RESET_GRAPH = "Reset"
MENU_CLEAR_CONNECTIONS = "Clear connections"
MENU_DRAW_GRID = "Draw grid"
MENU_CHANGE_COLOR = "Change color..."

ATTR_STAMP = "stamp"
ATTR_GRID = "grid"

SHORTCUT_UNDO = "Ctrl+Z"
SHORTCUT_REDO = "Ctrl+Y"
SHORTCUT_REDO_ALT = "Ctrl+Shift+Z"
SHORTCUT_CUT = "Ctrl+X"
SHORTCUT_COPY = "Ctrl+C"
SHORTCUT_PASTE = "Ctrl+V"
SHORTCUT_DUPLICATE = "Ctrl+D"
SHORTCUT_DELETE = "Delete"
SHORTCUT_SELECT_ALL = "Ctrl+A"
SHORTCUT_GRID = "Ctrl+G"

# Màu sắc và thông số hộp chọn vùng chữ nhật (Marquee Selection Box)
COLOR_SELECTION_BOX_FILL = "#3B82F6"
COLOR_SELECTION_BOX_BORDER = "#1D4ED8"
SELECTION_BOX_ALPHA = 40

# ========== 14. HẰNG SỐ ĐỘNG CƠ MÔ PHỎNG PME (GIAI ĐOẠN 6) ==========
# Action Labels
ACTION_SIM_RUN = "Run"
ACTION_SIM_STOP = "Stop"
ACTION_SIM_PAUSE = "Pause"
ACTION_SIM_STEP = "Step"
ACTION_SIM_RESET = "Reset"
ACTION_SIM_REPLAY = "Replay"

# Tooltips
TOOLTIP_SIM_RUN = "Run simulation (F9)"
TOOLTIP_SIM_STOP = "Stop simulation (F9)"
TOOLTIP_SIM_PAUSE = "Pause simulation (Space)"
TOOLTIP_SIM_RESUME = "Resume simulation (Space)"
TOOLTIP_SIM_STEP = "Single step (F11)"
TOOLTIP_SIM_REPLAY = "Replay trace (F10)"
TOOLTIP_SIM_RESET = "Reset simulation to t0"

# Global Shortcuts
SHORTCUT_SIM_RUN = "F9"
SHORTCUT_SIM_REPLAY = "F10"
SHORTCUT_SIM_STEP = "F11"
SHORTCUT_SIM_PAUSE = "Space"

# Simulation States
SIM_STATE_STOPPED = "STOPPED"
SIM_STATE_RUNNING = "RUNNING"
SIM_STATE_PAUSED = "PAUSED"
SIM_STATE_REPLAYING = "REPLAYING"

# Solver Core Program Options (Ánh xạ từ PMScriptGenerator.java)
SOLVER_OPT_EULER_LN = 0
SOLVER_OPT_EULER_ENHANCED_LN = 1
SOLVER_OPT_RK4_LN = 2
SOLVER_OPT_EULER_QN = 3
SOLVER_OPT_EULER_ENHANCED_QN = 4
SOLVER_OPT_RK4_QN = 5
SOLVER_OPT_EULER_PSEUDO_LN = 6
SOLVER_OPT_EULER_PSEUDO_QN = 7

# Model Parameter Keys (Ánh xạ từ ModelParameters.java & SettingsModel.java)
ATTR_CORE_PROGRAM_OPTION = "coreProgramOption"
ATTR_IMPLICIT_VARIABLE = "implicitVariable"
ATTR_TIME_STEP = "coreTimeStep"
ATTR_START_TIME = "coreStartTime"
ATTR_END_TIME = "coreEndTime"
ATTR_CORE_TIME_SPEED_UP = "coreTimeSpeedUp"
ATTR_BREAK_OPTION = "coreBreakOption"
ATTR_BREAK_CONDITION = "coreBreakCondition"
ATTR_STEPS_OPTION = "coreStepsOption"
ATTR_STEPS = "coreSteps"
ATTR_STAMP_STEP = "stampStep"
ATTR_STAMP_CLEAR = "stampClear"
ATTR_AUTO_SCRIPT = "autoScript"
ATTR_AUTO_START = "autoStart"
ATTR_RUN_LOOP = "runLoop"
ATTR_MODEL_IN_ANIMATION = "modelInAnimation"

# Subroutine names & Suffixes (ModelParameters.java)
ANIMATION_SUB = "updateAnimation"
SETUP_SUB = "setupAnimation"
TIDYUP_SUB = "tidyupAnimation"
E_SUFFIX = "Old"
EE_SUFFIX = "Old"
RK_SUFFIX = "RK"
DOUBLE_UNDERSCORE = "__"
OUTPUT_COUNTER = "Index__"

# Thuộc tính PM Node (Ánh xạ từ PMWidget.java)
ATTR_FORMULA = "formula"
ATTR_START = "start"
ATTR_CONDITION = "condition"
ATTR_TRIGGER_CONDITION = "triggerCondition"
ATTR_RELAIS = "relais"
ATTR_RELAIS_CONDITION = "relaisCondition"
ATTR_MEASURE_TYPE = "measureType"
ATTR_GUI_ELEMENT = "guiElement"


