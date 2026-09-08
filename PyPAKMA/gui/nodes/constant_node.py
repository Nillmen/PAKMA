from gui.node_item import BaseNodeItem

class ConstantNodeItem(BaseNodeItem):
    """
    Giao diện cho khối dữ liệu hằng số.
    """
    def __init__(self, key="Constant", parent=None):
        super().__init__(key, node_type="ConstantNode", parent=parent)
        self.model_ref = None
                
    def bind_constant_model(self, model):
        self.model_ref = model
        self.bind_model(model.key)
