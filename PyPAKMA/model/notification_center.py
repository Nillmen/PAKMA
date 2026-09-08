class NotificationCenter:
    """
    Triển khai mẫu thiết kế Pub/Sub (Observer) thuần Python.
    Tương đương class NotificationCenter.java trong JPAKMA.
    Đảm bảo việc truyền tín hiệu giữa Model (dữ liệu) và GUI mà không vi phạm chuẩn MVC.
    """
    _instance = None
    
    def __new__(cls):
        # Đảm bảo chỉ có 1 instance duy nhất (Singleton pattern)
        if cls._instance is None:
            cls._instance = super(NotificationCenter, cls).__new__(cls)
            cls._instance.queues = {}
        return cls._instance
        
    @classmethod
    def shared_center(cls):
        return cls()
        
    def subscribe(self, topic: str, callback: callable):
        """Đăng ký lắng nghe một kênh (topic)"""
        if not topic or not callback:
            return
            
        if topic not in self.queues:
            self.queues[topic] = set()
            
        self.queues[topic].add(callback)
        
    def unsubscribe(self, topic: str, callback: callable):
        """Hủy đăng ký"""
        if topic in self.queues:
            if callback in self.queues[topic]:
                self.queues[topic].remove(callback)
            if not self.queues[topic]:
                del self.queues[topic]
                
    def publish(self, sender, topic: str, data=None):
        """Bắn tín hiệu thông báo cho tất cả những ai đang lắng nghe"""
        if not topic:
            return
            
        if topic in self.queues:
            dead_callbacks = []
            # Chạy qua danh sách các callback đã đăng ký và gọi chúng
            for callback in list(self.queues[topic]):
                try:
                    callback(sender, topic, data)
                except RuntimeError as e:
                    # Bắt lỗi PyQt khi đối tượng C++ (ví dụ BaseNodeItem) đã bị xóa khỏi bộ nhớ
                    if "has been deleted" in str(e):
                        dead_callbacks.append(callback)
                    else:
                        print(f"Lỗi khi gửi thông báo tới {callback}: {e}")
                except Exception as e:
                    print(f"Lỗi khi gửi thông báo tới {callback}: {e}")
            
            # Tự động dọn dẹp các callback bị "treo" (dangling pointers)
            for cb in dead_callbacks:
                self.unsubscribe(topic, cb)
