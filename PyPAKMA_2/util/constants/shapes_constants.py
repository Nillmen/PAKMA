"""
Cấu hình kích thước, màu sắc và thuộc tính của các hình khối hoạt họa (Animation Shapes).
"""

# Phông chữ chuẩn cho các Shape
SHAPE_FONT_FAMILY = "Segoe UI"
SHAPE_FONT_SIZE_BOLD = 8
SHAPE_FONT_SIZE_TITLE = 9

# Tiền tố tên tự sinh cho Shapes
SHAPE_PREFIX_RECT = "rect"
SHAPE_PREFIX_OVAL = "oval"
SHAPE_PREFIX_BALL = "ball"
SHAPE_PREFIX_SPRING = "spring"
SHAPE_PREFIX_ARROW = "arrow"
SHAPE_PREFIX_VECTOR = "v"
SHAPE_PREFIX_BAR = "bar"
SHAPE_PREFIX_TEXT = "text"
SHAPE_PREFIX_LABEL_RECT = "lrect"
SHAPE_PREFIX_POLYGON = "poly"
SHAPE_PREFIX_CHAIN_VECTOR = "cvector"
SHAPE_PREFIX_MULTI_VECTOR = "mvector"
SHAPE_PREFIX_TEXTAREA = "textarea"
SHAPE_PREFIX_TEXTVIEW = "textview"             # TextViewWidget.java (textview.gif)
# --- 5 linh kien bo sung cho du bo PAKMA Borland Delphi 5.0 ---
SHAPE_PREFIX_LINE = "line"                  # pakconst.pas: zLinie (id 0)
SHAPE_PREFIX_TRIANGLE = "tri"               # pakconst.pas: zDreieck (id 17)
SHAPE_PREFIX_CLOCK = "clock"                # pakconst.pas: zUhr (id 8)
SHAPE_PREFIX_RESISTOR_CHAIN = "rchain"      # pakconst.pas: zWiderstandskette (id 4)
SHAPE_PREFIX_SCALE = "scale"                # pakconst.pas: zSkala (id 18)
SHAPE_PREFIX_CIRCLE = "circle"              # pakconst.pas: zKreis (id 6)

# RectWidget
RECT_DEFAULT_WIDTH = 100.0
RECT_DEFAULT_HEIGHT = 60.0
RECT_COLOR_FILL = "#EEF2FC"
RECT_COLOR_BORDER = "#3366CC"
RECT_BORDER_WIDTH = 1.5
RECT_CORNER_RADIUS = 4.0

# OvalWidget
OVAL_DEFAULT_WIDTH = 100.0
OVAL_DEFAULT_HEIGHT = 60.0
OVAL_COLOR_FILL = "#E8F5E9"
OVAL_COLOR_BORDER = "#2E7D32"
OVAL_BORDER_WIDTH = 1.5

# CircleWidget (zKreis)
CIRCLE_DEFAULT_RADIUS = 40.0
CIRCLE_DEFAULT_WIDTH = 80.0
CIRCLE_DEFAULT_HEIGHT = 80.0
CIRCLE_COLOR_FILL = "#E8F5E9"
CIRCLE_COLOR_BORDER = "#2E7D32"
CIRCLE_BORDER_WIDTH = 1.5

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

# Vector & Arrow design attributes (Ánh xạ 1:1 từ VectorWidget.java & ArrowWidget.java)
ATTR_DESIGN_HEAD = "headdesign"
ATTR_DESIGN_FOOT = "footdesign"
ATTR_DESIGN_SHAFT = "shaftdesign"
ATTR_LINE_WIDTH = "linewidth"
ATTR_LINE_DASHES = "dashes"
ATTR_ALL_DASHED = "alldashed"
ATTR_HEAD_POS = "headpos"
ATTR_TAIL_POS = "tailpos"

# VectorWidget head/foot design types (0-6; 7 = legacy Heuer, hidden from UI)
ARROW_DESIGN_NONE = 0
ARROW_DESIGN_ANGLE = 1
ARROW_DESIGN_BACKANGLE = 2
ARROW_DESIGN_FLAT = 3
ARROW_DESIGN_RING = 4
ARROW_DESIGN_LHOOK = 5
ARROW_DESIGN_RHOOK = 6
ARROW_DESIGN_HEUER = 7  # Legacy JPAKMA value; mapped to ARROW_DESIGN_ANGLE on load

