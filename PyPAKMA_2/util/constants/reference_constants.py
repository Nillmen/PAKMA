"""
Catalog thuoc tinh @ theo loai doi tuong animation (phan loai + danh sach token SO).

Dung cho popup `@` (formula_line_edit) de goi y thuoc tinh phu hop voi tung loai
doi tuong dang tham chieu. Chi liet ke token SO (geometry/size/angle/radius/value/
count/range...) vi `@` dung de soan cong thuc SO -> loai bo thuoc tinh chuoi
(text/html/align/url/color/name...).

Day la bang goi y (autocomplete), KHONG phai hop dong runtime: chi cac anchor
(elastic/tether) + nhung token da co getter trong WidgetWrapper moi chac chan
dinh gia duoc luc chay.
"""
from util.constants.arrow_constants import (
    BLOCK_ANCHORS, ENDPOINT_ANCHORS, TRIANGLE_ANCHORS, CORNER_ANCHORS,
    POLYGON_VERTEX_ANCHORS,
)
from util.constants.shapes_constants import (
    SHAPE_PREFIX_RECT, SHAPE_PREFIX_LABEL_RECT, SHAPE_PREFIX_POLYGON,
    SHAPE_PREFIX_OVAL, SHAPE_PREFIX_BALL, SHAPE_PREFIX_CIRCLE,
    SHAPE_PREFIX_TRIANGLE, SHAPE_PREFIX_LINE, SHAPE_PREFIX_CLOCK,
    SHAPE_PREFIX_RESISTOR_CHAIN, SHAPE_PREFIX_SCALE,
    SHAPE_PREFIX_ARROW, SHAPE_PREFIX_VECTOR, SHAPE_PREFIX_SPRING, SHAPE_PREFIX_BAR,
    SHAPE_PREFIX_CHAIN_VECTOR, SHAPE_PREFIX_MULTI_VECTOR,
    SHAPE_PREFIX_TEXT, SHAPE_PREFIX_TEXTAREA,
)
from util.constants.gauges_constants import (
    GAUGE_PREFIX_IMAGE,
    GAUGE_PREFIX_VIDEO,
    GAUGE_PREFIX_ANALOG, GAUGE_PREFIX_LINEAR, GAUGE_PREFIX_THERM, GAUGE_PREFIX_DIGITAL,
    GAUGE_PREFIX_PIN, GAUGE_PREFIX_COORD, GAUGE_PREFIX_MOUSE,
    GRAPH_PREFIX, PLOTTER3D_PREFIX,
    INPUT_PREFIX_BUTTON, INPUT_PREFIX_SCROLLBAR, INPUT_PREFIX_CHOICE,
    INPUT_PREFIX_OPTION, INPUT_PREFIX_TOUCHPAD, INPUT_PREFIX_EDIT,
)
from util.constants.shapes_constants import SHAPE_PREFIX_TEXTVIEW

# --- Nhom anchor lay tu mot nguon su that (BLOCK_ANCHORS / ENDPOINT_ANCHORS / TRIANGLE_ANCHORS) ---
_ANCHOR_BLOCK = tuple((t, "anchor") for t in BLOCK_ANCHORS)          # 10 neo truc nhat vat khoi
_ANCHOR_ENDPOINT = tuple((t, "anchor") for t in ENDPOINT_ANCHORS)    # startx/starty/endx/endy/middlex/middley
_ANCHOR_TRIANGLE = tuple((t, "anchor") for t in TRIANGLE_ANCHORS)    # p0x/p0y/p1x/p1y/p2x/p2y/apexx/apexy
_ANCHOR_CORNER = tuple((t, "anchor") for t in CORNER_ANCHORS)        # 4 goc hop bao (tach x/y)

# --- Kich thuoc hop bao (bo x/y khoi popup @o vi trung 100% voi centerx/centery;
#     van giu x/y trong REF_PROPERTY_TOKENS va runtime de tuong thich nguoc .pap cu) ---
_SIZE_WH = (("width", "size"), ("height", "size"))

# Dau de nhom hien thi (string English -> khong them key i18n moi).
REF_GROUP_LABELS = {
    "anchor": "Anchor",
    "geom": "Geometry",
    "size": "Size",
    "state": "Value",
    "special": "Special",
}

# Thu tu hien thi nhom trong popup.
REF_GROUP_ORDER = ("anchor", "geom", "size", "state", "special")

