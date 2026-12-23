"""
Cấu hình hộp thoại thuộc tính (Property Dialogs & Sheets), nhãn các trường, các nút bấm và thông báo.
"""

DLG_DEFAULT_WIDTH = 450           # Chiều rộng mặc định của hộp thoại thuộc tính
DLG_DEFAULT_HEIGHT = 400          # Chiều cao mặc định của hộp thoại thuộc tính
DLG_HEADER_ICON_SIZE = 32         # Kích thước icon hiển thị ở tiêu đề dialog

# Nhãn nút bấm chuẩn trong Dialog
BTN_OK = "OK"
BTN_CANCEL = "Cancel"
BTN_HELP = "Help"

DLG_STYLE_TYPE_LABEL = ""
DLG_STYLE_DEP_LABEL = ""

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
LBL_RATE_OF_CHANGE = "Calculation of variation:"
LBL_INITIAL_VALUE = "Initial value:"
LBL_VARIATION_NAME = "Name of variation:"
LBL_SENSOR_INPUT = "Sensor Input:"
LBL_ADOPT_VARIABLE = "Adopt Variable:"
LBL_CONTROL_SIGNAL = "Control Signal:"
LBL_TRIGGER_CONDITION = "Trigger Condition:"
LBL_ACTION_SCRIPT = "Action Script:"

MEASURE_CHANNELS = [
    "Channel 1 (Analog)",
    "Channel 2 (Analog)",
    "DIG/SONIC 1 (Motion)",
    "DIG/SONIC 2 (Photogate)",
    "Internal Timer (Clock)"
]

# Kích thước biểu tượng (Symbol Size) trong PMAbstractDialog
GRP_SYMBOL_SIZE = "Symbol size"
LBL_SIZE_SMALL = "Small (40 x 30)"
LBL_SIZE_MEDIUM = "Medium (60 x 45)"
LBL_SIZE_LARGE = "Large (80 x 60)"

# Hộp thoại Kế thừa giá trị (PMAdoptDialog)
LBL_ADOPT_IN = "Input:"
LBL_ADOPT_OUT = "Output:"
LBL_ADOPT_TRIGGER_MODE = "Via trigger"
LBL_ADOPT_COND_MODE = "Condition"
LBL_ADOPT_CONDITION = "Condition:"

# Hộp thoại Kích hoạt (PMTriggerDialog)
LBL_TRIGGER_KEY = "Key:"
LBL_TRIGGER_NUM = "Number:"

# Hộp thoại Điều khiển (PMSteerDialog)
LBL_CONTROL_MODE = "Control mode"
LBL_BIT_PATTERN = "Output bit pattern"
LBL_SWITCH_RELAY = "Switch relay"
LBL_RELAIS_OPEN_IF = "Set relay open, if:"

# Hộp thoại Điểm ngọn Vector (EndpunktSheet)
LBL_CARTESIAN_COORDS = "Use cartesian coordinates"
LBL_POLAR_COORDS = "Use polar coordinates"
GRP_CARTESIAN_TIP = "Vector tip respective to cartesian coords"
GRP_POLAR_TIP = "Vector tip respective to polar coords"
LBL_LENGTH = "Length:"
LBL_ANGLE_ROT = "Angle of rotation:"
LBL_DEGREES = "Degrees"
LBL_RADIANS = "Radians"

# Thanh trượt Scrollbar
LBL_RANGE_FORMAT = "Number format:"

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

MENU_PROPERTIES = "Properties..."
MENU_DELETE = "Delete"

# --- ScrollBar Dialog & Attributes ---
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
ATTR_VALUE_0 = "value0"
ATTR_VALUE_1 = "value1"
ATTR_TARGET_0 = "target0"
ATTR_TARGET_1 = "target1"
ATTR_TARGET_VAR = "targetVar"

TAB_SCROLLBAR_RANGE = "Range"
LBL_SB_MIN = "Minimum:"
LBL_SB_MAX = "Maximum:"
LBL_SB_INC = "Increment:"
GRP_SB_RANGE = "Value Range"
GRP_SB_LABELS = "Display Labels"
CHK_SB_MIN_LABEL = "Minimum"
CHK_SB_MAX_LABEL = "Maximum"
CHK_SB_VALUE_LABEL = "Value"
LBL_SB_PRE = "Prefix:"
LBL_SB_POST = "Suffix:"