# VectorWidget shaft design types
ARROW_DESIGN_SIMPLE_SHAFT = 0
ARROW_DESIGN_DOUBLE_SHAFT = 1

# ArrowWidget (Fat block arrow) head design types
DESIGN_HEAD_DEFAULT = 0
DESIGN_HEAD_HAT = 1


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
TEXT_MIN_FONT_SIZE = 8
TEXT_SCROLLBAR_COLOR = "#A5AEBA"
TEXT_SCROLLBAR_ALPHA = 170
TEXT_SCROLLBAR_WIDTH = 4.0

# LabelRect
LABEL_RECT_DEFAULT_WIDTH = 100.0
LABEL_RECT_DEFAULT_HEIGHT = 60.0

# PolygonWidget
POLYGON_DEFAULT_WIDTH = 100.0
POLYGON_DEFAULT_HEIGHT = 80.0
POLYGON_COLOR_FILL = "#EFF6FF"
POLYGON_COLOR_BORDER = "#2563EB"
POLYGON_BORDER_WIDTH = 1.8
ATTR_POINTS_COUNT = "pointsCount"
ATTR_IS_CLOSED = "isclosed"

# Sửa đường viền (Ánh xạ EditPathModifier/EditPathWidgetControl.java)
POLYGON_MIN_POINTS = 3
POLYGON_MAX_POINTS = 30
POLYGON_VERTEX_HANDLE_SIZE = 8.0     # núm vuông ở mỗi đỉnh khi sửa đường viền
POLYGON_VERTEX_HIT_RADIUS = 8.0      # bán kính bấm trúng đỉnh
POLYGON_EDGE_HIT_DIST = 6.0          # khoảng cách bấm trúng cạnh để chèn đỉnh
POLYGON_COLLINEAR_TOL = 0.75         # sai số coi 3 đỉnh là thẳng hàng
POLYGON_VERTEX_HOT_COLOR = "#DC2626"

# ChainVectorWidget
CHAIN_VECTOR_DEFAULT_WIDTH = 120.0
CHAIN_VECTOR_DEFAULT_HEIGHT = 60.0
ATTR_SUM_VECTOR = "sumVector"
ATTR_SUM_COLOR = "sumColor"
CHAIN_VECTOR_SUM_COLOR = "#DC2626"

# MultiVectorWidget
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
ATTR_POS_X = "posx"
ATTR_POS_Y = "posy"
PREFIX_LENGTH = "length"
PREFIX_ANGLE = "angle"
PREFIX_COLOR = "color"
PREFIX_RELATIVE = "relative"
# (ATTR_ZIP_URL đã khai báo tập trung tại gauges_constants.py = "ziparchive")

# TextAreaWidget
TEXTAREA_DEFAULT_WIDTH = 140.0
TEXTAREA_DEFAULT_HEIGHT = 80.0
TEXTAREA_COLOR_BG = "#FFFFFF"
TEXTAREA_COLOR_BORDER = "#CBD5E1"
TEXTAREA_COLOR_TEXT = "#0F172A"
ATTR_HTML = "html"
ATTR_ALIGN = "align"
# TextAreaWidget.java: ATTR_NUMBER_FORMAT + bo 3 thuoc tinh font (FontPane).
ATTR_NUMBER_FORMAT = "format"
ATTR_FONT_FAMILY = "fontfamily"
ATTR_FONT_SIZE = "fontsize"
ATTR_FONT_STYLE = "fontstyle"

# TextViewWidget (JPAKMA TextViewWidget.java: khung XEM van ban/HTML chi doc).
# Nen xam nhat = java.awt.Color.LIGHT_GRAY ma initializeModel() cua Java dat.
TEXTVIEW_DEFAULT_WIDTH = 220.0
TEXTVIEW_DEFAULT_HEIGHT = 120.0
TEXTVIEW_COLOR_BG = "#D3D3D3"
TEXTVIEW_COLOR_BORDER = "#000000"               # Java ve vien den, do day = ATTR_BORDER
TEXTVIEW_COLOR_TEXT = "#111827"
TEXTVIEW_FONT_SIZE = 11
TEXTVIEW_PADDING = 3.0
TEXTVIEW_SCROLL_STEP = 28.0                     # pixel moi not lan chuot
TEXTVIEW_DEFAULT_BORDER = 1                     # model.getInt("border", 1) cua Java
TEXTVIEW_DEFAULT_CONTENT = (
    "<html><body><h3>Text view</h3>"
    "<p>Read-only HTML page: text, local file or URL.</p></body></html>"
)
ATTR_URL = "url"                                # TextViewWidget.ATTR_URL
TEXTVIEW_HTML_SUFFIXES = (".html", ".htm")