# --- Catalog theo loai (bao phu 37/37 Animation Widget, chi token SO, 100% dong bo runtime) ---
REF_CATALOG = {
    "block": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (("angle", "special"),),
    "polygon": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (("count", "special"), ("angle", "special")),
    "triangle": _ANCHOR_BLOCK + _ANCHOR_CORNER + _ANCHOR_TRIANGLE + _SIZE_WH + (("angle", "special"),),
    "oval": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("radius", "size"), ("startangle", "special"), ("arcangle", "special"),
        ("angle", "special"),
    ),
    "circle": _ANCHOR_BLOCK + _ANCHOR_CORNER + _ANCHOR_ENDPOINT + _SIZE_WH + (
        ("radius", "size"), ("length", "size"), ("angle", "special"),
    ),
    "line": _ANCHOR_ENDPOINT + (
        ("length", "size"), ("angle", "special"),
    ),
    "endpoint": _ANCHOR_ENDPOINT + (
        ("length", "size"), ("breadth", "size"), ("angle", "special"),
    ),
    "spring": _ANCHOR_ENDPOINT + (
        ("length", "size"), ("breadth", "size"), ("coils", "special"), ("angle", "special"),
    ),
    "resistor_chain": _ANCHOR_ENDPOINT + (
        ("length", "size"), ("breadth", "size"), ("count", "special"), ("angle", "special"),
    ),
    "vector_chain": _ANCHOR_ENDPOINT + (
        ("length", "size"), ("count", "special"), ("angle", "special"),
    ),
    "text": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (("angle", "special"),),
    "image": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("nativewidth", "size"), ("nativeheight", "size"), ("angle", "special"),
    ),
    "multi_image": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("index", "state"), ("framecount", "special"),
        ("nativewidth", "size"), ("nativeheight", "size"), ("angle", "special"),
    ),
    "video": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("duration", "special"), ("fps", "special"),
        ("totalframes", "special"), ("currentframe", "state"), ("startframe", "special"),
        ("nativewidth", "size"), ("nativeheight", "size"), ("angle", "special"),
    ),
    "gauge": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("value", "state"), ("min", "state"), ("max", "state"),
    ),
    "digit_gauge": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (("value", "state"),),
    "scale": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("value", "state"), ("min", "state"), ("max", "state"),
        ("ticks", "special"), ("angle", "special"),
    ),
    "clock": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("value", "state"), ("hour", "state"), ("minute", "state"), ("fullcircle", "special"),
    ),
    "control": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (("value", "state"),),
    "scrollbar": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("value", "state"), ("min", "state"), ("max", "state"), ("step", "special"),
    ),
    "touchpad": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("value", "state"), ("valuex", "state"), ("valuey", "state"),
        ("xmin", "special"), ("xmax", "special"), ("ymin", "special"), ("ymax", "special"),
    ),
    "mouse": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("value", "state"), ("valuex", "state"), ("valuey", "state"), ("delay", "special"),
    ),
    "coord": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("xrange", "special"), ("yrange", "special"),
    ),
    "graph": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("xmin", "special"), ("xmax", "special"),
        ("ymin", "special"), ("ymax", "special"),
        ("xstep", "special"), ("ystep", "special"),
    ),
    "plotter3d": _ANCHOR_BLOCK + _ANCHOR_CORNER + _SIZE_WH + (
        ("xmin", "special"), ("xmax", "special"),
        ("ymin", "special"), ("ymax", "special"),
        ("zmin", "special"), ("zmax", "special"),
        ("aperture", "special"),
    ),
    "pin": _ANCHOR_BLOCK + (("angle", "special"),),
    # Fallback: dung object cua BLOCK_ANCHORS (10 neo) nhu cu.
    "unknown": _ANCHOR_BLOCK,
}

# --- Token thuoc tinh runtime dich duoc (dong bo 1-1 voi REF_CATALOG + _REF_TERM_PATTERN) ---
# Tu dong gop MOI token trong REF_CATALOG de khong bao gio co "dead token" bi validator bao sai.
_CATALOG_TOKENS = frozenset(
    tok.lower()
    for entries in REF_CATALOG.values()
    for tok, _grp in entries
)
REF_PROPERTY_TOKENS = frozenset(
    set(BLOCK_ANCHORS) | set(ENDPOINT_ANCHORS) | set(TRIANGLE_ANCHORS)
    | set(CORNER_ANCHORS) | set(POLYGON_VERTEX_ANCHORS)
    | _CATALOG_TOKENS
    | {"x", "y", "w", "h", "width", "height", "pos", "center",
       "top", "bottom", "left", "right",
       "p0", "p1", "p2", "apex",
       "radius", "length", "breadth", "angle", "value", "valuex", "valuey", "count"}
    | {f"p{i}" for i in range(1, 31)}
)

