import math
from model.base_model import Model
from model.notification_center import NotificationCenter

AVAILABLE_VARS = ['x', 'y', 'z', 'u', 'v', 'w']

class FunctionModel(Model):
    """
    Model lưu trữ và tính toán biểu thức toán học (ví dụ: x + y).
    Đã hỗ trợ N-to-N Wiring: nhận nhiều đầu vào cùng lúc (x, y, z...)
    """
    def __init__(self, key: str, expression="x * 2"):
        super().__init__(key, 0.0)
        self.expression = expression
        self.inputs = {} # Lữu trữ {source_key: {"var": "x", "value": 0.0}}
        
    def connect_input(self, source_key: str):
        if source_key in self.inputs:
            return
            
        # Tìm một biến (x, y, z...) chưa được sử dụng
        used_vars = [d["var"] for d in self.inputs.values()]
        var_name = f"var{len(self.inputs)+1}"
        for v in AVAILABLE_VARS:
            if v not in used_vars:
                var_name = v
                break
                
        self.inputs[source_key] = {"var": var_name, "value": 0.0}
        
        NotificationCenter.shared_center().subscribe(
            f"ModelUpdate_{source_key}", 
            self.on_input_changed
        )
        self._notify_vars_changed()
        
    def disconnect_input(self, source_key: str):
        if source_key in self.inputs:
            del self.inputs[source_key]
            NotificationCenter.shared_center().unsubscribe(
                f"ModelUpdate_{source_key}", 
                self.on_input_changed
            )
            self._notify_vars_changed()
            self.evaluate()
            
    def _notify_vars_changed(self):
        # Báo cho giao diện biết tên biến vừa gán
        var_map = {d["var"]: key for key, d in self.inputs.items()}
        NotificationCenter.shared_center().publish(self, f"FunctionVarsUpdated_{self.key}", var_map)
        
    def on_input_changed(self, sender, topic, data):
        source_key = topic.replace("ModelUpdate_", "")
        if source_key in self.inputs:
            self.inputs[source_key]["value"] = float(data)
            self.evaluate()
        
    def evaluate(self):
        try:
            # Môi trường an toàn cho eval, hỗ trợ toán học
            safe_env = {"math": math}
            safe_env.update(math.__dict__)
            
            # Bơm toàn bộ các biến x, y, z... vào không gian tính toán
            for data in self.inputs.values():
                safe_env[data["var"]] = data["value"]
            
            # Tính toán biểu thức
            result = eval(self.expression, {"__builtins__": {}}, safe_env)
            self.value = float(result) # Kích hoạt setter -> báo cáo Pub/Sub ra UI
        except Exception:
            # Khi bị lỗi cú pháp hoặc thiếu biến (ngắt dây cáp)
            self.value = 0.0
            
    def to_dict(self):
        d = super().to_dict()
        d["expression"] = self.expression
        return d
        
    def from_dict(self, data: dict):
        super().from_dict(data)
        self.expression = data.get("expression", self.expression)
