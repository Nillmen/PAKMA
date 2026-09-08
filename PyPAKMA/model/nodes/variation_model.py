from model.base_model import Model

class VariationModel(Model):
    """Thẻ Model tạo sự biến thiên / ngẫu nhiên."""
    def __init__(self, key: str):
        super().__init__(key, 0.0)
