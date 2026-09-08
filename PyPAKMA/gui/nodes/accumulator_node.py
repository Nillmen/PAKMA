from gui.node_item import BaseNodeItem
from model.nodes.accumulator_model import AccumulatorModel

class AccumulatorNodeItem(BaseNodeItem):
    """
    Giao diện khối Tích Phân. (Thuần Icon như JPAKMA)
    Giá trị ban đầu (Initial Value) sẽ được thiết lập qua hộp thoại Control Center.
    """
    def __init__(self, key="Accumulator", parent=None):
        super().__init__(key, node_type="AccumulatorNode", parent=parent)
        self.model_ref = None
        
    def bind_accumulator_model(self, model: AccumulatorModel):
        self.model_ref = model
        self.bind_model(model.key)

