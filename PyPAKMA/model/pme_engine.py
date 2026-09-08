from PyQt6.QtCore import QObject, QTimer
from model.notification_center import NotificationCenter

class PMEEngine(QObject):
    """
    Physics Modeling Environment Engine (Động cơ Mô phỏng Vật lý).
    Dùng Timer để sinh ra một chuỗi nhịp thời gian (Tick), tạo thành vòng lặp mô phỏng.
    """
    _instance = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = PMEEngine()
        return cls._instance
        
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dt = 0.05 # 50 milliseconds mỗi bước (20 FPS)
        self.t = 0.0   # Thời gian mô phỏng hiện tại
        
        self.timer = QTimer(self)
        self.timer.setInterval(int(self.dt * 1000))
        self.timer.timeout.connect(self.tick)
        
    def start(self):
        if not self.timer.isActive():
            self.timer.start()
            
    def pause(self):
        if self.timer.isActive():
            self.timer.stop()
            
    def tick(self):
        # Tăng thời gian và phát sóng radio ra toàn hệ thống
        self.t += self.dt
        NotificationCenter.shared_center().publish("PME", "PME_Tick", self.dt)
        NotificationCenter.shared_center().publish("PME", "PME_Time", self.t)
        
    def reset(self):
        # Dừng đồng hồ và khôi phục vạch xuất phát
        self.pause()
        self.t = 0.0
        NotificationCenter.shared_center().publish("PME", "PME_Time", self.t)
        NotificationCenter.shared_center().publish("PME", "PME_Reset", None)
