"""
Ánh xạ từ GraphView.java (Tab Animation).
Bao gồm:
  - ButtonBar trên: Nút Delete All, Toggle Grid, Widget Control Center, Groups, Clear Canvas.
  - Palette trái: 3 nhóm thu gọn (Input Controls, Shapes & Drawing, Gauges & Measurement).
  - Canvas phải: Không gian đồ họa WidgetPanel và WidgetView với Pan/Zoom/Select.
  - Tự động kết nối công cụ vẽ Shapes & Gauges và tự chuyển về Pointer khi đặt xong.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                              QToolBar, QToolButton, QScrollArea, QButtonGroup)
from PyQt6.QtCore import Qt, QSize

from util.constants import (BUTTONBAR_ICON_SIZE, PALETTE_ICON_SIZE, PALETTE_BTN_SIZE,
                            PALETTE_WIDTH, PALETTE_SCROLL_WIDTH,
                            COLLAPSE_BTN_HEIGHT, COLLAPSE_ICON_WIDTH, COLLAPSE_ICON_HEIGHT,
                            ANIMATION_CANVAS_WIDTH, ANIMATION_CANVAS_HEIGHT,
                            ATTR_NAME, ATTR_CLASS, ATTR_CLASS_NAME,
                            ATTR_ZORDER, ATTR_HIDDEN)
from util.resource_manager import Icons, get_icon
from util.i18n import tr, bind_tip, bind_text
from gui.widget import (
    WidgetPanel, WidgetView, ANIMATION_WIDGET_MAP,
    ANIMATION_WIDGET_LABELS, ANIMATION_WIDGET_GROUPS,
    VectorWidget, ImageWidget,
)

# Map NAP doi tuong Animation tu file: ten class (ngan) -> lop Widget.
# Sinh tu ANIMATION_WIDGET_MAP (NGUON DUY NHAT cua chieu TAO) nen moi widget
# them vao palette tu dong nap duoc - khong bao gio bi lang round-trip nua.
# Cong them cac alias ten class Java ma file .pap co the chua ma khong nam
# tren palette (SimpleArrowWidget/ImageWidget). TextViewWidget nay da co mat
# tren palette nen tu dong nap dung lop - khong con alias.
JAVA_CLASS_TO_WIDGET = {cls.__name__: cls for cls in ANIMATION_WIDGET_MAP.values()}
JAVA_CLASS_TO_WIDGET.update({
    "SimpleArrowWidget": VectorWidget,
    "ImageWidget": ImageWidget,
})


# Anchor value -> (x_token, y_token) dung de sinh term tu du lieu attach cu.
_ANCHOR_PAIR = {
    "startx": ("startx", "starty"), "starty": ("startx", "starty"),
    "endx": ("endx", "endy"), "endy": ("endx", "endy"),
    "middlex": ("middlex", "middley"), "middley": ("middlex", "middley"),
    "center": ("centerx", "centery"), "centerx": ("centerx", "centery"),
    "centery": ("centerx", "centery"),
    "left": ("leftx", "lefty"), "leftx": ("leftx", "lefty"), "lefty": ("leftx", "lefty"),
    "right": ("rightx", "righty"), "rightx": ("rightx", "righty"), "righty": ("rightx", "righty"),
    "top": ("topx", "topy"), "topx": ("topx", "topy"), "topy": ("topx", "topy"),
    "bottom": ("bottomx", "bottomy"), "bottomx": ("bottomx", "bottomy"),
    "bottomy": ("bottomx", "bottomy"),
}


def _synthesize_endpoint_terms(wm):
    """Tuong thich nguoc (Phan C): file .pap cu deo neo diem mut qua
    ATTR_ATTACH_TARGET/ANCHOR_* (che do elastic) ma CHUA co term. Sinh term
    xstartterm/ystartterm (goc) va xendterm/yendterm (ngon) tu du lieu attach cu
    de CONG THUC tro thanh nguon dinh vi duy nhat. Che do tether cu -> giu
    nguyen vi tri tinh (khong sinh link). Van giu nguyen ATTR_ATTACH_* trong
    model de round-trip khong mat du lieu."""
    from util.constants import (
        ATTR_ATTACH_MODE_START, ATTR_ATTACH_MODE_END, ATTACH_MODE_TETHER,
        ATTR_ATTACH_TARGET_START, ATTR_ATTACH_TARGET_END,
        ATTR_ATTACH_ANCHOR_START, ATTR_ATTACH_ANCHOR_END,
        ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
    )

    def _pair(anchor):
        return _ANCHOR_PAIR.get((anchor or "center").strip().lower(),
                                ("centerx", "centery"))

    def _bracket(name):
        name = (name or "").strip()
        return f"<{name}>" if name else None

    for term_x, term_y, t_attr, a_attr, m_attr in (
        (ATTR_START_X_TERM, ATTR_START_Y_TERM,
         ATTR_ATTACH_TARGET_START, ATTR_ATTACH_ANCHOR_START, ATTR_ATTACH_MODE_START),
        (ATTR_END_X_TERM, ATTR_END_Y_TERM,
         ATTR_ATTACH_TARGET_END, ATTR_ATTACH_ANCHOR_END, ATTR_ATTACH_MODE_END),
    ):
        if wm.get_string(term_x, "") or wm.get_string(term_y, ""):
            continue  # Da co term do nguoi dung nhap -> khong ghi de
        if wm.get_string(m_attr, "") == ATTACH_MODE_TETHER:
            continue  # Tether cu: giu vi tri tinh, khong sinh link
        target = _bracket(wm.get_string(t_attr, ""))
        if not target:
            continue
        x_tok, y_tok = _pair(wm.get_string(a_attr, ""))
        wm.put(term_x, f"{target}.{x_tok}")
        wm.put(term_y, f"{target}.{y_tok}")


class CollapsibleGroup(QWidget):
    """
    Ánh xạ từ ToolBar.CollapseButton (ToolBar.java dòng 163-239).
    Nhấn nút mũi tên => Ẩn/Hiện toàn bộ nhóm nút phía dưới.
    """
    def __init__(self, collapsed=False, parent=None, title_key: str = "", title_default: str = ""):
        super().__init__(parent)
        self._collapsed = collapsed
        self._items = []
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Nút thu gọn/mở rộng (CSS được định nghĩa trong main.qss qua objectName)
        self.toggle_btn = QToolButton()
        self.toggle_btn.setObjectName("CollapseButton")
        self.toggle_btn.setCheckable(True)
        self.toggle_btn.setChecked(not collapsed)
        self.toggle_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.toggle_btn.setIconSize(QSize(COLLAPSE_ICON_WIDTH, COLLAPSE_ICON_HEIGHT))
        self.toggle_btn.setFixedWidth(PALETTE_WIDTH)
        self.toggle_btn.setFixedHeight(COLLAPSE_BTN_HEIGHT)
        # Hint ten nhom khi roi vao mui ten thu/mo (i18n, tu dong doi khi hot-switch)
        if title_key:
            bind_tip(self.toggle_btn, title_key, title_default)
        self._update_icon()
        self.toggle_btn.toggled.connect(self._on_toggle)
        layout.addWidget(self.toggle_btn, 0, Qt.AlignmentFlag.AlignHCenter)
        
        # Container cho các icon
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(1)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.content)
        
        self.content.setVisible(not collapsed)
        
    def add_tool(self, icon_identifier: str, tooltip: str) -> QToolButton:
        """Thêm một nút công cụ vào nhóm, icon_identifier là hằng số Icons.*"""
        btn = QToolButton()
        btn.setObjectName("PaletteToolButton")
        btn.setIcon(get_icon(icon_identifier))
        btn.setIconSize(QSize(PALETTE_ICON_SIZE, PALETTE_ICON_SIZE))
        btn.setToolTip(tooltip)
        btn.setCheckable(True)
        btn.setFixedSize(PALETTE_BTN_SIZE, PALETTE_BTN_SIZE)
        self.content_layout.addWidget(btn, 0, Qt.AlignmentFlag.AlignHCenter)
        self._items.append(btn)
        return btn
        
    def _on_toggle(self, checked):
        self._collapsed = not checked
        self.content.setVisible(checked)
        self._update_icon()
        
    def _update_icon(self):
        if self._collapsed:
            self.toggle_btn.setIcon(get_icon(Icons.COLLAPSE_V_CLOSED))
        else:
            self.toggle_btn.setIcon(get_icon(Icons.COLLAPSE_V_OPENED))


class GraphView(QWidget):
    """
    Ánh xạ từ GraphView.java (Tab Animation).
    Bao gồm ButtonBar trên, Palette 3 nhóm thu gọn bên trái, và Canvas vẽ bên phải.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.design_buttons = []
        self.init_ui()

    @property
    def panel(self):
        """Trả về WidgetPanel của Tab Animation."""
        return self.canvas_scene

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ========== 1. KHỞI TẠO CANVAS & VIEWPORT TRƯỚC ==========
        self.canvas_scene = WidgetPanel(width=ANIMATION_CANVAS_WIDTH, height=ANIMATION_CANVAS_HEIGHT)
        # Chuột phải trên vùng trống -> "Add Component" > "<nhóm palette>" > "<Component>"
        self.canvas_scene.component_menu_enabled = True
        self.canvas_view = WidgetView(self.canvas_scene)
        from gui.widget.sim_status_badge import SimStatusBadge
        self.sim_status_badge = SimStatusBadge(self.canvas_view)
        self.canvas_view.add_floating_control(self.sim_status_badge, margin=12, corner="top-right")
        self.sim_status_badge.setVisible(False)

        # ========== 2. BUTTON BAR (Thanh ngang phía trên) ==========
        self.btnbar = QToolBar("Animation Buttons")
        self.btnbar.setIconSize(QSize(BUTTONBAR_ICON_SIZE, BUTTONBAR_ICON_SIZE))
        self.btnbar.setMovable(False)
        btnbar = self.btnbar

        # --- Hien thi ---
        act_grid = btnbar.addAction(get_icon(Icons.GRID), tr("ui.btn_grid", "Toggle Grid"))
        bind_text(act_grid, "ui.btn_grid", "Toggle Grid")
        bind_tip(act_grid, "ui.btn_grid_tip", "Toggle grid")
        act_grid.setCheckable(True)
        act_grid.setChecked(True)
        act_grid.toggled.connect(self.canvas_scene.toggle_grid)
        self.design_buttons.append(act_grid)
        btnbar.addSeparator()

        # --- Quan ly doi tuong, nhom & su kien ---
        act_wc = btnbar.addAction(get_icon(Icons.WC_CENTER), tr("ui.btn_wc", "Widget Control Center"))
        bind_text(act_wc, "ui.btn_wc", "Widget Control Center")
        bind_tip(act_wc, "ui.btn_wc_tip", "Launch object control center")
        act_wc.triggered.connect(self.open_widget_control_center)
        self.design_buttons.append(act_wc)

        act_groups = btnbar.addAction(get_icon(Icons.GROUPS), tr("ui.btn_groups", "Groups"))
        bind_text(act_groups, "ui.btn_groups", "Groups")
        bind_tip(act_groups, "ui.btn_groups_tip", "Edit groups")
        act_groups.triggered.connect(self.open_group_frame)
        self.design_buttons.append(act_groups)

        act_events = btnbar.addAction(get_icon(Icons.EVENT_BOARD), tr("ui.btn_events", "Events"))
        bind_text(act_events, "ui.btn_events", "Events")
        bind_tip(act_events, "ui.btn_events_tip", "Event Board")
        act_events.triggered.connect(lambda: self.open_event_board())
        self.design_buttons.append(act_events)
        btnbar.addSeparator()

        # --- Don dep & xoa (dat cuoi thanh sau vach ngan de tranh bam nham) ---
        act_clear = btnbar.addAction(get_icon(Icons.CLEAR_CANVAS), tr("ui.btn_clear", "Clear Canvas"))
        bind_text(act_clear, "ui.btn_clear", "Clear Canvas")
        bind_tip(act_clear, "ui.btn_clear_tip", "Clear canvas from stamped objects")
        act_clear.triggered.connect(self.clear_canvas_trails)

        act_trash = btnbar.addAction(get_icon(Icons.TRASH), tr("ui.btn_delete_all", "Delete All"))
        bind_text(act_trash, "ui.btn_delete_all", "Delete All")
        bind_tip(act_trash, "ui.btn_delete_all_tip", "Delete all objects on this panel")
        act_trash.triggered.connect(self.canvas_scene.delete_all)
        self.design_buttons.append(act_trash)

        main_layout.addWidget(btnbar)

        # ========== 3. CONTENT AREA ==========
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # --- Palette dọc bên trái ---
        palette_widget = QWidget()
        palette_widget.setFixedWidth(PALETTE_WIDTH)
        palette_layout = QVBoxLayout(palette_widget)
        palette_layout.setContentsMargins(2, 2, 2, 2)
        palette_layout.setSpacing(2)
        palette_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        # Quản lý độc quyền các nút công cụ trên Palette
        self.tool_button_group = QButtonGroup(self)
        self.tool_button_group.setExclusive(True)

        # Pointer (luôn hiện, không thuộc nhóm thu gọn nào)
        self.pointer_btn = QToolButton()
        self.pointer_btn.setObjectName("PaletteToolButton")
        self.pointer_btn.setIcon(get_icon(Icons.POINTER))
        self.pointer_btn.setIconSize(QSize(PALETTE_ICON_SIZE, PALETTE_ICON_SIZE))
        bind_tip(self.pointer_btn, "ui.tip_selection", "Selection tool")
        self.pointer_btn.setCheckable(True)
        self.pointer_btn.setChecked(True)
        self.pointer_btn.setFixedSize(PALETTE_BTN_SIZE, PALETTE_BTN_SIZE)
        self.pointer_btn.clicked.connect(lambda: self.canvas_scene.set_tool(Icons.POINTER))
        self.tool_button_group.addButton(self.pointer_btn)
        palette_layout.addWidget(self.pointer_btn, 0, Qt.AlignmentFlag.AlignHCenter)

        # --- Nhóm 1..3: Input Controls / Shapes & Drawing / Gauges & Measurement ---
        # Dựng từ ANIMATION_WIDGET_GROUPS — cùng nguồn với menu chuột phải
        # "Add Component" nên palette và menu ngữ cảnh không bao giờ lệch nhau.
        for title_key, title_default, collapsed, tool_ids in ANIMATION_WIDGET_GROUPS:
            group = CollapsibleGroup(collapsed=collapsed, title_key=title_key,
                                     title_default=title_default)
            for icon_id in tool_ids:
                key, default = ANIMATION_WIDGET_LABELS[icon_id]
                self._add_tool(group, icon_id, key, default)
            palette_layout.addWidget(group)

        # --- Nhóm 4: PM Widgets in Animation (khớp 1:1 GraphView.java dòng 251-276) ---
        self.group_pm = CollapsibleGroup(collapsed=True, title_key="ui.group_pm", title_default="Model widgets")
        self._add_tool(self.group_pm, Icons.PM_EFFECT_ARROW, "ui.tool_pm_effect", "Effect Arrow")
        self._add_tool(self.group_pm, Icons.PM_CONSTANT, "ui.tool_pm_constant", "Constant Widget")
        self._add_tool(self.group_pm, Icons.PM_FUNCTION, "ui.tool_pm_function", "Function Widget")
        self._add_tool(self.group_pm, Icons.PM_ACCUMULATE, "ui.tool_pm_cumulate", "Cumulate Widget")
        self._add_tool(self.group_pm, Icons.PM_VARIATION, "ui.tool_pm_variation", "Variation Widget")
        self._add_tool(self.group_pm, Icons.PM_MEASURE, "ui.tool_pm_measure", "Measure Widget")
        palette_layout.addWidget(self.group_pm)
        # Ẩn theo mặc định trừ khi modelInAnimation được bật trong SettingsModel
        self.group_pm.setVisible(False)

        # Khi hoàn thành tạo Widget -> Tự động chuyển về Pointer
        self.canvas_scene.tool_finished.connect(self._on_tool_finished)

        # Spacer đẩy lên trên
        palette_layout.addStretch()

        # ScrollArea bọc palette
        self.palette_scroll = QScrollArea()
        self.palette_scroll.setObjectName("PaletteScrollArea")
        self.palette_scroll.setWidget(palette_widget)
        self.palette_scroll.setWidgetResizable(True)
        self.palette_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.palette_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.palette_scroll.setFixedWidth(PALETTE_SCROLL_WIDTH)

        content_layout.addWidget(self.palette_scroll)

        # --- Canvas Viewport ---
        content_layout.addWidget(self.canvas_view, 1)

        main_layout.addLayout(content_layout, 1)

    def set_presentation_mode(self, mode: bool):
        """Chuyển đổi giữa chế độ Thiết kế (Design Mode) và Trình chiếu / Tương tác (Presentation Mode)."""
        self.btnbar.setVisible(not mode)
        self.palette_scroll.setVisible(not mode)
        # Zoom bar KHONG bi an khi khoa workspace (Presentation Mode):
        # o mode nay workspace van zoom duoc (cuon chuot) nen thanh dieu
        # khien zoom phai luon nhin thay duoc - an no la khong nhat quan.
        self.canvas_scene.set_design_mode(not mode)

    def _add_tool(self, group: CollapsibleGroup, icon_id: str, key: str, tooltip_default: str) -> QToolButton:
        """Thêm công cụ vào nhóm, đưa vào nhóm nút độc quyền và gán sự kiện kích hoạt.

        Tooltip duoc rang buoc i18n (bind_tip) de tu dong dich lai khi hot-switch.
        """
        btn = group.add_tool(icon_id, tr(key, tooltip_default))
        bind_tip(btn, key, tooltip_default)
        self.tool_button_group.addButton(btn)
        btn.clicked.connect(lambda checked, tid=icon_id: self.canvas_scene.set_tool(tid))
        return btn

    def _on_tool_finished(self):
        """Tự động chuyển về Pointer khi đã đặt xong một Widget lên Canvas."""
        self.pointer_btn.setChecked(True)
        self.canvas_scene.set_tool(Icons.POINTER)

    def open_widget_control_center(self):
        """Mở cửa sổ Trung tâm điều khiển đối tượng (WidgetControlFrame - nút wccenter.gif)."""
        from util.task_progress import wait_cursor
        parent_win = self.window() or self
        with wait_cursor():
            if not hasattr(self, "_wc_frame") or self._wc_frame is None:
                from gui.widget_control_frame import WidgetControlFrame
                self._wc_frame = WidgetControlFrame(self.canvas_scene, parent_win)
            else:
                self._wc_frame.refresh_table()
        self._wc_frame.show()
        self._wc_frame.raise_()
        self._wc_frame.activateWindow()

    def open_group_frame(self):
        """Mở cửa sổ Quản lý nhóm đối tượng (GroupFrame - nút groups.gif)."""
        from util.task_progress import wait_cursor
        parent_win = self.window() or self
        with wait_cursor():
            if not hasattr(self, "_group_frame") or self._group_frame is None:
                from gui.group_frame import GroupFrame
                self._group_frame = GroupFrame(self.canvas_scene, parent_win)
            else:
                self._group_frame.refresh_table()
        self._group_frame.show()
        self._group_frame.raise_()
        self._group_frame.activateWindow()

    def open_event_board(self, owner_filter: str = ""):
        """Mo cua so Bang Su Kien Khong Code non-modal (EventBoardFrame)."""
        from PyQt6 import sip
        from util.task_progress import wait_cursor
        parent_win = self.window() or self
        sync_fn = getattr(parent_win, "sync_document_from_views", None)
        if callable(sync_fn):
            sync_fn()
        doc = getattr(self, "document", None) or getattr(parent_win, "document", None)
        engine = getattr(parent_win, "pme_engine", None)
        with wait_cursor():
            eb = getattr(self, "_event_board_frame", None)
            if eb is None or sip.isdeleted(eb):
                from gui.events.event_board_frame import EventBoardFrame
                self._event_board_frame = EventBoardFrame(
                    doc=doc, panel=self.canvas_scene, pme_engine=engine, parent=parent_win
                )
            else:
                self._event_board_frame.set_document(doc, panel=self.canvas_scene)
            if owner_filter:
                self._event_board_frame.set_owner_filter(owner_filter)
        self._event_board_frame.show()
        self._event_board_frame.raise_()
        self._event_board_frame.activateWindow()
        return self._event_board_frame

    def update_sim_status_badge(
        self, state: str, t=None, *, t_end=None, is_endless: bool = False, clear_time: bool = False
    ):
        """Cap nhat huy hieu trang thai Chay / Tam dung / Hoan tat / Phat lai tren goc canvas."""
        badge = getattr(self, "sim_status_badge", None)
        if badge is not None:
            badge.update_status(state, t=t, t_end=t_end, is_endless=is_endless, clear_time=clear_time)

    def update_sim_badge_time(self, t):
        badge = getattr(self, "sim_status_badge", None)
        if badge is not None:
            badge.update_time(t)

    def clear_canvas_trails(self):
        """Dọn sạch vệt quỹ đạo mô phỏng trên Canvas (ClearCanvasAction - nút clearcanvas.gif)."""
        removed = self.canvas_scene.clear_stamped_canvas()
        print(f"[ClearCanvas] Đã dọn sạch {removed} vệt quỹ đạo mô phỏng trên Canvas.")

    def set_model_in_animation(self, enabled: bool):
        """
        Ẩn / Hiện nhóm công cụ PM Widgets trên Tab Animation.
        Ánh xạ 1:1 từ GraphView.java: update(Observable, Object) -> modelButtons.setHidden(!show).
        """
        self.group_pm.setVisible(enabled)

    def is_model_in_animation(self) -> bool:
        """Kiểm tra trạng thái hiển thị của nhóm PM Widgets trên Tab Animation."""
        return not self.group_pm.isHidden()

    def set_document(self, doc, progress=None):
        """Gắn kết Document với GraphView, nạp các Widget Hoạt họa và đồng bộ cấu hình SettingsModel.

        progress (LoadProgress, tuy chon): bao cao tien do + kiem tra Huy khi dung widget.
        """
        self.document = doc
        self.canvas_scene.document = doc
        self.canvas_scene.reset_for_document()
        self.animation_widgets = []
        if not doc:
            return

        if hasattr(doc, "settings") and doc.settings:
            self.set_model_in_animation(doc.settings.model_in_animation)

        from model.widget_model import WidgetModel

        self.animation_widgets = []
        unmapped = []
        for anim in getattr(doc, "animation_elements", []):
            if progress is not None and progress.tick():
                break
            raw_cls = anim.get(ATTR_CLASS) or anim.get(ATTR_CLASS_NAME) or ""
            cls_name = raw_cls.split(".")[-1] if raw_cls else ""
            w_cls = JAVA_CLASS_TO_WIDGET.get(cls_name)
            if w_cls:
                wm = WidgetModel(name=anim.get(ATTR_NAME, ""))
                wm.doc = doc
                for k, v in anim.items():
                    wm.put(k, v)
                w = w_cls(wm)
                # Tuong thich nguoc: sinh term tu du lieu attach cu cho widget
                # 2 diem mut (Arrow/Vector/Spring/Bar) chua co term.
                if hasattr(w, "p_from"):
                    _synthesize_endpoint_terms(wm)
                w.doc = doc
                w._anim_dict = anim
                w.update_from_model()
                z = wm.get_int(ATTR_ZORDER, None)
                if z is not None:
                    w.setZValue(-float(z))
                if wm.contains(ATTR_HIDDEN):
                    w.setVisible(wm.get_int(ATTR_HIDDEN, 0) == 0)
                self.canvas_scene.addItem(w)
                self.animation_widgets.append(w)
            elif cls_name:
                # Khong co lop Widget cho ten class nay -> doi tuong bi bo qua.
                # Canh bao (khong im lang nhu truoc) theo guong JPAKMA EventLog.
                unmapped.append(cls_name)

        if unmapped:
            print("[Animation] Bo qua doi tuong khong co lop Widget tuong thich: "
                  + ", ".join(sorted(set(unmapped))))

        # Các widget lưu tọa độ theo giá trị world của coordsys (ChainVector/MultiVector)
        # cần tính lại sau khi toàn bộ CoordinateWidget/GraphWidget đã nằm trên Scene.
        from util import scene_index
        from util.constants import ATTR_COORDSYS
        scene_index.invalidate(self.canvas_scene)
        for w in self.animation_widgets:
            if hasattr(w, "is_point_only_widget") and w.is_point_only_widget():
                mdl = getattr(w, "model", None)
                if mdl is not None and (mdl.get(ATTR_COORDSYS) or mdl.get("coordSys")):
                    w._in_init = True
                    try:
                        w.update_from_model()
                    finally:
                        w._in_init = False
                    if mdl.contains(ATTR_HIDDEN):
                        w.setVisible(mdl.get_int(ATTR_HIDDEN, 0) == 0)

        self.canvas_scene.set_design_mode(True)
        if getattr(self, "_event_board_frame", None) is not None:
            self._event_board_frame.set_document(doc, panel=self.canvas_scene)
        self.canvas_view.center_on_content()
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, self.canvas_view.center_on_content)

