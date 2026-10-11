from PyQt6.QtWidgets import QMainWindow
from PyQt6.QtCore import Qt
from gui.main_view import MainView
from util.i18n import tr, I18nManager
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
        self.status_ready = True  # chi khi chua co thong bao khac moi ghi "Ready"
        self.statusBar().showMessage(tr("ui.status_ready", "Ready"))

        # Center window
        self.center_window()

        # Dang ky hot-switch ngon ngu cho khung cua so chinh.
        I18nManager.get_instance().register_retranslate_target(self)

    def retranslate_ui(self):
        """Dich lai tieu de + trang thai cua khung cua so chinh khi ngon ngu thay doi."""
        # Giu nguyen ten du an (neu co) khi doi ngon ngu.
        current = self.windowTitle()
        if current and " - " in current:
            title = current.split(" - ", 1)[1]
            self.set_title(title)
        else:
            self.setWindowTitle(APP_TITLE)
        if getattr(self, "status_ready", False):
            self.statusBar().showMessage(tr("ui.status_ready", "Ready"))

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
