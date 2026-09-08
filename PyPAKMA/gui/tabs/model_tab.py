import os
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QSplitter, QToolBar
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon
from gui.palette import NodePaletteWidget
from gui.workspace import WorkspaceScene, WorkspaceView

class ModelTab(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # Left Panel (Palette)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        self.palette = NodePaletteWidget()
        left_layout.addWidget(self.palette)
        
        # Right Panel (Canvas + Toolbar)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        self.scene = WorkspaceScene(self.main_window)
        self.view = WorkspaceView(self.scene, self.main_window)
        
        # Thanh nút ngang phía trên Canvas (btnbar trong Java: Trash + Grid)
        model_top_toolbar = QToolBar("Model Tools")
        model_top_toolbar.setIconSize(QSize(24, 24))
        
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        img_dir = os.path.join(base_dir, "resources", "images")
        
        model_top_toolbar.addAction(QIcon(os.path.join(img_dir, "trash.gif")), "Delete All")
        model_top_toolbar.addAction(QIcon(os.path.join(img_dir, "grid.gif")), "Toggle Grid")
        
        right_layout.addWidget(model_top_toolbar)
        right_layout.addWidget(self.view)
        
        # Add to splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        
        # Set initial sizes
        splitter.setSizes([200, 800])
