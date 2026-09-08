from PyQt6.QtWidgets import QFileDialog, QMessageBox
from gui.node_item import BaseNodeItem

class FileController:
    """Controller phụ trách việc Mở và Lưu file, tách biệt khỏi MainWindow."""
    
    def __init__(self, parent_widget, document, scene):
        self.parent = parent_widget
        self.document = document
        self.scene = scene
        
    def save_file(self):
        # Đồng bộ tọa độ giao diện vào Model trước khi lưu
        for item in self.scene.items():
            if isinstance(item, BaseNodeItem):
                m = self.document.get(item.bound_key)
                if m:
                    m.pos_x = item.x()
                    m.pos_y = item.y()
                    
        file_name, _ = QFileDialog.getSaveFileName(self.parent, "Save File", "", "JSON Files (*.json);;XML Files (*.xml)")
        if file_name:
            if file_name.endswith('.xml'):
                self.document.save_to_xml(file_name)
            else:
                self.document.save_to_json(file_name)
            QMessageBox.information(self.parent, "Thành công", "Đã lưu file!")
            
    def load_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self.parent, "Open File", "", "JSON Files (*.json);;XML Files (*.xml)")
        if file_name:
            if file_name.endswith('.xml'):
                self.document.load_from_xml(file_name)
            else:
                self.document.load_from_json(file_name)
