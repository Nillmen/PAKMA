import time
import math
import threading

class MockSerial:
    """
    Giả lập cổng COM (Serial) để sinh dữ liệu giống thiết bị Vernier LabPro thật.
    Thiết bị thật gửi chuỗi dạng: {time, val1, val2}
    """
    def __init__(self, port, baudrate=9600, timeout=1):
        self.port = port
        self.is_open = True
        self.start_time = time.time()
        self.active = False
        
    def write(self, data: bytes):
        cmd = data.decode('utf-8', errors='ignore').strip()
        # Lệnh bắt đầu đo của LabPro: s{3,time,samples,0}
        if cmd.startswith("s{3,"):
            self.active = True
            self.start_time = time.time()
        # Lệnh dừng hoặc reset
        elif cmd == "s{0}" or cmd == "s":
            self.active = False
            
    def readline(self) -> bytes:
        if not self.is_open:
            return b""
            
        if not self.active:
            time.sleep(0.1)
            return b""
            
        # Tính toán thời gian trôi qua và sinh sóng hình sin giả lập
        t = time.time() - self.start_time
        val1 = math.sin(t * 2) * 10.0 + 15.0 # Sóng hình sin biên độ 10, offset 15
        val2 = math.cos(t * 2) * 5.0  # Một sóng cos khác
        
        # Format chuẩn của LabPro
        response = f"{{{t:.3f},{val1:.3f},{val2:.3f}}}\n"
        
        # Cố tình delay một chút để mô phỏng tốc độ đọc Serial thực tế (khoảng 20ms = 50Hz)
        time.sleep(0.02) 
        
        return response.encode('utf-8')
        
    def close(self):
        self.is_open = False
        self.active = False
