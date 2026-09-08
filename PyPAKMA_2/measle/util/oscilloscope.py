"""
Ánh xạ từ Oscilloscope.java.
Tiện ích hiển thị dao động ký (Oscilloscope) hiển thị sóng tín hiệu cảm biến thời gian thực.
"""


class Oscilloscope:
    """
    Dao động ký ảo (Ánh xạ từ Oscilloscope.java).
    """
    def __init__(self, time_span: float = 10.0):
        self.time_span = time_span
