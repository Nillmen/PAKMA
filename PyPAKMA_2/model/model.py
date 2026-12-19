"""
Ánh xạ từ Model.java.
Quản lý toàn bộ danh sách các biến trạng thái, tham số và quan hệ phụ thuộc tô-pô trong bài toán mô phỏng vật lý.
"""
from model.widget_model import WidgetModel
from model.notification_center import NotificationCenter
from util.math_util import rewrite_object_reference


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

    def rename_widget(self, old_name: str, new_name: str):
        """Đổi tên một WidgetModel trong mô hình và cập nhật các liên kết phụ thuộc."""
        if old_name == new_name or not old_name or not new_name:
            return
        wm = self.widgets.pop(old_name, None)
        if wm is not None:
            wm.name = new_name
            wm.put("__NAME__", new_name)
            wm.put("name", new_name)
            self.widgets[new_name] = wm

        # Cập nhật danh sách liên kết dây
        new_conns = []
        for src, dst in self.connections:
            s = new_name if src == old_name else src
            d = new_name if dst == old_name else dst
            new_conns.append((s, d))
        self.connections = new_conns

        # D-i: lan truyen token <old_name> / old_name.<prop> trong MOI term
        # (va moi chuoi) cua MOI WidgetModel -> lien ket cong thuc khong bi treo
        # sau khi doi ten nguon. (data la nguon that ma resolver doc; giu dong
        # bo properties.)
        low_old = old_name.lower()
        for other in self.widgets.values():
            for k, v in list(other.data.items()):
                if not isinstance(v, str):
                    continue
                if (k.endswith("_target") or k.lower() == "coordsys") and v.strip().lower() == low_old:
                    nv = new_name
                elif low_old in v.lower():
                    nv = rewrite_object_reference(v, old_name, new_name)
                else:
                    continue
                if nv != v:
                    other.data[k] = nv
                    if k in other.properties:
                        other.properties[k] = nv

        NotificationCenter.default_center().post_notification("model_changed", (old_name, new_name))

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
