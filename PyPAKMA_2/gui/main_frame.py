from PyQt6.QtWidgets import QMainWindow
from PyQt6.QtCore import Qt
from gui.main_view import MainView
from util.constants import (APP_TITLE, DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT,
                            MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)


class MainFrame(QMainWindow):
    """
    Ánh xạ từ MainFrame.java.
    Khung cửa sổ chính của PyPAKMA_2 (100% Pure View).
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)

        # Ánh xạ: getContentPane().add( view, BorderLayout.CENTER )
        self.main_view = MainView(self)
        self.setCentralWidget(self.main_view)

        # Status Bar
        self.statusBar().showMessage("Ready")

        # Center window
        self.center_window()

    def center_window(self):
        """Ánh xạ từ WindowUtilities.centerWindow()"""
        screen = self.screen().availableGeometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def set_title(self, title):
        """Ánh xạ từ MainFrame.java setTitle()"""
        if title:
            super().setWindowTitle(f"{APP_TITLE} - {title}")
        else:
            super().setWindowTitle(APP_TITLE)
