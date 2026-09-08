from model.notification_center import NotificationCenter
from model.document import Document

class WiringController:
    """Controller phụ trách việc kết nối và ngắt kết nối các đường truyền dữ liệu (Wires)."""
    
    def __init__(self, document: Document):
        self.document = document
        
        # Đăng ký lắng nghe sự kiện từ giao diện (cắm cáp/rút cáp)
        NotificationCenter.shared_center().subscribe("WiringConnected", self.on_wiring_connected)
        NotificationCenter.shared_center().subscribe("WiringDisconnected", self.on_wiring_disconnected)
        
    def on_wiring_connected(self, sender, topic, data):
        source_key, dest_key = data
        source_model = self.document.get(source_key)
        dest_model = self.document.get(dest_key)
        
        if dest_model and hasattr(dest_model, 'connect_input'):
            dest_model.connect_input(source_key)
            
            # [HOTFIX] Truyền ngay lập tức giá trị hiện tại của thẻ nguồn sang thẻ đích
            # Tránh lỗi thẻ đích nhận giá trị 0.0 do chưa có sự kiện cập nhật từ nguồn
            if source_model:
                NotificationCenter.shared_center().publish(
                    source_model, f"ModelUpdate_{source_key}", source_model.value
                )
                
    def on_wiring_disconnected(self, sender, topic, data):
        source_key, dest_key = data
        dest_model = self.document.get(dest_key)
        if hasattr(dest_model, 'disconnect_input'):
            dest_model.disconnect_input(source_key)
