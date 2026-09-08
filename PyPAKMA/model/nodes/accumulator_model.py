from model.base_model import Model
from model.notification_center import NotificationCenter

class AccumulatorModel(Model):
    """
    Model Tích phân (Stock/Accumulator).
    Dùng thuật toán Euler siêu tốc để mô phỏng tích lũy:
    Giá_trị_mới = Giá_trị_cũ + Tốc_độ_thay_đổi * dt
    """
    def __init__(self, key: str, initial_value: float = 0.0):
        super().__init__(key, initial_value)
        self.initial_value = initial_value
        self.input_rate = 0.0
        self.input_key = None
        
        # Hỗ trợ Đa Nguồn (Multi-source): Mỗi sợi dây nối vào sẽ là 1 dòng chảy
        self.input_rates = {} # key: source_key, value: rate_value
        
        # Đăng ký nhận nhịp đập từ tim của hệ thống (PME Engine)
        NotificationCenter.shared_center().subscribe("PME_Tick", self.on_tick)
        NotificationCenter.shared_center().subscribe("PME_Reset", self.on_reset)
        
    def on_reset(self, sender, topic, data):
        self.value = self.initial_value
        
    def connect_input(self, source_key: str):
        self.input_rates[source_key] = 0.0
        NotificationCenter.shared_center().subscribe(
            f"ModelUpdate_{source_key}", 
            self.on_input_changed
        )
        
    def disconnect_input(self, source_key: str):
        if source_key in self.input_rates:
            del self.input_rates[source_key]
            NotificationCenter.shared_center().unsubscribe(
                f"ModelUpdate_{source_key}", 
                self.on_input_changed
            )
            
    def on_input_changed(self, sender, topic, data):
        # Trích xuất source_key từ topic (VD: "ModelUpdate_Constant_1" -> "Constant_1")
        source_key = topic.replace("ModelUpdate_", "")
        self.input_rates[source_key] = float(data)
        
    def on_tick(self, sender, topic, dt):
        # Thuật toán Euler: Tính diện tích hình chữ nhật của vi phân
        total_rate = sum(self.input_rates.values())
        new_val = self.value + (total_rate * dt)
        self.value = float(new_val) # Kích hoạt Data Binding vẽ UI
        
    def to_dict(self):
        d = super().to_dict()
        d["initial_value"] = self.initial_value
        return d
        
    def from_dict(self, data: dict):
        super().from_dict(data)
        self.initial_value = data.get("initial_value", self.initial_value)