# Thuộc tính XML động học trong WidgetModel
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
ATTR_COORDSYS_IDX = "coordsysidx"
ATTR_IS_POLAR = "ispolarused"

# --- Self-anchor (F): chon DIEM CUA CHINH widget ma gia tri X/Y tro toi ---
# JPAKMA: OrtSheet xterm/yterm LUON = TAM (getMoveCenterCommand). Day la mo
# rong opt-in: mac dinh 'center' -> hanh vi cu y het (file cu khong co key =
# center, khong thay doi). Chi 9 diem bounding-box (vhat khoi) tu sinh tu
# tu-vung BLOCK_ANCHORS cua @o: ghep truc X {leftx,centerx,rightx} voi truc Y
# {topy,centery,bottomy}. (u,v) = ty-le trong hop (0,0)=tren-trai, 1=duoi-phai.
ATTR_SELF_ANCHOR = "selfanchor"
SELF_ANCHOR_DEFAULT = "center"
SELF_ANCHOR_GRID = {
    "topleft": (0.0, 0.0), "top": (0.5, 0.0), "topright": (1.0, 0.0),
    "left": (0.0, 0.5), "center": (0.5, 0.5), "right": (1.0, 0.5),
    "bottomleft": (0.0, 1.0), "bottom": (0.5, 1.0), "bottomright": (1.0, 1.0),
}
TARGET_CENTER = "$center$"

# --- Vi tri TUONG DOI (Delta / anchored motion) ---
# Mac dinh TAT -> file cu va hanh vi JPAKMA giu nguyen (xterm/yterm = toa do
# tuyet doi). Khi BAT: xterm/yterm duoc hieu la DO DOI so voi goc (xbase,
# ybase) nen vat khong con "nhay" tu vi tri thiet ke sang gia tri tinh duoc.
#   toa do dat = (xbase, ybase) + (xterm, yterm)
ATTR_POS_RELATIVE = "posrelative"
ATTR_BASE_X = "xbase"
ATTR_BASE_Y = "ybase"
ATTR_BREADTH = "breadth"
ATTR_SEGMENTS = "segments"
ATTR_BORDER = "border"
ATTR_FILLED = "filled"
ATTR_BORDER_COLOR = "bordercolor"
ATTR_TEXT = "text"
ATTR_TEXT_SCRIPT = "text-script"
ATTR_TEXT_TERM = "textterm"
ATTR_COLOR_SCRIPT = "color-script"
ATTR_COLOR_TERM = "colorterm"
ATTR_COLOR_R_SCRIPT = "colorr-script"
ATTR_COLOR_G_SCRIPT = "colorg-script"
ATTR_COLOR_B_SCRIPT = "colorb-script"
# JPAKMA FarbDialogSheet.java: 4 kenh mau nhap duoi dang bieu thuc
# (so = mau tinh, bieu thuc = mau doi khi chay).
ATTR_TERM_COLOR_R = "colortermr"
ATTR_TERM_COLOR_G = "colortermg"
ATTR_TERM_COLOR_B = "colortermb"
ATTR_TERM_COLOR_ALPHA = "colortermalpha"
ATTR_RIGID_CONNECTION = "rigidconnection"
ATTR_DASHES = "dashes"
ATTR_ALPHA = "alpha"
ATTR_START_ANGLE = "startAngle"
ATTR_ARC_ANGLE = "arcAngle"
ATTR_BORDER_START_ANGLE = "borderStartAngle"
ATTR_BORDER_ARC_ANGLE = "borderArcAngle"

