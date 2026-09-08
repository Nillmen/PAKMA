from gui.node_item import BaseNodeItem

class SensorNodeItem(BaseNodeItem):
    """
    Giao diện cho khối Cảm biến (Sensor). (Thuần Icon như JPAKMA)
    """
    def __init__(self, key="Sensor", parent=None):
        super().__init__(key, node_type="SensorNode", parent=parent)
        self.model_ref = None
        
    def bind_sensor_model(self, model):
        self.model_ref = model
        self.bind_model(model.key)
