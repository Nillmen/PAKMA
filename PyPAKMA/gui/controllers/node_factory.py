import typing
from model.base_model import Model
from model.nodes.function_model import FunctionModel
from model.nodes.sensor_model import SensorModel
from model.nodes.graph_model import GraphModel
from model.nodes.accumulator_model import AccumulatorModel
from model.nodes.variation_model import VariationModel
from model.nodes.adopt_model import AdoptModel
from model.nodes.steer_model import SteerModel
from model.nodes.trigger_model import TriggerModel

from gui.node_item import BaseNodeItem
from gui.nodes.constant_node import ConstantNodeItem
from gui.nodes.function_node import FunctionNodeItem
from gui.nodes.sensor_node import SensorNodeItem
from gui.nodes.graph_node import GraphNodeItem
from gui.nodes.accumulator_node import AccumulatorNodeItem
from gui.nodes.variation_node import VariationNodeItem
from gui.nodes.adopt_node import AdoptNodeItem
from gui.nodes.steer_node import SteerNodeItem
from gui.nodes.trigger_node import TriggerNodeItem

class NodeFactory:
    """Factory Pattern để quản lý việc tạo Model và NodeItem, tránh if-elif rườm rà."""
    
    @staticmethod
    def create_model(model_class_name: str, key: str) -> typing.Optional[Model]:
        registry = {
            "Model": lambda k: Model(key=k, value=0.0),
            "FunctionModel": lambda k: FunctionModel(key=k, expression="x"),
            "SensorModel": lambda k: SensorModel(key=k, channel=0),
            "GraphModel": lambda k: GraphModel(key=k, max_points=200),
            "AccumulatorModel": lambda k: AccumulatorModel(key=k, initial_value=0.0),
            "VariationModel": lambda k: VariationModel(key=k),
            "AdoptModel": lambda k: AdoptModel(key=k),
            "SteerModel": lambda k: SteerModel(key=k),
            "TriggerModel": lambda k: TriggerModel(key=k)
        }
        factory = registry.get(model_class_name)
        return factory(key) if factory else None

    @staticmethod
    def create_node_item(model_data: Model) -> BaseNodeItem:
        model_type = type(model_data).__name__
        registry = {
            "Model": ConstantNodeItem,
            "FunctionModel": FunctionNodeItem,
            "SensorModel": SensorNodeItem,
            "GraphModel": GraphNodeItem,
            "AccumulatorModel": AccumulatorNodeItem,
            "VariationModel": VariationNodeItem,
            "AdoptModel": AdoptNodeItem,
            "SteerModel": SteerNodeItem,
            "TriggerModel": TriggerNodeItem
        }
        
        item_class = registry.get(model_type, BaseNodeItem)
        node = item_class(model_data.key)
        node.setPos(model_data.pos_x, model_data.pos_y)
        
        # Gọi phương thức bind tương ứng với loại node
        if model_type == "Model":
            node.bind_constant_model(model_data)
        elif model_type == "FunctionModel":
            node.bind_function_model(model_data)
        elif model_type == "SensorModel":
            node.bind_sensor_model(model_data)
        elif model_type == "GraphModel":
            node.bind_graph_model(model_data)
        elif model_type == "AccumulatorModel":
            node.bind_accumulator_model(model_data)
        elif model_type == "VariationModel":
            node.bind_variation_model(model_data)
        elif model_type == "AdoptModel":
            node.bind_adopt_model(model_data)
        elif model_type == "SteerModel":
            node.bind_steer_model(model_data)
        elif model_type == "TriggerModel":
            node.bind_trigger_model(model_data)
        else:
            node.bind_model(model_data.key)
            
        # Kích hoạt cập nhật giao diện lần đầu
        node.on_model_update(None, None, model_data.value)
        return node
