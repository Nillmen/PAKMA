from model.base_model import Model

class SteerModel(Model):
    """Thẻ Model điều hướng và lái hệ thống mô phỏng."""
    def __init__(self, key: str):
        super().__init__(key, 0.0)
