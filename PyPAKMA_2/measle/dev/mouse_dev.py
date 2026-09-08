"""
Ánh xạ từ MouseDev.java.
Sử dụng con trỏ chuột như một thiết bị đo cảm biến tọa độ X, Y và vận tốc kéo tay thời gian thực.
"""


class MouseDev:
    """
    Trình điều khiển cảm biến chuột (Ánh xạ từ MouseDev.java).
    """
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
