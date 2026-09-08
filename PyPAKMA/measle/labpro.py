import threading
import time
from model.notification_center import NotificationCenter

try:
    import serial
except ImportError:
    serial = None

from measle.mock_serial import MockSerial

class LabProDev:
    """
    Lớp giao tiếp với thiết bị Vernier LabPro qua cổng COM.
    Chạy một luồng ngầm (Thread) để đọc dữ liệu liên tục mà không làm đơ giao diện.
    """
    def __init__(self, port_name="MOCK"):
        self.port_name = port_name
        self.is_running = False
        self.serial_conn = None
        self.thread = None
        
    def connect(self):
        if self.port_name == "MOCK":
            self.serial_conn = MockSerial("MOCK")
            print("Đã kết nối LabPro (Chế độ Giả lập Mock)")
        else:
            if serial is None:
                raise ImportError("Thư viện pyserial chưa được cài đặt. Dùng 'pip install pyserial' để cài.")
            self.serial_conn = serial.Serial(self.port_name, 38400, timeout=0.1)
            print(f"Đã kết nối LabPro (Chế độ Thực: {self.port_name})")
            
        self.is_running = True
        self.thread = threading.Thread(target=self._read_loop, daemon=True)
        self.thread.start()
        
    def _read_loop(self):
        while self.is_running and self.serial_conn and self.serial_conn.is_open:
            try:
                line = self.serial_conn.readline()
                if line:
                    text = line.decode('utf-8', errors='ignore').strip()
                    self._parse_and_publish(text)
            except Exception as e:
                print(f"Lỗi đọc Serial: {e}")
                time.sleep(1)
                
    def _parse_and_publish(self, text: str):
        # Text dạng: {1.234, 15.6, -2.1}
        if text.startswith("{") and text.endswith("}"):
            inner = text[1:-1]
            parts = inner.split(",")
            try:
                values = [float(p.strip()) for p in parts]
                if len(values) >= 2:
                    t = values[0]
                    sensor_data = values[1:]
                    # Publish dữ liệu bóc tách được ra toàn hệ thống
                    NotificationCenter.shared_center().publish(self, "labpro:datareceived", (t, sensor_data))
            except ValueError:
                pass
                
    def start_measurement(self, interval_ms=20):
        if not self.serial_conn:
            return
        # Lệnh bắt đầu chuẩn LabPro: 3,time_in_sec,samples,0
        # -1 samples nghĩa là chạy liên tục
        time_sec = interval_ms / 1000.0
        cmd = f"s{{3,{time_sec},-1,0}}\n"
        self.serial_conn.write(cmd.encode('utf-8'))
        
    def stop_measurement(self):
        if not self.serial_conn:
            return
        self.serial_conn.write(b"s{0}\n")
        
    def close(self):
        self.is_running = False
        if self.serial_conn:
            self.stop_measurement()
            time.sleep(0.2) # Chờ thiết bị nhận lệnh dừng
            self.serial_conn.close()
        if self.thread:
            self.thread.join(timeout=1.0)
