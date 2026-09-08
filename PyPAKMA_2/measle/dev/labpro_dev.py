"""
Ánh xạ từ LabProDev.java & LabProIO.java.
Trình điều khiển thiết bị giao tiếp với Vernier LabPro qua giao tiếp nối tiếp Serial (sử dụng thư viện pyserial).
"""


class LabProDev:
    """
    Trình điều khiển cảm biến Vernier LabPro (Ánh xạ từ LabProDev.java).
    """
    def __init__(self, port: str = "COM1", baudrate: int = 38400):
        self.port = port
        self.baudrate = baudrate
        self.is_connected = False

    def connect(self) -> bool:
        """Kết nối tới cổng serial của LabPro."""
        return False

    def disconnect(self):
        """Ngắt kết nối."""
        self.is_connected = False
