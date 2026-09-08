import collections
import time
from model.base_model import Model
from model.notification_center import NotificationCenter

class GraphModel(Model):
    """
    Model lưu trữ dữ liệu chuỗi thời gian để vẽ đồ thị.
    Tự động giới hạn số điểm (trượt đi khi dữ liệu quá dài).
    """
    def __init__(self, key: str, max_points: int = 500):
        super().__init__(key, 0.0)
        self.max_points = max_points
        self.start_time = time.time()
        
        NotificationCenter.shared_center().subscribe("PME_Reset", self.on_reset)
        
        # Dùng deque để tự động xóa điểm cũ nhất khi vượt quá max_points
        self.x_data = collections.deque(maxlen=max_points)
        self.y_data = collections.deque(maxlen=max_points)
        
    def on_reset(self, sender, topic, data):
        self.x_data.clear()
        self.y_data.clear()
        self.start_time = time.time()
        NotificationCenter.shared_center().publish(self, f"ModelUpdate_{self.key}", ([], []))
        
    def connect_input(self, source_key: str):
        """Lắng nghe dữ liệu từ đầu vào"""
        NotificationCenter.shared_center().subscribe(
            f"ModelUpdate_{source_key}", 
            self.on_input_changed
        )
        
    def disconnect_input(self, source_key: str):
        """Ngắt kết nối dữ liệu từ đầu vào"""
        NotificationCenter.shared_center().unsubscribe(
            f"ModelUpdate_{source_key}", 
            self.on_input_changed
        )
        
    def on_input_changed(self, sender, topic, data):
        # Dữ liệu từ thẻ trước cập nhật
        t = time.time()
        if self.start_time is None:
            self.start_time = t
            
        relative_t = t - self.start_time
        
        # Cập nhật danh sách điểm
        self.x_data.append(relative_t)
        self.y_data.append(float(data))
        
        # Phát thông báo (truyền 2 mảng x và y ra ngoài để UI vẽ)
        NotificationCenter.shared_center().publish(self, f"ModelUpdate_{self.key}", (list(self.x_data), list(self.y_data)))
        
    def to_dict(self):
        d = super().to_dict()
        d["max_points"] = self.max_points
        return d
        
    def from_dict(self, data: dict):
        super().from_dict(data)
        self.max_points = data.get("max_points", self.max_points)
        self.x_data = collections.deque(maxlen=self.max_points)
        self.y_data = collections.deque(maxlen=self.max_points)