# --- Button Group Dialog & Attributes ---
TAB_BUTTON_GROUP = "Options"
GRP_BG_ITEMS = "Options List"
GRP_BG_EDIT = "Selected Option Content"
BTN_BG_CREATE = "+ Add Item"
BTN_BG_REMOVE = "- Remove Item"
BTN_BG_UP = "\u25b2 Up"
BTN_BG_DOWN = "\u25bc Down"
LBL_BG_ITEM_TEXT = "Option label:"

# --- PropertyDialog & Sheets Constants ---
BTN_INPUT_ASSISTANCE = "Input assistance"
TITLE_PROPERTIES_OF = "Properties of "

TAB_LOCATION = "Location"
TAB_ANGLE = "Angle"
# 0.7.6: tab "Geometry" gop Location + Angle (Position/Anchor/Size/Rotation)
# cho cac component hinh hoc; TAB_LOCATION/TAB_ANGLE giu lai cho cac dialog
# khac va cho tuong thich file cu.
TAB_GEOMETRY = "Geometry"
GRP_POSITION = "Position"
GRP_ROTATION = "Rotation"
GRP_ADVANCED = "Advanced"
LBL_POS_SOURCE = "Positioning:"
LBL_POS_SOURCE_POINTS = "Points (P1/P2)"
LBL_POS_SOURCE_POINTS_TRI = "Points (P1/P2/P3)"
LBL_POS_SOURCE_POINTS_POLY = "Points (P1..PN)"
LBL_POS_SOURCE_POINT_SINGLE = "Point (P1)"
LBL_POS_SOURCE_LOCATION = "Location (Formula)"
LBL_SELECT_POINT = "Select point"

# Sơ đồ chọn nhanh điểm P1/P2/P3 trong tab Geometry (PointPickerWidget)
POINT_PICKER_WIDTH = 112
POINT_PICKER_HEIGHT = 92
POINT_PICKER_BTN_WIDTH = 28
POINT_PICKER_BTN_HEIGHT = 22
COLOR_POINT_PICKER_STROKE = "#94A3B8"
POINT_PICKER_STROKE_WIDTH = 1.5
POINT_PICKER_LAYOUTS = {
    "bbox": {"P1": (0.18, 0.22), "P2": (0.82, 0.78)},
    "oval": {"P1": (0.18, 0.22), "P2": (0.82, 0.78)},
    "fromto": {"P1": (0.20, 0.76), "P2": (0.80, 0.24)},
    "fromto_xy": {"P1": (0.20, 0.76), "P2": (0.80, 0.24)},
    "circle": {"P1": (0.50, 0.50), "P2": (0.84, 0.30)},
    "tri3": {"P1": (0.50, 0.18), "P2": (0.82, 0.80), "P3": (0.18, 0.80)},
}

# Sơ đồ chọn nhanh đỉnh P1..PN trong tab Geometry (PolygonVertexPicker)
POLY_PICKER_WIDTH = 164
POLY_PICKER_HEIGHT = 116
POLY_ANCHOR_PICKER_WIDTH = 132
POLY_ANCHOR_PICKER_HEIGHT = 96
POLY_ZOOM_DIALOG_WIDTH = 500
POLY_ZOOM_DIALOG_HEIGHT = 430
COLOR_POLY_PICKER_BG = "#F8FAFC"
COLOR_POLY_PICKER_BORDER = "#CBD5E1"
COLOR_POLY_PICKER_TIP = "#64748B"
COLOR_POLY_PICKER_FILL = "#EFF6FF"
COLOR_POLY_PICKER_STROKE = "#3B82F6"
COLOR_POLY_PICKER_HALO = "#93C5FD"
COLOR_POLY_PICKER_SELECTED = "#2563EB"
COLOR_POLY_PICKER_HOVER_FILL = "#DBEAFE"
COLOR_POLY_PICKER_LABEL_SEL = "#1D4ED8"
COLOR_POLY_PICKER_LABEL = "#334155"
COLOR_POLY_CENTER_FILL = "#F59E0B"
COLOR_POLY_CENTER_HALO = "#FDE68A"
COLOR_POLY_CENTER_SELECTED = "#D97706"
COLOR_POLY_LABEL_PILL_BG = "#FFFFFF"
COLOR_POLY_LABEL_PILL_BORDER = "#CBD5E1"
TAB_DISPLAY = "Display"
# 0.7.18: tab dinh dang so cua DigitGauge tach khoi "Display" (truoc day trung ten)
TAB_DIGITS = "Digits"
# 0.7.19: 2 tab rieng cho dong ho kim va tam giac (PAKMA 2002: tsUhr / tsdreieck)
TAB_CLOCK = "Clock"
TAB_TRIANGLE = "Triangle"
TAB_LABELS = "Labels"
TAB_TEXT = "Text"
TAB_VECTOR_TAIL = "Vector tail"
TAB_VECTOR_TIP = "Vector tip"
TAB_SPRING = "Spring"
TAB_COORDINATE_SYSTEM = "Coordinate system"
TAB_EVENT_SCRIPT = "Event script"
TAB_IMAGE = "Image"
TAB_ZIP_FILE = "Zip file"
TAB_AXES = "Axes"
TAB_BORDER = "Border"
TAB_DASHES = "Dashes"
TAB_GENERAL = "General"
TAB_VECTORS = "Vectors"