# ---------------------------------------------------------------------------
# LineWidget (Delphi PAKMA: zLinie - duong thang 2 diem mut, co net dut)
# Luu y: KHONG dat ten LINE_* de tranh nham lan voi hang so bo cuc khac.
# ---------------------------------------------------------------------------
LINE_DEFAULT_WIDTH = 120.0
LINE_DEFAULT_HEIGHT = 12.0
LINE_COLOR = "#1F2937"
LINE_WIDTH = 2.0
LINE_BREADTH = 12.0

# ---------------------------------------------------------------------------
# TriangleWidget (Delphi PAKMA: zDreieck - tam giac can, to mau + vien)
# ---------------------------------------------------------------------------
TRIANGLE_DEFAULT_WIDTH = 90.0
TRIANGLE_DEFAULT_HEIGHT = 80.0
TRIANGLE_COLOR_FILL = "#FDE68A"
TRIANGLE_COLOR_BORDER = "#B45309"
TRIANGLE_BORDER_WIDTH = 1.5
# 0.7.19: huong dinh tam giac (PAKMA 2002 luu co `winkel_links`: dinh nam ben
# trai hay ben phai canh day). Mac dinh "up" = hinh dang cu -> file .pap cu
# khong doi hinh khi mo lai.
ATTR_TRIANGLE_ORIENTATION = "orientation"
TRIANGLE_ORIENTATION_UP = "up"
TRIANGLE_ORIENTATION_DOWN = "down"
TRIANGLE_ORIENTATION_LEFT = "left"
TRIANGLE_ORIENTATION_RIGHT = "right"
TRIANGLE_ORIENTATIONS = (
    TRIANGLE_ORIENTATION_UP, TRIANGLE_ORIENTATION_DOWN,
    TRIANGLE_ORIENTATION_LEFT, TRIANGLE_ORIENTATION_RIGHT,
)

# ---------------------------------------------------------------------------
# ClockWidget (Delphi PAKMA: zUhr - dong ho kim thoi gian thuc)
# Doi tuong dang TRON nen luon KHOA TI LE (keep_aspect_ratio = True).
# ---------------------------------------------------------------------------
CLOCK_DEFAULT_WIDTH = 120.0
CLOCK_DEFAULT_HEIGHT = 120.0
CLOCK_COLOR_FACE = "#FFFFFF"
CLOCK_COLOR_BORDER = "#334155"
CLOCK_COLOR_TICK = "#475569"
CLOCK_COLOR_HOUR = "#0F172A"
CLOCK_COLOR_MINUTE = "#1D4ED8"
CLOCK_COLOR_SECOND = "#DC2626"
CLOCK_BORDER_WIDTH = 2.0
CLOCK_TICK_COUNT = 12
CLOCK_FONT_SIZE = 7
# Thuoc tinh model
ATTR_SHOW_SECONDS = "showseconds"
ATTR_CLOCK_HOUR = "hour"
ATTR_CLOCK_MINUTE = "minute"
ATTR_CLOCK_RUNNING = "running"
# 0.7.19: gia tri ung voi MOT vong kim khi kim duoc dieu khien bang bien
# (PAKMA 2002: tsUhr - "Full circle equals", mac dinh 60.000).
ATTR_CLOCK_FULL_CIRCLE = "fullcircle"
CLOCK_FULL_CIRCLE = 60.0

# ---------------------------------------------------------------------------
# ResistorChainWidget (Delphi PAKMA: zWiderstandskette / Rechteckkette)
# N o vuong noi tiep nhau giua 2 diem mut, dung de ve mach dien.
# ---------------------------------------------------------------------------
RESISTOR_CHAIN_DEFAULT_WIDTH = 160.0
RESISTOR_CHAIN_DEFAULT_HEIGHT = 42.0
RESISTOR_CHAIN_COUNT = 4
RESISTOR_CHAIN_COLOR_FILL = "#F8FAFC"
RESISTOR_CHAIN_COLOR_BORDER = "#334155"
RESISTOR_CHAIN_BORDER_WIDTH = 1.4
RESISTOR_CHAIN_BREADTH = 34.0
RESISTOR_CHAIN_MIN_COUNT = 1
RESISTOR_CHAIN_MAX_COUNT = 20
# Delphi TWiderstandkette: f_l (Factor of rectangle length) va che do tu dong
# cua W_breite / l_breite (0 = tu dong, dung dung cong thuc Get_autobreite).
ATTR_CHAIN_FACTOR_LENGTH = "factorlength"
RESISTOR_CHAIN_FACTOR_LENGTH = 1.0
RESISTOR_CHAIN_FACTOR_MIN = 0.0
RESISTOR_CHAIN_FACTOR_MAX = 1.5
RESISTOR_CHAIN_AUTO_WIDTH_FACTOR = 0.35   # W_breite := round(0.35 * W_laenge)
RESISTOR_CHAIN_MIN_WIDTH = 2.0

