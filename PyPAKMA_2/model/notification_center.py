"""
Ánh xạ từ NotificationCenter.java & Subscriber.java.
Hệ thống Observer phân phối sự kiện đồng bộ/bất đồng bộ giữa tầng Dữ liệu (Model) và tầng Giao diện (View).
"""
from typing import Callable, Any


class NotificationCenter:
    """
    Trung tâm thông báo toàn cục theo mẫu Observer Pattern (Ánh xạ từ NotificationCenter.java).
    Cho phép các đối tượng Model phát tín hiệu thay đổi và View đăng ký lắng nghe tự động.
    """
    _default_center = None

    def __init__(self):
        self._listeners: dict[str, list[Callable[[str, Any], None]]] = {}

    @classmethod
    def default_center(cls) -> "NotificationCenter":
        """Lấy phiên bản singleton mặc định của NotificationCenter."""
        if cls._default_center is None:
            cls._default_center = NotificationCenter()
        return cls._default_center

    def add_observer(self, event_name: str, callback: Callable[[str, Any], None]):
        """Đăng ký lắng nghe sự kiện."""
        if event_name not in self._listeners:
            self._listeners[event_name] = []
        if callback not in self._listeners[event_name]:
            self._listeners[event_name].append(callback)

    def remove_observer(self, event_name: str, callback: Callable[[str, Any], None]):
        """Hủy đăng ký sự kiện."""
        if event_name in self._listeners and callback in self._listeners[event_name]:
            self._listeners[event_name].remove(callback)

    def post_notification(self, event_name: str, data: Any = None):
        """Phát thông báo tới tất cả các subscriber đã đăng ký."""
        for callback in self._listeners.get(event_name, []):
            try:
                callback(event_name, data)
            except Exception as e:
                print(f"[NotificationCenter] Error delivering {event_name}: {e}")
