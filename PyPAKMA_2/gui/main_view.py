import os
import time
from PyQt6 import sip
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QToolBar, QSizePolicy,
    QApplication, QSlider, QComboBox, QToolButton, QFrame, QLabel, QPushButton,
    QMenu, QMessageBox
)
from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QAction

from gui.graph_view import GraphView
from gui.pme_view_bridge import PMEViewBridge
from gui.pm_view import PMView
from gui.script_view import ScriptView
from gui.util import file_dialog
from gui.dlg.project_options_dialog import ProjectOptionsDialog
from gui.dlg.measle_setup_dialog import MeasleSetupDialog
from gui.action import (
    UndoAction, RedoAction, CutAction, CopyAction, PasteAction,
    DuplicateAction, DeleteAction, SelectAllAction
)
from gui.action.run_action import (
    RunSimulationAction, PauseSimulationAction, StepSimulationAction,
    ReplaySimulationAction, ResetSimulationAction
)
from pme.pme_engine import PMEEngine
from pme.pms_script_generator import PMScriptGenerator
from model.document import Document
from model.notification_center import NotificationCenter
from util.constants import (
    MAIN_TOOLBAR_ICON_SIZE, FILE_DIALOG_FILTER_PROJECTS, FILE_DIALOG_FILTER_SAVE,
    ATTR_AUTO_SCRIPT,
    SAVE_PROGRESS_THRESHOLD, SAVE_PROGRESS_LABEL,
    SAVE_PROGRESS_CANCEL_TEXT, SAVE_PROGRESS_TITLE
)
from util.resource_manager import Icons, get_icon
from util.i18n import tr, bind_text, bind_tip, I18nManager
from util.app_settings import AppSettings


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
        # Danh sach chuoi giao dien (Action/nhan tab) gan voi khoa i18n de hot-switch khong khoi dong lai.
        self._translatable_actions = []  # list[(action, text_key, text_default, tip_key, tip_default)]
        self._translatable_tabs = []     # list[(index, text_key, text_default, tip_key, tip_default)]
        
        # Khởi tạo PMEEngine và các Action mô phỏng vật lý (Phase 6 - PME)
        self.pme_engine = PMEEngine.get_instance(self.document)
        self.pme_engine.attach_view(PMEViewBridge(self))
        self.pme_engine.state_changed.connect(self._on_sim_state_changed)
        self.pme_engine.step_dispatched.connect(self._on_sim_step_badge)
        self.pme_engine.script_error.connect(self._on_script_error)
        self.pme_engine.script_output.connect(self._on_script_output)
        self.pme_engine.rule_message.connect(self._on_rule_message)
        self.is_presentation_mode = False
        self.mode_action = None
        self.new_action = None
        self.open_action = None
        self.help_action = None
        self.save_action = None
        self.save_as_action = None
        self._quick_start_dismissed = False
        self._non_cmd_dirty = False
        self._syncing_cmd_dirty = False

        self.run_action = RunSimulationAction(self.pme_engine, self)
        self.pause_action = PauseSimulationAction(self.pme_engine, self)
        self.step_action = StepSimulationAction(self.pme_engine, self)
        self.replay_action = ReplaySimulationAction(self.pme_engine, self)
        self.reset_action = ResetSimulationAction(self.pme_engine, self)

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
                    self.paste_action, self.duplicate_action, self.delete_action, self.select_all_action,
                    self.run_action, self.pause_action, self.step_action, self.replay_action, self.reset_action):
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

        # ---- Thanh phat lai (Reproduktion): chi hien khi engine dang REPLAYING.
        self.replay_bar = self.create_replay_bar()
        layout.addWidget(self.replay_bar)

        # ---- Banner bao loi runtime chung (hien ca khi tab Script dang an - P4).
        self.runtime_error_bar = self._create_runtime_error_bar()
        layout.addWidget(self.runtime_error_bar)

        # ---- Banner thong bao su kien tu Event Board (ACTION_SHOW_MESSAGE).
        self.rule_message_bar = self._create_rule_message_bar()
        layout.addWidget(self.rule_message_bar)

        # ---- Thanh goi y bat dau nhanh cho du an trong (an tu dong khi co vat hoac dong).
        self.quick_start_banner = self._create_quick_start_banner()
        layout.addWidget(self.quick_start_banner)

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
        self._translatable_tabs.append(
            (0, "ui.tab_animation", "Animation", "ui.tab_animation_tip", "Graphical representation"))

        # Tab 1: Model (PMView)
        self.pm_view = PMView(self)
        self.pm_view.set_document(self.document)
        self.views.append(self.pm_view)
        self.tabbed_pane.addTab(self.pm_view, 
                                get_icon(Icons.TAB_MODEL),
                                "Model")
        self.tabbed_pane.setTabToolTip(1, "Physical model")
        self._translatable_tabs.append(
            (1, "ui.tab_model", "Model", "ui.tab_model_tip", "Physical model"))

        # Tab 2: Script (ScriptView)
        self.script_view = ScriptView(self)
        self.script_view.set_document(self.document)
        self.views.append(self.script_view)
        self.tabbed_pane.addTab(self.script_view,
                                get_icon(Icons.TAB_SCRIPT),
                                "Script")
        self.tabbed_pane.setTabToolTip(2, "PASCL script")
        self._translatable_tabs.append(
            (2, "ui.tab_script", "Script", "ui.tab_script_tip", "PASCL script"))

        # Mặc định chọn Tab Animation
        self.tabbed_pane.setCurrentIndex(0)

        # Bắt sự kiện chuyển Tab (Giống TabListener trong Java)
        self.tabbed_pane.currentChanged.connect(self.on_tab_changed)
        # Noi signal selection (canvas) / trang thai soan thao (Script) de cac nut
        # Copy/Cut/Paste... cap nhat truc tiep, khong giu trang thai cu.
        self._wire_toolbar_state()
        self._wire_dirty_tracking()
        # Khởi tạo trạng thái ban đầu và kết nối Undo/Redo cho Tab 0
        self.on_tab_changed(0)
        self.refresh_quick_start_banner()

        # Dang ky nhan ban vao I18nManager de toan bo chuoi chrome duoc dich lai
        # truc tiep khi nguoi dung doi ngon ngu (KHONG can khoi dong lai ung dung).
        I18nManager.get_instance().register_retranslate_target(self)

        # Ap dung tuy chon an/hien tab Script theo AppSettings va nghe thay doi live
        self._apply_script_tab_visibility()
        AppSettings.get_instance().changed.connect(self._on_app_setting_changed)

    def _create_runtime_error_bar(self) -> QFrame:
        """Banner bao loi runtime PASCL/mo phong hien ngay tren MainView (khong phu thuoc tab Script)."""
        bar = QFrame(self)
        bar.setObjectName("RuntimeErrorBanner")
        hl = QHBoxLayout(bar)
        hl.setContentsMargins(10, 4, 10, 4)
        hl.setSpacing(8)
        self._lbl_runtime_error = QLabel("", bar)
        self._lbl_runtime_error.setWordWrap(True)
        btn_close = QPushButton("×", bar)
        btn_close.setFixedWidth(24)
        btn_close.clicked.connect(bar.hide)
        hl.addWidget(self._lbl_runtime_error, 1)
        hl.addWidget(btn_close)
        bar.setVisible(False)
        return bar

    def _create_rule_message_bar(self) -> QFrame:
        """Banner thông báo nổi từ hành động Show message của Event Board."""
        from PyQt6.QtCore import QTimer
        bar = QFrame(self)
        bar.setObjectName("RuleMessageBanner")
        hl = QHBoxLayout(bar)
        hl.setContentsMargins(10, 5, 10, 5)
        hl.setSpacing(8)
        self._lbl_rule_message = QLabel("", bar)
        self._lbl_rule_message.setWordWrap(True)
        btn_close = QPushButton("×", bar)
        btn_close.setFixedWidth(24)
        btn_close.clicked.connect(bar.hide)
        hl.addWidget(self._lbl_rule_message, 1)
        hl.addWidget(btn_close)
        bar.setVisible(False)
        self._rule_msg_timer = QTimer(self)
        self._rule_msg_timer.setSingleShot(True)
        self._rule_msg_timer.timeout.connect(bar.hide)
        return bar

    def _create_quick_start_banner(self) -> QFrame:
        """Thanh huong dan bat dau nhanh cho nguoi moi (chi hien khi du an dang trong)."""
        bar = QFrame(self)
        bar.setObjectName("QuickStartBanner")
        hl = QHBoxLayout(bar)
        hl.setContentsMargins(10, 4, 10, 4)
        hl.setSpacing(8)
        self._lbl_quick_start = QLabel(
            tr(
                "ui.quick_start_hint",
                "Quick start: 1. Open a sample (.pap, Ctrl+O) or pick a tool on the left → 2. Double-click an object to edit properties → 3. Press Run (F9).",
            ),
            bar,
        )
        self._lbl_quick_start.setWordWrap(True)
        self._btn_quick_start_guide = QPushButton(
            tr("ui.quick_start_btn", "Quick Guide..."), bar
        )
        self._btn_quick_start_guide.setObjectName("QuickStartGuideBtn")
        self._btn_quick_start_guide.setToolTip(
            tr("ui.quick_start_btn_tip", "Open the step-by-step Quick Start guide in Documentation")
        )
        self._btn_quick_start_guide.clicked.connect(self._open_quick_start_guide)
        btn_close = QPushButton("×", bar)
        btn_close.setFixedWidth(24)
        btn_close.setToolTip(tr("ui.quick_start_dismiss_tip", "Hide this hint"))
        btn_close.clicked.connect(self._dismiss_quick_start_banner)
        self._btn_quick_start_close = btn_close
        hl.addWidget(self._lbl_quick_start, 1)
        hl.addWidget(self._btn_quick_start_guide, 0)
        hl.addWidget(btn_close, 0)
        return bar

    def _open_quick_start_guide(self):
        from gui.dlg.help_viewer import DocumentViewerDialog
        DocumentViewerDialog.open_documentation(self, initial_topic="quickstart")

    def _dismiss_quick_start_banner(self):
        self._quick_start_dismissed = True
        if getattr(self, "quick_start_banner", None) is not None:
            self.quick_start_banner.setVisible(False)

    def _is_workspace_empty(self) -> bool:
        from gui.widget.widget import Widget
        for view_attr in ("graph_view", "pm_view"):
            v = getattr(self, view_attr, None)
            sc = getattr(v, "canvas_scene", None) if v is not None else None
            if sc is not None and not sip.isdeleted(sc):
                if any(isinstance(it, Widget) for it in sc.items()):
                    return False
        doc = getattr(self, "document", None)
        if doc is not None:
            if getattr(doc, "animation_elements", None):
                return False
            model = getattr(doc, "model", None)
            if model is not None and getattr(model, "widgets", None):
                return False
        return True

    def refresh_quick_start_banner(self):
        """Chi hien thanh Quick Start khi du an trong, chua bi dong va khong o Presentation Mode."""
        bar = getattr(self, "quick_start_banner", None)
        if bar is None or sip.isdeleted(bar):
            return
        should_show = (
            not self._quick_start_dismissed
            and not getattr(self, "is_presentation_mode", False)
            and self._is_workspace_empty()
        )
        bar.setVisible(should_show)

    def _on_rule_message(self, text: str, duration_s: float = 2.5):
        """Hiển thị thông báo nổi trên khung chính khi Event Board chạy ACTION_SHOW_MESSAGE."""
        bar = getattr(self, "rule_message_bar", None)
        lbl = getattr(self, "_lbl_rule_message", None)
        if bar is None or lbl is None:
            return
        msg = str(text or "").strip()
        if not msg:
            bar.hide()
            return
        lbl.setText(msg)
        bar.setVisible(True)
        timer = getattr(self, "_rule_msg_timer", None)
        if timer is not None:
            timer.stop()
            if duration_s and duration_s > 0.0:
                timer.start(int(round(duration_s * 1000.0)))

    def _on_app_setting_changed(self, key: str):
        if sip.isdeleted(self):
            return
        from util.app_settings import (
            KEY_SHOW_SCRIPT_TAB, KEY_ELEMENT_NAME_COLOR, KEY_POINT_MARKER_COLOR,
        )
        if key == KEY_SHOW_SCRIPT_TAB:
            self._apply_script_tab_visibility()
        elif key in (KEY_ELEMENT_NAME_COLOR, KEY_POINT_MARKER_COLOR):
            for view_attr in ("graph_view", "pm_view"):
                v = getattr(self, view_attr, None)
                sc = getattr(v, "canvas_scene", None) if v is not None else None
                if sc is not None:
                    if key == KEY_POINT_MARKER_COLOR and hasattr(sc, "sync_point_markers"):
                        sc.sync_point_markers()
                    sc.update()

    def _apply_script_tab_visibility(self):
        if sip.isdeleted(self) or not hasattr(self, "tabbed_pane"):
            return
        show = AppSettings.get_instance().show_script_tab()
        if self.tabbed_pane.count() > 2:
            if not show and self.tabbed_pane.currentIndex() == 2:
                self.tabbed_pane.setCurrentIndex(0)
            self.tabbed_pane.setTabVisible(2, show)
            if show and hasattr(self, "script_view") and hasattr(self.script_view, "set_editing_enabled"):
                # Mỗi lần bật hiển thị tab Script -> mặc định khóa chỉ đọc để an toàn
                self.script_view.set_editing_enabled(False)

    def retranslate_ui(self):
        """Dich lai toan bo chuoi giao dien cua MainView (toolbar + nhan tab) theo ngon ngu hien hanh.

        Duoc I18nManager goi luc khoi dong va moi khi language_changed duoc phat.
        """
        for action, text_key, text_default, tip_key, tip_default in self._translatable_actions:
            try:
                action.setText(tr(text_key, text_default))
                if tip_key:
                    action.setToolTip(tr(tip_key, tip_default or ""))
            except (RuntimeError, Exception):
                pass  # Action co the bi huy ben duoi (C++ object deleted)
        if hasattr(self, "tabbed_pane"):
            for index, text_key, text_default, tip_key, tip_default in self._translatable_tabs:
                self.tabbed_pane.setTabText(index, tr(text_key, text_default))
                if tip_key:
                    self.tabbed_pane.setTabToolTip(index, tr(tip_key, tip_default or ""))
        if getattr(self, "_lbl_quick_start", None) is not None:
            self._lbl_quick_start.setText(
                tr(
                    "ui.quick_start_hint",
                    "Quick start: 1. Open a sample (.pap, Ctrl+O) or pick a tool on the left → 2. Double-click an object to edit properties → 3. Press Run (F9).",
                )
            )
        if getattr(self, "_btn_quick_start_guide", None) is not None:
            self._btn_quick_start_guide.setText(tr("ui.quick_start_btn", "Quick Guide..."))
            self._btn_quick_start_guide.setToolTip(
                tr("ui.quick_start_btn_tip", "Open the step-by-step Quick Start guide in Documentation")
            )
        if getattr(self, "_btn_quick_start_close", None) is not None:
            self._btn_quick_start_close.setToolTip(tr("ui.quick_start_dismiss_tip", "Hide this hint"))
        self._sync_mode_action()

    def create_button_bar(self):
        """
        Thanh công cụ chính phân nhóm theo luồng làm việc:
          [File & Export] | [Undo/Redo] | [Clipboard] | [Project & Diagnostics]
          | [Simulation Controls] [Script-only]  <spacer>  [Mode] | [Settings, Help] | [Exit]
        """
        toolbar = QToolBar("Main Toolbar")
        toolbar.setIconSize(QSize(MAIN_TOOLBAR_ICON_SIZE, MAIN_TOOLBAR_ICON_SIZE))
        toolbar.setMovable(False)

        def reg(action, text_key, text_default, tip_key=None, tip_default=None):
            """Ghi nhat chuoi cua Action gan voi khoa i18n de hot-switch ve sau."""
            self._translatable_actions.append(
                (action, text_key, text_default, tip_key, tip_default))
            return action

        # ========== 1. FILE & EXPORT ==========
        # --- new ---
        act = toolbar.addAction(get_icon(Icons.NEW), tr("ui.new", "New"))
        act.setToolTip(tr("ui.new_tip", "Create new project [Ctrl+N]"))
        act.setShortcut("Ctrl+N")
        reg(act, "ui.new", "New", "ui.new_tip", "Create new project [Ctrl+N]")
        act.triggered.connect(self.request_new_project)
        self.new_action = act
        self.design_buttons.append(act)

        # --- load ---
        act = toolbar.addAction(get_icon(Icons.LOAD), tr("ui.open", "Open"))
        act.setToolTip(tr("ui.open_tip", "Open existing project [Ctrl+O]"))
        act.setShortcut("Ctrl+O")
        reg(act, "ui.open", "Open", "ui.open_tip", "Open existing project [Ctrl+O]")
        act.triggered.connect(self.open_file_dialog)
        self.open_action = act

        # --- save (Ctrl+S) + menu xo xuong Save As (Ctrl+Shift+S) ---
        self.save_action = toolbar.addAction(get_icon(Icons.SAVE), tr("ui.save", "Save"))
        self.save_action.setToolTip(tr("ui.save_tip", "Save project [Ctrl+S]"))
        self.save_action.setShortcut("Ctrl+S")
        reg(self.save_action, "ui.save", "Save", "ui.save_tip", "Save project [Ctrl+S]")
        self.save_action.triggered.connect(self.save_file)
        self.design_buttons.append(self.save_action)

        self.save_as_action = QAction(get_icon(Icons.SAVE), tr("ui.save_as", "Save As..."), self)
        self.save_as_action.setToolTip(
            tr("ui.save_as_tip", "Save project to a new .pap or .xml file [Ctrl+Shift+S]")
        )
        self.save_as_action.setShortcut("Ctrl+Shift+S")
        reg(
            self.save_as_action,
            "ui.save_as",
            "Save As...",
            "ui.save_as_tip",
            "Save project to a new .pap or .xml file [Ctrl+Shift+S]",
        )
        self.save_as_action.triggered.connect(self.save_file_as)
        self.addAction(self.save_as_action)
        self.design_buttons.append(self.save_as_action)

        save_menu = QMenu(self)
        act_menu_save = QAction(get_icon(Icons.SAVE), tr("ui.save", "Save"), save_menu)
        act_menu_save.setShortcut("Ctrl+S")
        act_menu_save.setShortcutContext(Qt.ShortcutContext.WidgetShortcut)
        reg(act_menu_save, "ui.save", "Save", None, None)
        act_menu_save.triggered.connect(self.save_file)
        save_menu.addAction(act_menu_save)
        save_menu.addAction(self.save_as_action)
        self.save_action.setMenu(save_menu)
        save_btn = toolbar.widgetForAction(self.save_action)
        if isinstance(save_btn, QToolButton):
            save_btn.setObjectName("SaveSplitButton")
            save_btn.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)

        # --- print (in cua so dang hien thi, giong PAKMA 2002) ---
        act = toolbar.addAction(get_icon(Icons.PRINT), tr("ui.print", "Print"))
        act.setToolTip(tr("ui.print_tip", "Print the active window [Ctrl+P]"))
        act.setShortcut("Ctrl+P")
        reg(act, "ui.print", "Print", "ui.print_tip", "Print the active window [Ctrl+P]")
        act.triggered.connect(self.print_active_window)

        # --- snapshot (xuat anh SVG cua canvas Animation/Model) ---
        self.snapshot_action = toolbar.addAction(
            get_icon(Icons.SNAPSHOT), tr("ui.snapshot", "Snapshot"))
        self.snapshot_action.setToolTip(
            tr("ui.snapshot_tip", "Take a SVG snapshot of the visible panel"))
        reg(self.snapshot_action, "ui.snapshot", "Snapshot",
            "ui.snapshot_tip", "Take a SVG snapshot of the visible panel")
        self.snapshot_action.triggered.connect(self.take_snapshot)
        toolbar.addSeparator()

        # ========== 2. EDIT (UNDO/REDO | CLIPBOARD) ==========
        # --- Undo ---
        toolbar.addAction(self.undo_action)
        reg(self.undo_action, "ui.undo", "Undo", None, None)
        self.design_buttons.append(self.undo_action)

        # --- Redo ---
        toolbar.addAction(self.redo_action)
        reg(self.redo_action, "ui.redo", "Redo", None, None)
        self.design_buttons.append(self.redo_action)
        toolbar.addSeparator()

        # --- Cut / Copy / Paste (thu tu chuan desktop) ---
        toolbar.addAction(self.cut_action)
        reg(self.cut_action, "ui.cut", "Cut", None, None)
        self.design_buttons.append(self.cut_action)

        toolbar.addAction(self.copy_action)
        reg(self.copy_action, "ui.copy", "Copy", None, None)
        self.design_buttons.append(self.copy_action)

        toolbar.addAction(self.paste_action)
        reg(self.paste_action, "ui.paste", "Paste", None, None)
        self.design_buttons.append(self.paste_action)
        toolbar.addSeparator()

        # ========== 3. PROJECT & DIAGNOSTICS ==========
        # --- prjoptions (cai dat cap DU AN .pap) ---
        act = toolbar.addAction(get_icon(Icons.PRJ_OPTIONS), tr("ui.project_options", "Project Options"))
        act.setToolTip(tr("ui.project_options_tip", "Change project options"))
        reg(act, "ui.project_options", "Project Options",
            "ui.project_options_tip", "Change project options")
        act.triggered.connect(self.open_project_options)
        self.design_buttons.append(act)

        # --- measlesetup ---
        act = toolbar.addAction(get_icon(Icons.MEASLE_SETUP), tr("ui.measle_setup", "Measle Setup"))
        act.setToolTip(tr("ui.measle_setup_tip", "Setup measurement sources"))
        reg(act, "ui.measle_setup", "Measle Setup",
            "ui.measle_setup_tip", "Setup measurement sources")
        act.triggered.connect(self.open_measle_setup)

        # --- eventlog ---
        act = toolbar.addAction(get_icon(Icons.EVENT_LOG), tr("ui.event_log", "Event Log"))
        act.setToolTip(tr("ui.event_log_tip", "Open script history & event log"))
        reg(act, "ui.event_log", "Event Log", "ui.event_log_tip", "Open script history & event log")
        act.triggered.connect(self.open_history_log)
        self.design_buttons.append(act)
        toolbar.addSeparator()

        # ========== 4. SIMULATION CONTROLS ==========
        # --- run ---
        self.run_button = self.run_action
        toolbar.addAction(self.run_action)
        # run_action tu quan ly nhan/tooltip theo trang thai (Run/Stop) nen KHONG reg() o day.

        # --- pause ---
        self.pause_button = self.pause_action
        toolbar.addAction(self.pause_action)
        # pause_action tu quan ly tooltip theo trang thai (Pause/Resume) nen KHONG reg() o day.

        # --- step / replay / reset: cum dieu khien chay (F11 / F10 / Ctrl+R).
        # KHONG them vao design_buttons: day la dieu khien phat, van can o
        # presentation mode (giong run/pause). Trang thai bat/tut do
        # _refresh_run_controls quan ly theo state_changed cua engine.
        toolbar.addAction(self.step_action)
        toolbar.addAction(self.replay_action)
        toolbar.addAction(self.reset_action)

        # --- Nut ngu canh chi cua tab Script (dat cuoi khoi trai de chuyen tab khong xo lech nut nao) ---
        self._script_sep = toolbar.addSeparator()
        self.compile_button = toolbar.addAction(
            get_icon(Icons.COMPILE), tr("ui.compile", "Compile"))
        self.compile_button.setToolTip(tr("ui.compile_tip", "Compile PASCL Script [F8]"))
        reg(self.compile_button, "ui.compile", "Compile",
            "ui.compile_tip", "Compile PASCL Script [F8]")
        self.compile_button.triggered.connect(self.compile_script)
        self.design_buttons.append(self.compile_button)

        self.font_button = toolbar.addAction(
            get_icon(Icons.FONT), tr("ui.font", "Font"))
        self.font_button.setToolTip(tr("ui.font_tip", "Choose display font"))
        reg(self.font_button, "ui.font", "Font", "ui.font_tip", "Choose display font")
        self.font_button.triggered.connect(self.choose_font)
        self.design_buttons.append(self.font_button)

        # ========== KHOANG TRONG DAY CUM HE THONG VE BEN PHAI ==========
        spacer = QWidget(toolbar)
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer)

        # ========== 5. MODE & SYSTEM (CAN PHAI) ==========
        # --- locked/unlocked (Mode toggle: mo khoa = Design, dong khoa + checked = Presentation) ---
        self.mode_action = toolbar.addAction(get_icon(Icons.UNLOCKED), tr("ui.toggle_mode", "Toggle Mode"))
        self.mode_action.setCheckable(True)
        self.mode_action.setChecked(False)
        # Tooltip dong theo trang thai khoa/mo khoa do _sync_mode_action() quan ly
        reg(self.mode_action, "ui.toggle_mode", "Toggle Mode", None, None)
        self.mode_action.triggered.connect(self.toggle_mode)
        self._sync_mode_action()
        toolbar.addSeparator()

        # --- settings (cai dat cap ung dung: ngon ngu, chu, thu muc, in, cua so) ---
        # Dat canh Help o cum he thong ben phai, tach han khoi Project Options.
        act = toolbar.addAction(get_icon(Icons.SETTINGS), tr("ui.settings", "Settings"))
        act.setToolTip(tr("ui.settings_tip", "Application settings (language, fonts, folders)"))
        reg(act, "ui.settings", "Settings",
            "ui.settings_tip", "Application settings (language, fonts, folders)")
        act.triggered.connect(self.open_settings)

        # --- Help ---
        act = toolbar.addAction(get_icon(Icons.HELP), tr("ui.help", "Help"))
        act.setToolTip(tr("ui.help_tip", "Show help [F1]"))
        act.setShortcut("F1")
        reg(act, "ui.help", "Help", "ui.help_tip", "Show help [F1]")
        act.triggered.connect(self.open_help)
        self.help_action = act
        toolbar.addSeparator()

        # --- exit (dat cuoi cung ben phai, tranh bam nham khi thao tac File ben trai) ---
        act = toolbar.addAction(get_icon(Icons.EXIT), tr("ui.exit", "Exit"))
        act.setToolTip(tr("ui.exit_tip", "Closes this application"))
        reg(act, "ui.exit", "Exit", "ui.exit_tip", "Closes this application")
        act.triggered.connect(self.exit_application)

        # Trang thai khoi diem cho cum nut chay (engine dang STOPPED).
        self._refresh_run_controls(self.pme_engine.state)
        return toolbar

    def _has_resettable_canvas_artifacts(self) -> bool:
        """Kiểm tra Canvas còn kết quả chạy cũ cần Reset (đường cong Graph, vết Stamp, video đang phát)."""
        bridge = getattr(self, "_pme_bridge", None)
        if bridge is None:
            bridge = getattr(getattr(self, "pme_engine", None), "view", None)
        fn = getattr(bridge, "has_resettable_artifacts", None)
        if callable(fn):
            try:
                return bool(fn())
            except Exception:
                return False
        return False

    def _refresh_run_controls(self, state: str):
        """Bat/tut nut Step/Replay/Reset theo trang thai engine.

        - Step (F11): tien 1 buoc ODE; tat khi dang phat lai vet hoac khi du
          an chay bang kich ban PASCL (single_step co tinh bo qua loai nay).
        - Replay (F10): chi khi bo dem vet con du lieu (sau mot lan chay).
        - Reset (Ctrl+R): bat khi dang chay/tam/phat lai, HOAC khi vua chay xong
          nhung tren Canvas van con duong cong Graph / vet Stamp / video dang phat.
        """
        from util.constants import SIM_STATE_STOPPED, SIM_STATE_REPLAYING
        eng = self.pme_engine
        replaying = (state == SIM_STATE_REPLAYING)
        # Du an kich ban PASCL khong the buoc tung dt ODE -> xm Step de khoi
        # bam vao nut "chet" (single_step return som ma khong co gi xay ra).
        try:
            script_driven = eng._is_script_driven()
        except Exception:
            script_driven = False
        if getattr(self, "step_action", None):
            self.step_action.setEnabled(not replaying and not script_driven)
        if getattr(self, "replay_action", None):
            self.replay_action.setEnabled(eng.trace_buffer.size() > 0)
        if getattr(self, "reset_action", None):
            self.reset_action.setEnabled(
                state != SIM_STATE_STOPPED or self._has_resettable_canvas_artifacts()
            )
        # Thanh phat lai chi hien khi dang REPLAYING; cap nhat dai cua thanh tua (co khan chong vong).
        if getattr(self, "replay_bar", None):
            self.replay_bar.setVisible(replaying)
            if replaying:
                self._replay_guard = True
                try:
                    self.replay_slider.setMaximum(max(0, eng.trace_buffer.size() - 1))
                finally:
                    self._replay_guard = False
                self._on_replay_playing_changed(not eng.is_replay_paused())

    def create_replay_bar(self) -> QWidget:
        """Thanh dieu khien phat lai (Reproduktion) lay cam hung tu PAKMA 2002.

        Chi noi vao API cua engine (toggle_replay / step_replay / seek_trace_index /
        set_replay_speed / exit_replay) va lang nghe trace_replay_progress /
        replay_playing_changed; KHONG giu logic chuyen dong o tang giao dien.
        """
        bar = QWidget(self)
        bar.setObjectName("replayBar")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(8, 3, 8, 3)
        lay.setSpacing(6)

        self.replay_toggle_btn = QToolButton(bar)
        self.replay_toggle_btn.setIcon(get_icon(Icons.RUN))
        self.replay_toggle_btn.setAutoRaise(True)
        self.replay_toggle_btn.clicked.connect(self.pme_engine.toggle_replay)
        bind_tip(self.replay_toggle_btn, "ui.replay_toggle", "Play / Pause replay")
        lay.addWidget(self.replay_toggle_btn)

        self.replay_back_btn = QToolButton(bar)
        self.replay_back_btn.setText("◀")
        self.replay_back_btn.setAutoRaise(True)
        self.replay_back_btn.clicked.connect(lambda: self.pme_engine.step_replay(-1))
        bind_tip(self.replay_back_btn, "ui.replay_step_back", "Previous frame")
        lay.addWidget(self.replay_back_btn)

        self.replay_fwd_btn = QToolButton(bar)
        self.replay_fwd_btn.setText("▶")
        self.replay_fwd_btn.setAutoRaise(True)
        self.replay_fwd_btn.clicked.connect(lambda: self.pme_engine.step_replay(1))
        bind_tip(self.replay_fwd_btn, "ui.replay_step_fwd", "Next frame")
        lay.addWidget(self.replay_fwd_btn)

        self.replay_slider = QSlider(Qt.Orientation.Horizontal, bar)
        self.replay_slider.setMinimum(0)
        self.replay_slider.setMaximum(0)
        self.replay_slider.valueChanged.connect(self._on_replay_slider_moved)
        bind_tip(self.replay_slider, "ui.replay_seek", "Scrub recorded motion")
        lay.addWidget(self.replay_slider, 1)

        self.replay_time_label = QLabel("t = 0.00 s (0 / 0)", bar)
        self.replay_time_label.setObjectName("replayTimeLabel")
        lay.addWidget(self.replay_time_label)

        self.replay_speed_combo = QComboBox(bar)
        for val, label in ((0.25, "0.25x"), (0.5, "0.5x"), (1.0, "1x"),
                           (2.0, "2x"), (4.0, "4x")):
            self.replay_speed_combo.addItem(label, val)
        self.replay_speed_combo.setCurrentIndex(2)          # 1x mac dinh
        self.replay_speed_combo.currentIndexChanged.connect(self._on_replay_speed_chosen)
        bind_tip(self.replay_speed_combo, "ui.replay_speed", "Playback speed")
        lay.addWidget(self.replay_speed_combo)

        self.replay_exit_btn = QPushButton(bar)
        self.replay_exit_btn.setObjectName("replayExitButton")
        bind_text(self.replay_exit_btn, "ui.replay_exit", "Exit replay")
        bind_tip(self.replay_exit_btn, "ui.replay_exit_tip", "Exit replay and restore design state")
        self.replay_exit_btn.clicked.connect(lambda: self.pme_engine.exit_replay(restore_design=True))
        lay.addWidget(self.replay_exit_btn)

        # Theo doi tien do & trang thai phat lai de dong bo slider, nhan thoi gian va icon Play/Pause.
        self._replay_guard = False
        self.pme_engine.trace_replay_progress.connect(self._on_replay_progress)
        self.pme_engine.replay_playing_changed.connect(self._on_replay_playing_changed)
        bar.setVisible(False)
        return bar

    def _on_replay_playing_changed(self, playing: bool):
        """Dong bo icon nut Play/Pause cua thanh Replay theo trang thai timer."""
        btn = getattr(self, "replay_toggle_btn", None)
        if btn is not None and not sip.isdeleted(btn):
            btn.setIcon(get_icon(Icons.PAUSE if playing else Icons.RUN))

    def _on_replay_slider_moved(self, index: int):
        """Keo thanh tua: dung tu dong roi xem frame thu `index` (qua engine)."""
        if getattr(self, "_replay_guard", False):
            return
        self.pme_engine.pause_replay()
        self.pme_engine.seek_trace_index(index)

    def _on_replay_speed_chosen(self, _idx: int):
        speed = self.replay_speed_combo.currentData()
        if speed is not None:
            self.pme_engine.set_replay_speed(float(speed))

    def _on_replay_progress(self, index: int, total: int):
        """Engine bao dang o frame `index`/`total` -> cap nhat thanh tua & nhan thoi gian, chong vong."""
        self._replay_guard = True
        try:
            self.replay_slider.setMaximum(max(0, total - 1))
            self.replay_slider.setValue(index)
        finally:
            self._replay_guard = False
        lbl = getattr(self, "replay_time_label", None)
        if lbl is not None and not sip.isdeleted(lbl):
            snap = self.pme_engine.trace_buffer.get_snapshot(index)
            t_val = snap[0] if snap is not None else 0.0
            lbl.setText(f"t = {t_val:.2f} s  ({index + 1} / {max(1, total)})")

    def get_current_panel(self):
        """Lấy WidgetPanel của View đang hoạt động (GraphView hoặc PMView)."""
        if self.current_view and hasattr(self.current_view, "panel"):
            return self.current_view.panel
        return None

    def print_active_window(self):
        """In đúng cửa sổ (canvas) đang hiển thị ra máy in / PDF.
        Ánh xạ 'Print active window' của PAKMA 2002: chụp khung hình đang xem rồi vẽ co giãn vừa trang."""
        from PyQt6.QtGui import QPainter
        from PyQt6.QtPrintSupport import QPrinter, QPrintDialog, QPrinterInfo
        from PyQt6.QtWidgets import QDialog
        from util.task_progress import wait_cursor
        canvas = getattr(self.current_view, "canvas_view", None) if self.current_view else None
        if canvas is None:
            canvas = self.current_view  # tab Script khong co canvas_view -> in ca view
        if canvas is None or canvas.width() <= 0 or canvas.height() <= 0:
            return
        store = AppSettings.get_instance()
        with wait_cursor():
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            # Nho may in da chon lan truoc (dang PAKMA 2002: in thang, khong hoi lai).
            remembered = store.printer_name()
            if remembered and QPrinterInfo.printerInfo(remembered).isValid():
                printer.setPrinterName(remembered)
            dialog = QPrintDialog(printer, self) if store.show_print_dialog() else None
        if dialog is not None:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            store.set_printer_name(printer.printerName())
        with wait_cursor():
            src = canvas.viewport() if hasattr(canvas, "viewport") else canvas
            pixmap = src.grab()
            if pixmap.isNull():
                return
            painter = QPainter(printer)
            target = painter.viewport()
            scaled = pixmap.scaled(target.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(0, 0, scaled)
            painter.end()

    def update_buttons(self):
        """
        Ánh xạ từ MainView.java -> updateButtons() (dòng 186-202).
        - fontButton/compileButton: chi hien o tab Script.
        - snapshotButton: chi hien khi canvas hien tai la WidgetPanel (Animation/Model).
        - Copy/Cut/Paste (+ Undo/Redo o tab Script): bat/tut theo dung rule View.java:
            * Canvas: Copy/Cut = co widget dang chon; Paste = clipboard noi bo co du lieu.
            * Script: uy quyen cho chinh QPlainTextEdit dang active (selection/clipboard/undo).
        Undo/Redo o tab Animation/Model do UndoAction/RedoAction tu quan ly qua
        CommandProcessor (attach trong on_tab_changed), nen khong dong o day.
        """
        from gui.widget.widget import Widget
        from gui.action.clipboard_manager import ClipboardManager

        is_script = isinstance(self.current_view, ScriptView)

        # --- font / compile: chi o tab Script (cung vach ngan) ---
        if getattr(self, "_script_sep", None) is not None:
            self._script_sep.setVisible(is_script)
        if self.font_button:
            self.font_button.setVisible(is_script)
        if self.compile_button:
            self.compile_button.setVisible(is_script)

        # --- snapshot: giu co dinh vi tri, chi vo hieu hoa o tab Script de toolbar khong bi xo lech ---
        if self.snapshot_action is not None:
            self.snapshot_action.setEnabled(not is_script)

        # --- Copy / Cut / Paste (+ Undo/Redo cho Script) ---
        if is_script:
            ed = self._current_script_editor()
            if ed is not None:
                has_sel = ed.textCursor().hasSelection()
                ro = ed.isReadOnly()
                clip_text = bool(QApplication.clipboard().text())
                doc = ed.document()
                if self.copy_action:
                    self.copy_action.setEnabled(has_sel)
                if self.cut_action:
                    self.cut_action.setEnabled(has_sel and not ro)
                if self.paste_action:
                    self.paste_action.setEnabled((not ro) and clip_text)
                if self.undo_action:
                    self.undo_action.setEnabled(doc.isUndoAvailable())
                if self.redo_action:
                    self.redo_action.setEnabled(doc.isRedoAvailable())
                return

        panel = self.get_current_panel()
        has_sel = False
        if panel is not None:
            try:
                has_sel = any(isinstance(it, Widget) for it in panel.selectedItems())
            except RuntimeError:
                has_sel = False
        if self.copy_action:
            self.copy_action.setEnabled(has_sel)
        if self.cut_action:
            self.cut_action.setEnabled(has_sel)
        if self.paste_action:
            self.paste_action.setEnabled(ClipboardManager.get_instance().has_data())

    def _current_script_editor(self):
        """QPlainTextEdit dang hien hanh tren tab Script (gom ca 4 sub-tab Extensions)."""
        from PyQt6.QtWidgets import QPlainTextEdit
        sv = getattr(self, "script_view", None)
        if sv is None:
            return None
        outer = getattr(sv, "script_tab_pane", None)
        if outer is None:
            return None
        cur = outer.currentWidget()
        ext = getattr(sv, "extensions_tabs", None)
        ext_page = getattr(sv, "extensions_page", None)
        if ext is not None and (cur is ext or (ext_page is not None and cur is ext_page)):
            cur = ext.currentWidget()
        if isinstance(cur, QPlainTextEdit):
            return cur
        return None

    def _wire_toolbar_state(self):
        """Noi signal de update_buttons chay lai khi selection (canvas) hoac trang
        thai soan thao (Script) doi, giup nut khong bi o trang thai cu.

        Java chi refresh khi doi tab; minh noi them selection/editor (superset) de
        trang thai disable luon chinh xac theo thoi gian thuc.
        """
        for v in (self.graph_view, self.pm_view):
            p = getattr(v, "panel", None)
            if p is not None and hasattr(p, "selectionChanged"):
                p.selectionChanged.connect(self.update_buttons)

        sv = getattr(self, "script_view", None)
        if sv is None:
            return
        for name in ("text_pane", "txt_setup", "txt_update", "txt_tidyup", "txt_subroutines"):
            ed = getattr(sv, name, None)
            if ed is None:
                continue
            ed.copyAvailable.connect(lambda _b: self.update_buttons())
            ed.undoAvailable.connect(lambda _b: self.update_buttons())
            ed.redoAvailable.connect(lambda _b: self.update_buttons())
        for tabs in (getattr(sv, "script_tab_pane", None), getattr(sv, "extensions_tabs", None)):
            if tabs is not None:
                tabs.currentChanged.connect(lambda _i: self.update_buttons())

        # Copy khong doi selection -> can refresh sau khi action chay de Paste bat ngay.
        for act in (self.copy_action, self.cut_action, self.paste_action,
                    getattr(self, "duplicate_action", None), getattr(self, "delete_action", None)):
            if act is not None:
                act.triggered.connect(lambda *_: self.update_buttons())

    def _wire_dirty_tracking(self):
        """Liên kết Undo/Redo của 2 canvas và NotificationCenter để theo dõi trạng thái chưa lưu."""
        for v in (self.graph_view, self.pm_view):
            sc = getattr(v, "canvas_scene", None)
            proc = getattr(sc, "command_processor", None) if sc is not None else None
            if proc is not None and hasattr(proc, "history_changed"):
                proc.history_changed.connect(self._on_command_history_changed)
            if sc is not None:
                for sig_name in ("widget_added", "widget_created", "widget_removed"):
                    sig = getattr(sc, sig_name, None)
                    if sig is not None:
                        sig.connect(lambda *_a: self.refresh_quick_start_banner())
        center = NotificationCenter.default_center()
        for ev in ("document_dirty", "document_clean", "document_cleared"):
            center.add_observer(ev, self._on_doc_dirty_event)
        self.destroyed.connect(self._unwire_dirty_tracking)

    def _unwire_dirty_tracking(self, *_args):
        center = NotificationCenter.default_center()
        for ev in ("document_dirty", "document_clean", "document_cleared"):
            center.remove_observer(ev, self._on_doc_dirty_event)

    def _on_doc_dirty_event(self, event_name: str, data=None):
        if sip.isdeleted(self):
            return
        if data is not None and data is not getattr(self, "document", None):
            return
        if self._syncing_cmd_dirty:
            return
        if event_name == "document_dirty":
            self._non_cmd_dirty = True
        elif event_name in ("document_clean", "document_cleared"):
            self._non_cmd_dirty = False
            self._mark_command_processors_clean()

    def _mark_command_processors_clean(self):
        for v in (getattr(self, "graph_view", None), getattr(self, "pm_view", None)):
            sc = getattr(v, "canvas_scene", None) if v is not None else None
            proc = getattr(sc, "command_processor", None) if sc is not None else None
            if proc is not None and hasattr(proc, "set_clean"):
                proc.set_clean()

    def _on_command_history_changed(self):
        if sip.isdeleted(self) or getattr(self, "document", None) is None:
            return
        all_clean = True
        for v in (getattr(self, "graph_view", None), getattr(self, "pm_view", None)):
            sc = getattr(v, "canvas_scene", None) if v is not None else None
            proc = getattr(sc, "command_processor", None) if sc is not None else None
            if proc is not None and hasattr(proc, "is_clean") and not proc.is_clean():
                all_clean = False
                break
        self._syncing_cmd_dirty = True
        try:
            if all_clean and not self._non_cmd_dirty:
                if self.document.is_dirty:
                    self.document.mark_clean()
            else:
                if not self.document.is_dirty:
                    self.document.mark_dirty()
        finally:
            self._syncing_cmd_dirty = False

    def on_tab_changed(self, index):
        """
        Ánh xạ từ TabListener (inner class) trong MainView.java.
        Được gọi mỗi khi người dùng nhấn vào tab khác.
        Tự động chuyển giao kết nối Undo/Redo tới CommandProcessor của Tab đang chọn (Per-View Undo).
        Khi chuyển sang Tab Script (index=2), tự động sinh kịch bản PASCL từ mô hình ODE
        nếu auto_script đang bật (Ánh xạ từ RunScriptAction.createScript trong Java).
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

        # Căn giữa nội dung của tab mới hiển thị
        if self.current_view and hasattr(self.current_view, "canvas_view"):
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, self.current_view.canvas_view.center_on_content)

        # Khi chuyển sang Tab Script (index=2): tự động sinh script từ Model topology
        # Ánh xạ từ RunScriptAction.createScript() + CompileAction.createScript() trong Java
        if index == 2:
            self._auto_generate_script()
        elif index == 0 and getattr(self, "document", None) is not None:
            # Khi chuyển sang Tab Animation (index=0): nap lai Model moi nhat vao Document.
            # sync_document_from_views von chi chay luc Save hoac sinh Script, nen neu
            # khong sync o day, cac node PM vua tao/xoa o Tab Model chua vao
            # doc.model.widgets -> scope kiem tra bien animation
            # (get_exported_variables/get_all_model_variables) bao nham "chua dinh nghia".
            self.sync_document_from_views()

        self.update_buttons()

    def _auto_generate_script(self):
        """
        Ánh xạ từ RunScriptAction.createScript() + CompileAction.createScript() trong Java.
        Dùng chung nguồn sự thật `pme.execution_mode.auto_generate_script`: tự động sinh
        kịch bản PASCL khi có PM Widget, onChange PASCL hoặc Extensions.
        """
        if not hasattr(self, "document") or not self.document:
            return
        if not hasattr(self, "script_view") or not self.script_view:
            return

        # Đồng bộ dữ liệu mới nhất từ các View vào Document trước khi kiểm tra
        self.sync_document_from_views()

        try:
            from pme.execution_mode import auto_generate_script

            script = auto_generate_script(self.document)
            if script:
                if hasattr(self.script_view, "set_editor_text_silently"):
                    self.script_view.set_editor_text_silently(self.script_view.text_pane, script)
                else:
                    self.script_view.text_pane.setPlainText(script)
        except Exception as e:
            import traceback
            print(f"[AutoGenScript] Error generating script from model: {e}")
            traceback.print_exc()
        if hasattr(self.script_view, "refresh_mode_banner"):
            self.script_view.refresh_mode_banner()

    def open_project_options(self):
        """Mở hộp thoại cấu hình dự án (ProjectOptionsDialog - nút prjoptions.gif)."""
        from util.task_progress import wait_cursor
        from gui.dlg.extensions_editor_widget import ExtensionsEditorWidget
        if not hasattr(self, "document") or self.document is None:
            self.document = Document()
        else:
            self.sync_document_from_views()
        self._had_extensions_before_projopt = ExtensionsEditorWidget.has_extensions(
            self.document.settings
        )
        with wait_cursor():
            dlg = ProjectOptionsDialog(self.document.settings, self, on_saved=self._on_project_options_saved)
        dlg.exec()

    def open_settings(self):
        """Mở hộp thoại Cài đặt cấp ứng dụng (SettingsDialog - nút bánh răng).

        Ngôn ngữ/cỡ chữ/thư mục/in/cửa sổ được lưu trong QSettings nên đổi một
        lần là các lần chạy sau vẫn giữ; riêng cỡ chữ áp dụng ngay qua signal
        AppSettings.changed mà MainFrame đang nghe.
        """
        from gui.dlg.settings_dialog import SettingsDialog
        from util.task_progress import wait_cursor
        with wait_cursor():
            dlg = SettingsDialog(self)
        dlg.exec()

    def open_measle_setup(self):
        """Mở hộp thoại cấu hình thiết bị đo (Measle Setup - nút measlesetup.gif).

        Dung MeasleManager singleton dung chung voi bo giai so, va truyen
        document hien hanh de cau hinh backend/kenh duoc luu round-trip .pap.
        """
        from measle.measle_manager import get_shared_measle_manager
        from util.task_progress import wait_cursor
        if not hasattr(self, "document") or self.document is None:
            self.document = Document()
        with wait_cursor():
            dlg = MeasleSetupDialog(
                manager=get_shared_measle_manager(), doc=self.document, parent=self)
        dlg.exec()

    def take_snapshot(self):
        """Chup anh panel dang hien ra file SVG (fallback PNG).

        Anh xa SnapshotAction.java (dùng Batik SVGGraphics2D + filter
        'SVG file (*.svg)'). O day dung QSvgGenerator cua PyQt6.QtSvg; neu
        khong co QtSvg thi fallback render scene ra QImage PNG (mo phong co
        che isAvailable() bat/tat nut cua Java).
        """
        from PyQt6.QtWidgets import QMessageBox
        from util.task_progress import wait_cursor
        panel = self.get_current_panel()  # WidgetPanel (la QGraphicsScene)
        if panel is None:
            QMessageBox.information(
                self, tr("ui.snapshot", "Snapshot"),
                tr("ui.snapshot_no_panel", "No visible panel to capture."))
            return

        path, sel = file_dialog.get_save_file_name(
            self, tr("ui.snapshot", "Snapshot"),
            "SVG file (*.svg);;PNG file (*.png)", hint="snapshot.svg")
        if not path:
            return
        with wait_cursor():
            ok, msg = self.export_scene_to_file(panel, path)
        if ok:
            QMessageBox.information(
                self, tr("ui.snapshot", "Snapshot"),
                tr("ui.snapshot_saved", "Snapshot saved to") + f"\n{msg}")
        else:
            QMessageBox.warning(
                self, tr("ui.snapshot", "Snapshot"),
                tr("ui.snapshot_error", "Could not save snapshot") + f": {msg}")

    @staticmethod
    def compute_export_rect(scene, margin: float = 24.0, max_dim: int = 8192):
        """Tinh vung noi dung an toan de chup anh scene (khong dung sceneRect 40000x40000).

        Tra ve (source_rect, target_width, target_height).
        Uu tien itemsBoundingRect() + margin; neu scene rong -> lay viewport hien
        hanh cua view dau tien hoac fallback 800x600. Luon chan kich thuoc toi da
        <= max_dim de khong bao gio cap phat QImage hang GB (BUG-01).
        """
        from PyQt6.QtCore import QRectF
        source_rect = QRectF()
        try:
            if scene is not None and scene.items():
                ib = scene.itemsBoundingRect()
                if ib.isValid() and ib.width() > 0 and ib.height() > 0:
                    source_rect = ib.adjusted(-margin, -margin, margin, margin)
        except Exception:
            source_rect = QRectF()

        if source_rect.isEmpty() or source_rect.width() <= 0 or source_rect.height() <= 0:
            views = scene.views() if (scene is not None and hasattr(scene, "views")) else []
            if views:
                try:
                    vp = views[0].viewport().rect()
                    mapped = views[0].mapToScene(vp).boundingRect()
                    if mapped.width() > 0 and mapped.height() > 0:
                        source_rect = mapped
                except Exception:
                    pass
        if source_rect.isEmpty() or source_rect.width() <= 0 or source_rect.height() <= 0:
            source_rect = QRectF(0.0, 0.0, 800.0, 600.0)

        w = max(1.0, float(source_rect.width()))
        h = max(1.0, float(source_rect.height()))
        if max_dim > 0 and (w > max_dim or h > max_dim):
            scale = min(max_dim / w, max_dim / h)
            w = max(1.0, w * scale)
            h = max(1.0, h * scale)
        return source_rect, int(round(w)), int(round(h))

    @staticmethod
    def _render_scene_to_png(scene, source_rect, width: int, height: int, png_path: str) -> bool:
        from PyQt6.QtCore import QRectF
        from PyQt6.QtGui import QImage, QPainter
        img = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
        if img.isNull():
            return False
        img.fill(Qt.GlobalColor.transparent)
        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        scene.render(painter, QRectF(0.0, 0.0, float(width), float(height)), source_rect)
        painter.end()
        return bool(img.save(png_path))

    @staticmethod
    def export_scene_to_file(scene, path):
        """Render scene (QGraphicsScene) ra file SVG, fallback PNG.

        Tra ve (True, duong_dan_thuc_te) hoac (False, thong_bao_loi). Tam
        sua/extension va thu SVG truoc, neu QtSvg khong san sang thi fallback
        PNG (mo phong SnapshotAction.isAvailable() cua Java). Tac ra thanh
        ham de test headless khong can QFileDialog.
        """
        from PyQt6.QtCore import QRectF, QSize
        source_rect, out_w, out_h = MainView.compute_export_rect(scene)
        target_rect = QRectF(0.0, 0.0, float(out_w), float(out_h))
        want_svg = not path.lower().endswith(".png")
        if want_svg and not path.lower().endswith(".svg"):
            path = path + ".svg"
        try:
            if want_svg:
                from PyQt6.QtSvg import QSvgGenerator
                from PyQt6.QtGui import QPainter
                gen = QSvgGenerator()
                gen.setFileName(path)
                gen.setSize(QSize(out_w, out_h))
                gen.setViewBox(target_rect)
                painter = QPainter(gen)
                scene.render(painter, target_rect, source_rect)
                painter.end()
            else:
                if not MainView._render_scene_to_png(scene, source_rect, out_w, out_h, path):
                    return False, "image.save failed"
        except Exception as e:
            # Fallback SVG -> PNG neu QtSvg khong san sang.
            if want_svg:
                png_path = os.path.splitext(path)[0] + ".png"
                try:
                    if MainView._render_scene_to_png(scene, source_rect, out_w, out_h, png_path):
                        return True, png_path
                except Exception as e2:
                    return False, f"{e} / {e2}"
            return False, str(e)
        return True, path

    def open_help(self):
        """Mo hop tho tro giup ve ung dung (nut help.gif)."""
        from gui.dlg.help_dialog import HelpDialog
        from util.task_progress import wait_cursor
        with wait_cursor():
            dlg = HelpDialog(self)
        dlg.exec()

    def choose_font(self):
        """Chon font hien thi cho editor cua ScriptView dang mo.

        Anh xa fontAction.java (chi khat khi tab Script dang chon - da duoc
        update_buttons() chi hien o tab Script).
        """
        from PyQt6.QtWidgets import QFontDialog
        if not (hasattr(self, "script_view") and self.script_view):
            return
        editor = self.script_view.text_pane
        current = editor.font()
        font, ok = QFontDialog.getFont(
            current, self, tr("ui.font", "Font"),
            QFontDialog.FontDialogOption.DontUseNativeDialog,
        )
        if ok:
            editor.setFont(font)

    def compile_script(self):
        """Kích hoạt biên dịch kịch bản trong ScriptView."""
        if hasattr(self, "script_view") and self.script_view:
            self.script_view.compile_script()

    def open_history_log(self):
        """Mở hộp thoại lịch sử phiên bản kịch bản và so sánh diff."""
        if hasattr(self, "script_view") and self.script_view:
            self.script_view.open_history_dialog()

    def _on_project_options_saved(self, settings):
        """Đồng bộ các thiết lập từ SettingsModel sang các View (bao gồm 4 ô Extensions)."""
        if hasattr(self, "graph_view") and self.graph_view:
            self.graph_view.set_model_in_animation(settings.model_in_animation)
        if hasattr(self, "script_view") and self.script_view and settings is not None:
            from util.constants import (
                ATTR_SETUP_SCRIPT, ATTR_UPDATE_SCRIPT,
                ATTR_TIDYUP_SCRIPT, ATTR_SUBS_SCRIPT,
            )
            mapping = (
                ("txt_setup", ATTR_SETUP_SCRIPT),
                ("txt_update", ATTR_UPDATE_SCRIPT),
                ("txt_tidyup", ATTR_TIDYUP_SCRIPT),
                ("txt_subroutines", ATTR_SUBS_SCRIPT),
            )
            for attr_name, key in mapping:
                ed = getattr(self.script_view, attr_name, None)
                if ed is not None:
                    val = str(settings.get(key, "") or "")
                    if hasattr(self.script_view, "set_editor_text_silently"):
                        self.script_view.set_editor_text_silently(ed, val)
                    else:
                        ed.setPlainText(val)
            from gui.dlg.extensions_editor_widget import ExtensionsEditorWidget
            had_before = getattr(self, "_had_extensions_before_projopt", False)
            self._had_extensions_before_projopt = False
            if had_before and not ExtensionsEditorWidget.has_extensions(settings):
                self.on_legacy_script_cleared()
            else:
                # Đồng bộ bản sinh tự động ở tab Script ngay sau khi lưu Extensions/Options
                self._auto_generate_script()
            if hasattr(self.script_view, "refresh_mode_banner"):
                self.script_view.refresh_mode_banner()
        if getattr(self, "document", None) is not None and hasattr(self.document, "mark_dirty"):
            self.document.mark_dirty()

    def on_legacy_script_cleared(self):
        """Dong bo lai script sau khi nguoi dung xoa ma PASCL cu (Extensions / Event script).

        Neu autoScript dang bat va khong con PM / onChange / Extensions nao, xoa luon
        ban script cu ton dong trong text_pane & doc.script_content de nut Play khong
        chay nham ma da xoa (va Event Board hoat dong ngay).
        """
        if not hasattr(self, "document") or self.document is None:
            return
        self.sync_document_from_views()
        from pme.execution_mode import auto_generate_script, should_auto_generate_script
        from util.constants import ATTR_AUTO_SCRIPT

        settings = getattr(self.document, "settings", None)
        auto_on = (
            bool(settings.get_bool(ATTR_AUTO_SCRIPT, True))
            if (settings is not None and hasattr(settings, "get_bool"))
            else True
        )
        if should_auto_generate_script(self.document):
            script = auto_generate_script(self.document)
            if script and hasattr(self, "script_view") and self.script_view:
                if hasattr(self.script_view, "set_editor_text_silently"):
                    self.script_view.set_editor_text_silently(self.script_view.text_pane, script)
                else:
                    self.script_view.text_pane.setPlainText(script)
        elif auto_on:
            self.document.script_content = ""
            if hasattr(self, "script_view") and self.script_view:
                if hasattr(self.script_view, "set_editor_text_silently"):
                    self.script_view.set_editor_text_silently(self.script_view.text_pane, "")
                else:
                    self.script_view.text_pane.setPlainText("")

    def set_document(self, doc: Document, progress=None):
        """Thiết lập tài liệu Document hiện tại và đồng bộ sang tất cả các Tab và PME Engine.

        progress (TaskProgress, tuy chon): bao cao tien do + kiem tra Huy khi dung widget.
        Neu user da bam Huy, bo qua viec dung widget (scene da duoc clear ben trong set_document).
        """
        self.document = doc
        if hasattr(self, "pme_engine") and self.pme_engine:
            self.pme_engine.set_document(doc)
        if hasattr(self, "graph_view") and self.graph_view:
            self.graph_view.set_document(doc, progress=progress)
        if hasattr(self, "pm_view") and self.pm_view:
            self.pm_view.set_document(doc, progress=progress)
            # Khoi PM la duoc thay bang khoi Function: bao ro len thanh trang
            # thai de nguoi dung biet vi sao mot bien khong chay nhu file goc.
            for warning in getattr(self.pm_view, "load_warnings", []):
                self._report_model_load_warning(warning)
        if hasattr(self, "script_view") and self.script_view:
            self.script_view.set_document(doc)
        self.is_presentation_mode = False
        self._sync_mode_action()
        self._non_cmd_dirty = False
        self._mark_command_processors_clean()
        if doc is not None and hasattr(doc, "mark_clean"):
            doc.mark_clean()
        # Nap du an moi -> cap nhat lai nut Step (xm neu kich ban PASCL) va thanh Quick Start.
        self._refresh_run_controls(self.pme_engine.state)
        self.refresh_quick_start_banner()

    def _sync_mode_action(self):
        """Đồng bộ icon, trạng thái bật/tắt và tooltip nút Mode theo trạng thái khóa hiện tại."""
        act = getattr(self, "mode_action", None)
        if act is None:
            return
        locked = bool(getattr(self, "is_presentation_mode", False))
        act.blockSignals(True)
        try:
            act.setChecked(locked)
            act.setIcon(get_icon(Icons.LOCKED if locked else Icons.UNLOCKED))
            if locked:
                act.setToolTip(tr(
                    "ui.toggle_mode_unlock_tip",
                    "Presentation mode (locked) — Click to unlock editing (Design mode)",
                ))
            else:
                act.setToolTip(tr(
                    "ui.toggle_mode_lock_tip",
                    "Design mode — Click to lock editing (Presentation mode)",
                ))
        finally:
            act.blockSignals(False)

    def toggle_mode(self, *_args):
        """Chuyển đổi Presentation Mode / Design Mode (Ánh xạ từ ModeAction.java)."""
        self.is_presentation_mode = not getattr(self, "is_presentation_mode", False)
        self._sync_mode_action()
        for v in self.views:
            if hasattr(v, "set_presentation_mode"):
                v.set_presentation_mode(self.is_presentation_mode)
        self.refresh_quick_start_banner()

    def _report_model_load_warning(self, message: str):
        """In mot loi nap khoi PM ra thanh trang thai va console Script.

        Tai sao khong dung QMessageBox: mot du an co the co nhieu khoi la,
        hop thoai chan lai tung cai se khong lam duoc gi; status bar (8 giay)
        va console van du de tim thay, va khoi bi thay the co tooltip rieng.
        """
        if hasattr(self, "script_view") and self.script_view:
            self.script_view.msg_list.appendPlainText(f"[model load] {message}\n")
        parent_frame = self.window()
        if parent_frame and hasattr(parent_frame, "statusBar"):
            parent_frame.statusBar().showMessage(message, 8000)

    def _on_sim_state_changed(self, state: str):
        """Đồng bộ chế độ tương tác tự động khi mô phỏng chạy / tạm dừng / phát lại (Ánh xạ runtimeExecEvent)."""
        from util.constants import SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_FINISHED, SIM_STATE_REPLAYING
        is_active = (state in (SIM_STATE_RUNNING, SIM_STATE_PAUSED, SIM_STATE_FINISHED, SIM_STATE_REPLAYING))
        for v in self.views:
            panel = getattr(v, "panel", None)
            if panel and hasattr(panel, "set_design_mode"):
                if is_active:
                    panel.set_design_mode(False)
                else:
                    panel.set_design_mode(not getattr(self, "is_presentation_mode", False))
        # Dong bo bat/tut cum nut Step/Replay/Reset theo state moi.
        self._refresh_run_controls(state)
        if hasattr(self, "graph_view") and self.graph_view and hasattr(self.graph_view, "update_sim_status_badge"):
            t_end, is_endless = (
                self.pme_engine.get_time_limit()
                if hasattr(self.pme_engine, "get_time_limit")
                else (None, False)
            )
            cur_t = None
            clear_t = (state == SIM_STATE_RUNNING and self.pme_engine._is_script_driven())
            if state == SIM_STATE_FINISHED and self.pme_engine.solver is not None and not self.pme_engine._is_script_driven():
                cur_t = float(self.pme_engine.solver.time)
            try:
                self.graph_view.update_sim_status_badge(
                    state, t=cur_t, t_end=t_end, is_endless=is_endless, clear_time=clear_t
                )
            except TypeError:
                self.graph_view.update_sim_status_badge(state)
        if state == SIM_STATE_RUNNING:
            if hasattr(self, "runtime_error_bar"):
                self.runtime_error_bar.hide()
            self._warn_invalid_event_rules_if_any()

    def _on_sim_step_badge(self, t: float, _state: dict):
        if sip.isdeleted(self):
            return
        gv = getattr(self, "graph_view", None)
        if gv is not None and not sip.isdeleted(gv) and hasattr(gv, "update_sim_badge_time"):
            if self.pme_engine._is_script_driven() and not getattr(self.pme_engine, "_last_script_has_time", True):
                gv.update_sim_badge_time(None)
            else:
                gv.update_sim_badge_time(t)
        # Khi Single Step hoac Run vua ghi khung dau tien vao trace_buffer, bat ngay nut Replay
        if getattr(self, "replay_action", None) and not self.replay_action.isEnabled():
            if self.pme_engine.trace_buffer.size() > 0:
                self.replay_action.setEnabled(True)

    def _warn_invalid_event_rules_if_any(self):
        """Thong bao nhe tren status bar neu co luat su kien thieu doi tuong khi bam Run."""
        doc = getattr(self, "document", None)
        settings = getattr(doc, "settings", None) if doc is not None else None
        raw = getattr(settings, "event_rules_json", "") if settings is not None else ""
        if not raw:
            return
        from model.event_rules import parse_event_rules, validate_ruleset

        w_names = []
        gv = getattr(self, "graph_view", None)
        scene = getattr(gv, "canvas_scene", None) if gv is not None else None
        if scene is not None:
            for it in scene.items():
                n = getattr(it, "name", None)
                if n:
                    w_names.append(str(n))
        rs = parse_event_rules(raw)
        err_rules = {
            iss.rule_id
            for iss in validate_ruleset(rs, widget_names=w_names if w_names else None)
            if iss.severity == "error"
        }
        if err_rules:
            parent_frame = self.window()
            if parent_frame and hasattr(parent_frame, "statusBar"):
                parent_frame.statusBar().showMessage(
                    tr("events.warn_invalid_on_run",
                       "Skipped {n} event rule(s) with missing widgets — open Events to check."
                       ).format(n=len(err_rules)),
                    6000,
                )

    def _on_script_error(self, message: str):
        """Bao loi thuc thi PASCL ra banner chung + status bar + console Script + crash log.

        Anh xa PASCLEvent.RUNTIME_ERROR_EVENT cua JPAKMA: hien ca tren banner
        chung de nguoi dung van thay loi khi tab Script dang bi an.
        """
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        if hasattr(self, "script_view") and self.script_view:
            self.script_view.msg_list.appendPlainText(f"[{ts}] SCRIPT RUNTIME ERROR: {message}\n")
        if hasattr(self, "runtime_error_bar") and hasattr(self, "_lbl_runtime_error"):
            self._lbl_runtime_error.setText(
                tr('ui.script_error', "Script error: {message}").format(message=message)
            )
            self.runtime_error_bar.show()
        parent_frame = self.window()
        if parent_frame and hasattr(parent_frame, "statusBar"):
            parent_frame.statusBar().showMessage(
                tr('ui.script_error', "Script error: {message}").format(message=message), 8000)
        try:
            from crash_log import CrashLog
            CrashLog().write(f"[{ts}] [script] {message}\n")
        except Exception:
            pass

    def _on_script_output(self, text: str):
        """Hien thi mot dong print/println cua kich ban len Console tab Script.

        Anh xa runtimePrintEvent cua ScriptView.java (ConsoleMsg trong msgList):
        truoc day output chi ra stdout nen nguoi dung chay tu GUI khong thay gi.
        """
        if hasattr(self, "script_view") and self.script_view:
            self.script_view.append_console_line(text)

    def load_file(self, file_path: str):
        """Nạp tệp dự án từ đĩa (.pap, .pm, .xml) và hiển thị lên toàn bộ các Tab."""
        if not os.path.exists(file_path):
            self._report_open_missing(file_path)
            return
        from model.document_reader import DocumentReader
        from util.task_progress import TaskProgress
        from util.constants import (
            LOAD_PROGRESS_THRESHOLD, LOAD_PROGRESS_LABEL,
            LOAD_PROGRESS_CANCEL_TEXT, LOAD_PROGRESS_TITLE)

        parent_frame = self.window()

        # Buoc 1: Giai nap + parse XML/GZIP (rat nhanh, thuong < 100ms).
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            doc = DocumentReader.read_from_file(file_path)
        except Exception as exc:
            # Tep hong / dinh dang khong ho tro: bao bang loi thuong, khong
            # de traceback Python bat ra man hinh nguoi dung.
            self._report_open_failure(file_path, exc)
            return
        finally:
            QApplication.restoreOverrideCursor()

        # Buoc 2: Dung hang loat widget tren GUI thread - co the keo dai voi du an lon.
        total = (
            len(getattr(doc, "animation_elements", []) or [])
            + len(getattr(getattr(doc, "model", None), "widgets", {}) or {})
            + len(getattr(doc, "connections_data", []) or [])
        )
        progress = TaskProgress(
            parent=parent_frame, label=tr('ui.loading', LOAD_PROGRESS_LABEL),
            total=total, threshold=LOAD_PROGRESS_THRESHOLD,
            cancel_text=tr('common.cancel', LOAD_PROGRESS_CANCEL_TEXT),
            title=tr('ui.loading_title', LOAD_PROGRESS_TITLE))
        try:
            self.set_document(doc, progress=progress)
        finally:
            progress.finish()

        # User bam Huy: tra ve trang thai trong va bao len status bar.
        if progress.canceled:
            self.set_document(Document())
            if parent_frame and hasattr(parent_frame, "statusBar"):
                parent_frame.statusBar().showMessage(tr('ui.load_canceled', "Loading canceled"), 3000)
            return

        base_name = os.path.basename(file_path)
        title = doc.title if doc.title else base_name
        if parent_frame and hasattr(parent_frame, "set_title"):
            parent_frame.set_title(title)

    def _report_open_missing(self, file_path: str):
        """Tệp không còn trên đĩa: báo bằng lời thường thay vì im lặng."""
        from gui.util.user_message import show_error
        show_error(
            self,
            tr("ui.open_project", "Open PAKMA Project"),
            tr("ui.open_missing",
               "The project file was not found:\n{path}", path=file_path))

    def _report_open_failure(self, file_path: str, exc: Exception):
        """Tệp hỏng/không hỗ trợ: thông điệp dễ hiểu, chi tiết kỹ thuật ẩn sau nút."""
        from gui.util.user_message import show_error, technical_detail
        show_error(
            self,
            tr("ui.open_project", "Open PAKMA Project"),
            tr("ui.open_failed",
               "Could not open \"{name}\". The file may be damaged or saved by "
               "an unsupported version.", name=os.path.basename(file_path)),
            detail=technical_detail(file_path, exc))

    def _report_save_failure(self, file_path: str, exc: Exception = None):
        """Lưu thất bại: nói người dùng cần kiểm tra gì, chi tiết để sau."""
        from gui.util.user_message import show_error, technical_detail
        show_error(
            self,
            tr("ui.save_project", "Save PAKMA Project"),
            tr("ui.save_failed",
               "Could not save \"{name}\". Check that the folder exists and "
               "that you may write to it.", name=os.path.basename(file_path)),
            detail=technical_detail(file_path, exc))

    def _ask_unsaved_changes_choice(self, proj_name: str) -> str:
        """Hiển thị hộp thoại xác nhận khi có thay đổi chưa lưu. Trả 'save' | 'discard' | 'cancel'."""
        box = QMessageBox(self.window() or self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle(tr("ui.unsaved_title", "Unsaved Changes"))
        box.setText(
            tr(
                "ui.unsaved_prompt",
                "Do you want to save changes to \"{name}\" before continuing?",
                name=proj_name,
            )
        )
        btn_save = box.addButton(tr("ui.btn_save", "Save"), QMessageBox.ButtonRole.AcceptRole)
        btn_discard = box.addButton(tr("ui.btn_dont_save", "Don't Save"), QMessageBox.ButtonRole.DestructiveRole)
        btn_cancel = box.addButton(tr("common.cancel", "Cancel"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(btn_save)
        box.setEscapeButton(btn_cancel)
        box.exec()

        clicked = box.clickedButton()
        if clicked is btn_save:
            return "save"
        if clicked is btn_discard:
            return "discard"
        return "cancel"

    def confirm_unsaved_changes(self) -> bool:
        """Hỏi người dùng nếu dự án hiện tại có thay đổi chưa lưu.

        Trả True nếu được phép tiếp tục (đã sạch, đã lưu thành công, hoặc chọn Không lưu).
        Trả False nếu người dùng bấm Hủy hoặc thao tác lưu bị hủy / thất bại.
        """
        doc = getattr(self, "document", None)
        if doc is None or not getattr(doc, "is_dirty", False):
            return True
        if doc.file_path:
            proj_name = os.path.basename(doc.file_path)
        elif doc.title:
            proj_name = doc.title
        else:
            proj_name = tr("ui.untitled", "Untitled")

        choice = self._ask_unsaved_changes_choice(proj_name)
        if choice == "save":
            return bool(self.save_file())
        if choice == "discard":
            return True
        return False

    def open_file_dialog(self, _checked: bool = False, *, confirm: bool = True):
        """Mở hộp thoại chọn tệp dự án PAKMA để nạp lên giao diện."""
        if confirm and not self.confirm_unsaved_changes():
            return
        file_path, _ = file_dialog.get_open_file_name(
            self,
            tr('ui.open_project', "Open PAKMA Project"),
            FILE_DIALOG_FILTER_PROJECTS
        )
        if file_path:
            self.load_file(file_path)

    def request_new_project(self, _checked: bool = False):
        """Tạo dự án mới từ tương tác người dùng (có hỏi lưu nếu dự án cũ chưa lưu)."""
        if not self.confirm_unsaved_changes():
            return
        self.new_project()

    def new_project(self, *, confirm: bool = False):
        """Tạo một dự án mới hoàn toàn trống."""
        if confirm and not self.confirm_unsaved_changes():
            return
        from util.task_progress import wait_cursor
        with wait_cursor():
            new_doc = Document()
            self.set_document(new_doc)
        parent_frame = self.window()
        if parent_frame and hasattr(parent_frame, "set_title"):
            parent_frame.set_title(tr("ui.untitled", "Untitled"))

    def exit_application(self):
        """Đóng ứng dụng."""
        parent_frame = self.window()
        if parent_frame:
            parent_frame.close()

    def sync_document_from_views(self):
        """
        Đồng bộ hóa trạng thái hiện tại từ toàn bộ các Tab (ScriptView, GraphView, PMView)
        vào đối tượng Document trước khi lưu xuống đĩa.
        """
        if not hasattr(self, "document") or self.document is None:
            self.document = Document()

        doc = self.document

        # 0. Day moi chinh sua dang do tren Event Board (neu dang mo) xuong Document
        gv = getattr(self, "graph_view", None)
        eb = getattr(gv, "_event_board_frame", None) if gv is not None else None
        if eb is not None and not sip.isdeleted(eb) and hasattr(eb, "flush_pending_edits"):
            eb.flush_pending_edits()

        # 1. Đồng bộ từ ScriptView
        if hasattr(self, "script_view") and self.script_view:
            doc.script_content = self.script_view.text_pane.toPlainText()
            if hasattr(doc, "settings") and doc.settings:
                doc.settings.setup_script = self.script_view.txt_setup.toPlainText()
                doc.settings.update_script = self.script_view.txt_update.toPlainText()
                doc.settings.tidyup_script = self.script_view.txt_tidyup.toPlainText()
                doc.settings.subs_script = self.script_view.txt_subroutines.toPlainText()

        # 2. Đồng bộ từ PMView (Model Nodes & Connections)
        if hasattr(self, "pm_view") and self.pm_view and hasattr(self.pm_view, "canvas_scene"):
            from gui.widget.connection import ConnectionWidget
            from gui.widget.pm_widget import PMWidget

            new_widgets = {}
            new_connections = []
            for item in self.pm_view.canvas_scene.items():
                if isinstance(item, PMWidget) and hasattr(item, "model") and item.model:
                    wm = item.model
                    pos = item.pos()
                    r = item.rect()
                    wm.name = item.name
                    if hasattr(item, "display_name") and item.display_name:
                        wm.put("__NAME__", item.display_name)
                    wm.put("x", round(pos.x(), 4))
                    wm.put("y", round(pos.y(), 4))
                    wm.put("width", round(r.width(), 4))
                    wm.put("height", round(r.height(), 4))
                    wm.put("__PID__", "PM")
                    java_cls = getattr(item, "JAVA_CLASS", f"de.uniwuerzburg.physik.pakma.gui.widget.{item.__class__.__name__}")
                    wm.widget_type = java_cls
                    wm.put("__CLASS__", java_cls)
                    if hasattr(item, "formula") and item.formula:
                        wm.expression = str(item.formula)
                        wm.put("formula", str(item.formula))
                    if hasattr(item, "value") and item.value is not None:
                        wm.value = item.value
                        wm.put("val", item.value)
                        wm.put("value", item.value)
                        if "constant" in java_cls.lower():
                            wm.put("formula", str(item.value))
                    if hasattr(item, "initial_value") and item.initial_value is not None:
                        wm.put("start", str(item.initial_value))
                        wm.put("init_val", item.initial_value)
                        wm.put("val", item.initial_value)
                        wm.put("value", item.initial_value)
                    if hasattr(item, "label_item") and item.label_item:
                        lpos = item.label_item.pos()
                        wm.put("label_pos", (round(lpos.x(), 4), round(lpos.y(), 4)))
                    new_widgets[item.name] = wm
                elif isinstance(item, ConnectionWidget):
                    conn_data = item.to_model_dict() if hasattr(item, "to_model_dict") else {}
                    if not conn_data:
                        src_name = getattr(item.source, "name", "")
                        dst_name = getattr(item.dest, "name", "")
                        conn_data = {
                            "__CLASS__": "de.uniwuerzburg.physik.pakma.gui.widget.ConnectionWidget",
                            "__PID__": "PM",
                            "from": f"{src_name}@out0",
                            "to": f"{dst_name}@in0",
                            "via#count": 0,
                        }
                    conn_data["name"] = getattr(item, "name", f"ConnectionWidget{len(new_connections) + 1}")
                    new_connections.append(conn_data)

            pm_active = bool(getattr(self.pm_view.canvas_scene, "_has_scene_activity", False))
            if new_widgets or pm_active:
                doc.model.widgets = new_widgets
            if new_connections or pm_active:
                doc.connections_data = new_connections

        # 3. Đồng bộ từ GraphView (Animation Widgets)
        if hasattr(self, "graph_view") and self.graph_view and hasattr(self.graph_view, "canvas_scene"):
            from gui.widget.widget import Widget, ResizeHandle
            from gui.widget.rotate_modifier import RotateModifier
            from util.constants import ATTR_FROM, ATTR_TO, ATTR_BREADTH, ATTR_ROTATE_POINT

            tracked_widgets = getattr(self.graph_view, "animation_widgets", [])
            scene_items_set = set(self.graph_view.canvas_scene.items())
            ordered_widgets = [w for w in tracked_widgets if w in scene_items_set]

            # Thêm bất kỳ Widget mới nào được tạo trên scene mà chưa có trong tracked_widgets
            for item in self.graph_view.canvas_scene.items():
                if isinstance(item, Widget) and hasattr(item, "model") and item not in ordered_widgets:
                    if not isinstance(item, (ResizeHandle, RotateModifier)):
                        ordered_widgets.append(item)

            new_anim_elements = []
            for item in ordered_widgets:
                if not isinstance(item, Widget) or not hasattr(item, "model") or not item.model:
                    continue

                wm = item.model
                # Sử dụng lại dictionary ban đầu nếu có để bảo tồn 100% các trường XML gốc
                if hasattr(item, "_anim_dict") and isinstance(item._anim_dict, dict):
                    anim_dict = item._anim_dict
                else:
                    anim_dict = {}

                if hasattr(wm, "data"):
                    anim_dict.update(wm.data)
                if hasattr(wm, "properties"):
                    anim_dict.update(wm.properties)
                anim_dict["name"] = wm.name
                anim_dict["__NAME__"] = wm.name
                cls_name = item.__class__.__name__
                anim_dict["__CLASS__"] = f"de.uniwuerzburg.physik.pakma.gui.widget.{cls_name}"
                anim_dict["__PID__"] = "GR"

                # 1. Widget 2 điểm mút (ArrowWidget, VectorWidget, BarWidget, SpringWidget)
                if hasattr(item, "p_from") and hasattr(item, "p_to"):
                    p1 = item.mapToScene(item.p_from)
                    p2 = item.mapToScene(item.p_to)
                    p1_tuple = (round(p1.x(), 4), round(p1.y(), 4))
                    p2_tuple = (round(p2.x(), 4), round(p2.y(), 4))

                    anim_dict["from"] = p1_tuple
                    anim_dict["to"] = p2_tuple
                    wm.set_point(ATTR_FROM, p1_tuple[0], p1_tuple[1])
                    wm.set_point(ATTR_TO, p2_tuple[0], p2_tuple[1])

                    breadth_val = getattr(item, "breadth", None)
                    if breadth_val is not None:
                        try:
                            anim_dict["breadth"] = round(float(breadth_val), 4)
                            wm.put(ATTR_BREADTH, anim_dict["breadth"])
                        except (TypeError, ValueError):
                            pass
                    elif hasattr(item, "breadth"):
                        # Widget 2 điểm không dùng breadth (vd CircleWidget đặt breadth = None)
                        anim_dict.pop("breadth", None)
                        wm.remove(ATTR_BREADTH)

                    # Loại bỏ các khóa bounding-box tránh xung đột tọa độ mút
                    anim_dict.pop("x", None)
                    anim_dict.pop("y", None)
                    anim_dict.pop("width", None)
                    anim_dict.pop("height", None)

                # 2. Widget hình khối / bảng điều khiển / cảm biến chuẩn (Rect, Oval, Button, Gauges...)
                else:
                    # (x, y) = goc tren-trai KHONG XOAY = pos (tam) + _rect.topLeft().
                    # Dung pos() chu khong mapToScene() de khong bi anh huong cua bien
                    # dang xoay (giong itemChange trong Widget), giu on dinh vi tri khi
                    # luu/mo lai cac khoi da Nghieng.
                    top_left = item.pos() + item.rect().topLeft()
                    w = item.rect().width()
                    h = item.rect().height()

                    x_val = round(top_left.x(), 4)
                    y_val = round(top_left.y(), 4)
                    w_val = round(w, 4)
                    h_val = round(h, 4)

                    anim_dict["x"] = x_val
                    anim_dict["y"] = y_val
                    anim_dict["width"] = w_val
                    anim_dict["height"] = h_val

                    wm.put("x", x_val)
                    wm.put("y", y_val)
                    wm.put("width", w_val)
                    wm.put("height", h_val)

                    # Đồng bộ tâm xoay RotatePoint
                    pt_data = wm.get_point(ATTR_ROTATE_POINT, None)
                    if pt_data is not None:
                        anim_dict["RotatePoint"] = (round(float(pt_data[0]), 4), round(float(pt_data[1]), 4))

                    # Đồng bộ 4 góc p00, p01, p02, p03 nếu phần tử ban đầu có lưu trữ
                    if "p00" in anim_dict:
                        anim_dict["p00"] = (x_val, y_val)
                    if "p01" in anim_dict:
                        tr = item.mapToScene(item.rect().topRight())
                        anim_dict["p01"] = (round(tr.x(), 4), round(tr.y(), 4))
                    if "p02" in anim_dict:
                        br = item.mapToScene(item.rect().bottomRight())
                        anim_dict["p02"] = (round(br.x(), 4), round(br.y(), 4))
                    if "p03" in anim_dict:
                        bl = item.mapToScene(item.rect().bottomLeft())
                        anim_dict["p03"] = (round(bl.x(), 4), round(bl.y(), 4))

                new_anim_elements.append(anim_dict)

            gr_active = bool(getattr(self.graph_view.canvas_scene, "_has_scene_activity", False))
            if new_anim_elements or gr_active:
                doc.animation_elements = new_anim_elements

    def _prepare_document_for_save(self):
        """Đảm bảo mô phỏng đã trở về trạng thái thiết kế trước khi đồng bộ Document để lưu."""
        from util.constants import SIM_STATE_STOPPED
        engine = getattr(self, "pme_engine", None)
        if engine is not None and getattr(engine, "state", SIM_STATE_STOPPED) != SIM_STATE_STOPPED:
            if hasattr(engine, "reset"):
                engine.reset()
        self.sync_document_from_views()
        self._auto_generate_script()

    def save_file(self, _checked: bool = False) -> bool:
        """Lưu dự án hiện tại vào file đã nạp hoặc gọi save_file_as nếu chưa có đường dẫn."""
        if not hasattr(self, "document") or not self.document or not self.document.file_path:
            return self.save_file_as()

        self._prepare_document_for_save()
        from model.document_writer import DocumentWriter
        from util.task_progress import TaskProgress
        from util.i18n import tr

        compress = self.document.file_path.lower().endswith(".pap")
        total = (
            len(getattr(self.document.model, "widgets", {}) or {})
            + len(getattr(self.document, "connections_data", []) or [])
            + len(getattr(self.document, "animation_elements", []) or [])
        )
        parent_frame = self.window()
        progress = TaskProgress(
            parent=parent_frame, label=tr('ui.saving', SAVE_PROGRESS_LABEL),
            total=total, threshold=SAVE_PROGRESS_THRESHOLD,
            cancel_text=tr('common.cancel', SAVE_PROGRESS_CANCEL_TEXT),
            title=tr('ui.saving_title', SAVE_PROGRESS_TITLE))
        try:
            success = DocumentWriter.write_to_file(
                self.document, self.document.file_path, compress=compress, progress=progress)
        except Exception as exc:
            self._report_save_failure(self.document.file_path, exc)
            return False
        finally:
            progress.finish()

        if progress.canceled:
            if parent_frame and hasattr(parent_frame, "statusBar"):
                parent_frame.statusBar().showMessage(
                    tr('ui.save_canceled', "Saving canceled"), 3000)
            return False

        if success:
            base_name = os.path.basename(self.document.file_path)
            title = self.document.title if self.document.title else base_name
            if parent_frame and hasattr(parent_frame, "set_title"):
                parent_frame.set_title(title)
            if parent_frame and hasattr(parent_frame, "statusBar"):
                parent_frame.statusBar().showMessage(
                    tr('ui.project_saved', "Project saved: {name}", name=base_name), 4000)
        else:
            self._report_save_failure(self.document.file_path)
        return success

    def save_file_as(self, _checked: bool = False) -> bool:
        """Mở hộp thoại Lưu dự án cho phép chọn định dạng .pap (nén) hoặc .xml (thuần)."""
        if not hasattr(self, "document") or self.document is None:
            self.document = Document()

        hint = self.document.file_path or "untitled.pap"

        file_path, selected_filter = file_dialog.get_save_file_name(
            self,
            tr('ui.save_project', "Save PAKMA Project"),
            FILE_DIALOG_FILTER_SAVE,
            hint=hint
        )

        if not file_path:
            return False

        if not (file_path.lower().endswith(".pap") or file_path.lower().endswith(".xml") or file_path.lower().endswith(".pm")):
            if "xml" in selected_filter.lower():
                file_path += ".xml"
            else:
                file_path += ".pap"

        self._prepare_document_for_save()
        from model.document_writer import DocumentWriter
        from util.task_progress import TaskProgress

        compress = file_path.lower().endswith(".pap")
        total = (
            len(getattr(self.document.model, "widgets", {}) or {})
            + len(getattr(self.document, "connections_data", []) or [])
            + len(getattr(self.document, "animation_elements", []) or [])
        )
        parent_frame = self.window()
        progress = TaskProgress(
            parent=parent_frame, label=tr('ui.saving', SAVE_PROGRESS_LABEL),
            total=total, threshold=SAVE_PROGRESS_THRESHOLD,
            cancel_text=tr('common.cancel', SAVE_PROGRESS_CANCEL_TEXT),
            title=tr('ui.saving_title', SAVE_PROGRESS_TITLE))
        try:
            success = DocumentWriter.write_to_file(
                self.document, file_path, compress=compress, progress=progress)
        except Exception as exc:
            self._report_save_failure(file_path, exc)
            return False
        finally:
            progress.finish()

        if progress.canceled:
            if parent_frame and hasattr(parent_frame, "statusBar"):
                parent_frame.statusBar().showMessage(
                    tr('ui.save_canceled', "Saving canceled"), 3000)
            return False

        if success:
            self.document.file_path = file_path
            base_name = os.path.basename(file_path)
            title = self.document.title if self.document.title else base_name
            if parent_frame and hasattr(parent_frame, "set_title"):
                parent_frame.set_title(title)
            if parent_frame and hasattr(parent_frame, "statusBar"):
                parent_frame.statusBar().showMessage(
                    tr('ui.project_saved', "Project saved: {name}", name=base_name), 4000)
        else:
            self._report_save_failure(file_path)
        return success


