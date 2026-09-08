from gui.node_item import BaseNodeItem

class AdoptNodeItem(BaseNodeItem):
    """Giao diện thẻ Adopt."""
    def __init__(self, key="Adopt", parent=None):
        super().__init__(key, node_type="AdoptNode", parent=parent)
        self.model_ref = None
        
    def bind_adopt_model(self, model):
        self.model_ref = model
        self.bind_model(model.key)
