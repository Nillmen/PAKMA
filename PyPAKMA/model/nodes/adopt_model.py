from model.base_model import Model

class AdoptModel(Model):
    """Thẻ Model bắt và xử lý sự kiện ngoại vi."""
    def __init__(self, key: str):
        super().__init__(key, 0.0)
