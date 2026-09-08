"""
Ánh xạ từ Model.java.
Quản lý toàn bộ danh sách các biến trạng thái, tham số và quan hệ phụ thuộc tô-pô trong bài toán mô phỏng vật lý.
"""
from model.widget_model import WidgetModel
from model.notification_center import NotificationCenter


class Model:
    """
    Trọng tâm quản lý cấu trúc mô hình vật lý (Ánh xạ từ Model.java).
    Lưu trữ danh sách WidgetModel và bảng nối dây liên kết dữ liệu giữa các biến.
    """
    def __init__(self):
        self.widgets: dict[str, WidgetModel] = {}
        self.connections: list[tuple[str, str]] = []  # (source_name, dest_name)
        self.time: float = 0.0
        self.dt: float = 0.01

    def add_widget(self, wm: WidgetModel):
        """Thêm một WidgetModel vào mô hình."""
        self.widgets[wm.name] = wm
        NotificationCenter.default_center().post_notification("model_changed", wm)

    def remove_widget(self, name: str):
        """Xóa một WidgetModel khỏi mô hình."""
        if name in self.widgets:
            del self.widgets[name]
            # Xóa các liên kết nối dây liên quan
            self.connections = [c for c in self.connections if c[0] != name and c[1] != name]
            NotificationCenter.default_center().post_notification("model_changed", name)

    def add_connection(self, source_name: str, dest_name: str):
        """Thêm liên kết dữ liệu giữa biến nguồn và biến đích."""
        conn = (source_name, dest_name)
        if conn not in self.connections:
            self.connections.append(conn)
            NotificationCenter.default_center().post_notification("model_changed", conn)

    def get_widget(self, name: str) -> WidgetModel | None:
        return self.widgets.get(name)

    def clear(self):
        """Xóa toàn bộ mô hình."""
        self.widgets.clear()
        self.connections.clear()
        self.time = 0.0
        NotificationCenter.default_center().post_notification("model_cleared", None)
