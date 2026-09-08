import os
from PyQt6.QtWidgets import QMainWindow
from PyQt6 import uic
from model.document import Document
from model.notification_center import NotificationCenter
from model.pme_engine import PMEEngine

from gui.tabs.animation_tab import AnimationTab
from gui.tabs.model_tab import ModelTab
from gui.tabs.script_tab import ScriptTab

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # Nạp giao diện tĩnh từ file .ui
        ui_path = os.path.join(os.path.dirname(__file__), "ui", "mainwindow.ui")
        uic.loadUi(ui_path, self)
        
        # 1. Khởi tạo Document (Model)
        self.document = Document()
        self.node_counters = {} # Bộ đếm để đặt tên không bị random
        
        # Tải lại toàn bộ icon bằng đường dẫn tuyệt đối để tránh lỗi mất icon
        from PyQt6.QtGui import QIcon
        img_dir = os.path.join(os.path.dirname(__file__), "resources", "images")
        
        # Icons cho 3 Tab chính
        self.tabbedPane.setTabIcon(0, QIcon(os.path.join(img_dir, "graphview.gif")))
        self.tabbedPane.setTabIcon(1, QIcon(os.path.join(img_dir, "modelview.gif")))
        self.tabbedPane.setTabIcon(2, QIcon(os.path.join(img_dir, "scriptview.gif")))
        
        # 2. Xây dựng Giao diện (Modular Components)
        self.animation_tab_widget = AnimationTab(self)
        self.layoutAnimation.addWidget(self.animation_tab_widget)
        
        self.model_tab_widget = ModelTab(self)
        self.layoutModel.addWidget(self.model_tab_widget)
        
        self.script_tab_widget = ScriptTab(self)
        self.layoutScript.addWidget(self.script_tab_widget)
        
        # Expose references for backwards compatibility with old controllers
        self.scene = self.model_tab_widget.scene
        
        # 3. Khởi tạo các Controllers (MVC)
        from gui.controllers.wiring_controller import WiringController
        self.wiring_controller = WiringController(self.document)
        
        from gui.controllers.file_controller import FileController
        self.file_controller = FileController(self, self.document, self.scene)
        
        # 4. Quản lý Toolbars và Menu
        actions_map = {
            "action_exit": "exit.gif", "action_mode": "locked.gif",
            "action_new": "new.gif", "action_load": "load.gif", "action_save": "save.gif",
            "action_compile": "ed_Compile.gif", "action_prjoptions": "prjoptions.gif",
            "action_measlesetup": "measlesetup.gif", "action_inspect": "inspect.gif",
            "action_eventlog": "eventlog.gif", "action_snapshot": "snapshot.gif",
            "action_font": "ed_Font.gif", "action_run": "run.gif", "action_pause": "pause.gif",
            "action_copy": "ed_Copy.gif", "action_cut": "ed_Cut.gif", "action_paste": "ed_Paste.gif",
            "action_undo": "ed_Undo.gif", "action_redo": "ed_Redo.gif", "action_help": "help.gif"
        }
        for obj_name, icon_file in actions_map.items():
            action = getattr(self, obj_name, None)
            if action:
                action.setIcon(QIcon(os.path.join(img_dir, icon_file)))
                
        self.action_save.triggered.connect(self.file_controller.save_file)
        self.action_load.triggered.connect(self.file_controller.load_file)
        
        self.setup_contextual_toolbar()
        
        # Mặc định mở Tab Animation (Sân khấu)
        self.tabbedPane.setCurrentIndex(0)
        self.tabbedPane.currentChanged.connect(self.on_tab_changed)
        # Gọi cập nhật lần đầu tiên
        self.on_tab_changed(0)
        
        # Lắng nghe sự kiện thêm/xóa Model vào Document
        NotificationCenter.shared_center().subscribe("document:add", self.on_document_add)
        NotificationCenter.shared_center().subscribe("document:clear", self.on_document_clear)
        
        # 5. Khởi động PME Engine và tích hợp lên Toolbar
        self.pme = PMEEngine.get_instance()
        self.action_run.triggered.connect(self.toggle_run)
        self.action_pause.triggered.connect(self.pme.pause)
        
        # Đồng hồ chạy mô phỏng
        from PyQt6.QtWidgets import QLabel
        self.time_label = QLabel(" Time: 0.00 s ")
        self.time_label.setStyleSheet("font-weight: bold; margin-left: 20px; color: blue;")
        self.toolBar.addWidget(self.time_label)
        NotificationCenter.shared_center().subscribe("PME_Time", self.update_time_label)
        
        # 6. Khởi động phần cứng (Giả lập Mock Serial)
        from measle.labpro import LabProDev
        self.labpro = LabProDev(port_name="MOCK")
        self.labpro.connect()
        self.labpro.start_measurement(interval_ms=50) # Đọc 20 lần 1 giây

    def setup_contextual_toolbar(self):
        # Gom nhóm các Actions đặc thù
        self.visual_actions = [
            getattr(self, "action_snapshot", None)
        ]
        self.script_actions = [
            getattr(self, "action_compile", None), 
            getattr(self, "action_font", None)
        ]
        # Chú ý: Các nút Cut, Copy, Paste, Undo, Redo luôn hiển thị trên thanh công cụ, 
        # do đó chúng không cần nằm trong mảng ẩn/hiện này.
        
    def on_tab_changed(self, index):
        """Bật tắt Toolbar dựa trên tab đang kích hoạt"""
        is_script_tab = (index == 2)
        
        # Ở tab Script thì ẩn nút Chụp ảnh (Snapshot)
        for act in self.visual_actions:
            if act:
                act.setVisible(not is_script_tab)
                
        # Ở tab Script thì hiện nút Compile và Font
        for act in self.script_actions:
            if act:
                act.setVisible(is_script_tab)

    def closeEvent(self, event):
        if hasattr(self, 'labpro'):
            self.labpro.close()
        super().closeEvent(event)
        
    def toggle_run(self):
        from PyQt6.QtGui import QIcon
        if self.pme.is_running:
            self.pme.pause()
            self.pme.reset()
            icon_path = os.path.join(os.path.dirname(__file__), "resources", "images", "run.gif")
        else:
            self.pme.start()
            icon_path = os.path.join(os.path.dirname(__file__), "resources", "images", "stop.gif")
        self.action_run.setIcon(QIcon(icon_path))
        
    def update_time_label(self, sender, topic, t):
        self.time_label.setText(f" Time: {t:.2f} s ")
        
    def on_node_dropped(self, model_class_name, item_name, x, y):
        base_name = model_class_name.replace("Model", "")
        if not base_name: base_name = "Constant"
            
        self.node_counters[base_name] = self.node_counters.get(base_name, 0) + 1
        new_key = f"{base_name}_{self.node_counters[base_name]}"
        
        from gui.controllers.node_factory import NodeFactory
        model = NodeFactory.create_model(model_class_name, new_key)
        if model:
            model.pos_x = x
            model.pos_y = y
            self.document.put(model)
            
    def on_document_add(self, sender, topic, model_data):
        from gui.controllers.node_factory import NodeFactory
        node = NodeFactory.create_node_item(model_data)
        self.scene.addItem(node)
        
    def on_animation_widget_dropped(self, widget_class_name, x, y):
        print(f"Dropped Animation Widget: {widget_class_name} at ({x}, {y})")
        
    def on_document_clear(self, sender, topic, data):
        self.scene.clear()
