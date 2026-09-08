from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QDialogButtonBox, QLabel
from model.base_model import Model

class NodePropertyDialog(QDialog):
    """Cửa sổ Popup (Control Center) dùng để chỉnh sửa thuộc tính của thẻ."""
    
    def __init__(self, model: Model, parent=None):
        super().__init__(parent)
        self.model = model
        self.model_type = type(model).__name__
        
        self.setWindowTitle(f"Properties: {self.model.key}")
        self.setMinimumWidth(300)
        
        # Bố cục chính
        self.layout = QVBoxLayout(self)
        
        # Bố cục Form để đặt các ô nhập liệu
        self.form_layout = QFormLayout()
        self.layout.addLayout(self.form_layout)
        
        # Lưu các ô input để lấy dữ liệu sau này
        self.inputs = {}
        
        self._build_dynamic_form()
        
        # Các nút bấm OK / Cancel
        self.button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        
        self.layout.addWidget(self.button_box)
        
    def _build_dynamic_form(self):
        """Sinh ra các trường nhập liệu tương ứng với loại thẻ."""
        # Trường Name (Chỉ đọc)
        name_label = QLabel(self.model.key)
        name_label.setStyleSheet("font-weight: bold; color: blue;")
        self.form_layout.addRow("Node ID:", name_label)
        
        if self.model_type == "Model":
            # Constant Node
            self.inputs["value"] = QLineEdit(str(self.model.value))
            self.form_layout.addRow("Constant Value:", self.inputs["value"])
            
        elif self.model_type == "FunctionModel":
            # Function Node
            self.inputs["expression"] = QLineEdit(getattr(self.model, "expression", "x"))
            self.form_layout.addRow("Expression f(...):", self.inputs["expression"])
            
        elif self.model_type == "AccumulatorModel":
            # Accumulator Node
            self.inputs["initial_value"] = QLineEdit(str(getattr(self.model, "initial_value", 0.0)))
            self.form_layout.addRow("Initial Value:", self.inputs["initial_value"])
            
        elif self.model_type == "SensorModel":
            # Sensor Node
            self.inputs["channel"] = QLineEdit(str(getattr(self.model, "channel", 0)))
            self.form_layout.addRow("Sensor Channel:", self.inputs["channel"])
            
        elif self.model_type == "GraphModel":
            # Graph Node
            self.inputs["max_points"] = QLineEdit(str(getattr(self.model, "max_points", 200)))
            self.form_layout.addRow("Max Points:", self.inputs["max_points"])
            
    def accept(self):
        """Khi người dùng bấm OK, cập nhật lại Model và phát sóng (publish)."""
        from model.notification_center import NotificationCenter
        
        try:
            if self.model_type == "Model":
                self.model.value = float(self.inputs["value"].text())
                
            elif self.model_type == "FunctionModel":
                self.model.expression = self.inputs["expression"].text()
                self.model.evaluate()
                
            elif self.model_type == "AccumulatorModel":
                self.model.initial_value = float(self.inputs["initial_value"].text())
                # Reset lại giá trị tích phân
                self.model.value = self.model.initial_value
                NotificationCenter.shared_center().publish(self.model, f"ModelUpdate_{self.model.key}", self.model.value)
                
            elif self.model_type == "SensorModel":
                self.model.channel = int(self.inputs["channel"].text())
                
            elif self.model_type == "GraphModel":
                self.model.max_points = int(self.inputs["max_points"].text())
                
        except ValueError:
            pass # Bỏ qua nếu nhập sai định dạng số
            
        super().accept()
