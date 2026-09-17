"""
Ánh xạ từ gui/Application.java.
Khởi tạo ứng dụng QApplication, nạp stylesheet và hiển thị MainFrame.
"""
import os
from PyQt6.QtWidgets import QApplication
from gui.main_frame import MainFrame
from util.resource_manager import apply_app_stylesheet


class PakmaApplication(QApplication):
    """
    Ứng dụng chính kế thừa QApplication.
    Tương ứng với de.uniwuerzburg.physik.pakma.gui.Application trong Java gốc.
    """
    def __init__(self, args):
        super().__init__(args)
        self.main_frame = None
        self.setup()

    def setup(self):
        # Áp dụng stylesheet tập trung từ Unified Resource Manager
        apply_app_stylesheet(self)
        
        # Giống JPAKMA: setFrame(mainFrame = new MainFrame(v));
        self.main_frame = MainFrame()
        self.main_frame.show()

        # Nạp tệp nếu được truyền qua tham số dòng lệnh CLI
        args = self.arguments()
        if len(args) > 1 and os.path.exists(args[1]):
            self.main_frame.main_view.load_file(args[1])