# --- CoordinateSystemSheet (tab chon he toa do de gan widget) ---
LBL_SCREEN_COORDS = "Screen coordinates"
GRP_ATTACHED_COORDSYS = "Attached coordinate system"

# --- CoordinateWidgetSheet (tab Axes cua CoordinateWidget) ---
LBL_X_RANGE = "x range"
LBL_Y_RANGE = "y range"
LBL_X_AXIS = "x axis"
LBL_Y_AXIS = "y axis"
LBL_AXIS_TO_LEFT = "To the left"
LBL_AXIS_TO_RIGHT = "To the right"
LBL_AXIS_UPWARD = "Upward"
LBL_AXIS_DOWNWARD = "Downward"

# --- ChainVectorPropSheet / MultiVectorPropSheet ---
GRP_CV_POSITION = "Position"
GRP_CV_OPTIONS = "Options"
GRP_CV_VECTORS_SETUP = "Vectors setup"
LBL_COUNT = "Count"
LBL_VEC_LENGTH = "Length"
LBL_ANGLE_SHORT = "Angle"
LBL_WEIGHT = "Weight"
LBL_RELATIVE_ANGLES = "Relative angles"
LBL_SUM_VECTOR = "Sum vector"
LBL_POINTED_ARROWS = "Pointed arrows"
LBL_FOOTLINE = "Footline"
LBL_HEADLINE = "Headline"
LBL_CENTERED_VECTORS = "Centered vectors"
LBL_BASE_X1 = "x1"
LBL_BASE_Y1 = "y1"
LBL_BASE_X2 = "x2"
LBL_BASE_Y2 = "y2"
GRP_MV_BASE_LINE = "Base line"

# --- MultiVectorElementsSheet (tab Vectors: bang liet ke per-vector) ---
LBL_COL_VECTOR = "Vector"
LBL_COL_POLAR = "Polar"
LBL_COL_RELATIVE = "Relative"
LBL_COL_LENGTH_X = "Length/x"
LBL_COL_ANGLE_Y = "Angle/y"
LBL_COL_COLOR = "Color"
BTN_RESET_VECTORS = "Reset all values to default"
VEC_EMPTY_ENTRY = "*"

# --- MultiImageSheet ---
GRP_IMAGE_MATRIX_RESOURCE = "Image matrix resource file"
LBL_FILE = "File"
BTN_OPEN = "Open"
FILE_FILTER_IBE = "Image matrix resource file (*.ibe *.IBE);;All Files (*)"

