"""
Ánh xạ từ Widget.java & ResizeModifier.java.
Lớp cơ sở cho toàn bộ các đối tượng đồ họa (Widgets) hiển thị trên Canvas.
Kế thừa QGraphicsItem để tận dụng tối đa khả năng tăng tốc phần cứng C++ của Qt.
Hỗ trợ 8 điểm neo Resize (ResizeHandle) co giãn linh hoạt khi được chọn.
"""
import math
import re
from typing import Optional, List, Any, Tuple
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsRectItem, QStyleOptionGraphicsItem, QWidget, QMenu
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QFontMetrics, QPixmap, QCursor, QTransform

from util.resource_manager import get_image_path, get_icon
from util.constants.icons import Icons
from util.i18n import tr
from util import scene_index
from util.app_settings import AppSettings
from util.coord_convention import y_scene_to_user
from util.math_util import color_channel, eval_math_term, format_decimal, wrap_shear_deg
from util.point_binding import has_live_point_binding, is_anim_ref_expr, resolve_point_live
from util.point_geometry import rect_from_points
from util.text_scale import scaled_font_size
from gui.util.color_codec import get_color
from gui.util.widget_snapshot import eval_widget_scalar_value
from util.constants import (
    WIDGET_ICON_WIDTH, WIDGET_ICON_HEIGHT, WIDGET_PADDING,
    WIDGET_LABEL_HEIGHT, WIDGET_MIN_WIDTH,
    WIDGET_LABEL_FONT_FAMILY, WIDGET_LABEL_FONT_SIZE, WIDGET_LABEL_COLOR,
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN, COLOR_HANDLE_FILL, COLOR_HANDLE_BORDER, HANDLE_BORDER_WIDTH,
    SHAPE_MIN_WIDTH, SHAPE_MIN_HEIGHT, MENU_PROPERTIES, MENU_DELETE, MENU_ROTATE,
    MENU_COPY_PASTE, MENU_Z_ORDER, MENU_STAMP_IT, MENU_SHEAR,
    MENU_INSPECTOR,
    ACTION_CUT, ACTION_COPY, ACTION_DUPLICATE, ACTION_DELETE,
    ACTION_BRING_TO_FRONT, ACTION_SEND_TO_BACK,
    ACTION_BRING_FORWARD, ACTION_SEND_BACKWARD, ACTION_LABELS,
    ATTR_STAMP, TAB_ANGLE, TAB_GEOMETRY,
    ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, LABEL_RECT_DEFAULT_HEIGHT, TEXT_COLOR_TEXT,
    ATTR_ANGLE, ATTR_ROTATE_POINT, COLOR_FALLBACK_GRAY,
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT, ATTR_COLOR, ATTR_BORDER_COLOR, ATTR_ALPHA,
    ATTR_ZORDER, ATTR_HIDDEN, ATTR_FROM, ATTR_TO, ATTR_TEXT, ATTR_BREADTH,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_ANGLE, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_TERM_LENGTH, ATTR_TERM_VALUE, ATTR_COORDSYS, ATTR_COORDSYS_IDX,
    ATTR_SELF_ANCHOR, SELF_ANCHOR_GRID, SELF_ANCHOR_DEFAULT,
    ATTR_POS_SOURCE, POS_SOURCE_POINTS, POS_SOURCE_LOCATION,
    ATTR_POS_RELATIVE, ATTR_BASE_X, ATTR_BASE_Y,
    ATTR_TERM_X_START, ATTR_TERM_Y_START, ATTR_TERM_X_END, ATTR_TERM_Y_END,
    ATTR_IS_POLAR, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM, ATTR_COLOR_SCRIPT, ATTR_COLOR_TERM,
    ATTR_NUMBER_FORMAT,
    ATTR_COLOR_R_SCRIPT, ATTR_COLOR_G_SCRIPT, ATTR_COLOR_B_SCRIPT, ATTR_TERM_SHEAR_ANGLE,
    ATTR_SHEAR_ANGLE,
    ATTR_TERM_COLOR_R, ATTR_TERM_COLOR_G, ATTR_TERM_COLOR_B, ATTR_TERM_COLOR_ALPHA,
    SHORTCUT_CUT, SHORTCUT_COPY, SHORTCUT_PASTE, SHORTCUT_DUPLICATE, SHORTCUT_DELETE,
    MENU_EXIT_ROTATE,
    BLOCK_ANCHORS, ENDPOINT_ANCHORS, TRIANGLE_ANCHORS, CORNER_ANCHORS,
    POLYGON_VERTEX_ANCHORS, REF_PROPERTY_TOKENS
)




from gui.widget.resize_handle import HandlePosition, ResizeHandle, ALL_HANDLES


# Regex nhận dạng tham chiếu vật thể trong công thức hoạt hình:
#   <Tên Đối Tượng>.method()   |   doi_tuong.prop   |   <đối_tượng>
# Biên dịch MỘT LẦN ở mức module từ nguồn sự thật duy nhất REF_PROPERTY_TOKENS.
_SORTED_PROP_TOKENS = "|".join(
    re.escape(tok) for tok in sorted(REF_PROPERTY_TOKENS, key=len, reverse=True)
)
_REF_TERM_PATTERN = re.compile(
    r"(?:<([\w\s]+)>|(?:\b([a-zA-Z_]\w*)))\."
    rf"((?i:get[a-zA-Z0-9_]*|{_SORTED_PROP_TOKENS}))(?:\(\))?|<([\w\s]+)>"
)
_ANCHOR_TOKENS = (
    frozenset(BLOCK_ANCHORS)
    | frozenset(ENDPOINT_ANCHORS)
    | frozenset(TRIANGLE_ANCHORS)
    | frozenset(CORNER_ANCHORS)
    | frozenset(POLYGON_VERTEX_ANCHORS)
    | frozenset({"p0", "p1", "p2", "apex"})
    | frozenset(f"p{i}" for i in range(1, 31))
)
_FALLBACK_BALL_NAMES = frozenset(
    ("ball", "circle", "oval", "sphere", "bong", "quabong", "qua_bong", "qua_cau")
)

# Sentinel cho cac gia tri dong (value/text/color) chua tung duoc ap dung lan nao.
_ANIM_UNSET = object()


