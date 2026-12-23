"""
Danh mục hằng số tên file icon trong resources/images/.
Tập trung tại Icons để tuyệt đối không có magic string ở bất cứ file logic nào.
"""

class Icons:
    # --- Main Toolbar ---
    EXIT = "exit.gif"
    LOCKED = "locked.gif"
    UNLOCKED = "unlocked.gif"
    NEW = "new.gif"
    LOAD = "load.gif"
    SAVE = "save.gif"
    PRINT = "print.gif"
    COMPILE = "ed_Compile.gif"
    FONT = "ed_Font.gif"
    PRJ_OPTIONS = "prjoptions.gif"
    SETTINGS = "settings.png"          # Nut Cai dat cap ung dung (PAKMA-Einstellungen)
    MEASLE_SETUP = "measlesetup.gif"
    EVENT_LOG = "eventlog.gif"
    SNAPSHOT = "snapshot.gif"
    RUN = "run.gif"
    PAUSE = "pause.gif"
    PAUSED = "paused.gif"
    STOP = "stop.gif"
    STEP = "forward.gif"               # Tien 1 buoc (F11) - tai dung icon ho san co
    REPLAY = "backward.gif"            # Phat lai vet (F10) - tai dung icon ho san co
    RESET = "reset.png"                # 0.8.8: ve dau (vong tron mui ten) - tach khoi stop.gif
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
    EVENT_BOARD = "event_board.png"
    LIVE_VALUES = "live_values.png"
    IMPORT_DATA = "import_data.png"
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
    SHAPE_TEXTVIEW = "textview.gif"                 # TextViewWidget.java (xem HTML chi doc)
    # --- 5 linh kien bo sung cho du bo PAKMA Borland Delphi 5.0 ---
    SHAPE_LINE = "line.gif"                         # zLinie
    SHAPE_TRIANGLE = "triangle.gif"                 # zDreieck
    SHAPE_CIRCLE = "circle.gif"                     # zKreis (TKreis id 6)
    GAUGE_CLOCK = "clock.gif"                       # zUhr
    SHAPE_RESISTOR_CHAIN = "resistorchain.gif"      # zWiderstandskette
    GAUGE_SCALE = "skala.gif"                       # zSkala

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
    VIDEO = "video.gif"                 # Mo rong cua PyPAKMA (PAKMA goc co Video add-on, JPAKMA khong)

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
    APP_ICON = "app_icon.ico"

    # --- Vector & Arrow Designs ---
    ARROW_DESIGN_NONE = "arrowdesignnone.gif"
    ARROW_DESIGN_ANGLE = "arrowdesignangle.gif"
    ARROW_DESIGN_BACKANGLE = "arrowdesignbackangle.gif"
    ARROW_DESIGN_FLAT = "arrowdesignflat.gif"
    ARROW_DESIGN_RING = "arrowdesignring.gif"
    ARROW_DESIGN_LHOOK = "arrowdesignlhook.gif"
    ARROW_DESIGN_RHOOK = "arrowdesignrhook.gif"