LBL_LOCATION = "Location"
LBL_SIZE = "Size"
LBL_COORD_X = "X"
LBL_COORD_Y = "Y"
LBL_WIDTH = "Width"
LBL_HEIGHT = "Height"
LBL_ANCHOR = "Anchor"
LBL_ANGLE_ROTATION = "Angle of rotation"
LBL_ANGLE_SHEAR = "Angle of shear"
LBL_SCALE_UNIT = "Scale Unit"
# (LBL_DEGREES / LBL_RADIANS đã khai báo ở đầu file này)
LBL_FILL_COLOR = "Fill Color"
LBL_BORDER_COLOR = "Border Color"
LBL_OPACITY = "Opacity (Alpha)"
LBL_LINE_STYLE = "Line Style"
LBL_FILL_TOGGLE = "Fill"
LBL_BORDER_TOGGLE = "Border"
GRP_PREVIEW = "Preview"
LINE_STYLE_SOLID = "Solid"
LINE_STYLE_DASH = "Dash"
LINE_STYLE_DOT = "Dot"
LINE_STYLE_DASHDOT = "DashDot"
LINE_STYLES = [LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT, LINE_STYLE_DASHDOT]
# FarbDialogSheet.java: 4 o R/G/B/Opacity cho phep gao so hoac bieu thuc mau dong
GRP_COLOR_FORMULA = "Color formula"
LBL_COLOR_RED = "Red"
LBL_COLOR_GREEN = "Green"
LBL_COLOR_BLUE = "Blue"
LBL_COLOR_OPACITY = "Opacity"
TIP_COLOR_FORMULA = ("Empty or a number = fixed colour; an expression such as "
                     "127+128*sin(t) = colour changes while the simulation runs. "
                     "Clear the box and type again to start over.")
# Chuoi dashes chuan JPAKMA (DashStroke.java); parser doc chung o util/dash_utils.py
DASHES_DASH = "- "
DASHES_DOT = ". "
# Gioi han do day net trong tab Display (PAKMA 2002: 0..20 px)
LINE_WIDTH_MAX = 20
LBL_TEXT_CONTENT = "Text:"
LBL_SCRIPT_MODE = "Script mode"
# TextAreaSheet.java: rieng TextArea moi co HTML mode + Alignment
LBL_HTML_MODE = "HTML mode"
LBL_ALIGNMENT = "Alignment:"
ALIGN_LEFT = "left"
ALIGN_CENTER = "center"
ALIGN_RIGHT = "right"
LBL_SEGMENTS = "Segments"
LBL_COIL_WIDTH = "Coil Width"
LBL_MORE_PROPERTIES = "More properties:"

# --- Graph & Scale Dialog Strings ---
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
BTN_CUSTOM_COLOR = "Custom color..."
BTN_CHOOSE_BORDER_COLOR = "Choose border color..."
DLG_TITLE_CHOOSE_FILL_COLOR = "Choose fill color"
DLG_TITLE_CHOOSE_BORDER_COLOR = "Choose border color"
MSG_CANNOT_DELETE_SCALE = "Cannot Delete Scale"

SWATCH_PALETTE_COLORS = [
    "#FFFFFF", "#E2E8F0", "#94A3B8", "#1E293B",
    "#EF4444", "#F97316", "#FBBF24", "#10B981",
    "#06B6D4", "#3B82F6", "#8B5CF6", "#EC4899"
]
DEFAULT_FILL_COLOR = "#3B82F6"
DEFAULT_BORDER_COLOR = "#1D4ED8"
PROPERTY_DIALOG_FRONT = 1
PROPERTY_DIALOG_BACK = 0
ATTR_SCRIPT_SUFFIX = "-script"

COLOR_FALLBACK_GRAY = "#DCDCDC"
COLOR_CHECKER_LIGHT = "#F0F0F0"
COLOR_CHECKER_DARK = "#C8C8C8"
COLOR_TEXT_WHITE = "#FFFFFF"
COLOR_TEXT_BLACK = "#000000"

# --- Formula Completer (FormulaLineEdit @f/@v/@o popup) ---
COMPLETER_BADGE_COLORS = {
    "fn":    "#8B5CF6",   # tam — ham so
    "const": "#F59E0B",   # vang — hang so
    "var":   "#10B981",   # luc — bien
    "obj":   "#3B82F6",   # xanh duong — doi tuong scene
}

# Toàn bộ tên hàm hợp lệ cho validator (đồng bộ 100% với SAFE_MATH_FUNCTIONS).
MATH_FUNCTIONS = {
    "sin", "cos", "tan",
    "asin", "acos", "atan", "atan2",
    "arcsin", "arccos", "arctan", "arctan2",
    "sinh", "cosh", "tanh",
    "sqrt", "sqr", "exp", "log", "ln", "log10",
    "abs", "sgn", "round", "floor", "ceil",
    "min", "max", "pow", "rad", "deg",
    "format", "str", "int", "float",
}

