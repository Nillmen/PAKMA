from PyQt6.QtWidgets import QWidget, QVBoxLayout, QSplitter, QTabWidget, QTextEdit
from PyQt6.QtCore import Qt

class ScriptTab(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # 1. Splitter dọc (Chia vùng lập trình và vùng hiển thị Log/Console)
        splitter = QSplitter(Qt.Orientation.Vertical)
        main_layout.addWidget(splitter)

        # 2. Vùng trên: QTabWidget (chứa Script và Extensions)
        self.top_tabs = QTabWidget()
        
        # 2.1 Tab "Script"
        self.tab_script = QWidget()
        script_layout = QVBoxLayout(self.tab_script)
        script_layout.setContentsMargins(0, 0, 0, 0)
        self.txt_script = QTextEdit()
        self.txt_script.setPlaceholderText("Main Script code here...")
        script_layout.addWidget(self.txt_script)
        self.top_tabs.addTab(self.tab_script, "Script")
        
        # 2.2 Tab "Extensions"
        self.tab_extensions = QWidget()
        ext_layout = QVBoxLayout(self.tab_extensions)
        ext_layout.setContentsMargins(0, 0, 0, 0)
        
        # Nested QTabWidget for Extensions
        self.ext_tabs = QTabWidget()
        ext_layout.addWidget(self.ext_tabs)
        
        # Các sub-tabs của Extensions
        self.txt_setup = QTextEdit()
        self.txt_setup.setPlaceholderText("Setup Animation code here...")
        self.ext_tabs.addTab(self.txt_setup, "SetupAnimation")
        
        self.txt_update = QTextEdit()
        self.txt_update.setPlaceholderText("Update Animation code here...")
        self.ext_tabs.addTab(self.txt_update, "UpdateAnimation")
        
        self.txt_tidyup = QTextEdit()
        self.txt_tidyup.setPlaceholderText("Tidyup Animation code here...")
        self.ext_tabs.addTab(self.txt_tidyup, "TidyupAnimation")
        
        self.txt_subroutines = QTextEdit()
        self.txt_subroutines.setPlaceholderText("Subroutines code here...")
        self.ext_tabs.addTab(self.txt_subroutines, "Subroutines")
        
        self.top_tabs.addTab(self.tab_extensions, "Extensions")
        
        # Thêm vùng trên vào splitter
        splitter.addWidget(self.top_tabs)
        
        # 3. Vùng dưới: Cửa sổ Console Log
        self.txt_console = QTextEdit()
        self.txt_console.setReadOnly(True)
        self.txt_console.setStyleSheet("background-color: #f0f0f0; color: #333; font-family: Consolas;")
        self.txt_console.setPlaceholderText("Console Output / Build Logs...")
        splitter.addWidget(self.txt_console)
        
        # Cài đặt tỷ lệ chiều cao (80% code, 20% console)
        splitter.setSizes([800, 200])
