from gui.node_item import BaseNodeItem

class TriggerNodeItem(BaseNodeItem):
    """Giao diện thẻ Trigger."""
    def __init__(self, key="Trigger", parent=None):
        super().__init__(key, node_type="TriggerNode", parent=parent)
        self.model_ref = None
        
    def bind_trigger_model(self, model):
        self.model_ref = model
        self.bind_model(model.key)