# ---------------------------------------------------------------------------
# ScaleWidget (Delphi PAKMA: zSkala - thang chia do co so va vach chia)
# ---------------------------------------------------------------------------
SCALE_DEFAULT_WIDTH = 180.0
SCALE_DEFAULT_HEIGHT = 50.0
SCALE_MIN = 0.0
SCALE_MAX = 10.0
SCALE_TICKS = 10
SCALE_COLOR_LINE = "#0F172A"
SCALE_COLOR_TICK = "#334155"
SCALE_COLOR_TEXT = "#0F172A"
SCALE_COLOR_POINTER = "#DC2626"
SCALE_LINE_WIDTH = 1.6
SCALE_FONT_SIZE = 7
# Thuoc tinh model
ATTR_SCALE_MIN = "scalemin"
ATTR_SCALE_MAX = "scalemax"
ATTR_SCALE_TICKS = "scaleticks"
ATTR_SCALE_VERTICAL = "scalevertical"
ATTR_SCALE_VALUE = "value"
# Delphi TSkala (tsSkala): 10 muc bo sung
ATTR_SCALE_REFERENCE = "scalereference"       # ReferenzName
ATTR_SCALE_REF_POINT = "scalerefpoint"         # ReferenzPunkt: "start" / "end"
ATTR_SCALE_SHOW_NAME = "scaleshowname"         # bSkalaElementnamenZeigen
ATTR_SCALE_SPACING = "scalespacing"            # StrichAbstand (0 = tu dong)
ATTR_SCALE_AUTO_DIVISION = "scaleautodivision"  # cSkalaAutomatischeUnterteilung
ATTR_SCALE_UNIT = "scaleunit"                  # EinheitX / EinheitY
ATTR_SCALE_UNIT_POS = "scaleunitpos"           # EinheitPositionObenLinks
ATTR_SCALE_KEEP_ZERO = "scalekeepzero"         # cSkalaNullZeichnen
ATTR_SCALE_EXTRA_DIV = "scaleextradiv"         # cSkalaUnterteilungMehrZeichnen
SCALE_REF_POINT_START = "start"
SCALE_REF_POINT_END = "end"
SCALE_REF_POINTS = (SCALE_REF_POINT_START, SCALE_REF_POINT_END)
SCALE_UNIT_POS_ABOVE_LEFT = "above_left"
SCALE_UNIT_POS_UNDER_RIGHT = "under_right"
SCALE_UNIT_POSITIONS = (SCALE_UNIT_POS_ABOVE_LEFT, SCALE_UNIT_POS_UNDER_RIGHT)
# Vach chia toi thieu cach nhau bao nhieu pixel khi tu dong chon buoc nhay
SCALE_MIN_TICK_DISTANCE = 40.0
# Buoc nhay dep: 1 / 2 / 5 / 10 x 10^n (PAKMA Get_autobreite cua TSkala)
SCALE_NICE_STEPS = (1.0, 2.0, 5.0, 10.0)

# --- Polygon drawing rubberband colors (PolygonDrawingStrategy) ---
COLOR_POLY_DRAW_LINE = "#0066CC"
COLOR_POLY_DRAW_RUBBER = "#2563EB"
COLOR_POLY_DRAW_CLOSE = "#10B981"
COLOR_POLY_DRAW_WHITE = "#FFFFFF"

# --- Triangle vertex handle colors (TriangleVertexHandle) ---
COLOR_TRI_VERTEX_FILL = "#FFFFFF"
COLOR_TRI_VERTEX_BORDER = "#0066CC"
COLOR_TRI_VERTEX_HOVER_BORDER = "#2563EB"
COLOR_TRI_VERTEX_HOVER_FILL = "#60A5FA"
