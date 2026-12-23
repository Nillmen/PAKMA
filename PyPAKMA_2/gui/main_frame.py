from PyQt6.QtWidgets import QMainWindow, QTabBar
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication
from gui.main_view import MainView
from model.notification_center import NotificationCenter
from util.i18n import tr, I18nManager
from util.constants import (APP_TITLE, APP_FONT_FAMILY, DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT,
                            MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
from util.app_settings import AppSettings, KEY_UI_FONT_SIZE
from util.resource_manager import apply_app_stylesheet, get_app_icon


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
        self._skip_close_prompt = False
        app_icon = get_app_icon()
        if not app_icon.isNull():
            self.setWindowIcon(app_icon)
        self.setWindowTitle(APP_TITLE)
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)

        # Cau hinh cap ung dung (nut Cai dat): co chu toan cua app va kich thuoc
        # cua so duoc doc tu QSettings, khong thuoc ve file .bao nao.
        self.app_settings = AppSettings.get_instance()
        self.app_settings.changed.connect(self._on_setting_changed)

        # Ánh xạ: getContentPane().add( view, BorderLayout.CENTER )
        self.main_view = MainView(self)
        self.setCentralWidget(self.main_view)

        # Ánh xạ MainFrame.java: doc.addObserver( this )
        self._subscribe_document()

        # Status Bar
        self.status_ready = True  # chi khi chua co thong bao khac moi ghi "Ready"
        self.statusBar().showMessage(tr("ui.status_ready", "Ready"))

        # Center window - hoac phuc hoi kich thuoc/vi tri da nho lan truoc
        # (PAKMA 2002 cung co tuy chon 'Fenstergroesse merken' trong Project Options).
        self._restore_window_geometry()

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
            if self.document_dirty:
                untitled = tr("ui.untitled", "Untitled")
                super().setWindowTitle(f"{APP_TITLE} - {untitled} *")
            else:
                super().setWindowTitle(APP_TITLE)
            return
        mark = " *" if self.document_dirty else ""
        super().setWindowTitle(f"{APP_TITLE} - {self._title}{mark}")

    def closeEvent(self, event):
        if not getattr(self, "_skip_close_prompt", False):
            mv = getattr(self, "main_view", None)
            if mv is not None and hasattr(mv, "confirm_unsaved_changes"):
                if not mv.confirm_unsaved_changes():
                    event.ignore()
                    return
        mv = getattr(self, "main_view", None)
        engine = getattr(mv, "pme_engine", None) if mv is not None else None
        if engine is not None and hasattr(engine, "stop"):
            try:
                engine.stop()
            except Exception:
                pass
        self._remember_window_geometry()
        self._unsubscribe_document()
        self._cleanup_media()
        super().closeEvent(event)

    def _cleanup_media(self):
        """Giải phóng nguồn media (VideoWidget) trước khi thoát, tránh log
        QFFmpeg::Demuxer / QObject::disconnect khi huỷ ứng dụng."""
        try:
            from gui.widget.video_widget import VideoWidget
        except Exception:
            return
        views = getattr(getattr(self, "main_view", None), "views", []) or []
        for v in views:
            panel = getattr(v, "panel", None)
            if panel is None or not hasattr(panel, "items"):
                continue
            for item in list(panel.items()):
                if isinstance(item, VideoWidget):
                    try:
                        item.cleanup()
                    except Exception:
                        pass

    # -----------------------------------------------------------------
    # Cau hinh ung dung (SettingsDialog -> AppSettings -> o day)
    # -----------------------------------------------------------------

    def _on_setting_changed(self, key: str):
        """Ap dung ngay mot muc vua doi trong hop Cai dat, khong can khoi dong lai."""
        if key == KEY_UI_FONT_SIZE:
            app = QApplication.instance()
            if app is None:
                return
            size = self.app_settings.ui_font_size()
            font = QFont(APP_FONT_FAMILY, size)
            # 1) Doi font cua toan app: widget ty de font theo se to/nho theo.
            app.setFont(font)
            # 2) Nap lai QSS: stylesheet dinh `font-size: Npx` cho nut/combo/nhan
            #    mo, ma px trong QSS khong chay theo app.setFont -> luc nap lai
            #    resource_manager phong chung theo ti le co chu nen cung to deu.
            apply_app_stylesheet(app)
            # 3) QTabBar la ngoai le can ep them: khi app co stylesheet no KHONG
            #    lay font moi tu app (do thuc nghiem: sau app.setFont(16),
            #    tabBar.font() van 9 va tabSizeHint nguyen 132x27), nen chu
            #    "Animation / Model / Script" giu co den khi mo lai app. Tab bar
            #    sinh SAU loi thi van dung (no doc font app luc tao) - chi can
            #    danh lai nhung cai dang ton tai, va phai danh SAU buoc 2.
            for bar in self.findChildren(QTabBar):
                bar.setFont(font)

    def _restore_window_geometry(self):
        """Phuc hoi kich thuoc + vi tri cua so lan truoc; neu khong co thi giua man hinh."""
        data = self.app_settings.window_geometry()
        if data and self.restoreGeometry(data):
            return
        self.center_window()

    def _remember_window_geometry(self):
        """Luu kich thuoc cua so khi dong (chi khi nguoi dung bat tuy chon nho)."""
        if self.app_settings.remember_window_geometry():
            self.app_settings.set_window_geometry(self.saveGeometry())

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
