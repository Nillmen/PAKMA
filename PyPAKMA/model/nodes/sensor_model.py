from model.base_model import Model
from model.notification_center import NotificationCenter
import threading
import time

class SensorModel(Model):
    """
    Model hứng dữ liệu từ phần cứng (LabPro).
    """
    def __init__(self, key: str, channel: int = 0):
        super().__init__(key, 0.0)
        self.channel = channel
        self.last_update_time = 0
        
        # Đăng ký nhận dữ liệu từ cảm biến
        NotificationCenter.shared_center().subscribe("labpro:datareceived", self.on_sensor_data)
        
    def on_sensor_data(self, sender, topic, data):
        # data là tuple (time, [val1, val2...])
        t, sensor_values = data
        
        # Chống nghẽn tín hiệu đồ họa: Nếu tốc độ bắn quá nhanh (nhỏ hơn 20ms), ta chỉ cập nhật UI 50 lần/giây.
        # Ở cấp độ Model, ta vẫn nhận đủ data để lưu file, nhưng hàm setter sẽ kích hoạt sự kiện UI.
        current_time = time.time()
        
        if self.channel < len(sensor_values):
            new_val = sensor_values[self.channel]
            
            # Cập nhật giá trị
            # Chỉ bắn tín hiệu cập nhật UI nếu đã trôi qua > 30ms kể từ lần cuối
            if current_time - self.last_update_time > 0.03:
                self.value = new_val # gọi setter kích hoạt UI
                self.last_update_time = current_time
            else:
                self._value = new_val # cập nhật ngầm không kích hoạt UI
                
    def to_dict(self):
        d = super().to_dict()
        d["channel"] = self.channel
        return d
        
    def from_dict(self, data: dict):
        super().from_dict(data)
        self.channel = data.get("channel", self.channel)
