"""
Ánh xạ từ MeasleManager.java & BufferedMeasleManager.java.
Trình quản lý các kênh dữ liệu đo lường, kết nối thiết bị cảm biến và cấp phát dữ liệu vào mô hình.
"""
from measle.buffer import MeasurementBuffer


class MeasleManager:
    """
    Quản trị trung tâm hệ thống đo lường phần cứng (Ánh xạ từ MeasleManager.java).
    """
    def __init__(self):
        self.channels: dict[str, MeasurementBuffer] = {}
        self.sampling_rate: float = 100.0  # Hz
        self.is_measuring: bool = False

    def register_channel(self, channel_name: str) -> MeasurementBuffer:
        """Đăng ký một kênh đo mới."""
        buf = MeasurementBuffer()
        self.channels[channel_name] = buf
        return buf

    def start_measurement(self):
        """Bắt đầu thu thập dữ liệu đo."""
        self.is_measuring = True

    def stop_measurement(self):
        """Dừng thu thập dữ liệu đo."""
        self.is_measuring = False
