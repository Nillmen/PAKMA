"""
Package `measle` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.measle`).
Hệ thống đo lường, kết nối thiết bị cảm biến phần cứng ngoài và lưu trữ dữ liệu thời gian thực:
- MeasurementBuffer: Bộ đệm lưu trữ chuỗi thời gian số liệu đo.
- MeasleManager: Quản lý các kênh đo và phiên đo lường.
- MeasleControlCenter: Trung tâm điều phối thiết bị ngoại vi.
"""
from measle.buffer import MeasurementBuffer
from measle.measle_manager import MeasleManager
from measle.measle_control_center import MeasleControlCenter

__all__ = [
    "MeasurementBuffer",
    "MeasleManager",
    "MeasleControlCenter",
]