# --- Bang phan loai theo PREFIX doi tuong (day du 37/37 Animation Widget) ---
_PREFIX_TO_CATEGORY = {
    SHAPE_PREFIX_RECT: "block",
    SHAPE_PREFIX_LABEL_RECT: "block",
    SHAPE_PREFIX_POLYGON: "polygon",
    SHAPE_PREFIX_TRIANGLE: "triangle",
    SHAPE_PREFIX_CLOCK: "clock",
    SHAPE_PREFIX_OVAL: "oval",
    SHAPE_PREFIX_BALL: "oval",
    SHAPE_PREFIX_CIRCLE: "circle",
    SHAPE_PREFIX_LINE: "line",
    SHAPE_PREFIX_VECTOR: "line",
    SHAPE_PREFIX_ARROW: "endpoint",
    SHAPE_PREFIX_BAR: "endpoint",
    SHAPE_PREFIX_SPRING: "spring",
    SHAPE_PREFIX_RESISTOR_CHAIN: "resistor_chain",
    SHAPE_PREFIX_CHAIN_VECTOR: "vector_chain",
    SHAPE_PREFIX_MULTI_VECTOR: "vector_chain",
    SHAPE_PREFIX_SCALE: "scale",
    SHAPE_PREFIX_TEXT: "text",
    SHAPE_PREFIX_TEXTAREA: "text",
    SHAPE_PREFIX_TEXTVIEW: "text",
    GAUGE_PREFIX_IMAGE: "image",
    GAUGE_PREFIX_VIDEO: "video",
    GAUGE_PREFIX_ANALOG: "gauge",
    GAUGE_PREFIX_LINEAR: "gauge",
    GAUGE_PREFIX_THERM: "gauge",
    GAUGE_PREFIX_DIGITAL: "digit_gauge",
    GAUGE_PREFIX_PIN: "pin",
    GAUGE_PREFIX_COORD: "coord",
    GAUGE_PREFIX_MOUSE: "mouse",
    GRAPH_PREFIX: "graph",
    PLOTTER3D_PREFIX: "plotter3d",
    INPUT_PREFIX_BUTTON: "control",
    INPUT_PREFIX_SCROLLBAR: "scrollbar",
    INPUT_PREFIX_CHOICE: "control",
    INPUT_PREFIX_OPTION: "control",
    INPUT_PREFIX_TOUCHPAD: "touchpad",
    INPUT_PREFIX_EDIT: "control",
}


def ref_category(widget) -> str:
    """Phan loai widget animation -> khoa trong REF_CATALOG (block/oval/video/graph/...).

    Nhan dien qua thuoc tinh PREFIX cua lop (phan biet MultiImageWidget vs ImageWidget);
    khong khop -> 'unknown'.
    """
    if widget is None:
        return "unknown"
    prefix = getattr(widget, "PREFIX", None)
    if prefix == GAUGE_PREFIX_IMAGE and hasattr(widget, "frame_count"):
        return "multi_image"
    if prefix and prefix in _PREFIX_TO_CATEGORY:
        return _PREFIX_TO_CATEGORY[prefix]
    return "unknown"


def catalog_for_widget(widget):
    """Tra ve danh sach (token, nhom) goi y cho widget; fallback 'unknown'."""
    cat = ref_category(widget)
    if cat == "polygon" and widget is not None:
        pts = tuple(getattr(widget, "point_names", ()) or ())
        if pts:
            n = len(pts)
        elif hasattr(widget, "_point_count") and callable(widget._point_count):
            n = int(widget._point_count() or 3)
        else:
            n = 3
        n = max(3, min(30, n))
        verts = tuple(
            (f"p{i}{axis}", "anchor")
            for i in range(1, n + 1)
            for axis in ("x", "y")
        )
        return _ANCHOR_BLOCK + verts + _ANCHOR_CORNER + _SIZE_WH + (("count", "special"), ("angle", "special"))
    return REF_CATALOG.get(cat, REF_CATALOG["unknown"])
