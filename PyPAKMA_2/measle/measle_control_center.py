"""
Ánh xạ từ MeasleControlCenter.java.
Trung tâm điều khiển phần cứng đo lường, cấu hình cổng COM kết nối Vernier LabPro.
"""
from measle.measle_manager import MeasleManager


class MeasleControlCenter:
    """
    Trung tâm điều phối thiết bị cảm biến (Ánh xạ từ MeasleControlCenter.java).
    """
    def __init__(self, manager: MeasleManager = None):
        self.manager = manager or MeasleManager()
