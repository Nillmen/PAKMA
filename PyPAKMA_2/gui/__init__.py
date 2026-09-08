"""
Package `gui` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui`).
Gói giao diện người dùng chính của PyPAKMA_2 xây dựng bằng PyQt6 thuần Code (Pure Python Code UI Architecture).
- PakmaApplication: Lớp điều phối vòng đời ứng dụng Application.
- MainFrame: Cửa sổ ứng dụng chính MainFrame.
- MainView: Khung nhìn trung tâm điều hướng 3 Tabs và Toolbar.
- GraphView: Tab Animation mô phỏng hoạt họa và đồ thị.
- PMView: Tab Model mô hình hóa vật lý.
- ScriptView: Tab Script soạn thảo và gỡ lỗi kịch bản PASCL.
"""
from gui.application import PakmaApplication
from gui.main_frame import MainFrame
from gui.main_view import MainView
from gui.graph_view import GraphView
from gui.pm_view import PMView
from gui.script_view import ScriptView

__all__ = [
    "PakmaApplication",
    "MainFrame",
    "MainView",
    "GraphView",
    "PMView",
    "ScriptView",
]
