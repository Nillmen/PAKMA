from gui.node_item import BaseNodeItem

class SteerNodeItem(BaseNodeItem):
    """Giao diện thẻ Steer."""
    def __init__(self, key="Steer", parent=None):
        super().__init__(key, node_type="SteerNode", parent=parent)
        self.model_ref = None
        
    def bind_steer_model(self, model):
        self.model_ref = model
        self.bind_model(model.key)
