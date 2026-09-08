import os
from PyQt6.QtWidgets import QListWidget, QListWidgetItem
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt, QSize

class NodePaletteWidget(QListWidget):
    """
    Bảng công cụ chứa danh sách các Node để người dùng kéo thả vào Canvas.
    Tái sử dụng các icon hoài niệm từ JPAKMA cũ.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        # Bật chế độ cho phép người dùng túm lấy Item
        self.setDragEnabled(True)
        self.setIconSize(QSize(32, 32))
        self.setSpacing(5)
        
        base_dir = os.path.dirname(os.path.abspath(__file__))
        img_dir = os.path.join(base_dir, "resources", "images")
        
        # Danh sách công cụ trong Model Tab (đúng thứ tự JPAKMA gốc: Pointer → Effect Arrow → Separator → Nodes)
        tools = [
            ("__Pointer__", "Pointer (Chọn/Di chuyển)", "pointer.gif"),
            ("__EffectArrow__", "Effect Arrow (Nối dây cáp)", "pm_effectarrow.gif"),
            ("Model", "Constant (Hằng số)", "pm_constant.gif"),
            ("FunctionModel", "Function (Hàm toán học)", "pm_function.gif"),
            ("AccumulatorModel", "Accumulator (Tích phân)", "pm_accumulate.gif"),
            ("VariationModel", "Variation (Biến thiên)", "pm_variation.gif"),
            ("SensorModel", "Sensor (Cảm biến LabPro)", "pm_measure.gif"),
            ("AdoptModel", "Adopt (Bắt sự kiện)", "pm_adopt.gif"),
            ("SteerModel", "Steer (Điều hướng)", "pm_steer.gif"),
            ("TriggerModel", "Trigger (Kích hoạt)", "pm_trigger.gif")
        ]
        
        for model_class, name, icon_file in tools:
            item = QListWidgetItem(name)
            icon_path = os.path.join(img_dir, icon_file)
            if os.path.exists(icon_path):
                item.setIcon(QIcon(icon_path))
            
            # Gắn dữ liệu ẩn vào Item để phân biệt lúc thả chuột
            item.setData(Qt.ItemDataRole.UserRole, model_class)
            self.addItem(item)
