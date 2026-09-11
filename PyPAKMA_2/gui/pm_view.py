"""
Ánh xạ từ PMView.java (Tab Model).
Bao gồm:
  - ButtonBar trên: Nút Delete All, Toggle Grid.
  - Toolbar dọc trái: 10 công cụ (Pointer, Effect Arrow, 8 PM Widgets).
  - Canvas phải: Không gian đồ họa WidgetPanel và WidgetView với Pan/Zoom/Select.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                              QToolBar, QScrollArea)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QActionGroup

from util.constants import (BUTTONBAR_ICON_SIZE, PALETTE_ICON_SIZE,
                            PALETTE_SCROLL_MAX_WIDTH,
                            MODEL_CANVAS_WIDTH, MODEL_CANVAS_HEIGHT)
from util.resource_manager import Icons, get_icon
from gui.widget import WidgetPanel, WidgetView


class PMView(QWidget):
    """
    Ánh xạ từ PMView.java (Tab Model).
    Quản lý mô hình vật lý với hệ thống Canvas WidgetPanel, Camera Viewport WidgetView,
    thanh công cụ ButtonBar và Palette công cụ mô hình.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.design_buttons = []
        self.tool_actions = {}
        self.init_ui()

    @property
    def panel(self):
        """Trả về WidgetPanel của Tab Model."""
        return self.canvas_scene

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ========== 1. KHỞI TẠO CANVAS & VIEWPORT TRƯỚC ==========
        self.canvas_scene = WidgetPanel(width=MODEL_CANVAS_WIDTH, height=MODEL_CANVAS_HEIGHT)
        self.canvas_view = WidgetView(self.canvas_scene)

        # ========== 2. BUTTON BAR (Thanh ngang phía trên) ==========
        btnbar = QToolBar("Model Buttons")
        btnbar.setIconSize(QSize(BUTTONBAR_ICON_SIZE, BUTTONBAR_ICON_SIZE))
        btnbar.setMovable(False)

        act_trash = btnbar.addAction(get_icon(Icons.TRASH), "Delete All")
        act_trash.setToolTip("Delete all objects on this panel")
        act_trash.triggered.connect(self.canvas_scene.delete_all)
        self.design_buttons.append(act_trash)

        act_grid = btnbar.addAction(get_icon(Icons.GRID), "Toggle Grid")
        act_grid.setToolTip("Toggle grid")
        act_grid.setCheckable(True)
        act_grid.setChecked(True)
        act_grid.toggled.connect(self.canvas_scene.toggle_grid)
        self.design_buttons.append(act_grid)

        main_layout.addWidget(btnbar)

        # ========== 3. CONTENT AREA (Toolbar dọc trái + Canvas phải) ==========
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # --- Toolbar dọc bên trái (Palette Model Tools) ---
        toolbar = QToolBar("Model Tools")
        toolbar.setOrientation(Qt.Orientation.Vertical)
        toolbar.setIconSize(QSize(PALETTE_ICON_SIZE, PALETTE_ICON_SIZE))
        toolbar.setMovable(False)

        self.tool_group = QActionGroup(self)
        self.tool_group.setExclusive(True)

        # Pointer
        self.pointer_act = toolbar.addAction(get_icon(Icons.POINTER), "Pointer")
        self.pointer_act.setToolTip("Selection tool")
        self.pointer_act.setCheckable(True)
        self.pointer_act.setChecked(True)
        self.tool_group.addAction(self.pointer_act)
        self.tool_actions[Icons.POINTER] = self.pointer_act
        self.pointer_act.triggered.connect(lambda: self.canvas_scene.set_tool(Icons.POINTER))

        # Effect Arrow
        arrow_act = toolbar.addAction(get_icon(Icons.PM_EFFECT_ARROW), "Effect Arrow")
        arrow_act.setToolTip("Effect Arrow")
        arrow_act.setCheckable(True)
        self.tool_group.addAction(arrow_act)
        self.tool_actions[Icons.PM_EFFECT_ARROW] = arrow_act
        arrow_act.triggered.connect(lambda: self.canvas_scene.set_tool(Icons.PM_EFFECT_ARROW))

        toolbar.addSeparator()

        # Tất cả PM Widget tools (Ánh xạ từ dòng 63-101 của PMView.java)
        pm_items = [
            (Icons.PM_CONSTANT,    "Constant Widget"),
            (Icons.PM_FUNCTION,    "Function Widget"),
            (Icons.PM_ACCUMULATE,  "Cumulate Widget"),
            (Icons.PM_VARIATION,   "Variation Widget"),
            (Icons.PM_MEASURE,     "Measure Widget"),
            (Icons.PM_ADOPT,       "Adopt Widget"),
            (Icons.PM_STEER,       "Steer Widget"),
            (Icons.PM_TRIGGER,     "Trigger Widget"),
        ]
        for icon_id, tip in pm_items:
            act = toolbar.addAction(get_icon(icon_id), tip)
            act.setToolTip(tip)
            act.setCheckable(True)
            self.tool_group.addAction(act)
            self.tool_actions[icon_id] = act
            # Kết nối sự kiện khi chọn công cụ trên Palette
            act.triggered.connect(self._make_tool_trigger(icon_id))

        # Khi hoàn thành tạo Widget hoặc Arrow -> Tự động quay về công cụ Pointer
        self.canvas_scene.tool_finished.connect(self._on_tool_finished)

        # Bọc toolbar dọc trong ScrollArea
        scroll = QScrollArea()
        scroll.setObjectName("PaletteScrollArea")
        scroll.setWidget(toolbar)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setMaximumWidth(PALETTE_SCROLL_MAX_WIDTH)

        content_layout.addWidget(scroll)

        # --- Canvas Viewport ---
        content_layout.addWidget(self.canvas_view, 1)

        main_layout.addLayout(content_layout, 1)

    def _make_tool_trigger(self, tool_id: str):
        """Tạo hàm closure gắn mã công cụ tương ứng."""
        return lambda checked=True: self.canvas_scene.set_tool(tool_id)

    def _on_tool_finished(self):
        """Tự động chuyển về công cụ Pointer khi đặt xong Node/Arrow."""
        self.pointer_act.setChecked(True)
        self.canvas_scene.set_tool(Icons.POINTER)
