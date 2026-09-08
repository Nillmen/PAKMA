from gui.node_item import BaseNodeItem
from model.notification_center import NotificationCenter

class FunctionNodeItem(BaseNodeItem):
    """
    Giao diện cho khối Hàm toán học đa biến. (Thuần Icon như JPAKMA)
    """
    def __init__(self, key="Function", parent=None):
        super().__init__(key, node_type="FunctionNode", parent=parent)
        self.model_ref = None
            
    def bind_function_model(self, model):
        self.model_ref = model
        self.bind_model(model.key)