# Danh sách gợi ý gọn trên popup @f và Input Assistance (bỏ alias trùng lặp như
# arcsin/arccos/arctan/arctan2 — vẫn chấp nhận nếu gõ tay hoặc nạp tệp .pap cũ).
MATH_FUNCTIONS_NUMERIC_SUGGESTIONS = (
    "abs", "acos", "asin", "atan", "atan2",
    "ceil", "cos", "cosh", "deg", "exp",
    "float", "floor", "int", "ln", "log", "log10",
    "max", "min", "pow", "rad", "round",
    "sgn", "sin", "sinh", "sqr", "sqrt", "tan", "tanh",
)
# Hàm trả về chuỗi: chỉ gợi ý ở ô công thức văn bản/script (expect_number=False).
MATH_FUNCTIONS_TEXT_EXTRA = ("format", "str")

# Hằng số hợp lệ cho validator (cả hoa/thường để tương thích ngược tệp .pap cũ;
# tất cả đều có trong SAFE_MATH_FUNCTIONS). KHONG gom t/dt (xem TIME_VARIABLES).
MATH_CONSTANTS = {
    "pi", "PI", "Pi", "e", "E"
}

# Hằng số chuẩn hiển thị trên popup @v và Input Assistance (không lặp trùng PI/Pi/E).
MATH_CONSTANTS_SUGGESTIONS = ("pi", "e")

# Bien thoi gian ngam dinh ma bo gia tu cap (ctx['t'], ctx['dt']). Duoc de xuat
# duoi badge 'var' (khong phai 'const') va van duoc validate chap nhan tu do.
TIME_VARIABLES = {"t", "dt"}

# --- Animation sheet classes (hien box Objects trong Input Assistant) ---
ANIMATION_SHEET_CLASSES = (
    "FusspunktSheet", "OrtSheet", "FarbSheet",
    "PinDialogSheet", "TextSheet", "TextAreaSheet",
    "ScaledGaugeDialogSheet", "DigitGaugeDialogSheet", "GraphenProperties",
    "MultiVectorPropSheet", "ChainVectorPropSheet", "ResistorChainSheet",
    "PointBindingSheet", "PolygonPointsSheet",
    "Plotter3DSheet", "MultiImageSheet",
    "TouchpadDialogSheet", "EditDialogSheet", "MouseMeasureDialogSheet",
    # 0.7.6: Event builder chọn widget đích trong danh sách đối tượng của scene
    # (và Input Assistant gợi ý tên widget cho ô script).
    "OnChangeScriptSheet",
    # 0.7.19: tab Clock có ô công thức "Linked to" -> cần danh sách đối tượng scene.
    "ClockSheet",
    # 0.7.20: tab Scale có ô chọn "Reference element" -> cần danh sách đối tượng scene.
    "ScaleSheet",
)

# --- Fallback thong bao validate dung >= 2 noi (NumberLineEdit + InlineEditor
#     canvas cua EditWidget). Key i18n: numeric.err_not_number. ---
ERR_NUMERIC_NOT_NUMBER = "Must be a number"

# --- ButtonDialogSheet: tieu de tab (English fallback cho tr()) + khoa icon ---
TAB_PROPERTIES = "Properties"
TAB_MASK = "Mask"
ATTR_ICON = "iconfile"

# --- OnChangeScriptSheet: khoa luu kich ban su kien trong model ---
ATTR_ONCHANGE_SCRIPT = "script"

# Dong dau cua `script` do Event builder sinh ra: JSON luat su kien (mot dong,
# de boc tach). GUI dung de doc/ghi, bo sinh ma dung de loai khoi ma chay.
EVENT_RULES_HEADER = "// EVENT-RULES:"

# --- Status & code history log foreground colors ---
COLOR_STATUS_ERROR = "#B91C1C"
COLOR_STATUS_WARN = "#B45309"
COLOR_STATUS_OK = "#15803D"
COLOR_HISTORY_ERR = "#cb2431"
COLOR_HISTORY_NORMAL = "#24292f"
