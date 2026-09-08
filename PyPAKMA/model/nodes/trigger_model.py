from model.base_model import Model

class TriggerModel(Model):
    """Thẻ Model kích hoạt sự kiện khi đạt một điều kiện ngưỡng."""
    def __init__(self, key: str):
        super().__init__(key, 0.0)
