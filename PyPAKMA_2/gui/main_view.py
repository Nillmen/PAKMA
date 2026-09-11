from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTabWidget, QToolBar)
from PyQt6.QtCore import QSize

from gui.graph_view import GraphView
from gui.pm_view import PMView
from gui.script_view import ScriptView
from gui.dlg.project_options_dialog import ProjectOptionsDialog
from gui.action import (
    UndoAction, RedoAction, CutAction, CopyAction, PasteAction,
    DuplicateAction, DeleteAction, SelectAllAction
)
from model.document import Document
from util.constants import MAIN_TOOLBAR_ICON_SIZE
from util.resource_manager import Icons, get_icon


class MainView(QWidget):
    """
    Ánh xạ từ MainView.java.
    Quản lý JTabbedPane (3 tab: Animation, Model, Script) + Toolbar chính trên cùng.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.document = Document()
        self.current_view = None
        self.views = []

        # Các tham chiếu nút đặc biệt (sẽ ẩn hiện theo context)
        self.run_button = None
        self.pause_button = None
        self.font_button = None
        self.compile_button = None
        self.snapshot_action = None
        self.design_buttons = []  # dsgnButtons trong Java
        
        # Khởi tạo các Action chuẩn hóa kế thừa ActionStrategy
        self.undo_action = UndoAction(self, panel_provider=self.get_current_panel)
        self.redo_action = RedoAction(self, panel_provider=self.get_current_panel)
        self.cut_action = CutAction(self, panel_provider=self.get_current_panel)
        self.copy_action = CopyAction(self, panel_provider=self.get_current_panel)
        self.paste_action = PasteAction(self, panel_provider=self.get_current_panel)
        self.duplicate_action = DuplicateAction(self, panel_provider=self.get_current_panel)
        self.delete_action = DeleteAction(self, panel_provider=self.get_current_panel)
        self.select_all_action = SelectAllAction(self, panel_provider=self.get_current_panel)

        for act in (self.undo_action, self.redo_action, self.cut_action, self.copy_action,
                    self.paste_action, self.duplicate_action, self.delete_action, self.select_all_action):
            self.addAction(act)

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ========== 1. TOOLBAR (Thanh công cụ ngang trên cùng) ==========
        # Ánh xạ từ createButtonBar() trong MainView.java (dòng 81-181)
        self.toolbar = self.create_button_bar()
        layout.addWidget(self.toolbar)

        # ========== 2. TABBED PANE (3 Tab chính) ==========
        self.tabbed_pane = QTabWidget()
        layout.addWidget(self.tabbed_pane)

        # Tab 0: Animation (GraphView)
        self.graph_view = GraphView(self)
        self.graph_view.set_document(self.document)
        self.views.append(self.graph_view)
        self.tabbed_pane.addTab(self.graph_view, 
                                get_icon(Icons.TAB_ANIMATION),
                                "Animation")
        self.tabbed_pane.setTabToolTip(0, "Graphical representation")

        # Tab 1: Model (PMView)
        self.pm_view = PMView(self)
        self.views.append(self.pm_view)
        self.tabbed_pane.addTab(self.pm_view, 
                                get_icon(Icons.TAB_MODEL),
                                "Model")
        self.tabbed_pane.setTabToolTip(1, "Physical model")

        # Tab 2: Script (ScriptView)
        self.script_view = ScriptView(self)
        self.views.append(self.script_view)
        self.tabbed_pane.addTab(self.script_view,
                                get_icon(Icons.TAB_SCRIPT),
                                "Script")
        self.tabbed_pane.setTabToolTip(2, "PASCL script")

        # Mặc định chọn Tab Animation
        self.tabbed_pane.setCurrentIndex(0)

        # Bắt sự kiện chuyển Tab (Giống TabListener trong Java)
        self.tabbed_pane.currentChanged.connect(self.on_tab_changed)
        # Khởi tạo trạng thái ban đầu và kết nối Undo/Redo cho Tab 0
        self.on_tab_changed(0)

    def create_button_bar(self):
        """
        Ánh xạ 1:1 từ MainView.java -> createButtonBar() (dòng 81-181).
        Thứ tự các nút CHÍNH XÁC theo thứ tự xuất hiện trong mã Java.
        Sử dụng hằng số định danh từ lớp Icons (Resource Manager).
        """
        toolbar = QToolBar("Main Toolbar")
        toolbar.setIconSize(QSize(MAIN_TOOLBAR_ICON_SIZE, MAIN_TOOLBAR_ICON_SIZE))
        toolbar.setMovable(False)

        # --- exit ---
        act = toolbar.addAction(get_icon(Icons.EXIT), "Exit")
        act.setToolTip("Closes this application")
        toolbar.addSeparator()

        # --- locked (Mode toggle) ---
        act = toolbar.addAction(get_icon(Icons.LOCKED), "Toggle Mode")
        act.setToolTip("Toggle presentation/design mode")
        self.design_buttons.append(act)
        toolbar.addSeparator()

        # --- new ---
        act = toolbar.addAction(get_icon(Icons.NEW), "New")
        act.setToolTip("Create new project")
        self.design_buttons.append(act)

        # --- load ---
        act = toolbar.addAction(get_icon(Icons.LOAD), "Open")
        act.setToolTip("Open existing project")

        # --- save ---
        act = toolbar.addAction(get_icon(Icons.SAVE), "Save")
        act.setToolTip("Save current project")
        self.design_buttons.append(act)
        toolbar.addSeparator()

        # --- Compile (Chỉ hiện ở tab Script) ---
        self.compile_button = toolbar.addAction(
            get_icon(Icons.COMPILE), "Compile")
        self.compile_button.setToolTip("Compile")
        self.design_buttons.append(self.compile_button)

        # --- prjoptions ---
        act = toolbar.addAction(get_icon(Icons.PRJ_OPTIONS), "Project Options")
        act.setToolTip("Change project options")
        act.triggered.connect(self.open_project_options)
        self.design_buttons.append(act)

        # --- measlesetup ---
        act = toolbar.addAction(get_icon(Icons.MEASLE_SETUP), "Measle Setup")
        act.setToolTip("Setup measurement sources")

        # --- eventlog ---
        act = toolbar.addAction(get_icon(Icons.EVENT_LOG), "Event Log")
        act.setToolTip("Open event log")
        self.design_buttons.append(act)

        # --- snapshot ---
        self.snapshot_action = toolbar.addAction(
            get_icon(Icons.SNAPSHOT), "Snapshot")
        self.snapshot_action.setToolTip("Take a SVG snapshot of the visible panel")

        # --- Font (Chỉ hiện ở tab Script) ---
        self.font_button = toolbar.addAction(
            get_icon(Icons.FONT), "Font")
        self.font_button.setToolTip("Choose display font")
        self.design_buttons.append(self.font_button)
        toolbar.addSeparator()

        # --- run ---
        self.run_button = toolbar.addAction(
            get_icon(Icons.RUN), "Run")
        self.run_button.setToolTip("Run script")

        # --- pause ---
        self.pause_button = toolbar.addAction(
            get_icon(Icons.PAUSE), "Pause")
        self.pause_button.setToolTip("Pause script")
        self.pause_button.setEnabled(False)
        toolbar.addSeparator()

        # --- Copy ---
        toolbar.addAction(self.copy_action)
        self.design_buttons.append(self.copy_action)

        # --- Cut ---
        toolbar.addAction(self.cut_action)
        self.design_buttons.append(self.cut_action)

        # --- Paste ---
        toolbar.addAction(self.paste_action)
        self.design_buttons.append(self.paste_action)

        # --- Undo ---
        toolbar.addAction(self.undo_action)
        self.design_buttons.append(self.undo_action)

        # --- Redo ---
        toolbar.addAction(self.redo_action)
        self.design_buttons.append(self.redo_action)
        toolbar.addSeparator()

        # --- Help ---
        act = toolbar.addAction(get_icon(Icons.HELP), "Help")
        act.setToolTip("Show help")

        return toolbar

    def get_current_panel(self):
        """Lấy WidgetPanel của View đang hoạt động (GraphView hoặc PMView)."""
        if self.current_view and hasattr(self.current_view, "panel"):
            return self.current_view.panel
        return None

    def update_buttons(self):
        """
        Ánh xạ từ MainView.java -> updateButtons() (dòng 186-202).
        fontButton và compileButton chỉ hiển thị khi currentView là ScriptView.
        """
        is_script = isinstance(self.current_view, ScriptView)
        if self.font_button:
            self.font_button.setVisible(is_script)
        if self.compile_button:
            self.compile_button.setVisible(is_script)

    def on_tab_changed(self, index):
        """
        Ánh xạ từ TabListener (inner class) trong MainView.java.
        Được gọi mỗi khi người dùng nhấn vào tab khác.
        Tự động chuyển giao kết nối Undo/Redo tới CommandProcessor của Tab đang chọn (Per-View Undo).
        """
        if 0 <= index < len(self.views):
            self.current_view = self.views[index]
        else:
            self.current_view = None

        # Đồng bộ CommandProcessor cho UndoAction / RedoAction theo Tab hiện tại
        active_panel = self.get_current_panel()
        processor = getattr(active_panel, "command_processor", None) if active_panel else None
        self.undo_action.attach_processor(processor)
        self.redo_action.attach_processor(processor)

        self.update_buttons()

    def open_project_options(self):
        """Mở hộp thoại cấu hình dự án (ProjectOptionsDialog - nút prjoptions.gif)."""
        if not hasattr(self, "document") or self.document is None:
            self.document = Document()
        dlg = ProjectOptionsDialog(self.document.settings, self, on_saved=self._on_project_options_saved)
        dlg.exec()

    def _on_project_options_saved(self, settings):
        """Đồng bộ các thiết lập từ SettingsModel sang các View."""
        if hasattr(self, "graph_view") and self.graph_view:
            self.graph_view.set_model_in_animation(settings.model_in_animation)

    def set_document(self, doc: Document):
        """Thiết lập tài liệu Document hiện tại và đồng bộ sang các Tab."""
        self.document = doc
        if hasattr(self, "graph_view") and self.graph_view:
            self.graph_view.set_document(doc)

