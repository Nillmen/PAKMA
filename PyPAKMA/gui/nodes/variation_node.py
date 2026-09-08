from gui.node_item import BaseNodeItem

class VariationNodeItem(BaseNodeItem):
    """Giao diện thẻ Variation (Biến thiên)."""
    def __init__(self, key="Variation", parent=None):
        super().__init__(key, node_type="VariationNode", parent=parent)
        self.model_ref = None
        
    def bind_variation_model(self, model):
        self.model_ref = model
        self.bind_model(model.key)
