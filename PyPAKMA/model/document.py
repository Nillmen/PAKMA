import json
import xml.etree.ElementTree as ET
from model.notification_center import NotificationCenter
from model.base_model import Model

class Document:
    """
    Vùng chứa trung tâm của mọi dữ liệu.
    Quản lý danh sách các Model và chức năng Save/Load.
    """
    def __init__(self):
        self.widget_data = {}
        self.modified = False
        
    def put(self, model: Model):
        if not model or not model.key:
            return False
            
        self.widget_data[model.key] = model
        self.modified = True
        
        # Báo cáo cho hệ thống biết có model mới
        NotificationCenter.shared_center().publish(self, "document:add", model)
        return True
        
    def get(self, key: str):
        return self.widget_data.get(key)
        
    def remove(self, key: str):
        if key in self.widget_data:
            model = self.widget_data.pop(key)
            self.modified = True
            NotificationCenter.shared_center().publish(self, "document:remove", model)
            return model
        return None
        
    def clear(self):
        self.widget_data.clear()
        self.modified = True
        NotificationCenter.shared_center().publish(self, "document:clear", None)
        
    # --- JSON Support ---
    def save_to_json(self, filepath: str):
        data = {k: v.to_dict() for k, v in self.widget_data.items()}
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
            
    def load_from_json(self, filepath: str):
        self.clear()
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for key, dict_val in data.items():
                m = Model(key=key)
                m.from_dict(dict_val)
                self.put(m)
                
    # --- XML Support (Tương thích JPAKMA cũ) ---
    def save_to_xml(self, filepath: str):
        root = ET.Element("document")
        for key, model in self.widget_data.items():
            model_el = ET.SubElement(root, "model")
            model_el.set("key", key)
            for k, v in model.to_dict().items():
                attr = ET.SubElement(model_el, k)
                attr.text = str(v)
                
        tree = ET.ElementTree(root)
        tree.write(filepath, encoding='utf-8', xml_declaration=True)
        
    def load_from_xml(self, filepath: str):
        self.clear()
        try:
            tree = ET.parse(filepath)
            root = tree.getroot()
            for model_el in root.findall('model'):
                key = model_el.get('key')
                if key:
                    m = Model(key=key)
                    # Đọc và ánh xạ các tag con vào dict
                    data_dict = {}
                    for child in model_el:
                        data_dict[child.tag] = child.text
                    m.from_dict(data_dict)
                    self.put(m)
        except Exception as e:
            print(f"Lỗi đọc XML: {e}")
