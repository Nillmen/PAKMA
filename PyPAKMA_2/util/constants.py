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
EXT_QSS = ".qss"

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

# ========== 11. CẤU HÌNH HỘP THOẠI THUỘC TÍNH (PROPERTIES DIALOGS) ==========
DLG_DEFAULT_WIDTH = 450           # Chiều rộng mặc định của hộp thoại thuộc tính
DLG_DEFAULT_HEIGHT = 400          # Chiều cao mặc định của hộp thoại thuộc tính
DLG_HEADER_ICON_SIZE = 32         # Kích thước icon hiển thị ở tiêu đề dialog

# Nhãn nút bấm chuẩn trong Dialog
BTN_OK = "OK"
BTN_CANCEL = "Cancel"
BTN_HELP = "Help"

# Nhãn các trường nhập liệu chuẩn
LBL_NAME = "Name:"
LBL_DESCRIPTION = "Description:"
LBL_VALUE = "Value:"
LBL_UNIT = "Unit:"
LBL_FORMULA = "Formula:"
LBL_OUTPUT_ANIMATION = "Output in animation"
LBL_INPUTS_DEPENDENCIES = "Connected Inputs (Dependencies):"
LBL_NO_INPUTS = "None (No inputs connected)"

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
# Tiền tố tên tự sinh cho Shapes
SHAPE_PREFIX_RECT = "rect"
SHAPE_PREFIX_OVAL = "ball"
SHAPE_PREFIX_SPRING = "spring"
SHAPE_PREFIX_ARROW = "arrow"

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

# ArrowWidget
ARROW_DEFAULT_WIDTH = 110.0
ARROW_DEFAULT_HEIGHT = 36.0
ARROW_SHAPE_COLOR_FILL = "#4F46E5"
ARROW_SHAPE_COLOR_BORDER = "#312E81"
ARROW_SHAPE_BORDER_WIDTH = 1.5
ARROW_HEAD_MAX_LEN = 28.0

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

# DigitGaugeWidget
DIGIT_DEFAULT_WIDTH = 110.0
DIGIT_DEFAULT_HEIGHT = 48.0
DIGIT_DEFAULT_VALUE = 24.50
DIGIT_DEFAULT_UNIT = "m/s"
DIGIT_COLOR_BG = "#0F172A"
DIGIT_COLOR_BORDER = "#334155"
DIGIT_COLOR_SCREEN = "#020617"
DIGIT_COLOR_TEXT = "#10B981"
DIGIT_FONT_FAMILY = "Consolas"
DIGIT_FONT_SIZE = 15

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
THERM_COLOR_MERCURY = "#E11D48"
THERM_COLOR_BULB_BORDER = "#BE123C"
THERM_TUBE_WIDTH = 6.0
THERM_BULB_RADIUS = 8.0
THERM_NUM_TICKS = 5



