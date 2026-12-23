"""
Ánh xạ từ WidgetPanel.java & ConnectionRubberbandStrategy.java.
Panel sân khấu đồ họa trung tâm của PyPAKMA (Canvas QGraphicsScene).
Quản lý lưới tọa độ thông minh vô cực, sinh tên đối tượng, xử lý sự kiện đặt Widget và liên kết ConnectionWidget.
Hỗ trợ tạo cả PM Widgets (Tab Model) và Shapes / Gauges (Tab Animation).
Hỗ trợ kéo thả dây chun đàn hồi trực quan (ConnectionRubberBandWidget) theo chuẩn 1:1 Java gốc.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QApplication, QGraphicsScene, QMenu
from PyQt6.QtCore import Qt, QEvent, QObject, QRectF, QPointF, QLineF, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen

from util.constants import (
    Icons, MODEL_CANVAS_WIDTH, MODEL_CANVAS_HEIGHT,
    DEFAULT_GRID_SIZE, CANVAS_MAJOR_GRID_MULTIPLE, CANVAS_MIN_SCREEN_GRID,
    CANVAS_BG_COLOR, CANVAS_GRID_COLOR,
    CANVAS_MAJOR_GRID_COLOR,
    CANVAS_VIRTUAL_WIDTH, CANVAS_VIRTUAL_HEIGHT
)
from util.i18n import tr
from util.resource_manager import get_icon
from gui.widget.widget import Widget
from gui.widget.pm_widgets import PM_WIDGET_MAP
from gui.widget.connection import ConnectionWidget, ConnectionRubberBandWidget, PylonWidget
from gui.widget.shapes import (
    RectWidget, OvalWidget, SpringWidget, ArrowWidget,
    VectorWidget, BarWidget, TextWidget, ButtonWidget, ScrollbarWidget,
    ChoiceWidget, OptionWidget, TouchpadWidget, EditWidget,
    LabeledWidget, PolygonWidget, ChainVectorWidget, MultiVectorWidget,
    TextAreaWidget, PinWidget, CoordinateWidget, MouseMeasureWidget,
    ImageWidget, MultiImageWidget, TextViewWidget,
    LineWidget, TriangleWidget, CircleWidget, ClockWidget, ResistorChainWidget, ScaleWidget
)
from gui.widget.gauges import (
    AnalogGaugeWidget, DigitGaugeWidget, ThermometerWidget, LinearGaugeWidget
)
from gui.widget.graphwidget import GraphWidget
from gui.widget.plotter3d import Plotter3DWidget
from gui.widget.video_widget import VideoWidget
from gui.command.command_processor import CommandProcessor
from gui.control.canvas_mouse_control import CanvasMouseControl

# Bản đồ liên kết đầy đủ toàn bộ các công cụ tạo Widget trên Tab Animation (Xóa bỏ 100% Fallback)
ANIMATION_WIDGET_MAP = {
    # --- Nhóm 1: Input Controls ---
    Icons.INPUT_BUTTON: ButtonWidget,
    Icons.INPUT_SCROLLBAR: ScrollbarWidget,
    Icons.INPUT_CHOICE: ChoiceWidget,
    Icons.INPUT_OPTION: OptionWidget,
    Icons.INPUT_TOUCHPAD: TouchpadWidget,
    Icons.INPUT_EDITFIELD: EditWidget,

    # --- Nhóm 2: Shapes & Drawing ---
    Icons.SHAPE_RECT: RectWidget,
    Icons.SHAPE_OVAL: OvalWidget,
    Icons.SHAPE_CIRCLE: CircleWidget,
    Icons.SHAPE_LABEL_RECT: LabeledWidget,
    Icons.SHAPE_BAR: BarWidget,
    Icons.SHAPE_SPRING: SpringWidget,
    Icons.SHAPE_ARROW: ArrowWidget,          # Mũi tên khối bản to (fatarrow.gif)
    Icons.SHAPE_VECTOR: VectorWidget,        # Vector lực/vận tốc thanh mảnh (simplearrow.gif)
    Icons.SHAPE_CHAIN_VECTOR: ChainVectorWidget,
    Icons.SHAPE_MULTI_VECTOR: MultiVectorWidget,
    Icons.SHAPE_POLYGON: PolygonWidget,
    Icons.SHAPE_TEXT: TextWidget,
    Icons.SHAPE_TEXTAREA: TextAreaWidget,
    Icons.SHAPE_TEXTVIEW: TextViewWidget,
    # --- Nhóm 2b: Linh kien bo sung cho du bo PAKMA Borland Delphi 5.0 ---
    Icons.SHAPE_LINE: LineWidget,                     # zLinie
    Icons.SHAPE_TRIANGLE: TriangleWidget,             # zDreieck
    Icons.SHAPE_RESISTOR_CHAIN: ResistorChainWidget,  # zWiderstandskette

    # --- Nhóm 3: Gauges & Measurement ---
    Icons.GAUGE_PIN: PinWidget,
    Icons.GAUGE_GRAPH: GraphWidget,
    Icons.GAUGE_ANALOG: AnalogGaugeWidget,
    Icons.GAUGE_LINEAR: LinearGaugeWidget,
    Icons.GAUGE_DIGITAL: DigitGaugeWidget,
    Icons.GAUGE_THERMOMETER: ThermometerWidget,
    Icons.GAUGE_CLOCK: ClockWidget,            # zUhr
    Icons.GAUGE_SCALE: ScaleWidget,            # zSkala
    Icons.GAUGE_MOUSE: MouseMeasureWidget,
    Icons.GAUGE_COORDINATE: CoordinateWidget,
    Icons.GAUGE_PLOTTER3D: Plotter3DWidget,
    Icons.GAUGE_IMAGE_MATRIX: MultiImageWidget,
    Icons.VIDEO: VideoWidget,          # Mo rong PyPAKMA: phat video that (MP4/AVI)
}

# Tên hiển thị (menu chuột phải "Add Component > <nhóm> > ...") cho từng công cụ Animation.
# Khoá = icon id (cùng khoá ANIMATION_WIDGET_MAP); giá trị = (i18n key, mặc định).
ANIMATION_WIDGET_LABELS = {
    Icons.INPUT_BUTTON: ("ui.tool_button", "Button"),
    Icons.INPUT_SCROLLBAR: ("ui.tool_scrollbar", "Scrollbar"),
    Icons.INPUT_CHOICE: ("ui.tool_choice", "Radiobuttons"),
    Icons.INPUT_OPTION: ("ui.tool_option", "Checkboxes"),
    Icons.INPUT_TOUCHPAD: ("ui.tool_touchpad", "2D Input"),
    Icons.INPUT_EDITFIELD: ("ui.tool_edit", "Input field"),

    Icons.SHAPE_RECT: ("ui.tool_rect", "Rectangle"),
    Icons.SHAPE_OVAL: ("ui.tool_oval", "Oval"),
    Icons.SHAPE_CIRCLE: ("ui.tool_circle", "Circle"),
    Icons.SHAPE_LABEL_RECT: ("ui.tool_labelrect", "Rectangle with labels"),
    Icons.SHAPE_BAR: ("ui.tool_bar", "Bar"),
    Icons.SHAPE_SPRING: ("ui.tool_spring", "Spring"),
    Icons.SHAPE_ARROW: ("ui.tool_arrow", "Arrow"),
    Icons.SHAPE_VECTOR: ("ui.tool_vector", "Vector"),
    Icons.SHAPE_CHAIN_VECTOR: ("ui.tool_chainvector", "Chain vector"),
    Icons.SHAPE_MULTI_VECTOR: ("ui.tool_multivector", "Multi vector"),
    Icons.SHAPE_POLYGON: ("ui.tool_polygon", "Polygon"),
    Icons.SHAPE_TEXT: ("ui.tool_text", "Text"),
    Icons.SHAPE_TEXTAREA: ("ui.tool_textarea", "Formatted text"),
    Icons.SHAPE_TEXTVIEW: ("ui.tool_textview", "Text view"),
    Icons.SHAPE_LINE: ("ui.tool_line", "Line"),
    Icons.SHAPE_TRIANGLE: ("ui.tool_triangle", "Triangle"),
    Icons.SHAPE_RESISTOR_CHAIN: ("ui.tool_resistorchain", "Resistor chain"),

    Icons.GAUGE_PIN: ("ui.tool_pin", "Pin widget"),
    Icons.GAUGE_GRAPH: ("ui.tool_graph", "Graph"),
    Icons.GAUGE_ANALOG: ("ui.tool_analog", "Analog gauge"),
    Icons.GAUGE_LINEAR: ("ui.tool_linear", "Linear gauge"),
    Icons.GAUGE_DIGITAL: ("ui.tool_digit", "Digital gauge"),
    Icons.GAUGE_THERMOMETER: ("ui.tool_thermometer", "Thermometer"),
    Icons.GAUGE_CLOCK: ("ui.tool_clock", "Clock"),
    Icons.GAUGE_SCALE: ("ui.tool_scale", "Scale"),
    Icons.GAUGE_MOUSE: ("ui.tool_mouse", "Mouse measurement"),
    Icons.GAUGE_COORDINATE: ("ui.tool_coord", "Coordinates"),
    Icons.GAUGE_PLOTTER3D: ("ui.tool_plotter3d", "3D Graph"),
    Icons.GAUGE_IMAGE_MATRIX: ("ui.tool_image", "Image matrix"),
    Icons.VIDEO: ("ui.tool_video", "Video"),
}

# Nhóm công cụ Animation — NGUỒN DUY NHẤT cho cả palette (sidebar) lẫn menu
# chuột phải "Add Component", nhờ đó hai nơi không bao giờ lệch nhau.
# Mỗi phần tử: (khoá i18n tiêu đề, tiêu đề mặc định, thu gọn sẵn?, [icon id...]).
ANIMATION_WIDGET_GROUPS = [
    ("ui.group_input", "Input controls", False, [
        Icons.INPUT_BUTTON,
        Icons.INPUT_CHOICE,
        Icons.INPUT_OPTION,
        Icons.INPUT_SCROLLBAR,
        Icons.INPUT_TOUCHPAD,
        Icons.INPUT_EDITFIELD,
    ]),
    ("ui.group_shapes", "Shapes & drawing", False, [
        Icons.SHAPE_RECT,
        Icons.SHAPE_OVAL,
        Icons.SHAPE_CIRCLE,
        # Icons.SHAPE_LABEL_RECT đã gộp 4 nhãn biên vào RectWidget (vẫn giữ trong
        # ANIMATION_WIDGET_MAP & JAVA_CLASS_TO_WIDGET để nạp file .pap cũ).
        Icons.SHAPE_BAR,
        Icons.SHAPE_SPRING,
        Icons.SHAPE_ARROW,
        Icons.SHAPE_VECTOR,
        Icons.SHAPE_CHAIN_VECTOR,
        Icons.SHAPE_MULTI_VECTOR,
        Icons.SHAPE_POLYGON,
        Icons.SHAPE_TEXT,
        Icons.SHAPE_TEXTAREA,
        Icons.SHAPE_LINE,
        Icons.SHAPE_TRIANGLE,
        Icons.SHAPE_RESISTOR_CHAIN,
    ]),
    ("ui.group_gauges", "Gauges & measurement", True, [
        Icons.GAUGE_PIN,
        Icons.GAUGE_GRAPH,
        Icons.GAUGE_ANALOG,
        Icons.GAUGE_LINEAR,
        Icons.GAUGE_DIGITAL,
        Icons.GAUGE_THERMOMETER,
        Icons.GAUGE_CLOCK,
        Icons.GAUGE_SCALE,
        Icons.GAUGE_MOUSE,
        Icons.GAUGE_COORDINATE,
        Icons.GAUGE_PLOTTER3D,
        Icons.GAUGE_IMAGE_MATRIX,
        Icons.VIDEO,
    ]),
]

# Ten hien thi + nhom khoi PM — NGUON DUY NHAT cho palette Tab Model lan menu
# chuot phai them khoi (dung nhu cach ANIMATION_WIDGET_GROUPS dung cho tab
# Animation), nen hai noi khong bao gio lech nhau.
# Mui ten Effect Arrow KHONG o day: no la cong cu keo noi hai khoi, khong the
# sinh ra bang mot cai chut nhu cac khoi.
PM_WIDGET_LABELS = {
    Icons.PM_CONSTANT: ("ui.tool_pm_constant", "Constant Widget"),
    Icons.PM_FUNCTION: ("ui.tool_pm_function", "Function Widget"),
    Icons.PM_ACCUMULATE: ("ui.tool_pm_cumulate", "Cumulate Widget"),
    Icons.PM_VARIATION: ("ui.tool_pm_variation", "Variation Widget"),
    Icons.PM_MEASURE: ("ui.tool_pm_measure", "Measure Widget"),
    Icons.PM_ADOPT: ("ui.tool_pm_adopt", "Adopt Widget"),
    Icons.PM_STEER: ("ui.tool_pm_steer", "Steer Widget"),
    Icons.PM_TRIGGER: ("ui.tool_pm_trigger", "Trigger Widget"),
}

PM_WIDGET_GROUPS = [
    ("ui.group_pm", "Model widgets", False, [
        Icons.PM_CONSTANT,
        Icons.PM_FUNCTION,
        Icons.PM_ACCUMULATE,
        Icons.PM_VARIATION,
        Icons.PM_MEASURE,
        Icons.PM_ADOPT,
        Icons.PM_STEER,
        Icons.PM_TRIGGER,
    ]),
]


class _PickEscapeFilter(QObject):
    """Bắt phím Esc / Enter / Mũi tên ở mức ứng dụng khi đang pick trên canvas (kể cả khi mất focus khỏi view)."""

    def __init__(self, panel):
        super().__init__(panel)
        self._panel = panel

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.KeyPress:
            if getattr(self._panel, "_pick_request", None) is None:
                return False
            key = event.key()
            if key == Qt.Key.Key_Escape:
                self._panel.cancel_canvas_pick(notify=True)
                return True
            if getattr(self._panel, "_pick_confirm_state", None) is not None:
                if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                    self._panel.confirm_canvas_pick()
                    return True
                step = 10.0 if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) else 1.0
                if key == Qt.Key.Key_Left:
                    self._panel._nudge_pick_confirm(-step, 0.0)
                    return True
                if key == Qt.Key.Key_Right:
                    self._panel._nudge_pick_confirm(step, 0.0)
                    return True
                if key == Qt.Key.Key_Up:
                    self._panel._nudge_pick_confirm(0.0, -step)
                    return True
                if key == Qt.Key.Key_Down:
                    self._panel._nudge_pick_confirm(0.0, step)
                    return True
        return False


class WidgetPanel(QGraphicsScene):
    """
    Panel đồ họa trung tâm của PyPAKMA (Ánh xạ từ WidgetPanel.java).
    Hỗ trợ:
      - Lưới tọa độ thông minh tự sinh vô cực, tự thích ứng theo độ zoom (LOD).
      - Tự động tạo Widget khi nhấp chuột với công cụ đang chọn (Tab Model & Animation).
      - Tạo liên kết kéo thả dây chun đàn hồi ConnectionRubberBandWidget trực tiếp giữa 2 Node.
      - Tự động đặt tên theo quy tắc prefix (c1, c2, f1, rect1, spring1...).
      - Xóa đối tượng và tự động dọn dẹp các đường liên kết liên quan.
    """
    tool_finished = pyqtSignal()
    widget_created = pyqtSignal(object)
    widget_removed = pyqtSignal(object)
    widget_added = pyqtSignal(object)

    def __init__(self, parent=None, width=MODEL_CANVAS_WIDTH, height=MODEL_CANVAS_HEIGHT):
        super().__init__(parent)
        self.default_width = width
        self.default_height = height
        
        # Không gian làm việc mở rộng đối xứng vô tận cho phép kéo rê (pan) và thu phóng (zoom) 360 độ tự do
        half_w = max(width, CANVAS_VIRTUAL_WIDTH) / 2
        half_h = max(height, CANVAS_VIRTUAL_HEIGHT) / 2
        self.setSceneRect(-half_w, -half_h, half_w * 2, half_h * 2)
        
        self.show_grid = True
        # Hiển thị tên phần tử trên canvas (nút "Show element names" kiểu PAKMA,
        # dùng lớp phủ ElementNameTagItem kéo thả được + đường nối, 0 vết hằn).
        self._show_names = False
        self._name_owner = None
        self._name_tags = {}
        self._point_marker_overlay = None
        self.selectionChanged.connect(self.sync_point_markers)
        self.grid_size = DEFAULT_GRID_SIZE
        self.current_tool = Icons.POINTER
        self._arrow_source: Optional[Widget] = None
        self._rubberband: Optional[ConnectionRubberBandWidget] = None

        # Menu chuột phải ở vùng trống canvas để thêm Widget: bật cho workspace
        # Tab Animation (GraphView) và Tab Model (PMView, từ 0.8.3).
        self.component_menu_enabled: bool = False
        # Nguồn danh mục và hình dạng menu: "animation" (mac dinh, menu 3 cap
        # "Add Component > nhom > component") hoac "model" (menu phang 1 cap,
        # vi tab Model chi co mot loai khoi PM).
        self.component_menu_kind: str = "animation"

        # Bộ xử lý hoàn tác Undo/Redo độc lập cho Tab này (Per-View CommandProcessor)
        self.command_processor = CommandProcessor()
        # Bộ điều phối trạng thái chuột và bàn phím trung tâm (State Machine)
        self.mouse_control = CanvasMouseControl(self)
        self.is_design_mode: bool = True
        self._pick_request = None  # (mode: "point"|"widget", callback)
        self._pick_confirm_state = None
        self._pick_escape_filter = None
        self._suppress_next_pick_context_menu: bool = False
        # Theo dõi scene đã từng có widget/dây nối được thêm/xóa từ sau lần reset gần nhất,
        # giúp sync_document_from_views xóa sạch Document sau delete_all() mà không ghi đè
        # model được nạp trực tiếp khi scene chưa hề chạm tới.
        self._has_scene_activity: bool = False

    def addItem(self, item):
        super().addItem(item)
        if isinstance(item, (Widget, ConnectionWidget)):
            self._has_scene_activity = True

    def removeItem(self, item):
        if isinstance(item, (Widget, ConnectionWidget)):
            self._has_scene_activity = True
        super().removeItem(item)

    def cancel_active_interaction(self):
        """Dọn dẹp thao tác tương tác đang dở trên Canvas (vẽ đa giác, dây nối, hộp chọn)."""
        mc = getattr(self, "mouse_control", None)
        if mc is not None:
            if getattr(mc, "polygon_strategy", None) is not None:
                mc.polygon_strategy.cleanup(reset_tool=False)
            if getattr(mc, "rubberband_strategy", None) is not None:
                mc.rubberband_strategy.cleanup()
                mc.rubberband_strategy = None
                mc.state = mc.STATE_IDLE
            if getattr(mc, "state", None) == mc.STATE_MARQUEE:
                mc.state = mc.STATE_IDLE
                if mc.marquee_box in self.items():
                    self.removeItem(mc.marquee_box)
                mc.marquee_origin = None

    def reset_for_document(self):
        """Dọn sạch trạng thái tương tác, nhãn tên, công cụ và lịch sử Undo trước khi nạp tài liệu mới."""
        if getattr(self, "_pick_request", None) is not None:
            self.cancel_canvas_pick(notify=True)
        mc = getattr(self, "mouse_control", None)
        if mc is not None and hasattr(mc, "cancel_active_tool"):
            mc.cancel_active_tool()
        else:
            self.cancel_active_interaction()
            self.set_tool(Icons.POINTER)
        if hasattr(self, "_clear_name_tags"):
            self._clear_name_tags()
        if hasattr(self, "_clear_point_markers"):
            self._clear_point_markers()
        cp = getattr(self, "command_processor", None)
        if cp is not None and hasattr(cp, "clear"):
            cp.clear()
        self.clear()
        self._has_scene_activity = False

    def set_design_mode(self, design: bool):
        """Thiết lập chế độ thiết kế / tương tác cho Scene và toàn bộ các Widget (Ánh xạ từ WidgetPanel.java)."""
        self.is_design_mode = bool(design)
        if not design:
            self.cancel_active_interaction()
            self.clearSelection()
        for item in self.items():
            if isinstance(item, Widget):
                item.set_design_mode(design)

    def set_tool(self, tool_id: str):
        """Thiết lập công cụ vẽ đang được chọn."""
        prev_tool = self.current_tool
        self.current_tool = tool_id
        if prev_tool != tool_id:
            self.cancel_active_interaction()
        if tool_id == Icons.POINTER:
            self._cancel_rubberband()
            for v in self.views():
                v.unsetCursor()
        else:
            if tool_id != Icons.PM_EFFECT_ARROW:
                self._cancel_rubberband()
            for v in self.views():
                v.setCursor(Qt.CursorShape.CrossCursor)

    def _cancel_rubberband(self):
        """Hủy bỏ trạng thái kéo dây chun tạm thời."""
        if self._rubberband:
            self._rubberband.remove_self()
            self._rubberband = None
        self._arrow_source = None

    def _find_widget_at(self, scene_pos: QPointF) -> Optional[Widget]:
        """Tìm đối tượng Widget tại tọa độ chỉ định, bỏ qua dây chun và các item trung gian."""
        for item in self.items(scene_pos):
            if item == self._rubberband:
                continue
            curr = item
            while curr and not isinstance(curr, Widget):
                curr = curr.parentItem()
            if isinstance(curr, Widget):
                return curr
        return None

    def toggle_grid(self, visible: bool = None):
        """Bật / tắt hiển thị đường lưới tọa độ."""
        if visible is None:
            self.show_grid = not self.show_grid
        else:
            self.show_grid = visible
        self.invalidate(QRectF(), QGraphicsScene.SceneLayer.BackgroundLayer)
        for view in self.views():
            view.resetCachedContent()
        self.update()

    def generate_name(self, prefix: str) -> str:
        """Sinh tên duy nhất: lấy số đầu tiên (từ 1) chưa bị trùng trong Scene.

        Ánh xạ 1:1 Document.getDefaultName() trong JPAKMA: luôn tái sử dụng
        số còn trống, nên sau khi đổi tên hoặc xóa đối tượng, số đó được
        cấp phát lại cho đối tượng mới (khớp hành vi bản gốc).
        """
        existing_names = {
            item.name for item in self.items() if isinstance(item, Widget)
        }
        idx = 1
        while f"{prefix}{idx}" in existing_names:
            idx += 1
        return f"{prefix}{idx}"

    def create_widget_at(self, tool_id: str,
                         scene_pos: Optional[QPointF] = None) -> Optional[Widget]:
        """Tạo Widget từ id công cụ (icon) tại vị trí scene — DÙNG CHUNG cho
        chuột trái (CanvasMouseControl) và menu chuột phải "Add Component".
        Trả về Widget vừa tạo (kèm lệnh Undo qua CreateWidgetCommand).
        """
        mapping = ANIMATION_WIDGET_MAP if tool_id in ANIMATION_WIDGET_MAP else None
        if mapping is None and tool_id in PM_WIDGET_MAP:
            mapping = PM_WIDGET_MAP
        if mapping is None:
            return None
        widget_cls = mapping[tool_id]
        prefix = getattr(widget_cls, "PREFIX", "w")
        widget = widget_cls(name=self.generate_name(prefix))
        if scene_pos is not None:
            widget.setPos(scene_pos)

        doc = getattr(self, "document", None) or getattr(self, "doc", None)
        if doc:
            widget.doc = doc
            if hasattr(widget, "model") and widget.model:
                widget.model.doc = doc

        if hasattr(widget, "set_design_mode"):
            widget.set_design_mode(bool(getattr(self, "is_design_mode", True)))

        from gui.command.create_widget_cmd import CreateWidgetCommand
        cmd = CreateWidgetCommand(self, widget)
        if self.command_processor:
            self.command_processor.execute(cmd)
        else:
            cmd.execute(None)
        return widget

    def create_widget_by_class(self, cls_name: str, x: float, y: float,
                               w: float, h: float) -> Optional[Widget]:
        """0.8.12: Hậu thuẫn cho hàm script createWidget(clsName, x, y, w, h)
        (CreateWidgetNode.java trong JPAKMA - WidgetFactory.getPrototype theo
        TÊN LỚP widget).

        Vì sao nằm ở gui thay vì pme: bảng tên-lớp → lớp widget là thuộc tính
        riêng của tầng hiển thị (ANIMATION_WIDGET_MAP/PM_WIDGET_MAP), còn máy
        ảo PASCL (pme/script) không được import gui - nên evaluator gọi hàm
        này bằng duck-typing (hasattr trên scene), đúng tính duck-typing mà
        _fn_clear_canvas đã dùng.

        Tái dùng create_widget_at() để giữ NGUYÊN chuỗi phát hành: sinh tên
        duy nhất (getDefaultName kiểu JPAKMA), nối document, và quan trọng
        nhất - CreateWidgetCommand qua command_processor nên Undo/Redo bao
        được widget tạo bằng script (JPAKMA: UndoManager cũng lệnh này).
        Trả None nếu tên không thuộc về lớp widget nào (Java: proto==null).

        Thuật toán tìm tên lớp: quét giá trị của hai map, so __name__ không
        phân biệt hoa/thuong; ten goc Java ("Rect", "OvalWidget",...) deu
        trúng nếu người dùng thêm/bớt hậu tố "Widget" (người dùng viết
        "Rect" hay "RectWidget" trong script JPAKMA cũ). Vị trí là góc trên
        trái của hình chữ nhật (x, y) kiểu JPAKMA → tâm của Qt (pos của
        QGraphicsItem nằm giữa) nên cộng thêm (w/2, h/2), khớp moveTo.
        """
        want = str(cls_name).strip().lower()
        if not want:
            return None
        # Cho phép viết "Rect" hoac "RectWidget": thieu hau to thi bo sung.
        candidates = {want, want + "widget"}
        for mapping in (ANIMATION_WIDGET_MAP, PM_WIDGET_MAP):
            for tool_id, widget_cls in mapping.items():
                if widget_cls.__name__.lower() in candidates:
                    # Goc -> tam: pos cua Qt la tam (pivot) cua widget.
                    center = QPointF(float(x) + float(w) / 2.0,
                                     float(y) + float(h) / 2.0)
                    return self.create_widget_at(tool_id, center)
        return None

    def build_component_menu(self, scene_pos: Optional[QPointF] = None) -> QMenu:
        """Menu ngữ cảnh vùng trống: thêm Widget ngay tại điểm chuột phải.

        Animation (ba cấp như sidebar): "Add Component" > "nhóm palette" > Component,
        lấy từ ANIMATION_WIDGET_GROUPS nên palette và menu luôn khớp nhau.

        Model (thẳng, một cấp): tab Model chỉ có một loại khối PM nên 8 mục đặt
        THANG trên menu - chuột phải là thấy danh sách khối ngay, khỏi phải mở
        hai cấp "Add Component > Model widgets" gian đoạn. Danh mục lấy từ
        PM_WIDGET_GROUPS (cũng là nguồn của palette).

        Mọi mục đều đi qua create_widget_at -> CreateWidgetCommand: Undo được,
        đối tượng mới tự được chọn.
        """
        is_model = self.component_menu_kind == "model"
        groups = PM_WIDGET_GROUPS if is_model else ANIMATION_WIDGET_GROUPS
        labels = PM_WIDGET_LABELS if is_model else ANIMATION_WIDGET_LABELS
        widget_map = PM_WIDGET_MAP if is_model else ANIMATION_WIDGET_MAP

        menu = QMenu()
        placements: list = []
        if is_model:
            placements = [(menu, tool_id)
                          for _k, _d, _c, tool_ids in groups for tool_id in tool_ids]
        else:
            add_menu = menu.addMenu(tr("menu.add_component", "Add Component"))
            for title_key, title_default, _collapsed, tool_ids in groups:
                group = add_menu.addMenu(tr(title_key, title_default))
                placements.extend((group, tool_id) for tool_id in tool_ids)

        for parent, tool_id in placements:
            widget_cls = widget_map.get(tool_id)
            if widget_cls is None:
                continue
            key, default = labels.get(
                tool_id, ("", widget_cls.__name__.replace("Widget", "")))
            label = tr(key, default) if key else default
            act = parent.addAction(get_icon(tool_id), label)
            act.triggered.connect(
                lambda checked=False, tid=tool_id, pos=scene_pos:
                self.create_widget_at(tid, pos))
        return menu

    def drawBackground(self, painter: QPainter, rect: QRectF):
        """Vẽ màu nền trắng và hệ thống lưới tọa độ thông minh tự sinh phủ toàn bộ vùng nhìn thấy."""
        super().drawBackground(painter, rect)
        painter.save()

        # 1. Nền trắng Canvas
        painter.fillRect(rect, QColor(CANVAS_BG_COLOR))

        # 2. Hệ thống lưới thông minh tự sinh phủ toàn bộ Viewport
        if self.show_grid:
            transform = painter.worldTransform()
            scale = transform.m11() if transform.m11() > 0 else 1.0

            grid = self.grid_size
            major_grid = grid * CANVAS_MAJOR_GRID_MULTIPLE
            draw_minor = (scale * grid >= CANVAS_MIN_SCREEN_GRID)

            r_left = rect.left()
            r_right = rect.right()
            r_top = rect.top()
            r_bottom = rect.bottom()

            major_lines = []
            if draw_minor:
                minor_lines = []
                left = int(math.floor(r_left)) - (int(math.floor(r_left)) % grid)
                top = int(math.floor(r_top)) - (int(math.floor(r_top)) % grid)

                x = float(left)
                while x <= r_right:
                    line = QLineF(x, r_top, x, r_bottom)
                    if abs(round(x)) % major_grid == 0:
                        major_lines.append(line)
                    else:
                        minor_lines.append(line)
                    x += grid

                y = float(top)
                while y <= r_bottom:
                    line = QLineF(r_left, y, r_right, y)
                    if abs(round(y)) % major_grid == 0:
                        major_lines.append(line)
                    else:
                        minor_lines.append(line)
                    y += grid
            else:
                minor_lines = None
                left_m = int(math.floor(r_left / major_grid)) * major_grid
                top_m = int(math.floor(r_top / major_grid)) * major_grid

                x = float(left_m)
                while x <= r_right:
                    major_lines.append(QLineF(x, r_top, x, r_bottom))
                    x += major_grid

                y = float(top_m)
                while y <= r_bottom:
                    major_lines.append(QLineF(r_left, y, r_right, y))
                    y += major_grid

            # Lưới ngang/dọc không cần khử răng cưa; dùng cosmetic pen để nét mảnh sắc và vẽ nhanh.
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

            if minor_lines:
                minor_pen = getattr(self, "_grid_minor_pen", None)
                if minor_pen is None:
                    minor_pen = QPen(QColor(CANVAS_GRID_COLOR), 0.0, Qt.PenStyle.SolidLine)
                    minor_pen.setCosmetic(True)
                    self._grid_minor_pen = minor_pen
                painter.setPen(minor_pen)
                painter.drawLines(minor_lines)

            if major_lines:
                major_pen = getattr(self, "_grid_major_pen", None)
                if major_pen is None:
                    major_pen = QPen(QColor(CANVAS_MAJOR_GRID_COLOR), 0.0, Qt.PenStyle.SolidLine)
                    major_pen.setCosmetic(True)
                    self._grid_major_pen = major_pen
                painter.setPen(major_pen)
                painter.drawLines(major_lines)

        painter.restore()

    @property
    def show_names(self) -> bool:
        return bool(getattr(self, "_show_names", False))

    @show_names.setter
    def show_names(self, value: bool):
        self._show_names = bool(value)
        self.sync_name_tags()

    @property
    def name_owner(self):
        return getattr(self, "_name_owner", None)

    @name_owner.setter
    def name_owner(self, value):
        self._name_owner = value
        if self._show_names:
            self.sync_name_tags()

    def toggle_names(self, visible: Optional[bool] = None):
        """Bật/tắt lớp phủ tên phần tử (kiểu toggle_grid)."""
        if visible is None:
            self.show_names = not self.show_names
        else:
            self.show_names = bool(visible)
        self.update()

    def _clear_name_tags(self):
        tags = getattr(self, "_name_tags", None)
        if not tags:
            return
        for tag in list(tags.values()):
            try:
                if tag.scene() is self:
                    self.removeItem(tag)
            except RuntimeError:
                pass
        tags.clear()

    def remove_name_tag_for(self, widget):
        """Gỡ nhãn tên của một widget khi widget rời khỏi scene."""
        tags = getattr(self, "_name_tags", None)
        if not tags:
            return
        tag = tags.pop(widget, None)
        if tag is not None:
            try:
                if tag.scene() is self:
                    self.removeItem(tag)
            except RuntimeError:
                pass

    def sync_name_tag_for(self, widget):
        """Cập nhật tức thì 1 nhãn tên khi widget di chuyển / đổi cỡ / đổi tên (O(1))."""
        if not getattr(self, "_show_names", False):
            return
        tags = getattr(self, "_name_tags", None)
        if tags is None:
            return
        tag = tags.get(widget)
        if tag is not None:
            tag.sync_from_owner()
            return
        if not isinstance(widget, Widget):
            return
        if getattr(widget, "_is_handle", False) or getattr(widget, "_is_modifier", False):
            return
        name = (getattr(widget, "name", "") or "").strip()
        if not name:
            return
        owner_filter = (getattr(self, "_name_owner", None) or "").strip().lower()
        if owner_filter and name.lower() != owner_filter:
            return
        self.sync_name_tags()

    def sync_name_tags(self):
        """Đồng bộ tập hợp ElementNameTagItem trên scene theo show_names & name_owner."""
        if not hasattr(self, "_name_tags"):
            self._name_tags = {}
        if not getattr(self, "_show_names", False):
            self._clear_name_tags()
            return

        from gui.widget.element_name_tag import ElementNameTagItem

        owner_filter = (getattr(self, "_name_owner", None) or "").strip().lower()
        eligible = set()
        for item in list(self.items()):
            if not isinstance(item, Widget):
                continue
            if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
                continue
            name = (getattr(item, "name", "") or "").strip()
            if not name:
                continue
            if owner_filter and name.lower() != owner_filter:
                continue
            eligible.add(item)

        # Gỡ nhãn thừa (widget đã xóa hoặc không còn khớp name_owner)
        for w in list(self._name_tags.keys()):
            if w not in eligible:
                self.remove_name_tag_for(w)

        # Tạo mới hoặc đồng bộ các nhãn đang hoạt động
        for w in eligible:
            tag = self._name_tags.get(w)
            if tag is None:
                tag = ElementNameTagItem(w)
                self._name_tags[w] = tag
                self.addItem(tag)
            else:
                if tag.scene() is not self:
                    self.addItem(tag)
                tag.sync_from_owner()

    def _clear_point_markers(self):
        """Gỡ lớp phủ nhãn điểm P1/P2 khỏi scene (khi reset/clear)."""
        ov = getattr(self, "_point_marker_overlay", None)
        self._point_marker_overlay = None
        if ov is None:
            return
        from PyQt6 import sip
        if not sip.isdeleted(ov):
            if ov.scene() is self:
                self.removeItem(ov)

    def sync_point_markers(self):
        """Đồng bộ lớp phủ nhãn P1/P2/P3/P1..PN ở tầng trên cùng (z=99950, không bao giờ bị hình đè)."""
        from PyQt6 import sip
        if sip.isdeleted(self):
            return
        ov = getattr(self, "_point_marker_overlay", None)
        if ov is not None and sip.isdeleted(ov):
            ov = None
            self._point_marker_overlay = None
        try:
            has_sel = bool(self.selectedItems())
        except RuntimeError:
            return
        if not has_sel:
            if ov is not None:
                ov.clear_markers()
            return
        if ov is None:
            from gui.widget.point_marker_overlay import PointMarkerOverlayItem
            ov = PointMarkerOverlayItem()
            self._point_marker_overlay = ov
            self.addItem(ov)
        elif ov.scene() is not self:
            self.addItem(ov)
        ov.sync_from_scene(self)

    def drawForeground(self, painter: QPainter, rect: QRectF):
        """Nhãn tên phần tử nay dùng ElementNameTagItem (QGraphicsItem riêng -> 0 vết hằn)."""
        super().drawForeground(painter, rect)

    def _clear_pick_confirm_items(self) -> None:
        """Gỡ bỏ điểm mốc và đường nối tạm trên scene khi kết thúc / hủy chế độ chọn điểm."""
        state = getattr(self, "_pick_confirm_state", None)
        self._pick_confirm_state = None
        if not state:
            return
        from PyQt6 import sip
        for key in ("guide_line", "marker"):
            item = state.get(key)
            if item is not None and not sip.isdeleted(item):
                if item.scene() is self:
                    self.removeItem(item)

    def _is_near_pick_marker(self, scene_pos: QPointF) -> bool:
        state = getattr(self, "_pick_confirm_state", None)
        if not state:
            return False
        marker = state.get("marker")
        if marker is None:
            return False
        m_pos = state["scene_pos"]
        views = self.views()
        if views:
            v = views[0]
            p_m = v.mapFromScene(m_pos)
            p_c = v.mapFromScene(scene_pos)
            dx = float(p_c.x() - p_m.x())
            dy = float(p_c.y() - p_m.y())
            return (dx * dx + dy * dy) <= (marker.HIT_RADIUS_PX * marker.HIT_RADIUS_PX)
        dx = float(scene_pos.x() - m_pos.x())
        dy = float(scene_pos.y() - m_pos.y())
        return (dx * dx + dy * dy) <= (marker.HIT_RADIUS_PX * marker.HIT_RADIUS_PX)

    def _set_pick_views_cursor(self, cursor_shape: Qt.CursorShape) -> None:
        for v in self.views():
            v.setCursor(cursor_shape)
            vp = v.viewport() if callable(getattr(v, "viewport", None)) else None
            if vp is not None:
                vp.setCursor(cursor_shape)

    def _update_pick_confirm_pos(self, scene_pos: QPointF) -> None:
        state = getattr(self, "_pick_confirm_state", None)
        if not state:
            return
        sp = QPointF(float(scene_pos.x()), float(scene_pos.y()))
        state["scene_pos"] = sp
        marker = state.get("marker")
        if marker is not None:
            marker.setPos(sp)
        guide = state.get("guide_line")
        anchor = state.get("anchor_scene_pos")
        if guide is not None and anchor is not None:
            guide.setLine(sp.x(), sp.y(), anchor.x(), anchor.y())

        from util.coord_convention import CoordFrame
        from util.math_util import format_number
        frame = state.get("coord_frame") or CoordFrame.screen()
        ux, uy = frame.from_scene(sp.x(), sp.y())
        sx = format_number(round(float(ux), 2))
        sy = format_number(round(float(uy), 2))
        lbl = state.get("label") or tr("dialog.point_null_pick_label", "Null point")
        if marker is not None:
            marker.set_badge_text(f"{lbl}: ({sx}, {sy})")
        hint = tr(
            "dialog.point_null_pick_hint",
            "{label}: ({x}, {y})  —  Click or drag marker, Enter / OK to confirm",
        ).format(label=lbl, x=sx, y=sy)
        for v in self.views():
            set_hint = getattr(v, "set_pick_hint", None)
            if callable(set_hint):
                set_hint(
                    hint,
                    on_cancel=lambda: self.cancel_canvas_pick(notify=True),
                    on_confirm=self.confirm_canvas_pick,
                )

    def _nudge_pick_confirm(self, dx: float, dy: float) -> None:
        state = getattr(self, "_pick_confirm_state", None)
        if not state:
            return
        cur = state["scene_pos"]
        self._update_pick_confirm_pos(QPointF(cur.x() + float(dx), cur.y() + float(dy)))

    def confirm_canvas_pick(self) -> None:
        """Xác nhận tọa độ đang chọn trên marker và trả về callback."""
        state = getattr(self, "_pick_confirm_state", None)
        pending = self._pick_request
        if pending is None or state is None:
            return
        sp = QPointF(state["scene_pos"])
        _mode, callback = pending
        self.cancel_canvas_pick(notify=False)
        if callable(callback):
            from util.coord_convention import y_scene_to_user
            try:
                callback((round(float(sp.x()), 2), round(float(y_scene_to_user(sp.y())), 2)))
            except Exception:
                pass

    def request_canvas_pick(
        self,
        mode: str,
        callback,
        *,
        confirm: bool = False,
        initial_scene_pos: Optional[QPointF] = None,
        anchor_scene_pos: Optional[QPointF] = None,
        coord_frame=None,
        label: str = "",
    ) -> None:
        """Bat che do lay 1 diem ('point', Y huong len 0.9.0) hoac 1 widget ('widget') tren canvas.

        Khi ``confirm=True`` (mode='point'): hiển thị điểm mốc chữ thập có thể bấm đặt / kéo thả /
        nhích phím mũi tên và chỉ chốt khi người dùng bấm OK (hoặc Enter / double-click).
        """
        if self._pick_request is not None:
            self.cancel_canvas_pick(notify=False)
        self.cancel_active_interaction()
        self._suppress_next_pick_context_menu = False
        self._pick_request = (mode, callback)

        use_confirm = bool(confirm) and mode == "point"
        if use_confirm:
            from PyQt6.QtWidgets import QGraphicsLineItem
            from gui.widget.canvas_pick_marker import CanvasPickMarkerItem

            start_pos = QPointF(initial_scene_pos) if initial_scene_pos is not None else QPointF(0.0, 0.0)
            guide_line = None
            if anchor_scene_pos is not None:
                anchor_pt = QPointF(anchor_scene_pos)
                guide_line = QGraphicsLineItem(start_pos.x(), start_pos.y(), anchor_pt.x(), anchor_pt.y())
                pen = QPen(QColor("#F97316"), 1.4, Qt.PenStyle.DashLine)
                pen.setCosmetic(True)
                guide_line.setPen(pen)
                guide_line.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
                guide_line.setZValue(9990.0)
                guide_line._is_modifier = True
                self.addItem(guide_line)
            else:
                anchor_pt = None

            marker = CanvasPickMarkerItem()
            self.addItem(marker)
            self._pick_confirm_state = {
                "scene_pos": start_pos,
                "anchor_scene_pos": anchor_pt,
                "coord_frame": coord_frame,
                "label": str(label or ""),
                "dragging": False,
                "marker": marker,
                "guide_line": guide_line,
            }
            self._set_pick_views_cursor(Qt.CursorShape.CrossCursor)
            self._update_pick_confirm_pos(start_pos)
        else:
            hint = (
                tr("events.pick_hint_pt", "Click canvas to pick coordinates (Right-click / Esc to cancel)...")
                if mode == "point"
                else tr("events.pick_hint_widget", "Click a widget on canvas (Right-click / Esc to cancel)...")
            )
            self._set_pick_views_cursor(Qt.CursorShape.CrossCursor)
            for v in self.views():
                set_hint = getattr(v, "set_pick_hint", None)
                if callable(set_hint):
                    set_hint(hint, on_cancel=lambda: self.cancel_canvas_pick(notify=True))

        app = QApplication.instance()
        if app is not None:
            flt = _PickEscapeFilter(self)
            app.installEventFilter(flt)
            self._pick_escape_filter = flt

    def cancel_canvas_pick(self, notify: bool = False) -> None:
        """Huy che do pick dang cho va khoi phuc con tro."""
        pending = self._pick_request
        self._pick_request = None
        self._clear_pick_confirm_items()
        flt = getattr(self, "_pick_escape_filter", None)
        if flt is not None:
            self._pick_escape_filter = None
            app = QApplication.instance()
            if app is not None:
                try:
                    app.removeEventFilter(flt)
                except RuntimeError:
                    pass
            try:
                flt.deleteLater()
            except RuntimeError:
                pass
        for v in self.views():
            vp = v.viewport() if callable(getattr(v, "viewport", None)) else None
            if vp is not None:
                vp.unsetCursor()
            if self.current_tool == Icons.POINTER:
                v.unsetCursor()
            set_hint = getattr(v, "set_pick_hint", None)
            if callable(set_hint):
                set_hint("")
        if notify and pending is not None:
            _mode, cb = pending
            if callable(cb):
                try:
                    cb(None)
                except Exception:
                    pass

    def mousePressEvent(self, event):
        """Xử lý sự kiện nhấn chuột thông qua State Machine CanvasMouseControl."""
        if self._pick_request is not None:
            state = getattr(self, "_pick_confirm_state", None)
            if state is not None:
                if event.button() == Qt.MouseButton.RightButton:
                    self._suppress_next_pick_context_menu = True
                    self.cancel_canvas_pick(notify=True)
                    event.accept()
                    return
                if event.button() == Qt.MouseButton.LeftButton:
                    state["dragging"] = True
                    marker = state.get("marker")
                    if marker is not None:
                        marker.set_interaction_state(hovered=True, dragging=True)
                    self._update_pick_confirm_pos(event.scenePos())
                    self._set_pick_views_cursor(Qt.CursorShape.ClosedHandCursor)
                    event.accept()
                    return
                event.accept()
                return
            mode, callback = self._pick_request
            if event.button() == Qt.MouseButton.RightButton:
                self._suppress_next_pick_context_menu = True
            self.cancel_canvas_pick(notify=False)
            if event.button() == Qt.MouseButton.LeftButton and callable(callback):
                if mode == "point":
                    from util.coord_convention import y_scene_to_user
                    sp = event.scenePos()
                    callback((round(float(sp.x()), 2), round(float(y_scene_to_user(sp.y())), 2)))
                else:
                    w = self._find_widget_at(event.scenePos())
                    callback(getattr(w, "name", "") if w is not None else "")
            elif callable(callback):
                callback(None)
            event.accept()
            return
        self._suppress_next_pick_context_menu = False
        if self.mouse_control and self.mouse_control.mouse_press(event):
            return
        super().mousePressEvent(event)
        if self.mouse_control and hasattr(self.mouse_control, "after_mouse_press"):
            self.mouse_control.after_mouse_press(event)

    def mouseMoveEvent(self, event):
        """Xử lý sự kiện rê chuột thông qua State Machine CanvasMouseControl."""
        if self._pick_request is not None and getattr(self, "_pick_confirm_state", None) is not None:
            state = self._pick_confirm_state
            marker = state.get("marker")
            if state.get("dragging"):
                self._update_pick_confirm_pos(event.scenePos())
                event.accept()
                return
            near = self._is_near_pick_marker(event.scenePos())
            if marker is not None:
                marker.set_interaction_state(hovered=near, dragging=False)
            self._set_pick_views_cursor(
                Qt.CursorShape.OpenHandCursor if near else Qt.CursorShape.CrossCursor
            )
            event.accept()
            return
        if self.mouse_control and self.mouse_control.mouse_move(event):
            return
        super().mouseMoveEvent(event)
        if self.mouse_control and hasattr(self.mouse_control, "after_mouse_move"):
            self.mouse_control.after_mouse_move(event)

    def mouseReleaseEvent(self, event):
        """Xử lý sự kiện nhả chuột thông qua State Machine CanvasMouseControl."""
        if self._pick_request is not None and getattr(self, "_pick_confirm_state", None) is not None:
            state = self._pick_confirm_state
            if event.button() == Qt.MouseButton.LeftButton and state.get("dragging"):
                state["dragging"] = False
                self._update_pick_confirm_pos(event.scenePos())
                near = self._is_near_pick_marker(event.scenePos())
                marker = state.get("marker")
                if marker is not None:
                    marker.set_interaction_state(hovered=near, dragging=False)
                self._set_pick_views_cursor(
                    Qt.CursorShape.OpenHandCursor if near else Qt.CursorShape.CrossCursor
                )
                event.accept()
                return
            event.accept()
            return
        if self.mouse_control and self.mouse_control.mouse_release(event):
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        """Xử lý nhấp đúp chuột mở PropertyDialog hoặc InlineEditor."""
        if self._pick_request is not None and getattr(self, "_pick_confirm_state", None) is not None:
            if event.button() == Qt.MouseButton.LeftButton:
                self._update_pick_confirm_pos(event.scenePos())
                self.confirm_canvas_pick()
            event.accept()
            return
        if self.mouse_control and self.mouse_control.mouse_double_click(event):
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        """Xử lý phím tắt thông qua CanvasMouseControl (Delete, Backspace, Escape)."""
        if self._pick_request is not None:
            key = event.key()
            if key == Qt.Key.Key_Escape:
                self.cancel_canvas_pick(notify=True)
                event.accept()
                return
            if getattr(self, "_pick_confirm_state", None) is not None:
                if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                    self.confirm_canvas_pick()
                    event.accept()
                    return
                step = 10.0 if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) else 1.0
                if key == Qt.Key.Key_Left:
                    self._nudge_pick_confirm(-step, 0.0)
                    event.accept()
                    return
                if key == Qt.Key.Key_Right:
                    self._nudge_pick_confirm(step, 0.0)
                    event.accept()
                    return
                if key == Qt.Key.Key_Up:
                    self._nudge_pick_confirm(0.0, -step)
                    event.accept()
                    return
                if key == Qt.Key.Key_Down:
                    self._nudge_pick_confirm(0.0, step)
                    event.accept()
                    return
        if self.mouse_control and self.mouse_control.key_press(event):
            return
        super().keyPressEvent(event)

    def contextMenuEvent(self, event):
        """Menu chuột phải trên workspace Tab Animation.

        Hai nhánh, theo đúng thứ tự ưu tiên:
          1. Có đối tượng dưới con trỏ và nó tự có menu riêng (Widget: Properties,
             Copy&Paste, Z-Order; dây nối; nhãn; tay xoay...) -> giao cho nó.
          2. Nền trống -> menu "Add Component" > <nhóm palette> > <Component>,
             tạo ngay component tại vị trí chuột phải.

        Lý do phải tự kiểm tra item: Qt chỉ chuyển sự kiện này xuống item khi scene
        đã ghi nhận con trỏ đang nằm trên item (underMouse). Đường đó không đáng tin
        ở đây vì mouse move bị CanvasMouseControl giữ lại trước khi tới scene, nên
        từ 0.7.5 mọi cú chuột phải đều rơi vào nhánh 2 và **mất menu Properties**.
        """
        if self._pick_request is not None or self._suppress_next_pick_context_menu:
            self._suppress_next_pick_context_menu = False
            event.accept()
            return
        if self._dispatch_context_menu_to_item(event):
            return

        if self.component_menu_enabled and getattr(self, "is_design_mode", True):
            menu = self.build_component_menu(event.scenePos())
            if not menu.isEmpty():
                menu.exec(event.screenPos())
                event.accept()
                return
        super().contextMenuEvent(event)

    def _dispatch_context_menu_to_item(self, event) -> bool:
        """Gọi contextMenuEvent của item trên cùng dưới con trỏ nếu nó có menu riêng.

        Trả về True khi đã có item xử lý (event được accept) -> nền trống không được
        bật menu "Add Component" nữa.
        """
        item = self.item_with_own_menu(event.scenePos())
        if item is None:
            return False
        item.contextMenuEvent(event)
        return event.isAccepted()

    def item_with_own_menu(self, scene_pos: QPointF):
        """Item trên cùng tại `scene_pos` tự có menu ngữ cảnh, hoặc None.

        Kiểm tra MRO Python thay vì so `is QGraphicsItem.contextMenuEvent` vì PyQt6/SIP
        tạo descriptor mới trên từng lớp con (khiến ResizeHandle / overlay không vượt qua phép `is`).
        """
        for item in self.items(scene_pos):        # item trên cùng duoc liet ke truoc
            if getattr(item, "_is_point_marker_overlay", False):
                continue
            has_custom_menu = any(
                "contextMenuEvent" in cls.__dict__
                for cls in type(item).__mro__
                if not getattr(cls, "__module__", "").startswith("PyQt6.")
            )
            if not has_custom_menu:
                continue
            return item
        return None

    def delete_selected(self):
        """Xóa các đối tượng đang chọn qua DeleteWidgetCommand có lưu lịch sử Undo
        (tự kích hoạt TaskProgress kèm nút Cancel khi xóa hàng loạt)."""
        selected = list(self.selectedItems())
        if not selected:
            return

        from gui.command.delete_widget_cmd import DeleteWidgetCommand
        cmd = DeleteWidgetCommand(self, selected)
        if self.command_processor:
            self.command_processor.execute(cmd)
        else:
            cmd.execute(None)

    def delete_all(self):
        """Xóa toàn bộ đối tượng trên Canvas, đồng bộ UI và bảo đảm vùng vẽ
        được cập nhật lại hoàn toàn (tránh đối tượng 'ma' còn sót trên màn hình)."""
        from util.task_progress import TaskProgress
        from util.i18n import tr
        self.cancel_active_interaction()
        self._cancel_rubberband()
        self._has_scene_activity = True
        # Gom vùng bao của mọi item TRƯỚC khi xóa để sau đó ép repaint đúng vùng
        # (kể cả khi item nằm ngoài sceneRect hoặc để lại vệt pixel cũ).
        dirty = QRectF()
        all_items = list(self.items())
        parent_win = self.views()[0].window() if self.views() else None
        progress = TaskProgress(
            parent=parent_win,
            label=tr("ui.deleting", "Clearing canvas..."),
            total=len(all_items),
            threshold=150,
            cancel_text=tr("common.cancel", "Cancel"),
            title=tr("ui.delete_all", "Clear"),
        )
        try:
            for item in all_items:
                if progress.tick():
                    break
                try:
                    sb = item.sceneBoundingRect()
                    if sb.isValid() and not sb.isEmpty():
                        dirty = dirty.united(sb) if not dirty.isNull() else QRectF(sb)
                except Exception:
                    pass

                # --- BƯỚC PHỤ: dọn kết nối / rotation. Những bước này KHÔNG được
                #     phép chặn việc gỡ item khỏi scene (xem lý giải bên dưới).
                try:
                    if isinstance(item, Widget):
                        if hasattr(item, "exit_rotate_mode"):
                            item.exit_rotate_mode()
                        if isinstance(item, ConnectionWidget):
                            item.remove_self()
                        else:
                            for arrow in list(getattr(item, "connected_arrows", []) or []):
                                try:
                                    arrow.remove_self()
                                except Exception:
                                    pass
                            try:
                                item.connected_arrows.clear()
                            except Exception:
                                pass
                except Exception:
                    pass

                # --- BƯỚC QUYẾT ĐỊNH: buộc item ra khỏi scene, bất kể bước phụ ở
                #     trên có ném exception. VideoWidget cần cleanup() tránh rò media.
                if isinstance(item, VideoWidget) and hasattr(item, "cleanup"):
                    try:
                        item.cleanup()
                    except Exception:
                        pass

                try:
                    if item.scene() is self:
                        self.removeItem(item)
                except Exception:
                    pass

                # --- Đồng bộ UI đang theo dõi scene (Widget Control Center, GroupFrame...)
                if isinstance(item, Widget) and hasattr(self, "widget_removed"):
                    try:
                        self.widget_removed.emit(item)
                    except Exception:
                        pass
        finally:
            progress.finish()

        self.update()
        if not dirty.isNull():
            self.update(dirty)
        # ÉP từng view lập lại TOÀN BỘ viewport một cách ĐỘC LẬP với hình học
        # của item (không dựa vào dirty-rect của item — vốn có thể là NaN/Inf sau
        # lỗi "giãn thành đường thẳng", khiên scene.update() theo vùng bị bỏ qua).
        # Đây là cách duy nhất cạo sạch "bóng ma" (ghost): đối tượng ĐÃ bị gỡ
        # khỏi scene.items() (nên app tưởng đã xóa, tên cũng được cấp phát lại)
        # nhưng vẫn còn in đốm pixel trên backing store của view.
        for v in self.views():
            try:
                # Xóa mọi cache nền/bit-mapped để ve lại từ drawBackground goc.
                v.resetCachedContent()
            except Exception:
                pass
            try:
                v.viewport().update()
                # repaint() dong bo: ve lai ngap toan viewport (drawBackground
                # lat ngap toàn bộ vùng nhìn thấy -> chon moi vet pixel cu).
                v.viewport().repaint()
            except Exception:
                pass

    def snapshot_design_state(self) -> dict:
        """Chụp model.data + model.properties của mọi Widget để phục hồi trạng thái thiết kế.

        Chuyển từ PMEEngine._snapshot_design_geometry: việc đọc model của Widget
        trên Scene thuộc lớp hiển thị, tầng PME không cần (và không được) biết.
        """
        snapshot = {}
        for item in self.items():
            if not (isinstance(item, Widget) and getattr(item, "model", None)):
                continue
            try:
                props = getattr(item.model, "properties", None)
                snapshot[id(item)] = {
                    "__data__": dict(item.model.data),
                    "__props__": dict(props) if isinstance(props, dict) else {},
                }
            except Exception:
                pass
        return snapshot

    def _refresh_viewports(self) -> None:
        """Xoá cache nền và đánh dấu vẽ lại toàn bộ viewport để không sót bóng ma pixel cũ."""
        for v in self.views():
            try:
                v.resetCachedContent()
            except Exception:
                pass
            try:
                v.viewport().update()
            except Exception:
                pass

    def restore_design_state(self, snapshot: dict) -> None:
        """Phục hồi model.data + model.properties từ snapshot và vẽ lại Widget theo trạng thái thiết kế.

        Đối xứng với snapshot_design_state(); thay cho
        PMEEngine._restore_design_geometry.
        """
        snapshot = snapshot or {}
        widgets = [
            it for it in self.items()
            if isinstance(it, Widget) and getattr(it, "model", None)
        ]
        # Phục hồi CoordinateWidget/GraphWidget trước để widget gắn coordsys
        # (vd ChainVector/MultiVector) đọc đúng CoordFrame thiết kế khi update.
        widgets.sort(key=lambda it: 0 if hasattr(it, "coord_frame") else 1)
        for item in widgets:
            saved = snapshot.get(id(item))
            if saved is not None:
                try:
                    if isinstance(saved, dict) and "__data__" in saved:
                        saved_data = saved["__data__"]
                        saved_props = saved.get("__props__", {})
                    else:
                        saved_data = saved
                        saved_props = None
                    item.model.data.clear()
                    item.model.data.update(saved_data)
                    if hasattr(item.model, "properties") and isinstance(item.model.properties, dict):
                        item.model.properties.clear()
                        if saved_props is not None:
                            item.model.properties.update(saved_props)
                        else:
                            for k, v in saved_data.items():
                                if k not in ("name", "x", "y", "width", "height", "value", "className", "__CLASS__", "formula", "expression"):
                                    item.model.properties[k] = v
                except Exception:
                    pass
            # Màu động (colortermr/g/b/alpha) không được giữ lại sau khi dừng.
            reset_color = getattr(item, "reset_dynamic_color", None)
            if callable(reset_color):
                reset_color()
            update = getattr(item, "update_from_model", None)
            if callable(update):
                item._restoring_design_state = True
                try:
                    update()
                except Exception:
                    pass
                finally:
                    item._restoring_design_state = False
        self.update()
        self._refresh_viewports()

    def clear_stamped_canvas(self) -> int:
        """
        Dọn sạch vệt quỹ đạo mô phỏng (Stamps / Trajectory Trails) trên Canvas
        (Ánh xạ 1:1 từ ClearCanvasAction.java & clearStampCanvas() trong Java JPAKMA).
        Chỉ xóa các dấu vết in tạm thời do hoạt họa mô phỏng sinh ra, bảo toàn 100% các Widget chính.
        """
        removed_count = 0
        for item in list(self.items()):
            # Các đối tượng vệt in mô phỏng hoặc đường vết quỹ đạo được đánh dấu _is_stamp = True
            if getattr(item, "_is_stamp", False):
                self.removeItem(item)
                removed_count += 1
        self.update()
        if removed_count > 0:
            self._refresh_viewports()
        return removed_count

    # -----------------------------------------------------------------
    # Ảnh chụp nhẹ khung hình & cắt lát đồ thị cho Replay Trace (F10)
    # -----------------------------------------------------------------

    def capture_graph_counts(self) -> dict:
        """Ghi lại độ dài mảng điểm hiện có của từng GraphWidget tại khung hình hiện tại."""
        counts: dict = {}
        for item in self.items():
            if hasattr(item, "curves") and hasattr(item, "add_point"):
                try:
                    counts[id(item)] = [len(c.points) for c in item.curves]
                except Exception:
                    pass
        return counts

    def snapshot_graph_curves(self) -> dict:
        """Chụp toàn bộ chuỗi điểm (x, y) đã vẽ của mọi GraphWidget trước khi bắt đầu Replay."""
        cache: dict = {}
        for item in self.items():
            if hasattr(item, "curves") and hasattr(item, "add_point"):
                try:
                    cache[id(item)] = [list(c.points) for c in item.curves]
                except Exception:
                    pass
        return cache

    def apply_graph_slice(self, full_curves: dict, counts: Optional[dict] = None) -> None:
        """Cắt lát (hoặc khôi phục đầy đủ khi counts=None) đường cong của GraphWidget theo khung Replay."""
        if not full_curves:
            return
        for item in self.items():
            if not (hasattr(item, "curves") and hasattr(item, "add_point")):
                continue
            saved = full_curves.get(id(item))
            if saved is None:
                continue
            cnts = counts.get(id(item)) if isinstance(counts, dict) else None
            try:
                for idx, curve in enumerate(item.curves):
                    pts = saved[idx] if idx < len(saved) else []
                    if cnts is not None and idx < len(cnts):
                        curve.set_data(pts[:max(0, int(cnts[idx]))])
                    else:
                        curve.set_data(pts)
                item.update()
            except Exception:
                pass

    def capture_visual_frame(self) -> dict:
        """Chụp trạng thái trực quan nhẹ (vị trí, kích thước, góc, ẩn-hiện, màu, chữ/giá trị)
        của mọi Widget hoạt hình để Replay tái hiện chính xác cả PASCL Script lẫn Event Board."""
        from gui.widget.resize_handle import ResizeHandle
        from gui.widget.rotate_modifier import RotateModifier
        frame: dict = {}
        for item in self.items():
            if not isinstance(item, Widget):
                continue
            if isinstance(item, (ResizeHandle, RotateModifier)) or getattr(item, "_is_stamp", False):
                continue
            try:
                st: dict = {
                    "vis": bool(item.isVisible()),
                    "rot": float(item.rotation()),
                }
                if hasattr(item, "p_from") and hasattr(item, "p_to"):
                    p1 = item.mapToScene(item.p_from)
                    p2 = item.mapToScene(item.p_to)
                    st["from"] = (float(p1.x()), float(p1.y()))
                    st["to"] = (float(p2.x()), float(p2.y()))
                else:
                    pos = item.pos()
                    st["pos"] = (float(pos.x()), float(pos.y()))
                    if hasattr(item, "rect"):
                        r = item.rect()
                        st["size"] = (float(r.width()), float(r.height()))
                if hasattr(item, "points") and isinstance(item.points, list) and item.points:
                    pts = [(float(p.x()), float(p.y())) for p in item.points if hasattr(p, "x")]
                    if pts:
                        st["pts"] = pts
                col = getattr(item, "_dynamic_color", None) or getattr(item, "color", None)
                if isinstance(col, QColor) and col.isValid():
                    st["col"] = col.name(QColor.NameFormat.HexArgb)
                fcol = getattr(item, "fill_color", None)
                if isinstance(fcol, QColor) and fcol.isValid():
                    st["fill_col"] = fcol.name(QColor.NameFormat.HexArgb)
                if hasattr(item, "text") and isinstance(item.text, str):
                    st["text"] = item.text
                if hasattr(item, "current_value") and isinstance(item.current_value, (int, float)):
                    st["val"] = float(item.current_value)
                elif hasattr(item, "value") and isinstance(item.value, (int, float)):
                    st["val"] = float(item.value)
                frame[id(item)] = st
            except Exception:
                pass
        return frame

    def apply_visual_frame(self, frame: dict) -> None:
        """Áp lại ảnh chụp trực quan của một khung hình Replay lên các Widget trên Scene."""
        if not frame:
            return
        for item in self.items():
            if not isinstance(item, Widget):
                continue
            st = frame.get(id(item))
            if st is None:
                continue
            try:
                if not getattr(item, "IS_DESIGN_TOOL", False):
                    item.setVisible(bool(st.get("vis", True)))
                if "from" in st and "to" in st and hasattr(item, "p_from") and hasattr(item, "p_to"):
                    fx, fy = st["from"]
                    tx, ty = st["to"]
                    if hasattr(item, "set_endpoints"):
                        item.set_endpoints(QPointF(fx, fy), QPointF(tx, ty))
                    else:
                        if hasattr(item, "prepareGeometryChange"):
                            item.prepareGeometryChange()
                        item.p_from = QPointF(0.0, 0.0)
                        item.p_to = QPointF(tx - fx, ty - fy)
                        item._in_init = True
                        item.setPos(fx, fy)
                        item._in_init = False
                elif "pos" in st:
                    px, py = st["pos"]
                    item._in_init = True
                    item.setPos(px, py)
                    item._in_init = False
                    if "size" in st and hasattr(item, "rect") and hasattr(item, "setRect"):
                        w, h = st["size"]
                        r = item.rect()
                        if abs(w - r.width()) > 1e-4 or abs(h - r.height()) > 1e-4:
                            item.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=False)
                if "rot" in st:
                    item.setRotation(float(st["rot"]))
                if "pts" in st and hasattr(item, "points"):
                    if hasattr(item, "prepareGeometryChange"):
                        item.prepareGeometryChange()
                    item.points = [QPointF(x, y) for x, y in st["pts"]]
                if st.get("col"):
                    qc = QColor(st["col"])
                    if hasattr(item, "_apply_dynamic_color"):
                        item._apply_dynamic_color(qc)
                    elif hasattr(item, "color"):
                        item.color = qc
                if st.get("fill_col") and hasattr(item, "fill_color"):
                    item.fill_color = QColor(st["fill_col"])
                if "text" in st and isinstance(getattr(item, "text", None), str):
                    item.text = st["text"]
                if "val" in st:
                    if hasattr(item, "set_value"):
                        item.set_value(st["val"])
                    elif hasattr(item, "current_value"):
                        item.current_value = st["val"]
                item.update()
            except Exception:
                pass
        self.update()
        self._refresh_viewports()
