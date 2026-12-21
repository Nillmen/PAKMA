"""
Ánh xạ từ gui/Application.java.
Khởi tạo ứng dụng QApplication, nạp stylesheet và hiển thị MainFrame.
"""
import os
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from gui.main_frame import MainFrame
from gui.dlg.dialog_scroll_fit import (install_group_title_clearance,
                                        install_input_height_fit)
from util.resource_manager import apply_app_stylesheet, apply_light_palette, get_app_icon
from util.constants import APP_QT_STYLE, APP_FONT_FAMILY
from util.app_settings import AppSettings


def _set_windows_app_user_model_id(app_id: str = "PAKMA.PyPAKMA.2") -> None:
    """Gan AppUserModelID tren Windows de Taskbar hien dung icon PyPAKMA thay vi icon Python."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
    except Exception:
        pass


class PakmaApplication(QApplication):
    """
    Ứng dụng chính kế thừa QApplication.
    Tương ứng với de.uniwuerzburg.physik.pakma.gui.Application trong Java gốc.
    """
    def __init__(self, args):
        _set_windows_app_user_model_id()
        super().__init__(args)
        self.main_frame = None
        self.setup()

    def setup(self):
        # Gan bieu tuong ung dung cap QApplication de cua so chinh va moi hop thoai deu ke thua
        app_icon = get_app_icon()
        if not app_icon.isNull():
            self.setWindowIcon(app_icon)

        # Ep kieu Fusion + khoa font mac dinh TRUOC khi tao widget de giao dien
        # render dong nhat moi may (khong phu thuoc native style Windows accent/DPI).
        self.setStyle(APP_QT_STYLE)
        # Fusion tren Qt 6.5+ doc theo palette dark-mode cua Windows -> toolbar/menu
        # 'toi thui' (nhung vung QSS khong ph). Ep palette SANG co dinh (hard-code,
        # bat chu theme OS) de dong nhat moi may - an tohon standardPalette().
        apply_light_palette(self)
        # Co chu lay tu hop Cai dat (QSettings); APP_FONT_SIZE chi la mac dinh
        # lan chay dau, nguoi dung doi thi lần sau vẫn giữ.
        self.setFont(QFont(APP_FONT_FAMILY, AppSettings.get_instance().ui_font_size()))

        # Áp dụng stylesheet tập trung từ Unified Resource Manager
        apply_app_stylesheet(self)

        # Ten khung (QGroupBox) trong cac hop thoai duoc QSS de cho bang so px
        # co dinh, khong theo co chu -> co chu lon thi de len noi dung va noi
        # ben trong bi nen. Bo loc nay tu do le theo vung ten that roi keo hop
        # thoai cao ra dung so px vua nong, khong can sua tung file.
        self._group_title_filter = install_group_title_clearance(self)

        # O nhap/combo cung bi cac sheet ep chieu cao bang px co dinh
        # (setMinimumHeight(26)/setMaximumHeight(28)) -> chu lon thi bi cat doc.
        # Bo loc nay nong san chieu cao theo sizeHint hien tai, chi khi can.
        self._input_height_filter = install_input_height_fit(self)

        # Giống JPAKMA: setFrame(mainFrame = new MainFrame(v));
        self.main_frame = MainFrame()
        self.main_frame.show()

        # Nạp tệp nếu được truyền qua tham số dòng lệnh CLI
        args = self.arguments()
        if len(args) > 1 and os.path.exists(args[1]):
            self.main_frame.main_view.load_file(args[1])

        # Khởi động ngầm nạp sẵn các module Dialog & AST compiler để khi nhấp đúp sẽ mở tức thì (<15ms)
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(100, self.warmup_dialogs)

    def warmup_dialogs(self):
        """Khởi động ngầm nạp sẵn các module Dialog, AST compiler và font cache để tăng tốc mở dialog tức thì (<50ms)."""
        try:
            # 1. Nạp trước các module Dialog đa tab & Sheets
            import gui.dlg.property_dialog
            import gui.dlg.spring_sheet
            import gui.dlg.fusspunkt_sheet
            import gui.dlg.farb_sheet
            import gui.dlg.pm_cumulate_dialog
            import gui.dlg.pm_variation_dialog
            import gui.dlg.pm_function_dialog
            from PyQt6.QtWidgets import QColorDialog, QLabel
            from gui.input.formula_line_edit import FormulaLineEdit

            # 2. Khởi tạo trước AST parser và cache biến
            FormulaLineEdit.validate_formula("t", {"t"})

            # 3. Rasterize thật các ký tự Unicode biểu tượng lên QPixmap nhỏ để Windows
            # DirectWrite cache font fallback (Segoe UI Symbol) ngay lúc khởi động nền,
            # tránh cú khựng ~1.2s khi mở hộp thoại Properties lần đầu tiên.
            from PyQt6.QtGui import QPixmap, QPainter
            pm = QPixmap(32, 20)
            pm.fill()
            p = QPainter(pm)
            p.setFont(self.font())
            p.drawText(0, 14, "✓ ⚠ • Δ X₀ Y₀ ° —")
            p.end()
        except Exception:
            pass


