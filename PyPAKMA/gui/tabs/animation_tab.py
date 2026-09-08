import os
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QSplitter, QToolBar
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon
from gui.animation_palette import AnimationPaletteWidget
from gui.animation_workspace import AnimationScene, AnimationView

class AnimationTab(QWidget):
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
        
        self.anim_palette = AnimationPaletteWidget()
        left_layout.addWidget(self.anim_palette)
        
        # Right Panel (Canvas + Toolbar)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        self.anim_scene = AnimationScene(self.main_window)
        self.anim_view = AnimationView(self.anim_scene, self.main_window)
        
        # Thanh công cụ ngang trên cùng của tab Animation
        anim_top_toolbar = QToolBar("Animation Tools")
        anim_top_toolbar.setIconSize(QSize(24, 24))
        
        # Đảm bảo đường dẫn tới thư mục images là chính xác (trừ lùi 1 thư mục do đang ở gui/tabs)
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        img_dir = os.path.join(base_dir, "resources", "images")
        
        anim_top_toolbar.addAction(QIcon(os.path.join(img_dir, "trash.gif")), "Clear All")
        anim_top_toolbar.addAction(QIcon(os.path.join(img_dir, "grid.gif")), "Toggle Grid")
        anim_top_toolbar.addAction(QIcon(os.path.join(img_dir, "wccenter.gif")), "Widget Control Center")
        anim_top_toolbar.addAction(QIcon(os.path.join(img_dir, "groups.gif")), "Groups")
        anim_top_toolbar.addAction(QIcon(os.path.join(img_dir, "clearcanvas.gif")), "Clear Canvas")
        
        right_layout.addWidget(anim_top_toolbar)
        right_layout.addWidget(self.anim_view)
        
        # Add to splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        
        # Set initial splitter sizes (e.g. 200px left, 800px right)
        splitter.setSizes([200, 800])