class Widget(QGraphicsItem):
    """
    Lớp cơ sở cho mọi Widget trên màn hình (Ánh xạ từ Widget.java).
    Hỗ trợ:
      - Tự động di chuyển (ItemIsMovable) và chọn (ItemIsSelectable).
      - Vẽ Icon và nhãn tên (Label) tự động căn giữa.
      - Hiển thị viền khung chọn chuẩn xác khi nhấp chuột.
      - Tự động cập nhật các đường dây ConnectionWidget kết nối khi di chuyển/co giãn.
      - Hỗ trợ 8 điểm neo co giãn (ResizeHandle) cho các Widget hoạt cảnh (Animation).
    """
    ICON_WIDTH = WIDGET_ICON_WIDTH
    ICON_HEIGHT = WIDGET_ICON_HEIGHT
    PADDING = WIDGET_PADDING
    LABEL_HEIGHT = WIDGET_LABEL_HEIGHT

    # Marker class ( Ánh xạ DesignTool.java ): DesignTool widget (Coordinate,
    # Pin, ...) chi co nghia dung khi thiet ke scene -> tu dong AN khi user bam
    # Play (design_mode=False) va hien lai khi quay ve Design. Widget binh
    # thuong khong co hanh vi nay.
    IS_DESIGN_TOOL: bool = False

    # KHOA TI LE khi keo GOC resize: True -> keo goc phai/trai-duoi tang/giam
    # dong thoi ca rong va cao theo ti le hien tai (khong lam meo hinh). Dat True
    # cho cac linh kien co hinh dang co dinh (dong ho kim, nhiet ke, dong ho kim
    # dong). Keo CANH giua van tu do de nguoi dung tinh chinh khi can.
    keep_aspect_ratio: bool = False

    # Cac diem neo co gian hien thi cho widget. Mac dinh = du 8 diem (4 goc + 4
    # giua canh). Widget hinh hop theo chuan PAKMA (chunhat/oval/tam giac) co the
    # gioi han con 2 goc doi bang cach dat = TWO_CORNER_HANDLES.
    resize_handle_positions: tuple = ALL_HANDLES

    # Ràng buộc kích thước tối thiểu & dải tỉ lệ (w/h) tuỳ chọn khi người dùng
    # kéo tay nắm resize tương tác (None = dùng mặc định SHAPE_MIN_WIDTH/HEIGHT
    # và không giới hạn tỉ lệ). Dùng cho các thiết bị đo để tránh quá dẹp/cao.
    min_resize_width = None
    min_resize_height = None
    max_resize_width = None
    max_resize_height = None
    min_aspect_ratio = None
    max_aspect_ratio = None

    # Phase 3: widget tham gia ràng buộc P1/P2 live (giải lại mỗi frame khi
    # chạy mô phỏng). Mặc định False; RectWidget bật True. Chỉ có tác dụng khi
    # khoá P1/P2 có trong model VÀ cờ AppSettings.point_binding_live() bật.
    supports_point_binding: bool = False

    # Loại adapter hình học cho P1/P2: "bbox" (rect/oval: x/y/w/h) hoặc
    # "fromto" (circle/arrow: from/to). Xem util/point_geometry.py.
    point_geometry_kind: str = "bbox"

    # Danh sách điểm điều khiển của phần tử (2 cho rect/oval/circle, 3 cho triangle).
    point_names: tuple = ("P1", "P2")

    # OrtSheet co hien khoi chon diem neo (self-anchor 3x3) cho widget nay khong.
    # Hinh hop / hinh don (rect, oval, tam giac, chu, anh...) dung duoc 9 diem box.
    # Da giac (PolygonWidget) khong co nghia voi 9 diem box -> tat (chi neo tam).
    uses_self_anchor: bool = True

    def __init__(self, name: Any = "", icon_id: str = None, parent=None,
                 width: float = None, height: float = None, model=None):
        super().__init__(parent)
        if hasattr(name, "name") and hasattr(name, "get"):
            actual_name = str(name.name)
            self.model = name
        else:
            actual_name = str(name)
            from model.widget_model import WidgetModel
            self.model = model or WidgetModel(name=actual_name)

        self.name = actual_name
        self.icon_id = icon_id
        self._pixmap = None
        
        # Kích thước cơ sở
        w = width if width is not None else max(self.ICON_WIDTH + self.PADDING * 2, WIDGET_MIN_WIDTH)
        h = height if height is not None else (self.ICON_HEIGHT + self.LABEL_HEIGHT + self.PADDING * 2)
        self._rect = QRectF(-w / 2, -h / 2, w, h)

        if self.model:
            has_endpoints = (
                "x1" in self.model.data or
                "from" in self.model.data or "to" in self.model.data
            )
            if not has_endpoints:
                if "x" not in self.model.data:
                    self.model.put("x", 0)
                if "y" not in self.model.data:
                    self.model.put("y", 0)
                if "width" not in self.model.data:
                    self.model.put("width", int(w) if float(w).is_integer() else w)
                if "height" not in self.model.data:
                    self.model.put("height", int(h) if float(h).is_integer() else h)
        
        # Khả năng co giãn và xoay (mặc định False cho các Node của Tab Model)
        self.is_resizable = False
        self.is_rotatable = False
        self.supports_shear = False  # Làm xiên hình học (Ánh xạ BorderWidget.java)
        self.has_labels = False      # Quản lý 4 nhãn biên (Ánh xạ LabeledWidget.java)
        self.is_design_mode = False  # Chế độ thiết kế / tương tác
        self._rotate_modifier = None
        self._labels = {}

        # Danh sách các mũi tên ConnectionWidget đang cắm vào/ra khỏi widget này
        self.connected_arrows = []

        # Thiết lập các cờ đồ họa cốt lõi của Qt
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)

        # 8 điểm neo co giãn kích thước (Resize Handles)
        self.handles: List[ResizeHandle] = []
        self._active_handle_pos: Optional[int] = None
        self._drag_start_rect: Optional[QRectF] = None
        self._drag_start_pos: Optional[QPointF] = None
        self._drag_start_scene_center: Optional[QPointF] = None
        # B: snapshot hinh hoc LUC BAT DAU keo resize de day lenh undo o end.
        self._resize_undo_old_rect: Optional[QRectF] = None
        self._resize_undo_old_center: Optional[QPointF] = None

    def _init_handles(self):
        """Khoi tao cac diem neo co gian kich thuoc khi is_resizable = True."""
        if not self.handles and self.is_resizable:
            self.handles = [ResizeHandle(i, self) for i in self.resize_handle_positions]
            self._layout_handles()
            self._update_handles_visibility()

    def rect(self) -> QRectF:
        """Trả về hình chữ nhật kích thước nội dung của Widget."""
        return self._rect

    # Quy ước (x, y) lưu trong model - MỘT nơi duy nhất quyết định, mọi chỗ ghi
    # (itemChange, MoveWidgetCommand) và đọc (update_from_model) đều đi qua đây.
    def model_xy_from_pos(self, pos: QPointF) -> tuple:
        """pos() (TÂM trên Scene) -> (x, y) lưu model.

        Vật khối: góc trên-trái KHÔNG XOAY = pos + _rect.topLeft() (Java JPAKMA
        setBounds). Không dùng mapToScene() vì nó áp thêm biến dạng xoay ->
        khi widget nghiêng sẽ lưu sai, lệch với OrtSheet (tâm = x + w/2).
        """
        top_left = pos + self._rect.topLeft()
        return top_left.x(), top_left.y()

    def pos_from_model_xy(self, x: float, y: float) -> QPointF:
        """Ngược của model_xy_from_pos: (x, y) model -> pos() (TÂM trên Scene)."""
        return QPointF(x - self._rect.left(), y - self._rect.top())

    def sync_model_position_from_geometry(self):
        """Ghi lại (x, y) trong model theo pos() + _rect HIỆN TẠI.

        Dùng cho các thay đổi KÍCH THƯỚC bằng code (không qua kéo tay): setRect()
        chỉ ghi width/height mà không đụng x/y, trong khi model lưu x/y = góc
        trên-trái (model_xy_from_pos). Nếu không đồng bộ, tâm suy ra từ model
        (x + w/2) sẽ lệch khỏi pos() thực -> mở/đóng Properties hoặc lưu/nạp lại
        file làm đối tượng "nhảy". Gọi NGAY SAU setRect(...).

        Bỏ qua vật 2 điểm mút (hình học do from/to quyết định, không dùng x/y box).
        """
        if not getattr(self, "model", None):
            return
        if hasattr(self, "p_from") and hasattr(self, "p_to"):
            return
        mx, my = self.model_xy_from_pos(self.pos())
        self.model.put(ATTR_X, mx)
        self.model.put(ATTR_Y, my)

    def _is_design_mode_active(self) -> bool:
        """Chế độ thiết kế đang bật hay không?

        Ưu tiên cờ của SCENE (WidgetPanel.is_design_mode) vì đó là nguồn chuẩn:
        widget mới tạo có thể chưa được gọi set_design_mode(True), trong khi cờ
        của scene luôn đúng ở mọi thời điểm. Không có scene (test đơn lẻ) thì
        lấy cờ của chính widget (mặc định True để không chặn oan).
        """
        scene = self.scene()
        if scene is not None and hasattr(scene, "is_design_mode"):
            return bool(scene.is_design_mode)
        return bool(getattr(self, "is_design_mode", True))

    def anchor_names(self) -> tuple:
        """Bộ tên neo hợp lệ cho loại widget này.

        Mặc định = 10 neo trực nhật vật khối + 8 neo GÓC hộp bao (topleft*/
        topright*/bottomleft*/bottomright*). Hình tròn override 4 góc thành
        điểm TRÊN VÀNH (xem CircleWidget.get_anchor_scene_pos).
        """
        return BLOCK_ANCHORS + CORNER_ANCHORS

    def get_anchor_scene_pos(self, anchor: str) -> Optional[QPointF]:
        """Tọa độ Scene của điểm neo trực nhật (rotation-safe qua mapToScene).

        Trả None nếu token không thuộc bộ neo của loại này (caller fallback).
        Đây là chỗ duy nhất định nghĩa neo trực nhật cho vật khối.
        """
        r = self.rect()
        cx = r.center().x()
        cy = r.center().y()
        prop = (anchor or "center").strip().lower()
        if prop in ("centerx", "centery", "center", "x", "y"):
            local_pt = QPointF(cx, cy)
        elif prop in ("topleft", "topleftx", "toplefty"):
            local_pt = QPointF(r.left(), r.top())
        elif prop in ("topright", "toprightx", "toprighty"):
            local_pt = QPointF(r.right(), r.top())
        elif prop in ("bottomleft", "bottomleftx", "bottomlefty"):
            local_pt = QPointF(r.left(), r.bottom())
        elif prop in ("bottomright", "bottomrightx", "bottomrighty"):
            local_pt = QPointF(r.right(), r.bottom())
        elif prop in ("left", "leftx", "lefty"):
            local_pt = QPointF(r.left(), cy)
        elif prop in ("right", "rightx", "righty"):
            local_pt = QPointF(r.right(), cy)
        elif prop in ("top", "topx", "topy"):
            local_pt = QPointF(cx, r.top())
        elif prop in ("bottom", "bottomx", "bottomy"):
            local_pt = QPointF(cx, r.bottom())
        else:
            # Token không thuộc neo trực nhật của loại này -> để caller fallback.
            return None
        return self.mapToScene(local_pt)

    def relative_ref_points(self) -> List[Tuple[str, str]]:
        """Danh sách (stored_key, display_label) không trùng lặp cho combo chọn điểm mốc Relative."""
        if getattr(self, "supports_point_binding", False):
            kind = getattr(self, "point_geometry_kind", "bbox")
            if kind == "bbox":
                return [
                    ("Center", "Center"),
                    ("P1", "TopLeft (P1)"),
                    ("Top", "Top"),
                    ("TopRight", "TopRight"),
                    ("Left", "Left"),
                    ("Right", "Right"),
                    ("BottomLeft", "BottomLeft"),
                    ("Bottom", "Bottom"),
                    ("P2", "BottomRight (P2)"),
                ]
            if kind == "single":
                return [
                    ("Center", "Center"),
                    ("P1", "TopLeft (P1)"),
                    ("Top", "Top"),
                    ("TopRight", "TopRight"),
                    ("Left", "Left"),
                    ("Right", "Right"),
                    ("BottomLeft", "BottomLeft"),
                    ("Bottom", "Bottom"),
                    ("BottomRight", "BottomRight"),
                ]
        return [
            ("Center", "Center"),
            ("TopLeft", "TopLeft"),
            ("Top", "Top"),
            ("TopRight", "TopRight"),
            ("Left", "Left"),
            ("Right", "Right"),
            ("BottomLeft", "BottomLeft"),
            ("Bottom", "Bottom"),
            ("BottomRight", "BottomRight"),
        ]

    def canonical_ref_point(self, ref_point: str) -> str:
        """Quy đổi các tên tương đương (vd TopLeft -> P1 trên widget bbox) để không lặp dòng khi nạp file cũ."""
        low = (ref_point or "").strip().lower()
        if getattr(self, "supports_point_binding", False):
            kind = getattr(self, "point_geometry_kind", "bbox")
            if kind == "bbox":
                if low == "topleft":
                    return "P1"
                if low == "bottomright":
                    return "P2"
            elif kind == "single":
                if low == "topleft":
                    return "P1"
        return (ref_point or "").strip()

    def valid_self_anchors(self) -> tuple:
        """Tập hợp tên điểm neo hợp lệ của chính widget (mặc định: 9 điểm lưới SELF_ANCHOR_GRID)."""
        return tuple(SELF_ANCHOR_GRID.keys())

    def self_anchor_name(self, name: Optional[str] = None) -> str:
        """Ten diem neo CUA CHINH widget (F). name None -> doc model ATTR_SELF_ANCHOR.

        Mac dinh 'center' = hanh vi JPAKMA cu (OrtSheet X/Y = TAM). Token khong
        hop le -> ve 'center' (an toan cho file cu / vat 2 mut).
        """
        if name is None:
            raw = ""
            if getattr(self, "model", None):
                raw = self.model.get_string(ATTR_SELF_ANCHOR, "") or ""
            name = (raw or SELF_ANCHOR_DEFAULT).strip().lower()
        else:
            name = (name or SELF_ANCHOR_DEFAULT).strip().lower()
        return name if name in self.valid_self_anchors() else SELF_ANCHOR_DEFAULT

    def self_anchor_local_point(self, name: Optional[str] = None) -> QPointF:
        """Toa do LOCAL (he toa do widget) cua diem neo da chon tren _rect hien tai.

        'center' -> tam _rect = (0, 0) (vhat khoi luu _rect dinh tam quanh pos).
        """
        r = self._rect
        anch = self.self_anchor_name(name)
        u, v = SELF_ANCHOR_GRID.get(anch, (0.5, 0.5))
        return QPointF(r.left() + u * r.width(), r.top() + v * r.height())

    def self_anchor_scene_offset(self, name: Optional[str] = None) -> QPointF:
        """Vector độ lệch trên Scene từ tâm pos() tới điểm neo đã chọn (rotation/custom-vertex safe)."""
        return self.mapToScene(self.self_anchor_local_point(name)) - self.pos()

    def anchor_picker_layout(self) -> tuple:
        """Bo (ten, hang, cot) cac nut chon diem neo hien tren OrtSheet.

        Mac dinh: luoi 3x3 day du (9 diem hop bao) cho hinh chu nhat/hop. Hinh dac
        biet co the override (tam giac 4 nut, oval 5 nut...).
        """
        return (
            ("topleft", 0, 0), ("top", 0, 1), ("topright", 0, 2),
            ("left", 1, 0), ("center", 1, 1), ("right", 1, 2),
            ("bottomleft", 2, 0), ("bottom", 2, 1), ("bottomright", 2, 2),
        )

    def _apply_anchor_position(self, tx: float, ty: float,
                               have_x: bool = True, have_y: bool = True,
                               anchor_name: Optional[str] = None) -> bool:
        """Dời widget để CHÍNH điểm neo đã chọn rơi đúng tọa độ (tx, ty) trên Scene.

        Chuẩn toán học thống nhất toàn hệ thống (khớp WidgetWrapper.moveCenterTo,
        pms_script_generator và Delta X0/Y0):
            anchor_scene = mapToScene(self_anchor_local_point(anchor_name))
            new_pos = pos + (target - anchor_scene)
        Ví dụ: chọn neo 'bottom' và đặt Y=0 -> cạnh đáy nằm đúng trên đường Y=0.
        Rotation-safe vì tính trực tiếp từ mapToScene; anchor='center' -> y hệt
        setPos(tx, ty). Trả về True nếu widget thực sự di chuyển.
        """
        anchor_scene = self.mapToScene(self.self_anchor_local_point(anchor_name))
        dx = (tx - anchor_scene.x()) if have_x else 0.0
        dy = (ty - anchor_scene.y()) if have_y else 0.0
        if abs(dx) < 1e-9 and abs(dy) < 1e-9:
            return False
        self.setPos(self.x() + dx, self.y() + dy)
        return True

    def is_point_only_widget(self) -> bool:
        """True với widget thuần điểm không có trang Formula (MultiVector/ChainVector)."""
        return getattr(self, "point_geometry_kind", "bbox") in (
            "fromto_xy", "single_posxy",
        )

    def effective_pos_source(self) -> str:
        """Nguồn điều khiển hình học duy nhất của widget: 'points' hoặc 'location'."""
        from util.point_binding import resolve_pos_source
        return resolve_pos_source(
            getattr(self, "model", None),
            bool(getattr(self, "supports_point_binding", False)),
            is_point_only=self.is_point_only_widget(),
            points=getattr(self, "point_names", ("P1", "P2")),
        )

    def is_relative_position(self) -> bool:
        """X/Y có đang ở chế độ TƯƠNG ĐỐI (Delta) hay không (đọc từ model)."""
        model = getattr(self, "model", None)
        if not model:
            return False
        try:
            return bool(model.get_int(ATTR_POS_RELATIVE, 0))
        except Exception:
            return False

    def location_base_offset(self) -> tuple:
        """Gốc (X0, Y0) cộng vào xterm/yterm khi bật Delta; (0, 0) khi tắt.

        Nhờ vậy công thức X/Y chỉ là ĐỘ DỜI: vật giữ nguyên chỗ đặt thiết kế
        khi Delta = 0 thay vì nhảy về giá trị tuyệt đối tính được.
        """
        model = getattr(self, "model", None)
        if not model or not self.is_relative_position():
            return 0.0, 0.0

        def _num(key: str) -> float:
            try:
                val = float(model.get(key, 0) or 0)
            except (TypeError, ValueError):
                return 0.0
            return val if math.isfinite(val) else 0.0

        return _num(ATTR_BASE_X), _num(ATTR_BASE_Y)

    # ------------------------------------------------------------------
    # Quy đổi tọa độ dùng chung cho mô phỏng (apply_simulation_step) và xem
    # trước lúc thiết kế (apply_design_location_preview, preview_*_from_text)
    # để hai luồng luôn đặt vật ở CÙNG một vị trí.
    #
    # "User space" = không gian giá trị công thức: hệ tọa độ của coordsys nếu
    # widget gắn coordsys, ngược lại là Scene với trục Y hướng lên.
    # ------------------------------------------------------------------
    def _coordsys_index(self) -> int:
        """Chỉ mục thang đo coordsys đang lưu trong model (mặc định 0)."""
        model = getattr(self, "model", None)
        if not model:
            return 0
        try:
            idx = int(model.get(ATTR_COORDSYS_IDX, 0) or 0)
        except (TypeError, ValueError):
            return 0
        return idx if idx >= 0 else 0

    def _resolve_coord_widget(self):
        """Widget hệ tọa độ (CoordWidget/GraphWidget) mà ATTR_COORDSYS trỏ tới (chặn tự gắn)."""
        model = getattr(self, "model", None)
        if not model:
            return None
        coordsys_name = model.get(ATTR_COORDSYS) or model.get("coordSys")
        if coordsys_name and self.scene():
            from util import scene_index
            cw = scene_index.find_widget(self.scene(), str(coordsys_name))
            if cw is not None and cw is not self and hasattr(cw, "to_screen"):
                return cw
        return None

    _COORD_UNSET = object()

    def _coord_frame(self, coord_w=_COORD_UNSET, scale_idx: Optional[int] = None):
        """CoordFrame đang áp dụng (không truyền arg -> tự tra; truyền None -> Screen)."""
        from util.coord_convention import CoordFrame, format_coordsys_label
        if coord_w is self._COORD_UNSET:
            coord_w = self._resolve_coord_widget()
        if coord_w is None or coord_w is self:
            return CoordFrame.screen()
        idx = self._coordsys_index() if scale_idx is None else (int(scale_idx) if int(scale_idx) >= 0 else 0)
        if hasattr(coord_w, "coord_frame"):
            return coord_w.coord_frame(idx)
        is_graph = hasattr(coord_w, "get_scale")
        ox, oy = coord_w.to_screen(0.0, 0.0, idx) if is_graph else coord_w.to_screen(0.0, 0.0)
        ux, uy = coord_w.to_screen(1.0, 1.0, idx) if is_graph else coord_w.to_screen(1.0, 1.0)
        lbl = format_coordsys_label(
            str(getattr(coord_w, "name", "") or ""),
            idx if is_graph else -1,
            is_graph=is_graph,
        )
        return CoordFrame(ox=float(ox), oy=float(oy), sx=float(ux - ox), sy=float(uy - oy), label=lbl)

    def _coord_to_scene(self, coord_w, px: float, py: float) -> tuple:
        """Tọa độ trong hệ coordsys -> Scene (đúng thang đo đã chọn)."""
        if coord_w is None:
            return float(px), float(py)
        return self._coord_frame(coord_w).to_scene(px, py)

    def _scene_to_coord(self, coord_w, sx: float, sy: float) -> tuple:
        """Ngược của _coord_to_scene: Scene -> tọa độ trong hệ coordsys."""
        if coord_w is None:
            return float(sx), float(sy)
        return self._coord_frame(coord_w).from_scene(sx, sy)

    def _user_to_scene_pt(self, coord_w, ux: float, uy: float) -> tuple:
        """User space -> Scene."""
        return self._coord_frame(coord_w).to_scene(ux, uy)

    def _scene_to_user_pt(self, coord_w, sx: float, sy: float) -> tuple:
        """Scene -> User space."""
        return self._coord_frame(coord_w).from_scene(sx, sy)

    def _delta_to_scene(self, coord_w, dx: float, dy: float) -> tuple:
        """Vector độ dời có dấu: User space -> Scene."""
        return self._coord_frame(coord_w).delta_to_scene(dx, dy)

    def _delta_from_scene(self, coord_w, dsx: float, dsy: float) -> tuple:
        """Vector độ dời có dấu: Scene -> User space."""
        return self._coord_frame(coord_w).delta_from_scene(dsx, dsy)

    def _size_to_scene(self, coord_w, w: float, h: float) -> tuple:
        """Kích thước (không âm): User space -> Scene."""
        return self._coord_frame(coord_w).size_to_scene(w, h)

    def _size_from_scene(self, coord_w, sw: float, sh: float) -> tuple:
        """Kích thước (không âm): Scene -> User space."""
        return self._coord_frame(coord_w).size_from_scene(sw, sh)

    def _location_target_scene(self, nx: Optional[float], ny: Optional[float],
                               coord_w=None, base_x: float = 0.0,
                               base_y: float = 0.0, coord_frame=None,
                               is_delta: bool = False,
                               anchor_name: Optional[str] = None) -> Optional[tuple]:
        """Vị trí Scene mà điểm neo của widget khối phải đặt tới.

        nx/ny: giá trị công thức X/Y (user space) hoặc None nếu trục đó không
        có công thức. base_x/base_y: gốc Delta (X0, Y0) lưu trong model theo hệ
        Scene. Khi ``is_delta=True``, quy đổi ``(base_x, base_y)`` sang ``frame``
        (tức ``scene_base + delta_to_scene(nx, ny)``). Trục không có công thức
        giữ đúng tọa độ hiện tại của ``self_anchor``. Trả None khi cả hai trục
        đều không có giá trị.
        """
        if nx is None and ny is None:
            return None
        from util.coord_convention import y_scene_to_user
        frame = coord_frame if coord_frame is not None else self._coord_frame(coord_w)
        if hasattr(self, "self_anchor_local_point"):
            anchor_pt = self.mapToScene(self.self_anchor_local_point(anchor_name))
            cur_ux, cur_uy = frame.from_scene(anchor_pt.x(), anchor_pt.y())
        else:
            cur_ux, cur_uy = frame.from_scene(self.x(), self.y())
        if is_delta:
            bux, buy = frame.from_scene(base_x, base_y)
            ux = nx + bux if nx is not None else cur_ux
            uy = ny + buy if ny is not None else cur_uy
        else:
            ux = nx + base_x if nx is not None else cur_ux
            uy = ny + y_scene_to_user(base_y) if ny is not None else cur_uy
        return frame.to_scene(ux, uy)

    def _endpoint_targets_scene(self, x1, y1, x2, y2, length=None, angle=None,
                                polar: bool = False, coord_w=None,
                                coord_frame=None) -> Optional[tuple]:
        """Hai điểm mút Scene mới của widget 2 điểm mút từ các giá trị công thức.

        Mỗi tham số là giá trị user space hoặc None (trục không có công thức ->
        giữ nguyên tọa độ hiện tại của trục đó). polar=True: điểm cuối tính từ
        điểm đầu theo (length, angle) - góc theo radian, Y hướng lên. Trả None
        nếu không có giá trị nào để áp dụng.
        """
        values = (x1, y1) + ((length, angle) if polar else (x2, y2))
        if all(v is None for v in values):
            return None
        frame = coord_frame if coord_frame is not None else self._coord_frame(coord_w)
        cur_p1 = self.scenePos() + self.p_from
        cur_p2 = self.scenePos() + self.p_to
        p1x, p1y = frame.from_scene(cur_p1.x(), cur_p1.y())
        p2x, p2y = frame.from_scene(cur_p2.x(), cur_p2.y())
        if x1 is not None:
            p1x = x1
        if y1 is not None:
            p1y = y1
        if polar:
            dx, dy = p2x - p1x, p2y - p1y
            use_l = length if length is not None else math.hypot(dx, dy)
            use_a = angle if angle is not None else math.atan2(dy, dx)
            p2x = p1x + use_l * math.cos(use_a)
            p2y = p1y + use_l * math.sin(use_a)
        else:
            if x2 is not None:
                p2x = x2
            if y2 is not None:
                p2y = y2
        s1 = frame.to_scene(p1x, p1y)
        s2 = frame.to_scene(p2x, p2y)
        return QPointF(*s1), QPointF(*s2)

    def _endpoint_polar_mode(self) -> bool:
        """Widget 2 điểm mút đang định nghĩa điểm cuối theo (độ dài, góc)?"""
        m = self.model
        if bool(m.get_int(ATTR_IS_POLAR, 0)):
            return True
        return bool(m.get(ATTR_TERM_LENGTH)) and not (
            m.get(ATTR_TERM_X_END) or m.get(ATTR_TERM_Y_END))

    def _set_endpoints_runtime(self, p1: QPointF, p2: QPointF) -> bool:
        """Đặt hai điểm mút (Scene) cho widget 2 điểm mút; trả True nếu có thay đổi."""
        if hasattr(self, "set_endpoints"):
            res = self.set_endpoints(p1, p2)
            return res is not False
        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        cur = self.pos()
        if (abs(cur.x() - p1.x()) <= 1e-6 and abs(cur.y() - p1.y()) <= 1e-6
                and abs(self.p_from.x()) <= 1e-6 and abs(self.p_from.y()) <= 1e-6
                and abs(self.p_to.x() - dx) <= 1e-6 and abs(self.p_to.y() - dy) <= 1e-6):
            return False
        self.setPos(p1.x(), p1.y())
        self.prepareGeometryChange()
        self.p_from = QPointF(0.0, 0.0)
        self.p_to = QPointF(dx, dy)
        if hasattr(self, "arrow_modifier") and self.arrow_modifier:
            self.arrow_modifier.update_positions(self.p_from, self.p_to)
        self.update()
        return True

    def _finite_term_value(self, term, ctx: Optional[dict] = None,
                           is_x: bool = True, receiver_frame=None) -> Optional[float]:
        """Giá trị số HỮU HẠN của một công thức vị trí (user space), lỗi -> None."""
        term = str(term or "").strip()
        if not term:
            return None
        try:
            val = float(self._eval_bound_term(
                term, ctx if ctx is not None else {}, is_x=is_x,
                receiver_frame=receiver_frame,
            ))
        except (TypeError, ValueError):
            return None
        return val if math.isfinite(val) else None

    @property
    def color(self) -> Optional[QColor]:
        """Màu sắc của Widget từ WidgetModel (Ánh xạ từ Widget.java getColor).

        Màu động lúc đang chạy (`_anim_color`, sinh ra từ colortermr/g/b/alpha)
        được ưu tiên; `update_from_model` xóa nó để trả về màu thiết kế.
        """
        anim = getattr(self, "_anim_color", None)
        if isinstance(anim, QColor) and anim.isValid():
            return anim
        if self.model and self.model.contains("color"):
            c = get_color(self.model, "color")
            if isinstance(c, QColor) and c.isValid():
                return c
        return None

    @color.setter
    def color(self, val: Any):
        if self.model:
            self.model.put("color", val)
            self.update()

    @property
    def display_name(self) -> str:
        """Tên hiển thị người dùng (Ánh xạ từ Widget.java getDisplayName)."""
        if hasattr(self, "model") and self.model:
            return self.model.display_name
        return getattr(self, "_display_name", getattr(self, "name", ""))

    def set_display_name(self, name: str):
        """Thiết lập tên hiển thị người dùng (Ánh xạ từ Widget.java setDisplayName)."""
        self._display_name = name
        self.name = name
        if hasattr(self, "model") and self.model:
            self.model.name = name
            self.model.put("__NAME__", name)
        # Tên đổi -> chỉ mục tên của Scene phải được dựng lại.
        from util import scene_index
        scene_index.invalidate(self.scene())

    def setRect(self, r: QRectF, update_pivot: bool = False):
        """Thiết lập kích thước nội dung mới, đồng thời cập nhật các điểm neo và liên kết."""
        self.prepareGeometryChange()
        old_rect = QRectF(self._rect)
        self._rect = r
        if hasattr(self, "model") and self.model and not getattr(self, "_preview_no_model_write", False):
            self.model.put("width", r.width())
            self.model.put("height", r.height())

            # Cập nhật tâm xoay tỷ lệ theo kích thước mới (Ánh xạ từ AlternResizeTransformCommand.java)
            # Chỉ cập nhật khi người dùng kéo co giãn tương tác (update_pivot=True)
            if update_pivot and old_rect.width() > 0 and old_rect.height() > 0 and (r != old_rect):
                pt_data = self.model.get_point(ATTR_ROTATE_POINT, None)
                if pt_data is not None:
                    old_pivot_scene = QPointF(float(pt_data[0]), float(pt_data[1]))
                    old_local = self.mapFromScene(old_pivot_scene)
                    u = (old_local.x() - old_rect.left()) / old_rect.width()
                    v = (old_local.y() - old_rect.top()) / old_rect.height()
                    new_local = QPointF(r.left() + u * r.width(), r.top() + v * r.height())
                    new_pivot_scene = self.mapToScene(new_local)
                else:
                    new_pivot_scene = self.mapToScene(r.center())

                self.model.set_point(ATTR_ROTATE_POINT, new_pivot_scene.x(), new_pivot_scene.y())
                if self._rotate_modifier is not None:
                    self._rotate_modifier.center_pt = new_pivot_scene
                    self._rotate_modifier.refit()
                # Lưu ý: Không gọi update_transform_origin() trong từng frame kéo chuột co giãn
                # để giữ cố định điểm neo (anchor). update_transform_origin() được gọi trong end_resizing().

        self._layout_handles()
        self._sync_name_tag()
        self._sync_point_markers()
        self.notify_connections_changed()
        self.update()

    @property
    def width(self) -> float:
        return self._rect.width()

    @width.setter
    def width(self, val: float):
        self.set_custom_size(val, self.height)

    @property
    def height(self) -> float:
        return self._rect.height()

    @height.setter
    def height(self, val: float):
        self.set_custom_size(self.width, val)

    def set_custom_size(self, width: float, height: float):
        """Thiết lập kích thước tùy chỉnh với ràng buộc kích thước tối thiểu (Min Size)."""
        w = max(SHAPE_MIN_WIDTH, width)
        h = max(SHAPE_MIN_HEIGHT, height)
        self.setRect(QRectF(-w / 2, -h / 2, w, h))

    def get_label(self, pos: str = "top") -> str:
        """Lấy nội dung nhãn viền theo vị trí ('top', 'bottom', 'left', 'right')."""
        return self._labels.get(str(pos).lower(), "")

    def set_label(self, pos: str, text: str):
        """Thiết lập nội dung nhãn viền theo vị trí ('top', 'bottom', 'left', 'right')."""
        self._labels[str(pos).lower()] = str(text)
        self.update()

    def _layout_handles(self):
        """Định vị lại 8 điểm neo trên các biên của hình chữ nhật nội dung."""
        if not self.handles:
            return
        r = self.rect()
        for h in self.handles:
            h.update_handle_pos(r)

    def _update_handles_visibility(self):
        """Hiển thị điểm neo chỉ khi Widget được chọn và hỗ trợ co giãn."""
        show = self.is_resizable and self.isSelected()
        for h in self.handles:
            h.setVisible(show)

    def start_resizing(self, handle_pos: int, scene_pos: QPointF):
        """Bắt đầu kéo co giãn từ một điểm neo xác định."""
        self._active_handle_pos = handle_pos
        self._drag_start_rect = QRectF(self._rect)
        self._drag_start_pos = scene_pos
        # Tam Scene LUC BAT DAU keo (giu co dinh suat keo de tinh vi tri moi
        # theo kieu doi-lap-co-dinh cua JPAKMA, tranh cong phan do pos doi theo
        # tung frame). _rect luon dinh tam tren pos nen tam Scene = scenePos().
        self._drag_start_scene_center = QPointF(self.scenePos())
        # Part E: snapshot width/height term + hinh hoc de bao ve khi tha chuot.
        start_rect = QRectF(self._rect)
        start_pos = QPointF(self.pos())
        # B: luu rect (kich thuoc) + center (pos) ban dau de end_resizing day
        # lenh undo phuc hoi DU ca hai (Ctrl+Z kieu cu chi phuc hoi width/height
        # -> pos/model.x/y cu -> vat nhay lech).
        self._resize_undo_old_rect = start_rect
        self._resize_undo_old_center = start_pos
        # Snapshot model & toạ độ P1/P2 ban đầu để guard liên kết Point Binding khi thả.
        mdl = getattr(self, "model", None)
        self._resize_model_snapshot = dict(mdl.data) if mdl is not None else None
        self._resize_start_points = {}
        if getattr(self, "supports_point_binding", False) and mdl is not None:
            try:
                geom = self.point_adapter()
                for pt in getattr(self, "point_names", ("P1", "P2")):
                    val = geom.read_point(mdl, pt)
                    if val is not None:
                        self._resize_start_points[pt.strip().upper()] = val
            except Exception:
                self._resize_start_points = {}
        if self.effective_pos_source() == POS_SOURCE_LOCATION:
            self._begin_formula_guard(
                [ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT],
                snapshot=start_rect,
                changed=lambda: (
                    abs(self._rect.width() - start_rect.width()) > 0.5
                    or abs(self._rect.height() - start_rect.height()) > 0.5
                ),
                restore=lambda: (self.setRect(start_rect), self.setPos(start_pos)),
            )
        else:
            self._formula_guard = None

    def continue_resizing(self, handle_pos: int, scene_pos: QPointF):
        """Tính toán biến thiên chuột và áp dụng kích thước mới với ràng buộc tối thiểu."""
        if self._drag_start_rect is None or self._drag_start_pos is None:
            return

        # Tính toán biến thiên theo hệ tọa độ cục bộ của đối tượng để chuẩn xác ngay cả khi đã xoay
        local_start = self.mapFromScene(self._drag_start_pos)
        local_curr = self.mapFromScene(scene_pos)
        delta = local_curr - local_start
        dx = delta.x()
        dy = delta.y()

        start = self._drag_start_rect
        pos = handle_pos

        # Xac dinh canh CO DINH (neo) va canh DI CHUY theo thao tac keo. Cho phep
        # canh di chuyen VUOT qua canh neo -> hinh LAT/DAO sang phia ben kia,
        # khop PAKMA keo 2 goc tu do (relem.pas s_sR/e_sR). Chi gioi han bang
        # kich thuoc toi thieu, KHONG chan buoc vuot nua (truoc day clip min nen
        # keo goc duoi len qua goc tren thi bi dung).
        moves_left = pos in (HandlePosition.TOP_LEFT, HandlePosition.LEFT, HandlePosition.BOTTOM_LEFT)
        moves_right = pos in (HandlePosition.TOP_RIGHT, HandlePosition.RIGHT, HandlePosition.BOTTOM_RIGHT)
        moves_top = pos in (HandlePosition.TOP_LEFT, HandlePosition.TOP, HandlePosition.TOP_RIGHT)
        moves_bottom = pos in (HandlePosition.BOTTOM_LEFT, HandlePosition.BOTTOM, HandlePosition.BOTTOM_RIGHT)

        min_w = SHAPE_MIN_WIDTH
        min_h = SHAPE_MIN_HEIGHT
        if getattr(self, "min_resize_width", None) is not None:
            min_w = max(SHAPE_MIN_WIDTH, float(self.min_resize_width))
        if getattr(self, "min_resize_height", None) is not None:
            min_h = max(SHAPE_MIN_HEIGHT, float(self.min_resize_height))
        max_w = getattr(self, "max_resize_width", None)
        if max_w is not None:
            max_w = max(min_w, float(max_w))
        max_h = getattr(self, "max_resize_height", None)
        if max_h is not None:
            max_h = max(min_h, float(max_h))

        if moves_left or moves_right:
            anchor_x = start.right() if moves_left else start.left()
            moving_x = (start.left() if moves_left else start.right()) + dx
            w = max(min_w, abs(moving_x - anchor_x))
            if max_w is not None:
                w = min(max_w, w)
            if moving_x >= anchor_x:
                new_left, new_right = anchor_x, anchor_x + w
            else:
                new_left, new_right = anchor_x - w, anchor_x
        else:
            new_left, new_right = start.left(), start.right()

        if moves_top or moves_bottom:
            anchor_y = start.bottom() if moves_top else start.top()
            moving_y = (start.top() if moves_top else start.bottom()) + dy
            h = max(min_h, abs(moving_y - anchor_y))
            if max_h is not None:
                h = min(max_h, h)
            if moving_y >= anchor_y:
                new_top, new_bottom = anchor_y, anchor_y + h
            else:
                new_top, new_bottom = anchor_y - h, anchor_y
        else:
            new_top, new_bottom = start.top(), start.bottom()

        r = QRectF(new_left, new_top, new_right - new_left, new_bottom - new_top).normalized()

        # KHOA TI LE ngang:doc khi keo GOC - chi cho widget dat keep_aspect_ratio
        # (dong ho Analog, Nhiet ke): keo to/thu thi rong va cao cung tang/giam
        # theo ti le hien tai, khong keo lech lam méo hinh (mat tron -> elip, bau
        # tron -> méo). Keo CANH giua van tu do (tru khi widget dat min/max_aspect_ratio).
        _corner = (HandlePosition.TOP_LEFT, HandlePosition.TOP_RIGHT,
                   HandlePosition.BOTTOM_LEFT, HandlePosition.BOTTOM_RIGHT)
        if getattr(self, "keep_aspect_ratio", False) and pos in _corner:
            sw = self._drag_start_rect.width()
            sh = self._drag_start_rect.height()
            if sw > 0 and sh > 0:
                aspect = sw / sh
                # truc nao lech ty le nhieu hon -> chu dao
                if abs(r.width() - sw) / sw >= abs(r.height() - sh) / sh:
                    new_w = max(min_w, r.width())
                    new_h = new_w / aspect
                else:
                    new_h = max(min_h, r.height())
                    new_w = new_h * aspect
                # Bảo đảm cả hai trục đều nằm trong [min, max] khi kéo góc.
                if new_w < min_w:
                    new_w = min_w
                    new_h = new_w / aspect
                if new_h < min_h:
                    new_h = min_h
                    new_w = new_h * aspect
                if max_w is not None and new_w > max_w:
                    new_w = max_w
                    new_h = new_w / aspect
                if max_h is not None and new_h > max_h:
                    new_h = max_h
                    new_w = new_h * aspect
                # dinh lai r, giu co dinh canh/goc DOI LAP (neo)
                r = QRectF(self._drag_start_rect)
                if pos in (HandlePosition.TOP_LEFT, HandlePosition.BOTTOM_LEFT):
                    r.setLeft(r.right() - new_w)
                else:
                    r.setRight(r.left() + new_w)
                if pos in (HandlePosition.TOP_LEFT, HandlePosition.TOP_RIGHT):
                    r.setTop(r.bottom() - new_h)
                else:
                    r.setBottom(r.top() + new_h)
        elif pos not in _corner:
            min_ar = getattr(self, "min_aspect_ratio", None)
            max_ar = getattr(self, "max_aspect_ratio", None)
            if (min_ar is not None or max_ar is not None) and r.width() > 0 and r.height() > 0:
                cw, ch = r.width(), r.height()
                if moves_left or moves_right:
                    lo_w = max(min_w, ch * float(min_ar)) if min_ar is not None else min_w
                    hi_w = ch * float(max_ar) if max_ar is not None else None
                    clamped_w = max(lo_w, cw)
                    if hi_w is not None:
                        clamped_w = min(max(lo_w, hi_w), clamped_w)
                    if moves_left:
                        r.setLeft(r.right() - clamped_w)
                    else:
                        r.setRight(r.left() + clamped_w)
                elif moves_top or moves_bottom:
                    lo_h = max(min_h, cw / float(max_ar)) if max_ar is not None else min_h
                    hi_h = cw / float(min_ar) if min_ar is not None else None
                    clamped_h = max(lo_h, ch)
                    if hi_h is not None:
                        clamped_h = min(max(lo_h, hi_h), clamped_h)
                    if moves_top:
                        r.setTop(r.bottom() - clamped_h)
                    else:
                        r.setBottom(r.top() + clamped_h)

        # GIU bat buoc _rect LUON dinh tam tren pos() - toan bo he toa do / neo /
        # model.x cua vat khoi gia dinh dieu nay (pos = TAM, model.x/y = goc
        # tren-trai = pos + _rect.topLeft). Kieu cu chi setRect lech tam va giu
        # pos co dinh -> TAM hinh hoc lech khoi DIEM NEO (dinh vi cong thuc = TAM)
        # va model.x/y KHONG duoc ghi (pos khong doi -> itemChange khong chay) ->
        # save/reload hoac mo lai Properties lam vat DICH vi tri. Ap2 JPAKMA
        # ResizeWidgetCommand (ghi du x/y/width/height, giu goc doi lap co dinh):
        # doi kich thuoc + DI CHU pos() de canh/goc doi lap van co dinh tren Scene.
        nw = r.width()
        nh = r.height()
        start_scene_center = self._drag_start_scene_center
        if start_scene_center is None:
            start_scene_center = QPointF(self.scenePos())
        # Dich chuyen tam trong Scene = anh xa rotation cua lech tam cuc bo so voi
        # rect ban dau; dung HIEU mapToScene de tr dich chuyen pos (khong tich luy).
        shift = self.mapToScene(r.center()) - self.mapToScene(self._drag_start_rect.center())
        new_center_scene = QPointF(start_scene_center.x() + shift.x(),
                                   start_scene_center.y() + shift.y())
        self.setRect(QRectF(-nw / 2.0, -nh / 2.0, nw, nh), update_pivot=True)
        self.setPos(new_center_scene.x(), new_center_scene.y())

        # Vat khoi dinh vi bang CONG THUC (xterm/yterm tro den vat khac, co the tu
        # tham chieu width/height de neo CANH): sau khi doi kich thuoc, dinh lai
        # theo term de DIEM NEO co dinh (term-la-chuan, ap2 JPAKMA).
        _mdl = getattr(self, "model", None)
        if (_mdl is not None
                and self.effective_pos_source() == POS_SOURCE_LOCATION
                and (_mdl.get(ATTR_TERM_X) or _mdl.get(ATTR_TERM_Y))):
            self.apply_design_location_preview()

        # Nguon vua doi kich thuoc -> widget khoi PHU THUOC (xterm/yterm tro den no)
        # cung phai bam theo SONG, giong luc keo di chuyen. (Truoc day chi move moi
        # refresh nen resize nguon lam dependent khoi ben tai den lan move/reload sau.)
        # Dung cascade (khong chi refresh) de ke ca mut vector/loi xo neo vao canh
        # vua gian cung bam theo, va lan xuong tang ke tiep cua chuoi neo.
        Widget.cascade_formula_updates(self)

    def sync_point_binding_cache_from_geometry(self):
        """Đồng bộ lại cache p*_x/p*_y (và dx/dy tĩnh của Rel. to) theo hình học mới.

        - Điểm Absolute hằng số (không polar, không displace, không gắn biến): cập nhật p*_x/p*_y.
        - Điểm Rel. to không gắn biến: cập nhật độ lệch tương đối (dx, dy) / (r, phi) khi
          1 đầu mút / góc bị kéo co giãn; kéo cả thân giữ nguyên hiệu nên không đổi gì.
        """
        if not getattr(self, "supports_point_binding", False):
            return
        if getattr(self, "_in_point_binding_live", False) or getattr(self, "_preview_no_model_write", False):
            return
        mdl = getattr(self, "model", None)
        if mdl is None:
            return
        try:
            from util.point_binding import (
                MODE_ABSOLUTE, MODE_RELTO, point_attr, read_binding, write_binding,
            )
            geom = self.point_adapter()
            points = getattr(self, "point_names", ("P1", "P2"))
            for p in points:
                kx, ky = point_attr(p, "x"), point_attr(p, "y")
                has_mode = mdl.contains(point_attr(p, "mode"))
                if not (mdl.contains(kx) or mdl.contains(ky) or has_mode):
                    continue
                b = read_binding(mdl, p, geom)
                if b.mode == MODE_ABSOLUTE and not b.polar and not b.displace and not b.has_variable:
                    if not (mdl.contains(kx) or mdl.contains(ky)):
                        continue
                    cur = geom.read_point(mdl, p)
                    if cur is not None:
                        vx = int(cur[0]) if float(cur[0]).is_integer() else float(cur[0])
                        vy = int(cur[1]) if float(cur[1]).is_integer() else float(cur[1])
                        mdl.put(kx, vx)
                        mdl.put(ky, vy)
                elif b.mode == MODE_RELTO and has_mode and not b.has_variable:
                    this_u = p.strip().upper()
                    other = (b.ref_point or "").strip().upper()
                    if not other or other == this_u:
                        other = "P2" if this_u == "P1" else "P1"
                    cur_p = geom.read_point(mdl, this_u)
                    cur_other = geom.read_point(mdl, other)
                    if cur_p is not None and cur_other is not None:
                        ndx = cur_p[0] - cur_other[0]
                        ndy = cur_p[1] - cur_other[1]
                        if abs(ndx - b.dx) > 1e-6 or abs(ndy - b.dy) > 1e-6:
                            b.dx = ndx
                            b.dy = ndy
                            if b.polar:
                                b.r = math.hypot(ndx, ndy)
                                b.phi = math.atan2(ndy, ndx)
                            write_binding(mdl, this_u, b)
        except Exception:
            pass

    def end_resizing(self):
        """Kết thúc thao tác kéo thả co giãn."""
        old_rect = getattr(self, "_resize_undo_old_rect", None)
        old_center = getattr(self, "_resize_undo_old_center", None)
        start_pts = getattr(self, "_resize_start_points", None) or {}
        model_snap = getattr(self, "_resize_model_snapshot", None)
        self._finish_formula_guard()

        # Guard liên kết điểm P1/P2 khi co giãn ở chế độ Points.
        mdl = getattr(self, "model", None)
        if (mdl is not None
                and start_pts
                and getattr(self, "supports_point_binding", False)
                and self.effective_pos_source() == POS_SOURCE_POINTS):
            try:
                from util.point_binding import (
                    find_broken_point_links,
                    find_dangling_point_targets,
                    detach_point_bindings_for_targets,
                    update_point_binding_offsets,
                    detach_point_bindings_to_fixed,
                )
                # Đảm bảo x/y trong model phản ánh đúng tâm mới trước khi đọc điểm.
                if hasattr(self, "model_xy_from_pos"):
                    mx, my = self.model_xy_from_pos(self.pos())
                    mdl.put(ATTR_X, mx)
                    mdl.put(ATTR_Y, my)
                geom = self.point_adapter()
                pts_all = getattr(self, "point_names", ("P1", "P2"))
                alive_names = Widget.scene_widget_names(self.scene())
                dangling = find_dangling_point_targets(mdl, pts_all, alive_names) if alive_names is not None else set()
                if dangling:
                    detach_point_bindings_for_targets(mdl, pts_all, dangling, geometry=geom)
                broken_all = []
                for pt in pts_all:
                    pt_u = pt.strip().upper()
                    old_xy = start_pts.get(pt_u)
                    cur_xy = geom.read_point(mdl, pt_u)
                    if old_xy is None or cur_xy is None:
                        continue
                    dpt = (cur_xy[0] - old_xy[0], cur_xy[1] - old_xy[1])
                    if abs(dpt[0]) < 0.5 and abs(dpt[1]) < 0.5:
                        continue
                    broken_all.extend(find_broken_point_links(
                        mdl,
                        points=[pt_u],
                        moved_points=[pt_u],
                        deltas={},
                        self_name=getattr(self, "name", ""),
                        own_delta=dpt,
                        geometry=geom,
                        existing_targets=alive_names,
                    ))
                if broken_all:
                    action = self._ask_point_link_change_for_self(broken_all)
                    if action == "cancel":
                        if model_snap is not None:
                            mdl.data.clear()
                            mdl.data.update(model_snap)
                        if old_rect is not None:
                            self.setRect(old_rect)
                        if old_center is not None:
                            self.setPos(old_center)
                    elif action == "update_offset":
                        update_point_binding_offsets(mdl, broken_all, geometry=geom)
                    elif action == "detach":
                        detach_point_bindings_to_fixed(mdl, broken_all, geometry=geom)
            except Exception:
                pass

        self._active_handle_pos = None
        self._drag_start_rect = None
        self._drag_start_pos = None
        self._drag_start_scene_center = None
        self._resize_undo_old_rect = None
        self._resize_undo_old_center = None
        self._resize_model_snapshot = None
        self._resize_start_points = None
        self.update_transform_origin()
        self.sync_point_binding_cache_from_geometry()
        # Chan lai trang thai cuoi cho dependent (guard co the vua Cancel/restore).
        Widget.cascade_formula_updates(self)
        # B: day lenh undo. Guard Cancel da restore ve old_rect/old_center nen
        # hinh hoc KHONG doi -> changed False -> khong push (dung). Accept hoac
        # khong co guard -> day ResizeWidgetCommand ghi DU rect + center.
        if old_rect is not None and old_center is not None:
            new_rect = QRectF(self._rect)
            new_center = QPointF(self.pos())
            changed = (
                abs(new_rect.width() - old_rect.width()) > 0.5
                or abs(new_rect.height() - old_rect.height()) > 0.5
                or abs(new_center.x() - old_center.x()) > 0.5
                or abs(new_center.y() - old_center.y()) > 0.5
            )
            if changed:
                self._push_resize_undo_command(
                    old_rect, old_center, new_rect, new_center)

    def _push_resize_undo_command(self, old_rect, old_center, new_rect, new_center):
        """Day ResizeWidgetCommand (hinh hoc DA ap dung do keo tuong tac) vao
        undo stack qua processor.push (KHONG chay lai do_it). Lay processor tu
        scene/view giong rotate_modifier/arrow_widget."""
        from gui.command.resize_widget_cmd import ResizeWidgetCommand
        processor = None
        sc = self.scene()
        if sc:
            if hasattr(sc, "command_processor"):
                processor = sc.command_processor
            elif hasattr(sc, "views") and sc.views():
                v = sc.views()[0]
                if hasattr(v, "command_processor"):
                    processor = v.command_processor
        cmd = ResizeWidgetCommand(self, old_rect, old_center, new_rect, new_center)
        if processor and hasattr(processor, "push"):
            processor.push(cmd)

    # -----------------------------------------------------------------
    # Part E: Bao ve cong thuc XAC DINH khoi thao tac truc tiep
    # (move / resize / rotate / keo diem muc). Hoi luc THA chuot;
    # Cancel -> khoi phuc nguyen trang; Accept -> xoa term lien quan.
    # -----------------------------------------------------------------
    def _begin_formula_guard(self, affected_terms, snapshot, changed, restore):
        """Goi luc BAT DAU thao tac truc tiep. Chi arm guard khi mot trong
        affected_terms la cong thuc DETERMINED (tha chuot se XOA lien ket nen can
        xac nhan). Term UNDETERMINED duoc GIU LAI va KHONG con hoi hop thoai (popup
        vang da bo theo yeu cau) -> khong can arm cho chung. changed: callable ->
        bool (hinh thuc su doi). restore: callable khoi phuc hinh hoc. Khong co
        term DETERMINED nao bi anh huong -> khong lam gi.
        """
        self._formula_guard = None
        model = getattr(self, "model", None)
        if not model:
            return
        try:
            doc = getattr(model, "doc", None)
            from gui.input.formula_state_classifier import (
                classify_formula, FormulaState,
            )
            determined = []
            for attr in affected_terms:
                try:
                    term = model.get_string(attr, "")
                except Exception:
                    term = model.get(attr, "")
                if not term or not isinstance(term, str):
                    continue
                st, _val = classify_formula(term, doc=doc, scene=self.scene(), widget=self)
                if st == FormulaState.DETERMINED:
                    determined.append((attr, term))
        except Exception:
            return
        if not determined:
            return
        self._formula_guard = {
            "terms": determined,
            "snapshot": snapshot,
            "changed": changed,
            "restore": restore,
        }

    def _finish_formula_guard(self):
        """Goi luc THA chuot. Tra ve 'accepted'/'cancelled'/'noop'/None.
        Chi hoi hop thoai cho term DETERMINED ('Formula will be removed'); term
        UNDETERMINED duoc GIU LAI va KHONG hoi (popup vang da bo theo yeu cau).
        Cancel -> restore() toan bo (term nguyen ven). Accept -> model.remove CHI
        cac term DETERMINED lien quan (giu gia tri tinh moi)."""
        guard = getattr(self, "_formula_guard", None)
        if not guard:
            return None
        self._formula_guard = None
        try:
            did_change = bool(guard["changed"]())
        except Exception:
            did_change = True
        if not did_change:
            return "noop"
        det = guard["terms"]
        obj = getattr(self, "name", "") or (
            self.model.display_name if getattr(self, "model", None) else "")
        proceed = True
        if det:
            det_names = ", ".join(t for (_a, t) in det)
            if not self._ask_formula_overwrite(obj, det_names):
                proceed = False
        # Guard chi arm cho term DETERMINED nen term UNDETERMINED tu dong duoc
        # tha tiep va GIU LAI (khong bi xoa) -> khong con popup canh bao.
        if not proceed:
            try:
                guard["restore"]()
            except Exception:
                pass
            if self.scene():
                self.scene().update()
            return "cancelled"
        for attr, _term in det:
            try:
                self.model.remove(attr)
            except Exception:
                pass
        if self.scene():
            self.scene().update()
        return "accepted"

    def _ask_formula_overwrite(self, obj: str, term_names: str) -> bool:
        """Hoi hop thoai xac nhan huy cong thuc DETERMINED luc tha chuot
        ('Formula will be removed'). UNDETERMINED khong con hop thoai rieng."""
        from PyQt6.QtWidgets import QMessageBox
        parent = None
        sc = self.scene()
        if sc is not None:
            try:
                views = sc.views()
                if views:
                    parent = views[0]
            except Exception:
                parent = None
        title = tr("formula.overwrite_title", "Formula will be removed")
        text = tr(
            "formula.overwrite_text",
            "{obj}'s position or size is set by a formula ({terms}). This "
            "action replaces that formula with the value you just set, so it "
            "will no longer update on its own. Continue?",
            obj=obj, terms=term_names,
        )
        box = QMessageBox(parent)
        box.setWindowTitle(title)
        box.setText(text)
        box.setIcon(QMessageBox.Icon.Warning)
        accept_label = tr("formula.keep_change", "Replace the formula")
        keep = box.addButton(accept_label, QMessageBox.ButtonRole.AcceptRole)
        cancel = box.addButton(tr("common.cancel", "Cancel"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        return box.clickedButton() is keep

    @staticmethod
    def scene_widget_names(scene) -> Optional[set]:
        """Tập tên (chữ thường) các Widget đang thực sự tồn tại trên scene (None nếu chưa gắn scene)."""
        if scene is None:
            return None
        names = set()
        for it in scene.items():
            if not isinstance(it, Widget):
                continue
            if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                continue
            for nm in (getattr(it, "name", ""), getattr(getattr(it, "model", None), "name", "")):
                s = (nm or "").strip().lower()
                if s:
                    names.add(s)
        return names

    @staticmethod
    def ask_point_link_change(parent, affected: list) -> str:
        """Hộp thoại 3 lựa chọn khi kéo/co giãn phá vỡ liên kết điểm P1/P2/...

        ``affected``: danh sách ``(widget, broken_entries)``.
        Trả về: ``"update_offset"`` | ``"detach"`` | ``"cancel"``.
        """
        from PyQt6.QtWidgets import QMessageBox
        lines = []
        all_can_update = True
        for widget, entries in affected:
            name = getattr(widget, "name", "") or (
                widget.model.display_name if getattr(widget, "model", None) else ""
            )
            labels = ", ".join(e.get("label", e.get("point", "")) for e in entries)
            lines.append(f"  \u2022 {name}: {labels}")
            if not all(e.get("can_update_offset", False) for e in entries):
                all_can_update = False
        objects = "\n".join(lines)
        box = QMessageBox(parent)
        box.setWindowTitle(tr("dialog.point_link_title", "Point link affected"))
        box.setText(tr(
            "dialog.point_link_text",
            "The point bindings below are linked to other objects:\n{objects}\n\n"
            "How do you want to handle these links?",
            objects=objects,
        ))
        box.setIcon(QMessageBox.Icon.Warning)
        btn_update = None
        if all_can_update:
            btn_update = box.addButton(
                tr("dialog.point_link_update_offset", "Update offset (Keep link)"),
                QMessageBox.ButtonRole.AcceptRole,
            )
        btn_detach = box.addButton(
            tr("dialog.point_link_detach", "Detach (Set to Fixed)"),
            QMessageBox.ButtonRole.DestructiveRole,
        )
        btn_cancel = box.addButton(
            tr("common.cancel", "Cancel"), QMessageBox.ButtonRole.RejectRole
        )
        box.setDefaultButton(btn_cancel)
        box.exec()
        clicked = box.clickedButton()
        if btn_update is not None and clicked is btn_update:
            return "update_offset"
        if clicked is btn_detach:
            return "detach"
        return "cancel"

    def _ask_point_link_change_for_self(self, broken_entries: list) -> str:
        """Hỏi người dùng xử lý liên kết điểm P1/P2 bị phá cho riêng widget này."""
        parent = None
        sc = self.scene()
        if sc is not None:
            try:
                views = sc.views()
                if views:
                    parent = views[0]
            except Exception:
                parent = None
        return Widget.ask_point_link_change(parent, [(self, broken_entries)])

    def mousePressEvent(self, event):
        """Bat dau keo di chuyen widget khoi.

        Bao ve cong thuc DETERMINED khi DI CHUYEN nay duoc xu ly TAP TRUNG tai
        WidgetDesignControl (gop ca selection nhieu doi tuong -> 1 hop thoai),
        nen khong con guard o day. Resize/rotate van giu guard rieng."""
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        """Tha chuot sau keo di chuyen. Guard move da chuyen ve control tap trung;
        _finish_formula_guard o day chi con tac dung cho resize (idempotent)."""
        super().mouseReleaseEvent(event)
        self._finish_formula_guard()

    @property
    def pixmap(self) -> QPixmap:
        """Nạp và cache ảnh QPixmap để vẽ hiệu năng cao."""
        if self._pixmap is None and self.icon_id:
            full_path = get_image_path(self.icon_id)
            self._pixmap = QPixmap(full_path)
        return self._pixmap

    def _border_label_texts(self) -> Tuple[str, str, str, str]:
        """Trả về 4 chuỗi nhãn biên (top, bottom, left, right) nếu widget hỗ trợ nhãn."""
        if not getattr(self, "has_labels", False) or not getattr(self, "model", None):
            return ("", "", "", "")
        m = self.model
        return (
            str(m.get(ATTR_TOP_LABEL, "") or ""),
            str(m.get(ATTR_BOTTOM_LABEL, "") or ""),
            str(m.get(ATTR_LEFT_LABEL, "") or ""),
            str(m.get(ATTR_RIGHT_LABEL, "") or ""),
        )

    def _has_any_border_label(self) -> bool:
        """True nếu widget có bật has_labels và có ít nhất 1 nhãn biên khác rỗng."""
        return any(self._border_label_texts())

    def _border_label_font(self) -> QFont:
        """Font cho 4 nhãn biên (tối thiểu 9pt để các điều khiển nhỏ vẫn đọc rõ)."""
        size = scaled_font_size(
            SHAPE_FONT_SIZE_BOLD,
            self.rect().height(),
            LABEL_RECT_DEFAULT_HEIGHT,
            min_size=9.0,
        )
        return QFont(SHAPE_FONT_FAMILY, size)

    def _expand_bounding_rect_for_labels(self, base_rect: QRectF) -> QRectF:
        """Mở rộng boundingRect bao trọn 4 nhãn biên CHỈ khi có nhãn khác rỗng (0 vết hằn)."""
        top_txt, bot_txt, left_txt, right_txt = self._border_label_texts()
        if not (top_txt or bot_txt or left_txt or right_txt):
            return base_rect

        r = self.rect()
        fm = QFontMetrics(self._border_label_font())
        lh = fm.height()

        left = base_rect.left()
        top = base_rect.top()
        right = base_rect.right()
        bottom = base_rect.bottom()

        if top_txt:
            top = min(top, r.top() - max(20.0, lh + 8.0))
            tw = fm.horizontalAdvance(top_txt) + 12.0
            if tw > r.width():
                extra = (tw - r.width()) * 0.5
                left = min(left, r.left() - extra)
                right = max(right, r.right() + extra)
        if bot_txt:
            bottom = max(bottom, r.bottom() + max(20.0, lh + 8.0))
            bw = fm.horizontalAdvance(bot_txt) + 12.0
            if bw > r.width():
                extra = (bw - r.width()) * 0.5
                left = min(left, r.left() - extra)
                right = max(right, r.right() + extra)
        if left_txt:
            lw = fm.horizontalAdvance(left_txt) + 14.0
            left = min(left, r.left() - lw)
        if right_txt:
            rw = fm.horizontalAdvance(right_txt) + 14.0
            right = max(right, r.right() + rw)

        return QRectF(left, top, right - left, bottom - top)

    def _paint_border_labels(self, painter: QPainter):
        """Vẽ 4 nhãn biên (trên, dưới, trái, phải) ngoài 4 cạnh của self.rect()."""
        top_txt, bot_txt, left_txt, right_txt = self._border_label_texts()
        if not (top_txt or bot_txt or left_txt or right_txt):
            return

        r = self.rect()
        painter.save()
        painter.setFont(self._border_label_font())
        painter.setPen(QPen(QColor(TEXT_COLOR_TEXT)))
        fm = painter.fontMetrics()
        lh = fm.height()

        if top_txt:
            tw = max(r.width(), fm.horizontalAdvance(top_txt) + 8.0)
            top_rect = QRectF(r.center().x() - tw / 2.0, r.top() - lh - 2.0, tw, lh)
            painter.drawText(top_rect, Qt.AlignmentFlag.AlignCenter, top_txt)

        if bot_txt:
            bw = max(r.width(), fm.horizontalAdvance(bot_txt) + 8.0)
            bot_rect = QRectF(r.center().x() - bw / 2.0, r.bottom() + 2.0, bw, lh)
            painter.drawText(bot_rect, Qt.AlignmentFlag.AlignCenter, bot_txt)

        if left_txt:
            lw = fm.horizontalAdvance(left_txt) + 6.0
            left_rect = QRectF(r.left() - lw - 4.0, r.top(), lw, r.height())
            painter.drawText(left_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, left_txt)

        if right_txt:
            rw = fm.horizontalAdvance(right_txt) + 6.0
            right_rect = QRectF(r.right() + 4.0, r.top(), rw, r.height())
            painter.drawText(right_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, right_txt)

        painter.restore()

    def boundingRect(self) -> QRectF:
        """
        Khu vực bao quanh bao gồm nội dung, nhãn và lề cho các điểm neo Resize.
        Đảm bảo Qt không bị xé hình hay để lại bóng vệt mờ khi di chuyển.
        """
        if self.is_resizable:
            margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
            base = self._rect.adjusted(-margin, -margin, margin, margin)
        else:
            w = max(self.ICON_WIDTH + self.PADDING * 2, WIDGET_MIN_WIDTH)
            h = self.ICON_HEIGHT + self.LABEL_HEIGHT + self.PADDING * 2
            base = QRectF(-w / 2, -h / 2, w, h)
        return self._expand_bounding_rect_for_labels(base)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        """Vẽ Icon, nhãn tên và viền chọn (Selection Box) cho các Node chuẩn."""
        rect = self.boundingRect()

        # 1. Vẽ khung chọn khi được Click (Selection highlight)
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.5, Qt.PenStyle.DashLine))
            fill_color = QColor(COLOR_SELECTION_FILL)
            fill_color.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(fill_color))
            painter.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 3, 3)

        # 2. Vẽ Icon ở nửa trên
        pm = self.pixmap
        cx = rect.center().x()
        from gui.widget.pm_widget import PMWidget
        if pm and not pm.isNull():
            icon_x = cx - pm.width() / 2
            icon_y = rect.top() + self.PADDING
            painter.drawPixmap(int(icon_x), int(icon_y), pm)
        elif isinstance(self, PMWidget):
            # Fallback nếu không có icon (chỉ dành cho Node mô hình Tab Model)
            painter.setPen(QPen(Qt.GlobalColor.black, 1))
            painter.setBrush(QBrush(QColor(COLOR_FALLBACK_GRAY)))
            painter.drawRect(int(cx - 12), int(rect.top() + self.PADDING), 24, 24)

        # 3. Vẽ nhãn tên (Label) ở nửa dưới (CHỈ vẽ cho Node mô hình Tab Model, không vẽ cho Tab Animation)
        if isinstance(self, PMWidget):
            painter.setPen(QPen(QColor(WIDGET_LABEL_COLOR)))
            font = QFont(WIDGET_LABEL_FONT_FAMILY, WIDGET_LABEL_FONT_SIZE, QFont.Weight.Bold)
            painter.setFont(font)
            text_rect = QRectF(rect.left(), rect.bottom() - self.LABEL_HEIGHT - 2,
                               rect.width(), self.LABEL_HEIGHT)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.name)

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        """Xử lý cập nhật điểm neo khi thay đổi vùng chọn và cập nhật đường liên kết khi di chuyển."""
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            show = bool(value)
            if not show and self._rotate_modifier is not None:
                self.exit_rotate_mode()
            if self.is_resizable and self._rotate_modifier is None:
                for h in self.handles:
                    h.setVisible(show)
        elif change == QGraphicsItem.GraphicsItemChange.ItemSceneChange:
            # Widget đang bị gỡ khỏi Scene (value is None) -> Dọn dẹp RotateModifier & nhãn tên
            old_sc = self.scene()
            if old_sc is not None and hasattr(old_sc, "remove_name_tag_for"):
                old_sc.remove_name_tag_for(self)
            if value is None and old_sc is not None and hasattr(old_sc, "sync_point_markers") and self.isSelected():
                self._sync_point_markers(force=True)
            if value is None and self._rotate_modifier is not None:
                self.exit_rotate_mode()
            # Thành phần của Scene đổi -> bỏ chỉ mục tên đã cache (tra cứu @o/<Ten>).
            from util import scene_index
            scene_index.invalidate(old_sc)
            scene_index.invalidate(value)
        elif change == QGraphicsItem.GraphicsItemChange.ItemSceneHasChanged:
            sc = self.scene()
            if sc is not None and getattr(sc, "_show_names", False) and hasattr(sc, "sync_name_tags"):
                sc.sync_name_tags()
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            self._sync_name_tag()
            self._sync_point_markers()
        elif change in (
            QGraphicsItem.GraphicsItemChange.ItemRotationHasChanged,
            QGraphicsItem.GraphicsItemChange.ItemTransformHasChanged,
            QGraphicsItem.GraphicsItemChange.ItemVisibleHasChanged,
        ):
            self._sync_point_markers()
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            new_pos = value
            if getattr(self, "_ignore_position_change", False):
                return new_pos

            old_pos = self.pos()
            dx = new_pos.x() - old_pos.x()
            dy = new_pos.y() - old_pos.y()

            # 1. Cập nhật x, y và dời RotatePoint theo AlternMoveTransformCommand của Java JPAKMA
            #    _preview_no_model_write: khi dang live-preview (chi de NHIN), DI
            #    chuyen item tren canvas nhung KHONG ghi ngươc vao model -> model
            #    luon giu gia tri COMMIT (cu) cho den khi bam OK.
            if hasattr(self, "model") and self.model and not getattr(self, "_preview_no_model_write", False):
                if not (hasattr(self, "p_from") and hasattr(self, "p_to")):
                    # Quy uoc (x, y) cua tung loai widget nam o model_xy_from_pos
                    # (vhat khoi: goc tren-trai KHONG XOAY; khoi PM: tam).
                    mx, my = self.model_xy_from_pos(new_pos)
                    self.model.put("x", mx)
                    self.model.put("y", my)
                    if not getattr(self, "_in_simulation_step", False):
                        self.sync_point_binding_cache_from_geometry()
                if not getattr(self, "_ignore_rotate_point_shift", False):
                    pt = self.model.get_point(ATTR_ROTATE_POINT, None)
                    if pt is not None:
                        self.model.set_point(ATTR_ROTATE_POINT, float(pt[0]) + dx, float(pt[1]) + dy)

            # 2. Dời các điểm của RotateModifier theo thời gian thực nếu đang mở
            if self._rotate_modifier is not None:
                if not getattr(self, "_ignore_rotate_point_shift", False):
                    self._rotate_modifier.prepareGeometryChange()
                    self._rotate_modifier.center_pt += QPointF(dx, dy)
                    self._rotate_modifier.hand_pt += QPointF(dx, dy)
                    self._rotate_modifier.update()

            if self.scene():
                self.notify_connections_changed()
            return new_pos

        return super().itemChange(change, value)

    def _sync_name_tag(self):
        """Đồng bộ hộp nhãn tên (Show element names) nếu scene đang bật cờ show_names."""
        sc = self.scene()
        if sc is not None and getattr(sc, "_show_names", False) and hasattr(sc, "sync_name_tag_for"):
            sc.sync_name_tag_for(self)

    def _uses_scene_point_marker_overlay(self) -> bool:
        sc = self.scene()
        return sc is not None and hasattr(sc, "sync_point_markers")

    def _sync_point_markers(self, *, force: bool = False):
        """Cập nhật lớp phủ nhãn P1/P2/P3/P1..PN trên Scene nếu widget đang được chọn."""
        if not force and not self.isSelected():
            return
        sc = self.scene()
        if sc is not None and hasattr(sc, "sync_point_markers"):
            sc.sync_point_markers()

    def collect_point_marker_specs(self) -> list:
        """Trả về danh sách PointMarkerSpec theo tọa độ Scene cho PointMarkerOverlayItem."""
        return []

    def notify_connections_changed(self):
        """Thông báo cho toàn bộ các đường dây kết nối vẽ lại theo tọa độ mới."""
        for arrow in self.connected_arrows:
            arrow.update_position()

    def add_arrow(self, arrow):
        """Đăng ký một mũi tên kết nối."""
        if arrow not in self.connected_arrows:
            self.connected_arrows.append(arrow)

    def remove_arrow(self, arrow):
        """Hủy đăng ký mũi tên khi bị xóa."""
        if arrow in self.connected_arrows:
            self.connected_arrows.remove(arrow)

    def mouseDoubleClickEvent(self, event):
        """Sự kiện nhấp đúp chuột -> Mở hộp thoại Properties (CHỈ ở chế độ Design).

        Khi mô phỏng đang chạy (design_mode=False), phải chặn mở Properties;
        các widget điều khiển (Button/Scrollbar/Choice/...) tương tác bằng một
        click/kéo nên không bị ảnh hưởng bởi việc chặn double-click.
        """
        if self._is_design_mode_active():
            self.open_properties_dialog()
        super().mouseDoubleClickEvent(event)

    def create_property_dialog(self, parent=None):
        """Ánh xạ từ Widget.createPropertyDialog() của Java JPAKMA.
        Cung cấp hộp thoại thuộc tính chuẩn (OrtSheet + FarbSheet) làm fallback cho mọi Widget."""
        if not hasattr(self, "model") or not self.model:
            return None
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd


    def update_from_model(self):
        """Cập nhật lại hình học và màu sắc của Widget từ WidgetModel sau khi lưu PropertyDialog hoặc nạp từ file .pap."""
        if not getattr(self, "_in_point_binding_live", False):
            self._has_runtime_geometry = False
        # Xóa cache tối ưu khung hình của phiên mô phỏng trước để lần chạy mới luôn cập nhật từ khung 0
        if hasattr(self, "_anim_last_value"):
            delattr(self, "_anim_last_value")
        if hasattr(self, "_anim_last_text"):
            delattr(self, "_anim_last_text")
        if hasattr(self, "_preview_points"):
            self._preview_points = None
        if hasattr(self, "_preview_is_closed"):
            self._preview_is_closed = None
        if hasattr(self, "model") and self.model:
            if hasattr(self.model, "name") and self.model.name and self.model.name != self.name:
                self.name = self.model.name
            self._ignore_position_change = True
            try:
                if hasattr(self, "p_from") and hasattr(self, "p_to"):
                    # Đối với các Widget 2 điểm mút (ArrowWidget, VectorWidget, BarWidget, SpringWidget)
                    pt_from = self.model.get_point(ATTR_FROM, None)
                    pt_to = self.model.get_point(ATTR_TO, None)
                    if pt_from is not None and pt_to is not None:
                        try:
                            fx, fy = float(pt_from[0]), float(pt_from[1])
                            tx, ty = float(pt_to[0]), float(pt_to[1])
                            # Gọi prepareGeometryChange() TRƯỚC khi đổi p_from/p_to để Qt lưu
                            # đúng boundingRect() cũ cần xóa (tránh bóng ma khi reset).
                            if hasattr(self, "prepareGeometryChange"):
                                self.prepareGeometryChange()
                            self.p_from = QPointF(0.0, 0.0)
                            self.p_to = QPointF(tx - fx, ty - fy)
                            self._in_init = True
                            self.setPos(fx, fy)
                            self._in_init = False
                            if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                                self.arrow_modifier.update_positions(self.p_from, self.p_to)
                        except (ValueError, TypeError):
                            pass
                    if hasattr(self, "breadth"):
                        br = self.model.get(ATTR_BREADTH, None)
                        if br is not None:
                            try:
                                new_br = float(br)
                                if new_br != self.breadth:
                                    if hasattr(self, "prepareGeometryChange"):
                                        self.prepareGeometryChange()
                                    self.breadth = new_br
                            except (ValueError, TypeError):
                                pass
                else:
                    # Đối với các Widget hình khối, hộp chọn, nút bấm
                    w = self.model.get(ATTR_WIDTH, None)
                    h = self.model.get(ATTR_HEIGHT, None)
                    fw = float(w) if w is not None else self._rect.width()
                    fh = float(h) if h is not None else self._rect.height()
                    if w is not None or h is not None:
                        try:
                            self.setRect(QRectF(-fw / 2, -fh / 2, fw, fh), update_pivot=False)
                            self._layout_handles()
                        except (ValueError, TypeError):
                            pass

                    x = self.model.get(ATTR_X, None)
                    y = self.model.get(ATTR_Y, None)
                    if x is not None and y is not None:
                        try:
                            self.setPos(self.pos_from_model_xy(float(x), float(y)))
                        except (ValueError, TypeError):
                            pass
            finally:
                self._ignore_position_change = False

            # 2. Cap nhat mau sac neu co thuoc tinh fill_color
            # LUU Y: trc day phan nay broadcast model['color'] cho ca line_color /
            # head_color / spring_color -> gay ra loi "mo Properties ROI, bam OK,
            # mau cua Vector/Spring bi doi" (vi cach set cung gia tri cho nhieu
            # attr mau doc lap). Cac subclass co mau rieng (VectorWidget,
            # SpringWidget, ...) tu dong cap nhat attr cua minh trong
            # update_from_model cua lop do.
            # Xoa mau dong truoc khi doc model: vat vua chay xong thi tro ve mau
            # thiet ke, khong giu lai mau cua buoc cuoi.
            self.reset_dynamic_color()
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                if hasattr(self, "fill_color"):
                    self.fill_color = c
                if hasattr(self, "color"):
                    try:
                        self.color = c
                    except Exception:
                        pass

            # 3. Cập nhật màu viền nếu có thuộc tính border_color
            bc = get_color(self.model, ATTR_BORDER_COLOR, None)
            if bc and hasattr(self, "border_color"):
                self.border_color = bc

            # 4. Cập nhật góc quay nếu là đối tượng hỗ trợ xoay
            # Chú ý: ArrowWidget/BarWidget/VectorWidget định hướng theo from/to.
            if getattr(self, "is_rotatable", False):
                if self.model.contains(ATTR_ANGLE):
                    ang = float(self.model.get_double(ATTR_ANGLE, 0.0))
                    if hasattr(self, "set_angle_rad"):
                        self.set_angle_rad(ang)
                elif abs(float(self.rotation())) > 1e-6:
                    # Khôi phục góc quay về 0 nếu angleterm xoay vật mà model gốc không lưu ATTR_ANGLE.
                    self.angle_rad = 0.0
                    self.setRotation(0.0)

            # 4b. 0.8.6: góc xiên (shearangle, đơn vị ĐỘ — OrtSheet lưu nguyên văn
            # số người dùng gõ). Trước đây giá trị chỉ được lưu/nạp ở dialog chứ
            # KHÔNG chỗ nào tiêu thụ -> hình không bao giờ xiên.
            if getattr(self, "supports_shear", False):
                sh = float(self.model.get_double(ATTR_SHEAR_ANGLE, 0.0) or 0.0)
                self.set_shear_deg(sh)

            # 5. Cập nhật thứ tự lớp (z-order)
            z = self.model.get_int(ATTR_ZORDER, None)
            if z is not None:
                # Trong Java Swing: zorder=0 là trên cùng (front), giá trị lớn là nền đáy (back)
                # Trong Qt: zValue càng lớn càng hiển thị bên trên -> ánh xạ: -float(z)
                self.setZValue(-float(z))

            # 5b. Áp dụng độ mờ tĩnh Opacity (ATTR_ALPHA, 0..255) trên toàn bộ đối tượng
            alpha_val = self.model.get_int(ATTR_ALPHA, 255)
            self.setOpacity(max(0.0, min(1.0, float(alpha_val) / 255.0)))

            # 6. Cập nhật trạng thái ẩn hiện (hidden).
            # Khi khóa `hidden` bị xóa lúc restore_design_state() (đối tượng gốc vốn
            # hiển thị bình thường nhưng bị RuleEngine/script ẩn lúc chạy), phải bật
            # lại setVisible(True) để không bị mất tích ở chế độ Design.
            if self.IS_DESIGN_TOOL and not self._is_design_mode_active():
                self.setVisible(False)
            elif self.model.contains(ATTR_HIDDEN):
                hid = self.model.get_int(ATTR_HIDDEN, 0)
                self.setVisible(hid == 0)
            elif not self.isVisible():
                self.setVisible(True)

            # 7. Cập nhật nhãn văn bản nếu có
            if getattr(self, "has_labels", False):
                self.prepareGeometryChange()
            if hasattr(self, "update_labels"):
                self.update_labels()
            self._sync_name_tag()
            self._sync_point_markers()

            self.update()

    def stamp_current_state(self):
        """
        In vệt trạng thái hiện tại lên Canvas (Stamping).
        Tương ứng với stampWidget / stampComponent trong WidgetPanel.java.
        """
        scene = self.scene()
        if not scene or not self.isVisible():
            return
        from PyQt6.QtWidgets import QGraphicsPixmapItem, QStyleOptionGraphicsItem
        from PyQt6.QtGui import QPixmap, QPainter
        from PyQt6.QtCore import Qt

        rect = self.boundingRect()
        w = max(2, int(rect.width() + 0.5))
        h = max(2, int(rect.height() + 0.5))
        pixmap = QPixmap(w, h)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(-rect.left(), -rect.top())
        option = QStyleOptionGraphicsItem()
        self.paint(painter, option, None)
        painter.end()

        stamp_item = QGraphicsPixmapItem(pixmap)
        stamp_item.setPos(self.scenePos() + rect.topLeft())
        stamp_item.setZValue(self.zValue() - 0.01)
        stamp_item._is_stamp = True
        scene.addItem(stamp_item)

    def _eval_bound_term(self, term_str: str, ctx: dict, is_x: bool,
                         receiver_frame=None) -> Optional[float]:
        """Đánh giá biểu thức toán học hoặc tham chiếu widget (<ball>.getX / ball.x / ball.top...) trong quá trình mô phỏng.

        Tra cứu vật thể dùng chỉ mục tên của Scene (`util.scene_index`) thay vì
        quét toàn bộ `scene.items()` cho mỗi tham chiếu -> giảm chi phí O(N) còn O(1).
        Áp dụng quy tắc receiver-frame: vị trí/kích thước hình học của vật đích
        được quy đổi sang ``receiver_frame`` (mặc định ``self._coord_frame()``).
        """
        if not term_str or not isinstance(term_str, str):
            return None
        if "<" not in term_str and "." not in term_str:
            return eval_math_term(term_str, ctx)

        frame = receiver_frame if receiver_frame is not None else self._coord_frame()

        _anchor_tokens = _ANCHOR_TOKENS
        # Danh dau tham chieu <vat> NGOAC DAI da bi xoa: KHONG duoc im lang tra 0
        # (gay nhay ve goc va ghi de toa do = 0 khi mo Properties / chay
        # simulation). Neu co thi cuoi ham tra ve None = "khong xac dinh".
        missing_ref = False
        # Thay tham chiếu vật thể bằng biến giữ chỗ (__ref_0__, ...) thay vì chèn
        # chuỗi số thực vào biểu thức -> tránh làm phình/xóa _COMPILE_CACHE mỗi frame.
        ref_values: Optional[dict] = None
        scene = self.scene()

        def _bind_num(val) -> str:
            nonlocal ref_values
            if ref_values is None:
                ref_values = {}
            key = f"__ref_{len(ref_values)}__"
            ref_values[key] = float(val)
            return key

        def _replace_widget_ref(match):
            nonlocal missing_ref
            target_name = (match.group(1) or match.group(2) or match.group(4) or "").strip()
            prop_name = (match.group(3) or "").lower()
            is_bracketed = bool(match.group(1) or match.group(4))

            target_item = scene_index.find_widget(scene, target_name) if scene is not None else None
            if target_item is None and scene is not None:
                # Dự phòng thông minh cho quả cầu / bóng / oval (hiếm khi dùng)
                if target_name.lower() in _FALLBACK_BALL_NAMES:
                    target_item = next(
                        (it for it in scene.items()
                         if it.__class__.__name__ == "OvalWidget" or getattr(it, "name", "").lower().startswith("oval")),
                        None
                    )
                # Dự phòng nếu chỉ có duy nhất 1 widget khác trên canvas (chỉ áp dụng khi người dùng dùng ngoặc <...>)
                if target_item is None and is_bracketed:
                    other_widgets = [
                        it for it in scene.items()
                        if hasattr(it, "rect") and it != self
                        and not getattr(it, "_is_handle", False)
                        and not getattr(it, "_is_modifier", False)
                        and it.__class__.__name__ not in ("ResizeHandle", "RotateModifier", "ArrowWidgetModifier")
                    ]
                    if len(other_widgets) == 1:
                        target_item = other_widgets[0]

            if target_item is None:
                # Nếu không tìm thấy target và không có ngoặc nhọn, giữ nguyên từ khóa để tránh can thiệp biến thường
                if not is_bracketed:
                    return match.group(0)
                # <vat> ngoac dai da bi xoa -> danh dau de ham tra None (khong xac
                # dinh) thay vi bam so 0 gay nhay ve goc / mat vi tri hien tai.
                missing_ref = True
                return "0.0"

            # Token neo theo loại (centerx/centery/.../startx/starty/endx/endy/middlex/middley/p0x/apexy...):
            # dùng resolver nhất quán của chính vật đích (get_anchor_scene_pos) -> trả đúng
            # thành phần x hoặc y của điểm neo (rotation-safe), khớp với gợi ý popup @.
            # Trục Y luôn trả theo quy ước Y hướng lên (y_scene_to_user).
            canon_prop = prop_name[3:] if prop_name.startswith("get") else prop_name
            if canon_prop in _anchor_tokens and hasattr(target_item, "get_anchor_scene_pos"):
                anchor_pt = target_item.get_anchor_scene_pos(canon_prop)
                if anchor_pt is not None:
                    use_x = True if canon_prop.endswith("x") else (False if canon_prop.endswith("y") else bool(is_x))
                    ux, uy = frame.from_scene(anchor_pt.x(), anchor_pt.y())
                    return _bind_num(ux if use_x else uy)

            # Thuộc tính số / chuyên biệt theo loại widget (width/height/radius/length/angle/
            # duration/fps/totalframes/min/max/xmin..zmax/coils/count/value...): dùng MỘT
            # nguồn sự thật duy nhất `eval_widget_scalar_value` (đồng bộ 100% với popup @o).
            if canon_prop:
                scalar_val = eval_widget_scalar_value(target_item, canon_prop, receiver_frame=frame)
                if scalar_val is not None:
                    return _bind_num(scalar_val)

            # Tìm tọa độ tâm và kích thước (fallback tương thích ngược cho .x / .y / .left / .right / .top / .bottom / <obj>)
            if hasattr(target_item, "rect") and hasattr(target_item, "mapToScene"):
                center_pt = target_item.mapToScene(target_item.rect().center())
                w = float(target_item.rect().width())
                h = float(target_item.rect().height())
            else:
                center_pt = target_item.scenePos()
                w = 0.0
                h = 0.0

            # Xác định chiều X hay Y
            check_x = is_x
            if "x" in prop_name or prop_name in ("left", "right"):
                check_x = True
            elif "y" in prop_name or prop_name in ("top", "bottom"):
                check_x = False

            if check_x:
                res_x = center_pt.x()
                if prop_name == "left":
                    res_x -= w / 2.0
                elif prop_name == "right":
                    res_x += w / 2.0
                return _bind_num(frame.from_scene(res_x, 0.0)[0])
            else:
                res_y = center_pt.y()
                if prop_name == "top":
                    res_y -= h / 2.0
                elif prop_name == "bottom":
                    res_y += h / 2.0
                return _bind_num(frame.from_scene(0.0, res_y)[1])

        replaced_expr = _REF_TERM_PATTERN.sub(_replace_widget_ref, term_str)
        if missing_ref:
            return None
        if ref_values is not None:
            stripped = replaced_expr.strip()
            if stripped in ref_values:
                return ref_values[stripped]
            eval_ctx = {**ctx, **ref_values} if ctx else ref_values
            return eval_math_term(stripped, eval_ctx)
        return eval_math_term(replaced_expr, ctx)

    def _apply_dynamic_color(self, new_color: QColor) -> bool:
        """Gán màu động cho mọi thuộc tính màu hiện có; trả True nếu CÓ đổi.

        Chỉ báo thay đổi khi màu thực sự khác để khung hình không phải repaint
        lặp lại cùng một màu (color-script thường trả về hằng số).

        `color` la property doc tu model nen khong the gan truc tiep (se ghi vao
        file); giu mau dong o `_anim_color` de property `color` tra ra ma
        khong lam ban model.
        """
        if not isinstance(new_color, QColor) or not new_color.isValid():
            return False
        changed = False
        if getattr(self, "_anim_color", None) != new_color:
            self._anim_color = new_color
            changed = True
        for attr_name in ("fill_color", "line_color", "head_color", "spring_color"):
            if hasattr(self, attr_name):
                if getattr(self, attr_name) != new_color:
                    setattr(self, attr_name, new_color)
                    changed = True
        return changed

    def reset_dynamic_color(self):
        """Xoa màu động để widget trở về đúng màu thiết kế trong model.

        Duoc goi khi dung/Reset mo phong. `update_from_model` cung xoa,
        nhưng mot so widget (MultiVector/ChainVector) ghi de ham do ma khong
        goi super -> can mot moc reset khong the bi bo tron.
        """
        self._anim_color = None
        if hasattr(self, "model") and self.model is not None:
            alpha_val = self.model.get_int(ATTR_ALPHA, 255)
            self.setOpacity(max(0.0, min(1.0, float(alpha_val) / 255.0)))

    def apply_simulation_step(self, t: float, variables: Optional[dict] = None,
                              *, skip_graph: bool = False):
        """
        Cập nhật trạng thái động học của Widget theo thời gian thực (Giai đoạn 6B - Multi-Term Animation Binding).
        Đánh giá toàn diện: xterm, yterm, xstartterm, ystartterm, xendterm, yendterm, lengthterm, angleterm,
        widthterm, heightterm, valueterm, text-script, color-script.
        """
        if not hasattr(self, "model") or not self.model:
            return

        if variables is not None and variables.get("t") == t:
            ctx = variables
        else:
            ctx = dict(variables) if variables else {}
            ctx["t"] = t

        # Theo dõi "có thay đổi thật" để bỏ qua repaint khi khung hình không
        # làm gì (vật đứng yên / công thức trả cùng giá trị).
        changed = False
        use_vert_formulas = False

        coord_w = self._resolve_coord_widget()

        def _val(key, is_x):
            term = self.model.get(key)
            return self._finite_term_value(term, ctx, is_x) if term else None

        # 1. Đánh giá đối tượng 2 điểm mút (ArrowWidget, VectorWidget, BarWidget, SpringWidget...)
        self._in_simulation_step = True
        try:
            pos_source = self.effective_pos_source()
            if hasattr(self, "p_from") and hasattr(self, "p_to"):
                if pos_source == POS_SOURCE_LOCATION:
                    pts = self._endpoint_targets_scene(
                        _val(ATTR_TERM_X_START, True), _val(ATTR_TERM_Y_START, False),
                        _val(ATTR_TERM_X_END, True), _val(ATTR_TERM_Y_END, False),
                        length=_val(ATTR_TERM_LENGTH, True), angle=_val(ATTR_TERM_ANGLE, False),
                        polar=self._endpoint_polar_mode(), coord_w=coord_w)
                    if pts is not None and self._set_endpoints_runtime(*pts):
                        changed = True
            else:
                use_vert_formulas = (
                    hasattr(self, "uses_vertex_formulas")
                    and callable(self.uses_vertex_formulas)
                    and self.uses_vertex_formulas()
                )
                # 2. Đánh giá vị trí (xterm, yterm) — CHỈ chạy khi pos_source == "location" (và không ở chế độ Vertices của Polygon)
                if pos_source == POS_SOURCE_LOCATION and not use_vert_formulas:
                    nx = _val(ATTR_TERM_X, True)
                    ny = _val(ATTR_TERM_Y, False)
                    if nx is not None or ny is not None:
                        # Che do Delta: (xterm, yterm) = DO DOI so voi goc (X0, Y0)
                        base_x, base_y = self.location_base_offset()
                        target = self._location_target_scene(
                            nx, ny, coord_w, base_x, base_y,
                            is_delta=self.is_relative_position(),
                        )
                        # F: term = vi tri DIEM NEO da chon (center = hanh vi cu y het)
                        if target is not None and self._apply_anchor_position(
                                target[0], target[1], have_x=nx is not None, have_y=ny is not None):
                            changed = True

                # 3. Đánh giá góc quay (angleterm) — chạy được ở cả 2 chế độ (chỉ cho widget hỗ trợ xoay / góc)
                ang_term = self.model.get(ATTR_TERM_ANGLE)
                if ang_term and (getattr(self, "is_rotatable", False) or getattr(self, "supports_angle_term", False)):
                    new_ang = eval_math_term(str(ang_term), ctx)
                    if new_ang is not None:
                        old_ang = getattr(self, "angle_rad", None)
                        if old_ang is None or abs(float(new_ang) - float(old_ang)) > 1e-9:
                            self.set_angle_rad(new_ang)
                            changed = True

                # 3b. 0.8.6: đánh giá góc xiên (shearterm) — kết quả hiểu theo ĐỘ,
                # nhất quán với ô số trong Advanced. Chỉ widget supports_shear.
                sh_term = self.model.get(ATTR_TERM_SHEAR_ANGLE)
                if sh_term and getattr(self, "supports_shear", False):
                    new_sh = eval_math_term(str(sh_term), ctx)
                    if new_sh is not None:
                        old_sh = getattr(self, "_shear_deg", 0.0)
                        if abs(float(new_sh) - float(old_sh)) > 1e-9:
                            self.set_shear_deg(new_sh)
                            changed = True

                if pos_source == POS_SOURCE_LOCATION and use_vert_formulas:
                    if hasattr(self, "_apply_vertex_formulas_runtime") and self._apply_vertex_formulas_runtime(ctx):
                        changed = True
        finally:
            self._in_simulation_step = False

        # 4. Đánh giá kích thước (widthterm, heightterm) — CHỈ chạy khi pos_source == "location" (bỏ qua nếu dùng công thức đỉnh Polygon)
        w_term = self.model.get(ATTR_TERM_WIDTH) if (pos_source == POS_SOURCE_LOCATION and not use_vert_formulas) else None
        h_term = self.model.get(ATTR_TERM_HEIGHT) if (pos_source == POS_SOURCE_LOCATION and not use_vert_formulas) else None
        if w_term or h_term:
            size_frame = self._coord_frame(coord_w)
            cur_w = self._rect.width()
            cur_h = self._rect.height()
            if w_term:
                nw = self._finite_term_value(w_term, ctx, True, receiver_frame=size_frame)
                if nw is not None and nw > 0.0:
                    sw, _ = size_frame.size_to_scene(nw, 0.0)
                    if sw > 1.0:
                        cur_w = sw
            if h_term:
                nh = self._finite_term_value(h_term, ctx, False, receiver_frame=size_frame)
                if nh is not None and nh > 0.0:
                    _, sh = size_frame.size_to_scene(0.0, nh)
                    if sh > 1.0:
                        cur_h = sh
            if abs(cur_w - self._rect.width()) > 1e-9 or abs(cur_h - self._rect.height()) > 1e-9:
                self.setRect(QRectF(-cur_w / 2, -cur_h / 2, cur_w, cur_h))
                changed = True

        # 5. Đánh giá giá trị đo (valueterm) cho các thiết bị đo hoặc thanh trượt
        val_term = self.model.get(ATTR_TERM_VALUE)
        if val_term and hasattr(self, "set_value"):
            new_val = eval_math_term(str(val_term), ctx)
            if new_val is not None:
                # Giá trị không đổi -> không cần gọi lại set_value/repaint.
                prev_val = getattr(self, "_anim_last_value", _ANIM_UNSET)
                if prev_val is _ANIM_UNSET or new_val != prev_val:
                    self._anim_last_value = new_val
                    self.set_value(new_val)
                    changed = True

        # 6. Đánh giá văn bản động (text-script / textterm) cho TextWidget, TextAreaWidget
        txt_term = self.model.get(ATTR_TEXT_SCRIPT) or self.model.get(ATTR_TEXT_TERM)
        if txt_term:
            new_txt = eval_math_term(str(txt_term), ctx)
            if new_txt is not None:
                # JPAKMA TextAreaWidget.getFunctionScript: co "format" thi boc
                # bieu thuc trong format("<pattern>", ...) -> DecimalFormat.
                fmt_pattern = str(self.model.get(ATTR_NUMBER_FORMAT, "") or "").strip()
                if fmt_pattern and not isinstance(new_txt, str):
                    new_txt_str = format_decimal(new_txt, fmt_pattern)
                elif isinstance(new_txt, float):
                    new_txt_str = f"{new_txt:.2f}".rstrip('0').rstrip('.') if '.' in f"{new_txt:.2f}" else f"{new_txt:.0f}"
                else:
                    new_txt_str = str(new_txt)
                # Chuỗi hiển thị không đổi -> bỏ qua việc đặt lại text.
                if new_txt_str != getattr(self, "_anim_last_text", None):
                    self._anim_last_text = new_txt_str
                    if hasattr(self, "content"):
                        self.content = new_txt_str
                    elif hasattr(self, "setText"):
                        self.setText(new_txt_str)
                    elif hasattr(self, "text"):
                        self.text = new_txt_str
                    changed = True

        # 7. Đánh giá màu sắc động.
        #    Chuan JPAKMA (AnimWidgetBase.getColorScript): 4 kenh R/G/B/Opacity,
        #    kenh nao khong co bieu thuc thi lay thanh phan tuong ung cua mau
        #    tinh trong model. Key cu `color*-script` / `colorterm` cua PyPAKMA
        #    van duoc doc de file cu khong bi mat hieu luc.
        r_term = self.model.get(ATTR_TERM_COLOR_R) or self.model.get(ATTR_COLOR_R_SCRIPT)
        g_term = self.model.get(ATTR_TERM_COLOR_G) or self.model.get(ATTR_COLOR_G_SCRIPT)
        b_term = self.model.get(ATTR_TERM_COLOR_B) or self.model.get(ATTR_COLOR_B_SCRIPT)
        a_term = self.model.get(ATTR_TERM_COLOR_ALPHA)

        if r_term or g_term or b_term or a_term:
            static_color = get_color(self.model, ATTR_COLOR, None)
            if not isinstance(static_color, QColor) or not static_color.isValid():
                static_color = getattr(self, "fill_color", None) or QColor(Qt.GlobalColor.black)
            channels = [static_color.red(), static_color.green(),
                        static_color.blue(), static_color.alpha()]
            # Khi có công thức alpha động (`a_term`), đưa opacity item về 1.0 để tránh nhân đôi với alpha tĩnh.
            if a_term and self.model.get(ATTR_ALPHA, None) is not None:
                channels[3] = self.model.get_int(ATTR_ALPHA, channels[3])
            for term, index in ((r_term, 0), (g_term, 1), (b_term, 2), (a_term, 3)):
                if not term:
                    continue
                # _eval_bound_term (khong phai eval_math_term thuan) de kenh mau
                # tham chieu duoc vat khac: `<Ball>.centerx`, `@o`...
                value = self._eval_bound_term(str(term), ctx, is_x=True)
                number = color_channel(value)
                if number is not None:
                    channels[index] = number
            if a_term and abs(self.opacity() - 1.0) > 1e-6:
                self.setOpacity(1.0)
                changed = True
            new_c = QColor(channels[0], channels[1], channels[2], channels[3])
            if self._apply_dynamic_color(new_c):
                changed = True
        else:
            col_term = self.model.get(ATTR_COLOR_SCRIPT) or self.model.get(ATTR_COLOR_TERM)
            if col_term:
                cv = eval_math_term(str(col_term), ctx)
                if cv is not None:
                    try:
                        if isinstance(cv, (int, float)):
                            ival = int(cv) & 0xFFFFFFFF
                            new_c = QColor((ival >> 16) & 0xFF, (ival >> 8) & 0xFF,
                                           ival & 0xFF, (ival >> 24) & 0xFF)
                        else:
                            new_c = QColor(str(cv))
                        if self._apply_dynamic_color(new_c):
                            changed = True
                    except Exception:
                        pass

        # 8. Nếu là GraphWidget: Cập nhật các đường cong có term_x_func, term_y_func
        #    (Khi đang Replay, PMEEngine tự cắt lát mảng điểm đã ghi để tránh nối zig-zag ngược).
        if not skip_graph and hasattr(self, "curves") and hasattr(self, "add_point"):
            for idx, curve in enumerate(self.curves):
                px = eval_math_term(curve.term_x_func, ctx) if curve.term_x_func else t
                py = eval_math_term(curve.term_y_func, ctx) if curve.term_y_func else None
                if px is not None and py is not None:
                    self.add_point(idx, px, py)
                    changed = True

        # 9. Ràng buộc P1/P2/P3/Points live: CHỈ chạy khi pos_source == "points"
        #    (không còn xung đột với Location & Size / công thức xterm/yterm).
        if getattr(self, "supports_point_binding", False) and pos_source == POS_SOURCE_POINTS:
            if self._apply_point_binding_live(ctx, pos_source=pos_source):
                changed = True

        # Chỉ repaint khi thật sự có thay đổi (truoc day luon goi moi khung hinh).
        if changed:
            self._has_runtime_geometry = True
            self.update()

    def read_point_live(self, point: str) -> Optional[Tuple[float, float]]:
        """Đọc toạ độ hiện tại của điểm P1/P2/P3/... hoặc điểm neo (Center/Top/Bottom/Left/Right).

        Khi widget đang chạy mô phỏng (``_has_runtime_geometry``), đọc trực tiếp
        từ ``pos()`` / ``_rect`` / ``p_from`` / ``p_to`` trên Scene để vật bám
        theo (Relative / Null point) thấy đúng vị trí từng frame kể cả khi vật
        đích di chuyển bằng công thức ``Geometry`` (không ghi đè model).
        """
        from util.point_binding import ANCHOR_REF_POINTS_LOWER
        pt_low = (point or "P1").strip().lower()
        if pt_low in ANCHOR_REF_POINTS_LOWER:
            if hasattr(self, "get_anchor_scene_pos"):
                ap = self.get_anchor_scene_pos(pt_low)
                if ap is not None:
                    return (ap.x(), ap.y())
        mdl = getattr(self, "model", None)
        geom = self.point_adapter()
        pt_key = (point or "P1").strip().upper()
        rot = abs(float(self.rotation() or 0.0)) if hasattr(self, "rotation") else 0.0
        if getattr(self, "_has_runtime_geometry", False) or rot > 1e-3:
            if geom.kind == "bbox":
                local = self._rect.topLeft() if pt_key == "P1" else self._rect.bottomRight()
                sp = self.mapToScene(local)
                return (sp.x(), sp.y())
            if geom.kind == "single":
                sp = self.mapToScene(self._rect.topLeft())
                return (sp.x(), sp.y())
            if geom.kind == "fromto" and hasattr(self, "p_from") and hasattr(self, "p_to"):
                local = self.p_from if pt_key == "P1" else self.p_to
                sp = self.mapToScene(local)
                return (sp.x(), sp.y())
        if mdl is None:
            return None
        return geom.read_point(mdl, point)

    def _apply_point_binding_design(self) -> bool:
        """Cập nhật lại hình học khi vật đích bị kéo/co giãn ở chế độ thiết kế."""
        return self._apply_point_binding_live(ctx=None, force_design=True)

    def _apply_point_binding_live(self, ctx=None, force_design: bool = False,
                                  pos_source: Optional[str] = None) -> bool:
        """Giải lại P1/P2/P3/Points mỗi frame (hoặc khi kéo-thả thiết kế).

        Tự chạy khi widget có gắn biến mô hình (``p*_var_x`` / ``p*_var_y``),
        có tham chiếu sang vật khác (Relative / Null point), hoặc khi công tắc
        ``AppSettings.point_binding_live()`` đang bật.
        """
        mdl = getattr(self, "model", None)
        if mdl is None:
            return False
        if (pos_source if pos_source is not None else self.effective_pos_source()) != POS_SOURCE_POINTS:
            return False
        points = getattr(self, "point_names", ("P1", "P2"))
        try:
            if not any(mdl.contains(f"{p.lower()}_mode") for p in points):
                return False
        except Exception:
            return False

        if not force_design and not has_live_point_binding(mdl, points):
            try:
                if not AppSettings.get_instance().point_binding_live():
                    return False
            except Exception:
                return False

        scene = self.scene()
        geometry = self.point_adapter()
        sim_ctx = ctx if (not force_design and isinstance(ctx, dict)) else {}

        coord_frame = self._coord_frame()

        def eval_var(expr, is_x: bool = True):
            if not expr:
                return None
            s = str(expr).strip()
            if is_anim_ref_expr(s):
                return self._eval_bound_term(s, sim_ctx, is_x=is_x, receiver_frame=coord_frame)
            if not sim_ctx:
                return None
            if s in sim_ctx:
                return sim_ctx[s]
            return eval_math_term(s, sim_ctx)

        eval_var._accepts_axis = True

        def lookup(target, ref):
            t = (target or "").strip()
            if not t or scene is None:
                return None
            it = scene_index.find_widget(scene, t)
            if it is None or it is self:
                return None
            if hasattr(it, "read_point_live") and callable(it.read_point_live):
                return it.read_point_live(ref)
            wm = getattr(it, "model", None)
            if wm is not None:
                return it.point_adapter().read_point(wm, ref)
            return None

        try:
            visiting = set()
            coords = {p: resolve_point_live(mdl, p, lookup, visiting, geometry,
                                            eval_var=eval_var, coord_frame=coord_frame)
                      for p in points}
        except Exception:
            return False

        self._in_point_binding_live = True
        try:
            if geometry.kind == "single":
                p1 = coords[points[0]]
                old_p1 = geometry.read_point(mdl, points[0])
                model_diff = (
                    old_p1 is None
                    or abs(old_p1[0] - p1[0]) > 1e-6
                    or abs(old_p1[1] - p1[1]) > 1e-6
                )
                if model_diff:
                    geometry.apply(mdl, [p1])
                target_pos = self.pos_from_model_xy(p1[0], p1[1])
                pos_diff = (
                    abs(self.pos().x() - target_pos.x()) > 1e-6
                    or abs(self.pos().y() - target_pos.y()) > 1e-6
                )
                if pos_diff:
                    self.setPos(target_pos)
                moved = model_diff or pos_diff
                if moved and not force_design:
                    self._has_runtime_geometry = True
                return moved

            if geometry.kind == "fromto" and hasattr(self, "set_endpoints"):
                try:
                    p1, p2 = coords[points[0]], coords[points[1]]
                    removed_legacy = False
                    if force_design:
                        for _tk in (ATTR_TERM_X_START, ATTR_TERM_Y_START,
                                    ATTR_TERM_X_END, ATTR_TERM_Y_END):
                            if _tk in mdl.data or _tk in mdl.properties:
                                mdl.remove(_tk)
                                removed_legacy = True
                    res = self.set_endpoints(
                        QPointF(p1[0], p1[1]),
                        QPointF(p2[0], p2[1]),
                        commit_model=True,
                    )
                except Exception:
                    return False
                moved = (res is not False) or removed_legacy
                if moved and not force_design:
                    self._has_runtime_geometry = True
                return moved

            if geometry.kind in ("fromto", "fromto_xy", "tri3", "poly", "single_posxy"):
                try:
                    new_pts = [coords[p] for p in points]
                    if not force_design:
                        unchanged = True
                        for p, np_ in zip(points, new_pts):
                            op = geometry.read_point(mdl, p)
                            if (op is None
                                    or abs(op[0] - np_[0]) > 1e-6
                                    or abs(op[1] - np_[1]) > 1e-6):
                                unchanged = False
                                break
                        if unchanged:
                            return False
                    geometry.apply(mdl, new_pts)
                    self.update_from_model()
                except Exception:
                    return False
                if not force_design:
                    self._has_runtime_geometry = True
                return True

            p1, p2 = coords["P1"], coords["P2"]
            x, y, w, h = rect_from_points(p1, p2)
            if w < 1.0 or h < 1.0:
                return False
            moved = False
            if force_design:
                geometry.apply(mdl, [p1, p2])
                moved = True
            if (abs(self._rect.width() - w) > 1e-6 or abs(self._rect.height() - h) > 1e-6):
                self.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=False)
                moved = True
            target_pos = self.pos_from_model_xy(x, y)
            if (abs(self.pos().x() - target_pos.x()) > 1e-6
                    or abs(self.pos().y() - target_pos.y()) > 1e-6):
                self.setPos(target_pos)
                moved = True
            if moved and not force_design:
                self._has_runtime_geometry = True
            return moved
        finally:
            self._in_point_binding_live = False

    @staticmethod
    def point_marker_color() -> QColor:
        """Màu nhãn điểm P1/P2/P3 trên canvas (đọc từ AppSettings, mặc định #B45309)."""
        from util.app_settings import AppSettings, DEFAULT_POINT_MARKER_COLOR
        try:
            return QColor(AppSettings.get_instance().point_marker_color())
        except Exception:
            return QColor(DEFAULT_POINT_MARKER_COLOR)

    def _measure_point_marker_pill(self, painter: QPainter, label: str, compact: bool = False):
        """Đo font và kích thước nửa chiều rộng/cao (hw, hh) cho pill nhãn điểm P1..PN."""
        from PyQt6.QtGui import QFontMetricsF
        from util.constants import (
            POINT_MARKER_FONT_SIZE,
            POINT_MARKER_FONT_SIZE_COMPACT,
            POINT_MARKER_PAD_X,
            POINT_MARKER_PAD_Y,
        )
        font = painter.font()
        font.setPointSize(POINT_MARKER_FONT_SIZE_COMPACT if compact else POINT_MARKER_FONT_SIZE)
        font.setBold(True)
        fm = QFontMetricsF(font)
        tw = fm.horizontalAdvance(label)
        th = fm.height()
        hw = tw / 2.0 + POINT_MARKER_PAD_X
        hh = th / 2.0 + POINT_MARKER_PAD_Y
        return font, hw, hh

    def _draw_point_marker_pill(
        self,
        painter: QPainter,
        anchor_pt: QPointF,
        center_pt: QPointF,
        label: str,
        *,
        compact: bool = False,
        highlighted: bool = False,
        draw_dot: bool = False,
        draw_leader: bool = True,
    ) -> QRectF:
        """Vẽ 1 pill nhãn điểm P1..PN nền trắng tương phản cao, viền theo màu marker và vạch nối ngắn."""
        from util.constants import (
            COLOR_POLY_PICKER_FILL,
            COLOR_POLY_PICKER_SELECTED,
            COLOR_TEXT_WHITE,
            POINT_MARKER_BG,
            POINT_MARKER_BORDER_ALPHA,
            POINT_MARKER_CORNER_RADIUS,
            POINT_MARKER_DOT_RADIUS,
            POINT_MARKER_LEADER_ALPHA,
        )

        font, hw, hh = self._measure_point_marker_pill(painter, label, compact=compact)
        pill = QRectF(center_pt.x() - hw, center_pt.y() - hh, hw * 2.0, hh * 2.0)

        accent = QColor(COLOR_POLY_PICKER_SELECTED) if highlighted else self.point_marker_color()
        border_col = QColor(accent)
        border_col.setAlpha(240 if highlighted else POINT_MARKER_BORDER_ALPHA)
        bg_col = QColor(COLOR_POLY_PICKER_FILL) if highlighted else QColor(*POINT_MARKER_BG)
        if highlighted:
            bg_col.setAlpha(245)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # 1. Vạch nối mảnh từ điểm mốc tới pill (pill vẽ đè lên sau nên không xuyên qua chữ)
        if draw_leader and math.hypot(center_pt.x() - anchor_pt.x(), center_pt.y() - anchor_pt.y()) > 2.0:
            leader_col = QColor(accent)
            leader_col.setAlpha(220 if highlighted else POINT_MARKER_LEADER_ALPHA)
            painter.setPen(QPen(leader_col, 1.0))
            painter.drawLine(anchor_pt, center_pt)

        # 2. Chấm neo nhỏ tại đúng tọa độ điểm (tùy chọn)
        if draw_dot:
            painter.setBrush(QBrush(accent))
            painter.setPen(QPen(QColor(COLOR_TEXT_WHITE), 1.0))
            painter.drawEllipse(anchor_pt, POINT_MARKER_DOT_RADIUS, POINT_MARKER_DOT_RADIUS)

        # 3. Nền pill + chữ (giữ chữ đứng thẳng kể cả khi widget bị xoay)
        rot = float(self.rotation() or 0.0) if hasattr(self, "rotation") else 0.0
        if abs(rot) > 1e-3:
            painter.translate(center_pt)
            painter.rotate(-rot)
            local_pill = QRectF(-hw, -hh, hw * 2.0, hh * 2.0)
        else:
            local_pill = pill

        painter.setBrush(QBrush(bg_col))
        painter.setPen(QPen(border_col, 1.2 if highlighted else 1.0))
        painter.drawRoundedRect(local_pill, POINT_MARKER_CORNER_RADIUS, POINT_MARKER_CORNER_RADIUS)

        painter.setFont(font)
        painter.setPen(QPen(accent, 1.0))
        painter.drawText(local_pill, Qt.AlignmentFlag.AlignCenter, label)
        painter.restore()
        return pill

    def paint_bbox_point_markers(self, painter: QPainter, rect: QRectF, *, p1_side: str = "top"):
        """Vẽ pill P1 (góc trên-trái) và P2 (góc dưới-phải) đẩy hẳn ra ngoài khung hộp bao."""
        if self._uses_scene_point_marker_overlay():
            return
        from util.constants import POINT_MARKER_GAP
        _, hw1, hh1 = self._measure_point_marker_pill(painter, "P1")
        _, hw2, hh2 = self._measure_point_marker_pill(painter, "P2")
        p1 = rect.topLeft()
        p2 = rect.bottomRight()
        if p1_side == "left":
            c1 = QPointF(p1.x() - hw1 - POINT_MARKER_GAP, p1.y())
        else:
            c1 = QPointF(p1.x() + hw1 + 4.0, p1.y() - hh1 - POINT_MARKER_GAP)
        c2 = QPointF(p2.x() - hw2 - 4.0, p2.y() + hh2 + POINT_MARKER_GAP)
        self._draw_point_marker_pill(painter, p1, c1, "P1", draw_dot=False, draw_leader=True)
        self._draw_point_marker_pill(painter, p2, c2, "P2", draw_dot=False, draw_leader=True)

    def paint_segment_point_markers(self, painter: QPainter, p_from: QPointF, p_to: QPointF):
        """Vẽ pill P1/P2 đẩy dọc ra ngoài 2 đầu mút để không bao giờ đè lên thân thanh/mũi tên/lò xo."""
        if self._uses_scene_point_marker_overlay():
            return
        from util.constants import POINT_MARKER_GAP
        vx = p_to.x() - p_from.x()
        vy = p_to.y() - p_from.y()
        dist = math.hypot(vx, vy)
        if dist < 1e-4:
            ux, uy = 1.0, 0.0
        else:
            ux, uy = vx / dist, vy / dist

        _, hw1, hh1 = self._measure_point_marker_pill(painter, "P1")
        _, hw2, hh2 = self._measure_point_marker_pill(painter, "P2")
        c1 = QPointF(p_from.x() - ux * (POINT_MARKER_GAP + hw1), p_from.y() - uy * (POINT_MARKER_GAP + hh1))
        c2 = QPointF(p_to.x() + ux * (POINT_MARKER_GAP + hw2), p_to.y() + uy * (POINT_MARKER_GAP + hh2))
        self._draw_point_marker_pill(painter, p_from, c1, "P1", draw_dot=False, draw_leader=True)
        self._draw_point_marker_pill(painter, p_to, c2, "P2", draw_dot=False, draw_leader=True)

    def paint_circle_point_markers(self, painter: QPainter, p_center: QPointF, p_rim: QPointF):
        """Vẽ pill P1 (tâm, nền tương phản né bán kính) và P2 (đẩy xuyên tâm ra ngoài vành tròn)."""
        if self._uses_scene_point_marker_overlay():
            return
        from util.constants import POINT_MARKER_GAP
        vx = p_rim.x() - p_center.x()
        vy = p_rim.y() - p_center.y()
        dist = math.hypot(vx, vy)
        if dist < 1e-4:
            ux, uy = 1.0, 0.0
        else:
            ux, uy = vx / dist, vy / dist

        _, hw1, hh1 = self._measure_point_marker_pill(painter, "P1")
        _, hw2, hh2 = self._measure_point_marker_pill(painter, "P2")
        c1 = QPointF(p_center.x() - ux * (POINT_MARKER_GAP + hw1), p_center.y() - uy * (POINT_MARKER_GAP + hh1))
        c2 = QPointF(p_rim.x() + ux * (POINT_MARKER_GAP + hw2), p_rim.y() + uy * (POINT_MARKER_GAP + hh2))
        self._draw_point_marker_pill(painter, p_center, c1, "P1", draw_dot=True, draw_leader=True)
        self._draw_point_marker_pill(painter, p_rim, c2, "P2", draw_dot=False, draw_leader=True)

    def paint_polygon_point_markers(
        self,
        painter: QPainter,
        points: list,
        *,
        closed: bool = True,
        highlight_index: int = -1,
        draw_dots: bool = True,
    ):
        """Vẽ pill P1..PN đẩy ra ngoài từng đỉnh đa giác/tam giác (xử lý cả góc lõm & tránh chồng chữ)."""
        if self._uses_scene_point_marker_overlay():
            return
        from PyQt6.QtGui import QPainterPath, QPolygonF
        from util.constants import POINT_MARKER_GAP
        n = len(points)
        if n == 0:
            return
        if n == 1:
            pt = points[0]
            _, hw, hh = self._measure_point_marker_pill(painter, "P1")
            c = QPointF(pt.x(), pt.y() - (POINT_MARKER_GAP + hh))
            self._draw_point_marker_pill(
                painter, pt, c, "P1", highlighted=(highlight_index == 0), draw_dot=draw_dots, draw_leader=True
            )
            return
        if n == 2:
            self.paint_segment_point_markers(painter, points[0], points[1])
            return

        cx = sum(p.x() for p in points) / float(n)
        cy = sum(p.y() for p in points) / float(n)

        poly_path = None
        if closed:
            poly_path = QPainterPath()
            poly_path.addPolygon(QPolygonF(points))
            poly_path.closeSubpath()

        outward_dirs = []
        for i, pt in enumerate(points):
            ux, uy = 0.0, -1.0
            if not closed and i == 0:
                dx = pt.x() - points[1].x()
                dy = pt.y() - points[1].y()
                d = math.hypot(dx, dy)
                if d > 1e-4:
                    ux, uy = dx / d, dy / d
            elif not closed and i == n - 1:
                dx = pt.x() - points[n - 2].x()
                dy = pt.y() - points[n - 2].y()
                d = math.hypot(dx, dy)
                if d > 1e-4:
                    ux, uy = dx / d, dy / d
            else:
                prev_pt = points[(i - 1) % n]
                next_pt = points[(i + 1) % n]
                v1x, v1y = prev_pt.x() - pt.x(), prev_pt.y() - pt.y()
                v2x, v2y = next_pt.x() - pt.x(), next_pt.y() - pt.y()
                d1, d2 = math.hypot(v1x, v1y), math.hypot(v2x, v2y)
                if d1 > 1e-4 and d2 > 1e-4:
                    v1x, v1y = v1x / d1, v1y / d1
                    v2x, v2y = v2x / d2, v2y / d2
                    bx, by = -(v1x + v2x), -(v1y + v2y)
                    bd = math.hypot(bx, by)
                    if bd > 1e-3:
                        ux, uy = bx / bd, by / bd
                    else:
                        # Đỉnh thẳng hàng -> lấy pháp tuyến hướng ra ngoài tâm
                        nx, ny = -v2y, v2x
                        if nx * (pt.x() - cx) + ny * (pt.y() - cy) < 0:
                            nx, ny = -nx, -ny
                        ux, uy = nx, ny
                else:
                    dx, dy = pt.x() - cx, pt.y() - cy
                    d = math.hypot(dx, dy)
                    if d > 1e-4:
                        ux, uy = dx / d, dy / d

            # Với đa giác kín bị lõm (góc lõm > 180°), kiểm tra nếu hướng thăm dò rơi vào trong hình thì lật ngược
            if poly_path is not None:
                probe_in = QPointF(pt.x() + ux * 7.0, pt.y() + uy * 7.0)
                if poly_path.contains(probe_in):
                    probe_flip = QPointF(pt.x() - ux * 7.0, pt.y() - uy * 7.0)
                    if not poly_path.contains(probe_flip):
                        ux, uy = -ux, -uy
                    else:
                        dx, dy = pt.x() - cx, pt.y() - cy
                        d = math.hypot(dx, dy)
                        if d > 1e-4:
                            ux, uy = dx / d, dy / d
            outward_dirs.append((ux, uy))

        compact = n > 10
        # Ưu tiên giữ nguyên nhãn của đỉnh đang hover/kéo và P1, P2 khi chống chồng lấp
        order = []
        if 0 <= highlight_index < n:
            order.append(highlight_index)
        for idx in range(n):
            if idx not in order:
                order.append(idx)

        placed_rects: list[QRectF] = []
        for idx in order:
            pt = points[idx]
            label = f"P{idx + 1}"
            ux, uy = outward_dirs[idx]
            _, hw, hh = self._measure_point_marker_pill(painter, label, compact=compact)
            px, py = -uy, ux  # tiếp tuyến vuông góc hướng ra ngoài

            candidates = [
                QPointF(pt.x() + ux * (POINT_MARKER_GAP + hw), pt.y() + uy * (POINT_MARKER_GAP + hh)),
                QPointF(pt.x() + ux * (POINT_MARKER_GAP + hw + 7.0), pt.y() + uy * (POINT_MARKER_GAP + hh + 7.0)),
                QPointF(pt.x() + ux * (POINT_MARKER_GAP + hw) + px * 11.0, pt.y() + uy * (POINT_MARKER_GAP + hh) + py * 11.0),
                QPointF(pt.x() + ux * (POINT_MARKER_GAP + hw) - px * 11.0, pt.y() + uy * (POINT_MARKER_GAP + hh) - py * 11.0),
            ]

            chosen = None
            for cand in candidates:
                rect = QRectF(cand.x() - hw - 1.0, cand.y() - hh - 1.0, (hw + 1.0) * 2.0, (hh + 1.0) * 2.0)
                if not any(rect.intersects(r) for r in placed_rects):
                    chosen = cand
                    break

            is_priority = (idx == highlight_index) or (idx in (0, 1)) or (n <= 6)
            if chosen is None:
                if is_priority:
                    chosen = candidates[0]
                else:
                    # Đỉnh quá dày -> vẫn chấm neo rõ điểm nhưng bỏ nhãn chồng chéo
                    if draw_dots:
                        from util.constants import COLOR_TEXT_WHITE, POINT_MARKER_DOT_RADIUS
                        painter.save()
                        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
                        painter.setBrush(QBrush(self.point_marker_color()))
                        painter.setPen(QPen(QColor(COLOR_TEXT_WHITE), 1.0))
                        painter.drawEllipse(pt, POINT_MARKER_DOT_RADIUS, POINT_MARKER_DOT_RADIUS)
                        painter.restore()
                    continue

            pill = self._draw_point_marker_pill(
                painter,
                pt,
                chosen,
                label,
                compact=compact,
                highlighted=(idx == highlight_index),
                draw_dot=draw_dots,
                draw_leader=True,
            )
            placed_rects.append(pill.adjusted(-1.0, -1.0, 1.0, 1.0))

    def point_adapter(self):
        """Adapter hình học cho P1/P2 theo ``point_geometry_kind``.

        Mặc định trả adapter **không trạng thái** theo kind (bbox/fromto).
        Widget biến đổi phức tạp (triangle) ghi đè để trả adapter gắn widget.
        """
        from util.point_geometry import get_geometry
        return get_geometry(self.point_geometry_kind)

    def apply_design_location_preview(self):
        """Xem trước vị trí ngay khi bấm OK (thiết kế), KHÔNG cần Play.

        Chỉ áp dụng khi Location (xterm/yterm, hoặc term 2 điểm mút) là biểu thức
        HỢP LỆ và giải ra số hữu hạn. Biểu thức không phân giải được (tham biến
        chưa chạy mô phỏng, tham chiếu lỗi...) -> BỎ QUA, giữ nguyên vị trí tĩnh.
        Điều này khớp yêu cầu: 'chỉ chạy khi biểu thức được công nhận đúng'.
        Dùng chung bộ quy đổi tọa độ với apply_simulation_step (coordsys, Delta,
        từng trục độc lập, tọa độ cực) để vị trí xem trước trùng lúc chạy.
        """
        if not (hasattr(self, "model") and self.model):
            return
        if self.effective_pos_source() == POS_SOURCE_POINTS:
            return
        coord_w = self._resolve_coord_widget()

        def _val(key, is_x):
            return self._finite_term_value(self.model.get(key), {}, is_x)

        # 1. Widget 2 điểm mút (Arrow/Vector/Spring/Bar...): term start/end
        if hasattr(self, "p_from") and hasattr(self, "p_to"):
            pts = self._endpoint_targets_scene(
                _val(ATTR_TERM_X_START, True), _val(ATTR_TERM_Y_START, False),
                _val(ATTR_TERM_X_END, True), _val(ATTR_TERM_Y_END, False),
                length=_val(ATTR_TERM_LENGTH, True), angle=_val(ATTR_TERM_ANGLE, False),
                polar=self._endpoint_polar_mode(), coord_w=coord_w)
            if pts is not None and hasattr(self, "set_endpoints"):
                self.set_endpoints(*pts)
            return

        # 2. Đa giác dùng công thức riêng từng đỉnh (Vertices)
        if (hasattr(self, "uses_vertex_formulas") and callable(self.uses_vertex_formulas)
                and self.uses_vertex_formulas()):
            if hasattr(self, "apply_design_vertex_formulas"):
                self.apply_design_vertex_formulas()
            return

        # 3. Widget khối: xterm/yterm (giá trị = điểm neo đã chọn, mặc định = tâm)
        nx = _val(ATTR_TERM_X, True)
        ny = _val(ATTR_TERM_Y, False)
        base_x, base_y = self.location_base_offset()
        target = self._location_target_scene(
            nx, ny, coord_w, base_x, base_y,
            is_delta=self.is_relative_position(),
        )
        if target is None:
            return
        self._apply_anchor_position(target[0], target[1],
                                    have_x=nx is not None, have_y=ny is not None)

    @classmethod
    def refresh_formula_dependents(cls, moved_widget: "Widget"):
        """Sống-cập nhật các widget KHỐI có xterm/yterm là công thức TRỰC TIẾP
        tham chiếu tới moved_widget, ngay khi moved_widget vừa bị kéo/di chuyển.

        LUU Y (Phase 60->61): duong dan production da chuyen sang
        `cascade_formula_updates` (no bao trum ca widget 2 diem mut); ham nay
        chi con duoc cac script do/audit trong `scratch/` goi truc tiep.

        Bo khuyet: sync_attached_endpoints (ArrowWidget) chi re-resolve widget 2
        diem mut (from/to); widget khoi dinh vi bang xterm/yterm (gia tri = TAM)
        khong duoc cap nhat luc keo -> phai mo Properties moi chay
        apply_design_location_preview. Ham nay bu dung do: goi truc tiep preview
        cho MỖI widget mà term cua no tro den moved_widget (khong phat tan).
        """
        import re
        scene = moved_widget.scene()
        if not scene:
            return
        # BFS de quy theo CHUOI BAC CAU (A->B->C): phep di chuyen/resize/xoay cua
        # nguon lan truyen den moi dependent truc tiep, roi den luot dependent cua
        # chung. `seen` (id) chan vong lap khi co chuoi/ty quy A<->B.
        seen = {id(moved_widget)}
        queue = [moved_widget]
        while queue:
            src = queue.pop(0)
            names = set()
            for nm in (getattr(src, "name", ""),
                       getattr(getattr(src, "model", None), "name", "")):
                nm = (nm or "").strip()
                if nm:
                    names.add(nm.lower())
            if not names:
                continue
            for item in scene.items():
                if item is src or not isinstance(item, Widget):
                    continue
                if id(item) in seen:
                    continue
                if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
                    continue
                if hasattr(item, "p_from") and hasattr(item, "p_to"):
                    continue  # widget 2 diem mut -> sync_attached_endpoints phu
                if not (hasattr(item, "model") and item.model):
                    continue
                xterm = item.model.get_string(ATTR_TERM_X, "") or ""
                yterm = item.model.get_string(ATTR_TERM_Y, "") or ""
                combined = f"{xterm} {yterm}"
                hit = False
                for n in names:
                    if re.search(rf"<\s*{re.escape(n)}\s*>|\b{re.escape(n)}\.", combined, re.IGNORECASE):
                        hit = True
                        break
                if hit:
                    seen.add(id(item))
                    item.apply_design_location_preview()
                    queue.append(item)  # de quy: dependent cua no cung phai bam theo

    @classmethod
    def cascade_formula_updates(cls, *moved_widgets: "Widget"):
        """Truyen bang CHUOI NEO qua CA widget khoi lan widget 2 diem mut.

        Vi sao can them ham nay: refresh_formula_dependents chi lan sang widget
        KHOI (no bo qua vat 2 diem mut - sync_attached_endpoints phu), con
        sync_attached_endpoints chi keo mut cua vat 2 diem muot theo duoc tro.
        Mot chuoi keo dai A -> spring B -> khoi C (hoac A -> vector B -> khoi C)
        vat C do VAY dung yen: B da deo theo A nhung khong ai tro lai refresh
        cho B -> neo cua C mat tuyet doi tren canvas (term van con, nen luc
        Play/mo Properties no nhay ve). Ham nay di BFS tren MOT index tham
        chieu (TEN -> vat co term DINH VI tro den ten do) va cap nhat RIET tung
        vat theo term cua chinh no, khong goi refresh/sync cho tung tang (quet
        scene lai N lan -> O(N^2); do 250 vat o benchmark mat ~1.5s/lan keo).
        `seen` (id) chan vong lap/ty quy A<->B va moi vat vao hang doi toi da
        mot lan nen BFS bao dong ket thuc.
        """
        import re
        from gui.widget.arrow_widget import ArrowWidget
        from util.constants import (
            ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
        )

        scene = None
        for src_widget in moved_widgets:
            if src_widget is None:
                continue
            sc = src_widget.scene()
            if sc is not None:
                scene = sc
                break
        if scene is None:
            return

        trackables = []
        for item in scene.items():
            if not isinstance(item, Widget):
                continue
            if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
                continue
            trackables.append(item)

        def _location_terms(widget):
            """Term DINH VI cua widget: khoi = xterm/yterm, 2 diem mut = 4 term."""
            model = getattr(widget, "model", None)
            if model is None:
                return ""
            parts = []
            for attr in (ATTR_TERM_X, ATTR_TERM_Y,
                         ATTR_START_X_TERM, ATTR_START_Y_TERM,
                         ATTR_END_X_TERM, ATTR_END_Y_TERM):
                try:
                    term = model.get_string(attr, "")
                except Exception:
                    term = ""
                if term and isinstance(term, str):
                    parts.append(term)
            if (hasattr(widget, "uses_vertex_formulas") and callable(widget.uses_vertex_formulas)
                    and widget.uses_vertex_formulas()):
                for p in getattr(widget, "point_names", ()) or ():
                    low = p.strip().lower()
                    for suffix in ("_term_x", "_term_y"):
                        try:
                            t = model.get_string(f"{low}{suffix}", "")
                        except Exception:
                            t = ""
                        if t and isinstance(t, str):
                            parts.append(t)
            return " ".join(parts)

        def _names_of(widget):
            out = set()
            for nm in (getattr(widget, "name", ""),
                       getattr(getattr(widget, "model", None), "name", "")):
                nm = (nm or "").strip().lower()
                if nm:
                    out.add(nm)
            return out

        def _referents(src_widget):
            """Vat co term DINH VI tro den src_widget (tra cuu index theo ten).
            Ten so sanh khong phan hoa/da khoang trang va nhan ca hai dang
            `<Ten>.neo` lan `Ten.neo` - dung nhu refresh_formula_dependents."""
            hits = []
            for n in _names_of(src_widget):
                for item in ref_index.get(n, ()):
                    if item is not src_widget and item not in hits:
                        hits.append(item)
            return hits

        from util.point_binding import has_target_reference, point_binding_targets

        def _apply_one(item):
            """Dinh vi LAI mot vat theo term hoac rang buoc P1/P2 cua CHINH no."""
            eff_src = (
                item.effective_pos_source()
                if hasattr(item, "effective_pos_source")
                else POS_SOURCE_LOCATION
            )
            if eff_src == POS_SOURCE_LOCATION:
                if hasattr(item, "p_from") and hasattr(item, "p_to"):
                    if isinstance(item, ArrowWidget):
                        if getattr(item, "_body_drag_suspend_pin", False):
                            return   # dang bi keo truc tiep -> phai di RIGID cung nhom
                        cur_from = item.mapToScene(item.p_from)
                        cur_to = item.mapToScene(item.p_to)
                        new_from = item._resolve_endpoint_scene("from") or cur_from
                        new_to = item._resolve_endpoint_scene("to") or cur_to
                        if new_from != cur_from or new_to != cur_to:
                            item.set_endpoints(new_from, new_to)
                else:
                    item.apply_design_location_preview()
                if hasattr(item, "value_range") and callable(item.value_range):
                    item.update()
                return

            # ChainVector / MultiVector lưu giá trị world -> vẽ lại theo hệ trục mới
            if hasattr(item, "is_point_only_widget") and item.is_point_only_widget():
                mdl = getattr(item, "model", None)
                if mdl is not None and (mdl.get(ATTR_COORDSYS) or mdl.get("coordSys")):
                    if hasattr(item, "update_from_model"):
                        item.update_from_model()
                return

            # Lan sang rang buoc diem P1/P2/P3 (Relative / Null point / <Obj>.prop) ngay luc keo-tha.
            if (getattr(item, "supports_point_binding", False)
                    and not getattr(item, "_body_drag_suspend_pin", False)):
                mdl = getattr(item, "model", None)
                pts = getattr(item, "point_names", ("P1", "P2"))
                if mdl is not None and has_target_reference(mdl, pts):
                    item._apply_point_binding_design()

        # Index TEN -> vat tro den ten do: dung MOT lan cho ca lan keo de BFS
        # chi O(so vat lien quan), khong O(N^2).
        lt_ref = re.compile(r"<\s*([^<>]+?)\s*>")
        dot_ref = re.compile(r"([A-Za-z_][\w]*)\s*\.")
        ref_index = {}
        for item in trackables:
            tokens = []
            combined = _location_terms(item)
            if combined:
                tokens.extend(t.strip().lower() for t in lt_ref.findall(combined))
                tokens.extend(t.strip().lower() for t in dot_ref.findall(combined))
            mdl = getattr(item, "model", None)
            if mdl is not None:
                cs_tok = str(mdl.get(ATTR_COORDSYS) or mdl.get("coordSys") or "").strip().lower()
                if cs_tok:
                    tokens.append(cs_tok)
            if getattr(item, "supports_point_binding", False) and mdl is not None:
                pts = getattr(item, "point_names", ("P1", "P2"))
                tokens.extend(point_binding_targets(mdl, pts))
            for token in tokens:
                if not token:
                    continue
                bucket = ref_index.setdefault(token, [])
                if item not in bucket:
                    bucket.append(item)

        from collections import deque
        queue = deque(dict.fromkeys(w for w in moved_widgets if w is not None))
        seen = {id(w) for w in queue}
        while queue:
            src = queue.popleft()
            for item in _referents(src):
                if id(item) in seen:
                    continue
                seen.add(id(item))
                _apply_one(item)
                queue.append(item)   # ke duoi cua no cung phai bam theo

    def preview_location_from_text(self, x_term: str, y_term: str,
                                   anchor_name: Optional[str] = None,
                                   base_x: float = 0.0, base_y: float = 0.0,
                                   coord_frame=None, is_delta: bool = False):
        """Xem trước SỐNG khi đang gõ trong OrtSheet (chưa bấm OK, chưa lưu model).

        Dời ngay trên Canvas bất kỳ trục nào mà văn bản ô nhập đang giải ra số
        HỮU HẠN (số tĩnh hoặc <đối_tượng>.<neo> hợp lệ). Trục chưa phân giải được
        (gõ dở, tham chiếu lỗi...) -> GIỮ nguyên vị trí hiện tại. Chỉ áp dụng cho
        widget khối (OrtSheet); widget 2 điểm mút dùng sheet riêng -> bỏ qua.

        base_x/base_y: gốc Delta (X0, Y0) trong hệ Scene - chỉ dùng khi widget
        bật chế độ tương đối, khác 0 và công thức ở trên là ĐỘ DỜI.
        """
        if not (hasattr(self, "model") and self.model):
            return
        if hasattr(self, "p_from") and hasattr(self, "p_to"):
            return  # OrtSheet chỉ dành cho widget khối

        nx = self._finite_term_value(x_term, {}, True, receiver_frame=coord_frame)
        ny = self._finite_term_value(y_term, {}, False, receiver_frame=coord_frame)
        cw = None if coord_frame is not None else self._resolve_coord_widget()
        target = self._location_target_scene(nx, ny, cw, base_x, base_y,
                                             coord_frame=coord_frame,
                                             is_delta=is_delta,
                                             anchor_name=anchor_name)
        if target is None:
            return
        # Live-preview: chi di chuyen item de NHIN, khong ghi model (giu gia tri cu).
        self._preview_no_model_write = True
        try:
            self._apply_anchor_position(target[0], target[1],
                                        have_x=nx is not None, have_y=ny is not None,
                                        anchor_name=anchor_name)
        finally:
            self._preview_no_model_write = False
        if self.scene():
            self.scene().update()

    def preview_size_from_text(self, w_term: str, h_term: str, coord_frame=None):
        """Xem trước SỐNG kích thước (Width/Height) trên Canvas mà không ghi model."""
        if not (hasattr(self, "model") and self.model):
            return
        if hasattr(self, "p_from") and hasattr(self, "p_to"):
            return
        frame = coord_frame if coord_frame is not None else self._coord_frame()
        nw = self._finite_term_value(w_term, {}, True, receiver_frame=frame)
        nh = self._finite_term_value(h_term, {}, False, receiver_frame=frame)
        cur_w = self._rect.width()
        cur_h = self._rect.height()
        if nw is not None and nw > 0.0:
            sw, _ = frame.size_to_scene(float(nw), 0.0)
            use_w = max(SHAPE_MIN_WIDTH, sw)
        else:
            use_w = cur_w
        if nh is not None and nh > 0.0:
            _, sh = frame.size_to_scene(0.0, float(nh))
            use_h = max(SHAPE_MIN_HEIGHT, sh)
        else:
            use_h = cur_h
        if abs(use_w - cur_w) < 1e-6 and abs(use_h - cur_h) < 1e-6:
            return
        self._preview_no_model_write = True
        try:
            self.setRect(QRectF(-use_w / 2.0, -use_h / 2.0, use_w, use_h), update_pivot=False)
        finally:
            self._preview_no_model_write = False
        if self.scene():
            self.scene().update()

    def preview_angle_from_text(self, angle_term: str, in_deg: bool = True):
        """Xem trước SỐNG góc xoay (Rotation) trên Canvas mà không ghi model."""
        if not (hasattr(self, "model") and self.model):
            return
        if not (getattr(self, "is_rotatable", False) or hasattr(self, "set_angle_rad")):
            return
        val = self._finite_term_value(angle_term, {}, True)
        if val is None:
            return
        rad = math.radians(val) if in_deg else val
        self._preview_no_model_write = True
        try:
            self.set_angle_rad(rad)
        finally:
            self._preview_no_model_write = False
        if self.scene():
            self.scene().update()

    def preview_shear_from_text(self, shear_term: str):
        """Xem trước SỐNG góc xiên (Shear) trên Canvas mà không ghi model."""
        if not (hasattr(self, "model") and self.model):
            return
        if not getattr(self, "supports_shear", False):
            return
        val = self._finite_term_value(shear_term, {}, True)
        if val is None:
            return
        self._preview_no_model_write = True
        try:
            self.set_shear_deg(val)
        finally:
            self._preview_no_model_write = False
        if self.scene():
            self.scene().update()

    def preview_points_visual(self, coords: dict):
        """Xem trước SỐNG vị trí hình học theo từ điển điểm {P1: (x, y), P2: ...} mà KHÔNG ghi model."""
        if not coords:
            return
        for xy in coords.values():
            if xy is None or not (math.isfinite(xy[0]) and math.isfinite(xy[1])):
                return
        from util.point_geometry import rect_from_points
        geom = self.point_adapter()
        prev_no_write = getattr(self, "_preview_no_model_write", False)
        prev_ign = getattr(self, "_ignore_position_change", False)
        self._preview_no_model_write = True
        self._ignore_position_change = True
        try:
            if geom.kind == "fromto" and hasattr(self, "set_endpoints"):
                p1, p2 = coords.get("P1"), coords.get("P2")
                if p1 is not None and p2 is not None:
                    self.set_endpoints(QPointF(p1[0], p1[1]), QPointF(p2[0], p2[1]), commit_model=False)
            elif geom.kind == "bbox":
                p1, p2 = coords.get("P1"), coords.get("P2")
                if p1 is not None and p2 is not None:
                    x, y, w, h = rect_from_points(p1, p2)
                    if w >= 1.0 and h >= 1.0:
                        self.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=False)
                        self.setPos(self.pos_from_model_xy(x, y))
            elif geom.kind == "single":
                pts = getattr(self, "point_names", ("P1",))
                p1 = coords.get(pts[0])
                if p1 is not None:
                    self.setPos(self.pos_from_model_xy(p1[0], p1[1]))
            elif geom.kind == "tri3" and hasattr(self, "_points"):
                pts = [coords.get(p) for p in ("P1", "P2", "P3")]
                if all(p is not None for p in pts):
                    self.prepareGeometryChange()
                    self._has_custom_points = True
                    self._points = [self.mapFromScene(QPointF(p[0], p[1])) for p in pts]
                    if hasattr(self, "_layout_handles"):
                        self._layout_handles()
                    self.update()
            elif geom.kind == "poly":
                from gui.widget.polygon_widget import poly_index_of
                ordered = sorted(
                    ((poly_index_of(k), v) for k, v in coords.items()
                     if poly_index_of(k) is not None and v is not None),
                    key=lambda kv: kv[0],
                )
                pts = [v for _, v in ordered]
                if pts:
                    if hasattr(self, "preview_polygon_scene_points"):
                        self.preview_polygon_scene_points(pts)
                    else:
                        self.prepareGeometryChange()
                        self._preview_points = [self.mapFromScene(QPointF(p[0], p[1])) for p in pts]
                        self.update()
        finally:
            self._preview_no_model_write = prev_no_write
            self._ignore_position_change = prev_ign
        if self.scene():
            self.scene().update()

    def preview_endpoint_point_from_text(self, which: str, x_term: str, y_term: str,
                                         coord_frame=None):
        """Xem trước SỐNG một điểm mút ('from' = đuôi/gốc, 'to' = ngọn/đích) của
        widget 2 điểm (Arrow/Vector/Spring/Bar) khi đang gõ ở Fusspunkt/EndpunktSheet.

        Dời điểm đó tới vị trí mà văn bản ô nhập đang giải ra (số tĩnh hoặc
        <đối_tượng>.<neo>), giữ nguyên điểm còn lại. Chỉ dời khi CẢ HAI trục của
        điểm đó phân giải ra số HỮU HẠN (tránh ngọn lệnh một trục). Bỏ qua với
        widget khối (không có p_from/p_to).
        """
        if not (hasattr(self, "model") and self.model):
            return
        if not (hasattr(self, "p_from") and hasattr(self, "p_to")):
            return  # preview_location_from_text phụ trách widget khối
        if not hasattr(self, "set_endpoints"):
            return

        frame = coord_frame if coord_frame is not None else self._coord_frame()
        ux = self._finite_term_value(x_term, {}, True, receiver_frame=frame)
        uy = self._finite_term_value(y_term, {}, False, receiver_frame=frame)
        if ux is None or uy is None:
            return
        # Quy đổi qua coordsys (nếu có) giống hệt lúc chạy mô phỏng.
        nx, ny = frame.to_scene(ux, uy)
        cur_p1 = self.scenePos() + self.p_from
        cur_p2 = self.scenePos() + self.p_to
        if which == "from":
            if getattr(self, "PREFIX", "") == "circle" or self.__class__.__name__ == "CircleWidget":
                # Với hình tròn: dời tâm P1 thì điểm vành P2 tịnh tiến theo để giữ nguyên bán kính R
                p1 = QPointF(nx, ny)
                p2 = QPointF(cur_p2.x() + (nx - cur_p1.x()), cur_p2.y() + (ny - cur_p1.y()))
            else:
                p1, p2 = QPointF(nx, ny), QPointF(cur_p2.x(), cur_p2.y())
        else:
            p1, p2 = QPointF(cur_p1.x(), cur_p1.y()), QPointF(nx, ny)
        # Live-preview: di chuyen item de NHIN nhung commit_model=False + chan
        # _preview_no_model_write -> model giu nguyen diem from/to CU (chua phien dich).
        self._preview_no_model_write = True
        try:
            self.set_endpoints(p1, p2, commit_model=False)
        finally:
            self._preview_no_model_write = False
        if self.scene():
            self.scene().update()

    def open_properties_dialog(self, initial_tab: Optional[str] = None,
                               focus_field: Optional[str] = None):
        """Mở hộp thoại thuộc tính chuyên biệt cho Widget.

        `focus_field`: "angle" | "shear" — đưa con trỏ vào đúng ô góc xoay /
        góc xiên trong tab Geometry (0.7.6: gộp Location + Angle).
        """
        from util.task_progress import wait_cursor
        parent_view = None
        if self.scene() and self.scene().views():
            parent_view = self.scene().views()[0]

        # 1. Ưu tiên mở qua DIALOG_CLASS chuyên biệt (cho các khối PMWidget thuộc Tab Model)
        dialog_cls = getattr(self, "DIALOG_CLASS", None)
        if dialog_cls:
            with wait_cursor():
                dlg = dialog_cls(self, parent=parent_view)
            if dlg.exec():
                scene = self.scene()
                doc = getattr(scene, "document", None) if scene is not None else None
                if doc is not None and hasattr(doc, "mark_dirty"):
                    doc.mark_dirty()
                win = parent_view.window() if parent_view is not None else None
                status_fn = getattr(win, "statusBar", None)
                if callable(status_fn):
                    status_fn().showMessage(
                        tr(
                            "ui.status_model_param_updated",
                            "Updated model parameter '{name}' — press Run (F9) to re-run the simulation.",
                        ).format(name=self.name),
                        6000,
                    )
            return

        # 2. Hoặc mở qua create_property_dialog() (PropertyDialog đa tab cho Animation Widgets)
        # Chụp model + vị trí TRƯỚC khi dựng hộp thoại: live preview (OrtSheet/Fusspunkt/
        # Endpunkt) có thể dời widget và ghi ngược vào model ngay lúc gõ/mở -> Cancel
        # phải khôi phục nguyên trạng (cả hình học trên Canvas lẫn dữ liệu model).
        _model_snapshot = dict(self.model.data) if (hasattr(self, "model") and self.model) else None
        _props_snapshot = (
            dict(self.model.properties)
            if (hasattr(self, "model") and self.model and isinstance(getattr(self.model, "properties", None), dict))
            else None
        )
        _pos_snapshot = QPointF(self.pos())
        _name_snapshot = getattr(self, "name", "")
        with wait_cursor():
            pd = self.create_property_dialog(parent=parent_view)
        if pd:
            if initial_tab and hasattr(pd, "select_tab_by_title"):
                pd.select_tab_by_title(initial_tab)
            if focus_field:
                for _sheet in getattr(pd, "sheets", []):
                    focus = getattr(_sheet, f"focus_{focus_field}", None)
                    if callable(focus) and focus():
                        break
            if pd.exec():
                self.update_from_model()
                if hasattr(self.model, "name") and self.model.name:
                    self.name = self.model.name
                self.apply_design_location_preview()
                Widget.cascade_formula_updates(self)
                # Day ChangePropertyCommand len CommandProcessor de Ctrl+Z / Ctrl+Y duoc sau khi sua Properties
                scene = self.scene()
                proc = getattr(scene, "command_processor", None) if scene is not None else None
                if proc is not None and _model_snapshot is not None and hasattr(self, "model") and self.model:
                    new_data = dict(self.model.data)
                    new_props = (
                        dict(self.model.properties)
                        if isinstance(getattr(self.model, "properties", None), dict)
                        else None
                    )
                    new_pos = QPointF(self.pos())
                    new_name = getattr(self, "name", "")
                    if (
                        new_data != _model_snapshot
                        or new_props != _props_snapshot
                        or new_pos != _pos_snapshot
                        or new_name != _name_snapshot
                    ):
                        from gui.command.property_cmd import ChangePropertyCommand
                        cmd = ChangePropertyCommand(
                            self,
                            _model_snapshot,
                            new_data,
                            old_props_dict=_props_snapshot,
                            new_props_dict=new_props,
                            old_pos=_pos_snapshot,
                            new_pos=new_pos,
                            old_name=_name_snapshot,
                            new_name=new_name,
                        )
                        proc.push(cmd)
                if scene:
                    scene.update()
            else:
                # Live preview có thể đã dời widget + ghi ngược model (set_endpoints /
                # itemChange) nhưng người dùng bấm Cancel -> khôi phục model + hình học.
                if _model_snapshot is not None and hasattr(self, "model") and self.model:
                    self.model.data.clear()
                    self.model.data.update(_model_snapshot)
                    if _props_snapshot is not None and isinstance(getattr(self.model, "properties", None), dict):
                        self.model.properties.clear()
                        self.model.properties.update(_props_snapshot)
                    for _nk in ("x", "y", "width", "height", "value"):
                        if _nk in _model_snapshot:
                            try:
                                setattr(self.model, _nk, float(_model_snapshot[_nk]))
                            except (ValueError, TypeError):
                                pass
                self.update_from_model()
                if _pos_snapshot is not None:
                    prev_ignore = getattr(self, "_ignore_position_change", False)
                    self._ignore_position_change = True
                    try:
                        self.setPos(_pos_snapshot)
                    finally:
                        self._ignore_position_change = prev_ignore
                if self.scene():
                    self.scene().update()
            return
        else:
            print(f"[Widget] Chưa có hộp thoại thuộc tính cho: {self.name}")

    def open_shear_dialog(self):
        """Mở hộp thoại thuộc tính tại tab Geometry, mở sẵn mục Advanced và
        đặt con trỏ vào ô góc xiên (0.7.6: tab Angle đã gộp vào Geometry)."""
        self.open_properties_dialog(
            initial_tab=tr("dialog.tab_geometry", TAB_GEOMETRY),
            focus_field="shear")


    def enter_rotate_mode(self):
        """Kích hoạt chế độ xoay đối tượng 360 độ qua RotateModifier (Ánh xạ từ RotateWidgetAction.java)."""
        if not self.scene():
            return
        if self._rotate_modifier is None:
            from gui.widget.rotate_modifier import RotateModifier
            self._rotate_modifier = RotateModifier(self)
            self.scene().addItem(self._rotate_modifier)
        else:
            self._rotate_modifier.refit_all()
        self.update_transform_origin()
        # Ẩn 8 điểm neo co giãn tạm thời trong khi đang xoay
        for h in self.handles:
            h.setVisible(False)
        self.update()

    def exit_rotate_mode(self):
        """Thoát chế độ xoay và hoàn trả lại các điểm neo ban đầu."""
        if self._rotate_modifier is not None:
            mod = self._rotate_modifier
            self._rotate_modifier = None
            sc = self.scene() or (mod.scene() if hasattr(mod, "scene") else None)
            if sc and mod in sc.items():
                sc.removeItem(mod)
        if self.isSelected() and self.is_resizable:
            for h in self.handles:
                h.setVisible(True)
        self.update()

    def update_transform_origin(self):
        """
        Tính toán và cố định transformOriginPoint theo tâm xoay ATTR_ROTATE_POINT.
        Có bù trừ pos để widget tuyệt đối không bị giật/nhảy vị trí trên Scene khi rotation != 0.
        """
        pivot_scene = self.get_rotate_point()
        local_pivot = self.mapFromScene(pivot_scene)
        old_origin = self.transformOriginPoint()

        if (local_pivot - old_origin).manhattanLength() < 1e-4:
            return

        if abs(self.rotation()) > 1e-4:
            ref_before = self.mapToScene(QPointF(0.0, 0.0))
            self.setTransformOriginPoint(local_pivot)
            ref_after = self.mapToScene(QPointF(0.0, 0.0))
            shift = ref_after - ref_before
            if shift.manhattanLength() > 1e-4:
                self._ignore_rotate_point_shift = True
                try:
                    self.setPos(self.pos() - shift)
                finally:
                    self._ignore_rotate_point_shift = False
        else:
            self.setTransformOriginPoint(local_pivot)

    def set_angle_rad(self, angle_rad: float):
        """Thiết lập góc quay theo Radian sử dụng cơ chế transform gốc của Qt."""
        angle_f = float(angle_rad)
        self.angle_rad = angle_f
        if hasattr(self, "model") and self.model and not getattr(self, "_preview_no_model_write", False):
            self.model.set_double(ATTR_ANGLE, angle_f)

        self.setRotation(math.degrees(angle_f))
        self.update()

    def set_shear_deg(self, shear_deg: float):
        """0.8.6: Kéo xiên (shear) hình theo phương ngang, đơn vị ĐỘ.

        Cơ chế: ma trận transform gốc của QGraphicsItem (QTransform.shear)
        nên KHÔNG xung đột với phép xoay — rotation() là tính chất riêng và
        Qt tự tổ hợp cả hai quanh transformOriginPoint.
        Góc quy về (-90, 90] rồi kẹp |beta| <= 80 để hệ số xiên tan() hữu hạn
        (tránh suy biến gần 90°): gõ 100 -> -80 (tan(100°) == tan(-80°)).
        Chỉ áp dụng cho widget có supports_shear=True (Rect/Oval/Text/Image...).
        """
        if not getattr(self, "supports_shear", False):
            return
        self.prepareGeometryChange()
        beta = wrap_shear_deg(shear_deg)   # (-90, 90] + kẹp ±80 (định nghĩa ở util)
        t = QTransform()
        t.shear(math.tan(math.radians(beta)), 0.0)
        self.setTransform(t)
        self._shear_deg = float(shear_deg)
        self.update()

    def get_rotate_point(self) -> QPointF:
        """Lấy tâm xoay theo tọa độ Scene (không gọi sceneBoundingRect để tránh đệ quy)."""
        if hasattr(self, "model") and self.model:
            pt = self.model.get_point(ATTR_ROTATE_POINT, None)
            if pt is not None:
                return QPointF(float(pt[0]), float(pt[1]))
        if hasattr(self, "rect"):
            return self.mapToScene(self.rect().center())
        return self.scenePos()

    def get_angle(self) -> float:
        """Lấy góc quay hiện tại theo Radian."""
        if hasattr(self, "model") and self.model:
            return float(self.model.get_double(ATTR_ANGLE, 0.0))
        return 0.0

    def update_rotation(self):
        """Cập nhật hiển thị khi góc quay hoặc tâm quay thay đổi."""
        self.update_transform_origin()
        self.set_angle_rad(self.get_angle())

    def get_context_menu(self) -> QMenu:
        """Tạo menu ngữ cảnh phân cấp hoàn chỉnh cho Widget (Ánh xạ getContextMenu() từ Java gốc)."""
        menu = QMenu()

        # 1. Properties... (Ánh xạ appendPropertyMenuEntry() từ Widget.java)
        if hasattr(self, "open_properties_dialog"):
            act_props = menu.addAction(tr("menu.properties", MENU_PROPERTIES))
            act_props.triggered.connect(lambda: self.open_properties_dialog())
            if self._is_design_mode_active() and not getattr(self, "IS_PM_WIDGET", False):
                act_events = menu.addAction(tr("menu.events", "Events..."))
                act_events.triggered.connect(self.open_event_board_for_self)
            menu.addSeparator()

        # 2. Nhãn 4 phía (Labels...) nếu Widget hỗ trợ nhãn biên (Ánh xạ LabeledWidget.java)
        if getattr(self, "has_labels", False):
            self._append_label_submenu(menu)
            menu.addSeparator()

        # 2b. Liên kết tới component khác bằng mũi tên Effect Arrow
        #     (chuột phải > Link to component > <Tên đối tượng>).
        if self._is_design_mode_active() and self._append_link_submenu(menu):
            menu.addSeparator()

        # 3. Menu con Copy&Paste (Ánh xạ Submenu 'Copy&Paste' từ Widget.java)
        sub_cp = menu.addMenu(tr("menu.copy_paste", MENU_COPY_PASTE))
        act_copy = sub_cp.addAction(f"{tr('action.copy', ACTION_COPY)}\t{SHORTCUT_COPY}")
        act_copy.triggered.connect(self.copy_self)

        act_cut = sub_cp.addAction(f"{tr('action.cut', ACTION_CUT)}\t{SHORTCUT_CUT}")
        act_cut.triggered.connect(self.cut_self)

        act_dup = sub_cp.addAction(f"{tr('action.duplicate', ACTION_DUPLICATE)}\t{SHORTCUT_DUPLICATE}")
        act_dup.triggered.connect(self.duplicate_self)

        act_del = sub_cp.addAction(f"{tr('action.delete', ACTION_DELETE)}\t{SHORTCUT_DELETE}")
        act_del.triggered.connect(self.delete_self)

        # 3b. Nút Delete trực tiếp ở cấp ngoài menu ngữ cảnh để người dùng xóa nhanh bằng 1 click
        act_root_del = menu.addAction(get_icon(Icons.TRASH), f"{tr('action.delete', ACTION_DELETE)}\t{SHORTCUT_DELETE}")
        act_root_del.triggered.connect(self.delete_self)
        menu.addSeparator()

        # 4. Menu con Z-Order (Anh xa Submenu 'Z-Order' tu Widget.java).
        # Bo sung theo PAKMA 2002: nang/ha tung bac ngoai len-dinh/xuong-day.
        sub_z = menu.addMenu(tr("menu.z_order", MENU_Z_ORDER))
        act_front = sub_z.addAction(tr("action.bring_to_front", ACTION_BRING_TO_FRONT))
        act_front.triggered.connect(self.move_to_front)

        act_forward = sub_z.addAction(tr("action.bring_forward", ACTION_BRING_FORWARD))
        act_forward.triggered.connect(self.move_forward)

        sub_z.addSeparator()

        act_backward = sub_z.addAction(tr("action.send_backward", ACTION_SEND_BACKWARD))
        act_backward.triggered.connect(self.move_back)

        act_back = sub_z.addAction(tr("action.send_to_back", ACTION_SEND_TO_BACK))
        act_back.triggered.connect(self.move_to_back)

        # 5. Checkbox 'Stamp it' (Ánh xạ AnimWidgetBase.java)
        if self.supports_stamping():
            menu.addSeparator()
            act_stamp = menu.addAction(tr("menu.stamp_it", MENU_STAMP_IT))
            act_stamp.setCheckable(True)
            act_stamp.setChecked(bool(self.model.get(ATTR_STAMP, False)))
            act_stamp.toggled.connect(self.set_stamp)

        # 6. Xoay (Rotate) cho các đối tượng TransformWidgetBase (is_rotatable)
        if getattr(self, "is_rotatable", False):
            menu.addSeparator()
            if getattr(self, "_rotate_modifier", None) is not None:
                act_rot = menu.addAction(tr("menu.exit_rotate", MENU_EXIT_ROTATE))
                act_rot.triggered.connect(self.exit_rotate_mode)
            else:
                act_rot = menu.addAction(tr("menu.rotate", MENU_ROTATE))
                act_rot.triggered.connect(self.enter_rotate_mode)

        # 7. Kéo xiên (Shear) cho các đối tượng BorderWidget (Rect, Oval, Image, Text, Plotter3D, Graph)
        if getattr(self, "supports_shear", False):
            act_shear = menu.addAction(tr("menu.shear", MENU_SHEAR))
            act_shear.triggered.connect(self.open_shear_dialog)

        # 8. Inspector doi tuong (anh xa InspectorAction.java - dat len menu de de tiep can)
        menu.addSeparator()
        act_inspector = menu.addAction(tr("menu.inspector", MENU_INSPECTOR))
        act_inspector.triggered.connect(self.open_inspector)

        # 9. Tai lieu huong dan (chuyen thang toi document cua component)
        act_doc = menu.addAction(get_icon(Icons.HELP), tr("menu.widget_document", "Document..."))
        act_doc.triggered.connect(self.open_component_help)

        return menu

    def open_component_help(self):
        """Mo cua so tai lieu huong dan cho linh kien nay."""
        from gui.dlg.help_viewer import DocumentViewerDialog
        DocumentViewerDialog.open_widget_doc(self)

    def open_inspector(self):
        """Mo cua so inspector cho toan bo canvas (anh xa InspectorAction.java)."""
        from gui.action.inspector_action import InspectorAction
        scene = self.scene()
        if scene is None:
            return
        action = InspectorAction(panel_provider=lambda: scene)
        action.execute()
        action.deleteLater()

    def contextMenuEvent(self, event):
        """Menu ngữ cảnh khi nhấp chuột phải vào Widget (Ánh xạ getContextMenu() từ Java).

        Menu này gồm các thao tác THIẾT KẾ (xoay/xóa/lớp/liên kết...) nên chỉ hiện
        ở chế độ Design; khi mô phỏng chạy (design_mode=False) thì bỏ qua.
        """
        if not self._is_design_mode_active():
            event.ignore()
            return
        menu = self.get_context_menu()
        if menu and not menu.isEmpty():
            menu.exec(event.screenPos())
        event.accept()

    def supports_stamping(self) -> bool:
        """Kiểm tra đối tượng có hỗ trợ đóng dấu vệt hoạt cảnh hay không (AnimWidgetBase)."""
        if getattr(self, "IS_PM_WIDGET", False):
            return False
        # Không áp dụng cho các phần tử kết nối dây/chốt
        from gui.widget.pylon_widget import PylonWidget
        from gui.widget.connection_widget import ConnectionWidget
        if isinstance(self, (PylonWidget, ConnectionWidget)):
            return False
        return True

    def set_stamp(self, stamp: bool):
        """Bật/tắt thuộc tính đóng dấu chuyển động (ATTR_STAMP)."""
        if self.model:
            self.model.put(ATTR_STAMP, bool(stamp))

    def copy_self(self):
        """Sao chép đối tượng vào Clipboard nội bộ."""
        from gui.action.clipboard_manager import ClipboardManager
        ClipboardManager.get_instance().copy_widgets([self])

    def cut_self(self):
        """Cắt đối tượng vào Clipboard nội bộ và xóa khỏi Canvas."""
        self.copy_self()
        self.delete_self()

    def duplicate_self(self):
        """Nhân bản đối tượng lệch +10px (Ánh xạ DuplicateAction.java)."""
        panel = self.scene()
        if panel:
            from gui.action.clipboard_manager import ClipboardManager
            ClipboardManager.get_instance().duplicate_widgets(panel, [self])

    def delete_self(self):
        """Xóa đối tượng khỏi Canvas qua DeleteWidgetCommand."""
        self.exit_rotate_mode()
        panel = self.scene()
        if panel:
            from gui.command.delete_widget_cmd import DeleteWidgetCommand
            cmd = DeleteWidgetCommand(panel, [self])
            processor = getattr(panel, "command_processor", None)
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)

    def move_to_front(self):
        """Đưa đối tượng lên lớp trên cùng (Ánh xạ moveToFront() / ZOrderAction.java)."""
        panel = self.scene()
        if panel:
            from gui.command.zorder_cmd import ZOrderCommand
            from util.constants import ACTION_BRING_TO_FRONT
            cmd = ZOrderCommand(panel, [self], ACTION_BRING_TO_FRONT)
            processor = getattr(panel, "command_processor", None)
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)

    def move_to_back(self):
        """Đưa đối tượng xuống lớp dưới cùng (Ánh xạ moveToBack() / ZOrderAction.java)."""
        panel = self.scene()
        if panel:
            from gui.command.zorder_cmd import ZOrderCommand
            from util.constants import ACTION_SEND_TO_BACK
            cmd = ZOrderCommand(panel, [self], ACTION_SEND_TO_BACK)
            processor = getattr(panel, "command_processor", None)
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)

    def move_forward(self):
        """Nâng đối tượng lên một bậc lớp hiển thị (+1).

        Bổ sung theo PAKMA 2002 (bEbenenGruppeHoch): không nhảy lên đỉnh mà
        chỉ đẩy một bậc, để xếp chen chính xác giữa các hình chồng lấp nhau.
        """
        panel = self.scene()
        if panel:
            from gui.command.zorder_cmd import ZOrderCommand
            from util.constants import ACTION_BRING_FORWARD
            cmd = ZOrderCommand(panel, [self], ACTION_BRING_FORWARD)
            processor = getattr(panel, "command_processor", None)
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)

    def move_back(self):
        """Hạ đối tượng xuống một bậc lớp hiển thị (-1).

        Đối với move_forward, ánh xạ bEbenenGruppeRunter của PAKMA 2002.
        """
        panel = self.scene()
        if panel:
            from gui.command.zorder_cmd import ZOrderCommand
            from util.constants import ACTION_SEND_BACKWARD
            cmd = ZOrderCommand(panel, [self], ACTION_SEND_BACKWARD)
            processor = getattr(panel, "command_processor", None)
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)

    def _append_link_submenu(self, menu: QMenu) -> bool:
        """Menu con "Link to component" liệt kê các component khác trên Canvas.

        Chọn một đối tượng -> tạo ConnectionWidget (mũi tên Effect Arrow) từ
        widget này tới đối tượng đó; các cặp đã có dây nối được bỏ khỏi menu.
        Trả về True nếu menu con có ít nhất một mục.
        """
        scene = self.scene()
        if scene is None:
            return False
        from gui.widget.connection_widget import ConnectionWidget
        from gui.widget.pylon_widget import PylonWidget

        targets = []
        for item in scene.items():
            if not isinstance(item, Widget) or item is self:
                continue
            if isinstance(item, (ConnectionWidget, PylonWidget)):
                continue
            if not item.isVisible() or self._is_linked_to(item):
                continue
            targets.append(item)
        if not targets:
            return False

        targets.sort(key=lambda w: str(getattr(w, "name", "") or ""))
        sub = menu.addMenu(tr("menu.link_component", "Link to component"))
        for target in targets:
            name = str(getattr(target, "name", "") or target.__class__.__name__)
            act = sub.addAction(tr("menu.link_to", "Link to {name}", name=name))
            act.triggered.connect(lambda checked=False, t=target: self.link_to(t))
        return True

    def _is_linked_to(self, other) -> bool:
        """Đã có ConnectionWidget nối widget này với `other` (một trong 2 chiều)?"""
        for arrow in list(getattr(self, "connected_arrows", []) or []):
            try:
                src, dst = getattr(arrow, "source", None), getattr(arrow, "dest", None)
            except RuntimeError:
                # Đối tượng C++ đã bị huỷ (đã xoá khỏi scene) -> bỏ qua.
                continue
            if (src is self and dst is other) or (src is other and dst is self):
                return True
        return False

    def link_to(self, target) -> bool:
        """Tạo liên kết (mũi tên nối) từ widget này tới `target` (có Undo)."""
        scene = self.scene()
        if scene is None or target is None or target is self:
            return False
        if self._is_linked_to(target):
            return False
        from gui.command.create_connection_cmd import CreateConnectionCommand
        cmd = CreateConnectionCommand(scene, self, target)
        processor = getattr(scene, "command_processor", None)
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)
        return True

    def open_event_board_for_self(self):
        """Mở cửa sổ Event Board lọc sẵn theo tên đối tượng này."""
        scene = self.scene()
        views = scene.views() if scene is not None else []
        for view in views:
            p = view
            while p is not None:
                if hasattr(p, "open_event_board") and callable(p.open_event_board):
                    p.open_event_board(owner_filter=getattr(self, "name", "") or "")
                    return
                p = p.parent() if callable(getattr(p, "parent", None)) else None

    def _append_label_submenu(self, menu: QMenu):
        """Thêm menu con Labels... để chỉnh sửa nhãn 4 phía (Ánh xạ LabeledWidget.java)."""
        sub_labels = menu.addMenu(tr("menu.labels", ACTION_LABELS))
        act_top = sub_labels.addAction(tr("menu.top_label", "Top label..."))
        act_top.triggered.connect(lambda: self._edit_label_dialog(ATTR_TOP_LABEL, tr("menu.top_label_title", "Top label")))

        act_bot = sub_labels.addAction(tr("menu.bottom_label", "Bottom label..."))
        act_bot.triggered.connect(lambda: self._edit_label_dialog(ATTR_BOTTOM_LABEL, tr("menu.bottom_label_title", "Bottom label")))

        act_left = sub_labels.addAction(tr("menu.left_label", "Left label..."))
        act_left.triggered.connect(lambda: self._edit_label_dialog(ATTR_LEFT_LABEL, tr("menu.left_label_title", "Left label")))

        act_right = sub_labels.addAction(tr("menu.right_label", "Right label..."))
        act_right.triggered.connect(lambda: self._edit_label_dialog(ATTR_RIGHT_LABEL, tr("menu.right_label_title", "Right label")))

    def _edit_label_dialog(self, attr_name: str, label_title: str):
        """Hộp thoại chỉnh sửa nhãn văn bản (Ánh xạ EditWidgetLabelAction.java)."""
        from PyQt6.QtWidgets import QInputDialog
        cur_val = str(self.model.get(attr_name, "") or "")
        parent_view = self.scene().views()[0] if (self.scene() and self.scene().views()) else None
        text, ok = QInputDialog.getText(parent_view, tr("menu.edit_label_title", "Edit {t}", t=label_title), tr("menu.edit_label_prompt", "Please enter a label text:"), text=cur_val)
        if ok:
            self.prepareGeometryChange()
            self.model.put(attr_name, text)
            self.update()


    def set_design_mode(self, design: bool):
        """Thiết lập chế độ thiết kế / tương tác (Ánh xạ 1:1 từ setDesignMode trong Widget.java)."""
        self.is_design_mode = bool(design)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, design)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, design)
        if not design:
            self.setSelected(False)
            self._update_handles_visibility()
        # JPAKMA parity (Widget.java line 152-157): Widget DesignTool tu dong
        # an/ hien theo design mode. User chi thay no khi soan thao, bam Play
        # thi Bien mat (dung cho CoordinateWidget + PinWidget).
        if self.IS_DESIGN_TOOL:
            self.setVisible(bool(design))
