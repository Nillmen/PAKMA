from model.notification_center import NotificationCenter

class Model:
    """
    Lớp Model cơ sở chịu trách nhiệm lưu trữ tham số vật lý.
    Tuyệt đối không chứa code PyQt.
    """
    def __init__(self, key: str, value=0.0):
        self.key = key
        self._value = value
        self.pos_x = 0.0
        self.pos_y = 0.0
        
    @property
    def value(self):
        return self._value
        
    @value.setter
    def value(self, new_val):
        self._value = float(new_val)
        # Gửi sự kiện cập nhật ra toàn hệ thống (UI sẽ lắng nghe cái này)
        NotificationCenter.shared_center().publish(
            sender=self,
            topic=f"ModelUpdate_{self.key}",
            data=self._value
        )
        
    def to_dict(self):
        return {
            "key": self.key,
            "value": self.value,
            "pos_x": self.pos_x,
            "pos_y": self.pos_y
        }
        
    def from_dict(self, data: dict):
        self.key = data.get("key", self.key)
        self.pos_x = float(data.get("pos_x", 0.0))
        self.pos_y = float(data.get("pos_y", 0.0))
        self.value = float(data.get("value", 0.0))

