from PyQt6.QtWidgets import QMainWindow
from PyQt6.QtCore import Qt
from gui.main_view import MainView
from model.notification_center import NotificationCenter
from util.i18n import tr, I18nManager
from util.constants import (APP_TITLE, DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT,
                            MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)


class MainFrame(QMainWindow):
    """
    Ánh xạ từ MainFrame.java.
    Khung cửa sổ chính của PyPAKMA_2 (100% Pure View).
    """

    # Sự kiện Document mà khung cửa sổ lắng nghe (MainFrame.java implements Observer).
    DOCUMENT_EVENTS = ("document_dirty", "document_clean", "document_cleared")

    def __init__(self):
        super().__init__()
        self._title = ""
        self.document_dirty = False
        self.setWindowTitle(APP_TITLE)
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)

        # Ánh xạ: getContentPane().add( view, BorderLayout.CENTER )
        self.main_view = MainView(self)
        self.setCentralWidget(self.main_view)

        # Ánh xạ MainFrame.java: doc.addObserver( this )
        self._subscribe_document()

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
        self._apply_window_title()
        if getattr(self, "status_ready", False):
            self.statusBar().showMessage(tr("ui.status_ready", "Ready"))

    # -----------------------------------------------------------------
    # Observer cua Document (MainFrame.java implements Observer)
    # -----------------------------------------------------------------

    def _subscribe_document(self):
        """Đăng ký lắng nghe sự kiện của Document qua NotificationCenter."""
        center = NotificationCenter.default_center()
        for event in self.DOCUMENT_EVENTS:
            center.add_observer(event, self._on_document_event)

    def _unsubscribe_document(self):
        center = NotificationCenter.default_center()
        for event in self.DOCUMENT_EVENTS:
            center.remove_observer(event, self._on_document_event)

    def _on_document_event(self, event_name: str, data=None):
        """Cập nhật dấu "đã sửa" trên tiêu đề khi Document đổi trạng thái."""
        doc = getattr(self.main_view, "document", None)
        dirty_now = bool(getattr(doc, "is_dirty", False)) if event_name != "document_cleared" else False
        if dirty_now == self.document_dirty:
            return
        self.document_dirty = dirty_now
        self._apply_window_title()

    def _apply_window_title(self):
        """Dựng lại tiêu đề cửa sổ: APP_TITLE - ten du an (+ " *" khi chua luu)."""
        if not self._title:
            super().setWindowTitle(APP_TITLE)
            return
        mark = " *" if self.document_dirty else ""
        super().setWindowTitle(f"{APP_TITLE} - {self._title}{mark}")

    def closeEvent(self, event):
        self._unsubscribe_document()
        super().closeEvent(event)

    def center_window(self):
        """Ánh xạ từ WindowUtilities.centerWindow()"""
        screen = self.screen().availableGeometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def set_title(self, title):
        """Ánh xạ từ MainFrame.java setTitle()"""
        self._title = title or ""
        self._apply_window_title()
