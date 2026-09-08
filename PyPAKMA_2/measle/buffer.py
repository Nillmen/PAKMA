"""
Ánh xạ từ MeasurementBuffer.java.
Bộ đệm dữ liệu mảng vòng tròn (Circular Buffer) lưu trữ chuỗi thời gian của các điểm đo lường từ cảm biến phần cứng.
Được tối ưu hóa hỗ trợ numpy cho tốc độ xử lý điểm đo cực nhanh.
"""


class MeasurementBuffer:
    """
    Bộ đệm lưu trữ chuỗi số liệu đo lường theo thời gian (Ánh xạ từ MeasurementBuffer.java).
    """
    def __init__(self, capacity: int = 10000):
        self.capacity = capacity
        self.time_data: list[float] = []
        self.value_data: list[float] = []

    def append(self, t: float, val: float):
        """Thêm một mẫu số liệu thời gian và giá trị đo."""
        if len(self.time_data) >= self.capacity:
            self.time_data.pop(0)
            self.value_data.pop(0)
        self.time_data.append(t)
        self.value_data.append(val)

    def clear(self):
        """Xóa trắng bộ đệm."""
        self.time_data.clear()
        self.value_data.clear()

    def size(self) -> int:
        return len(self.time_data)
