"""
Ánh xạ từ de.uniwuerzburg.physik.pakma.measle.MeasleManagerInterface.
Hợp đồng (interface) chung cho mọi nguồn đo: thiết bị phần cứng thật (LabPro),
chuột, hay máy phát tín hiệu ảo (Synthetic). MeasleManager và bộ giải số chỉ
làm việc qua giao diện này, nên việc đổi backend không ảnh hưởng tầng trên.
"""
from abc import ABC, abstractmethod
from typing import List


# Giá trị kênh "tắt" - theo JPAKMA: getChannelNames() luon bat dau bang "<off>".
CHANNEL_OFF = "<off>"


class MeasleDevice(ABC):
    """Giao diện thống nhất cho một nguồn/cổng đo lường."""

    # Tên hiển thị của thiết bị (vd: "Synthetic", "LabPro").
    label: str = "Device"

    @abstractmethod
    def setup_measurement(self) -> None:
        """Chuẩn bị tài nguyên thiết bị (mở cổng, cấp phát bộ đệm...)."""

    @abstractmethod
    def tidyup_measurement(self) -> None:
        """Giải phóng tài nguyên thiết bị (đóng cổng, dừng luồng lấy mẫu...)."""

    @abstractmethod
    def get_all_channel_names(self) -> List[str]:
        """Toàn bộ kênh thiết bị hỗ trợ (kể cả đang tắt) - Ánh xạ getAllChannelNames."""

    @abstractmethod
    def get_channel_names(self) -> List[str]:
        """Các kênh đang bật, mở đầu bằng CHANNEL_OFF - Ánh xạ getChannelNames."""

    @abstractmethod
    def define_measurement(self, channels: List[str]) -> bool:
        """Khai báo tập kênh cần đọc cho phiên đo. Trả về True nếu hợp lệ."""

    @abstractmethod
    def start_measurement(self, dt_ms: float, samples: int = -1) -> bool:
        """Bắt đầu đo. dt_ms = khoảng cách giữa hai mẫu (ms).
        samples <= 0 nghĩa là đo freerunning (liên tục)."""

    @abstractmethod
    def stop_measurement(self) -> bool:
        """Dừng đo. Trả về True nếu dừng thành công."""

    @abstractmethod
    def get_measurement(self) -> List[float]:
        """Trả về vector giá trị hiện hành, thứ tự khớp với define_measurement."""

    # ------------------------------------------------------------------
    # Tiện ích chung (không trừu tượng)
    # ------------------------------------------------------------------
    def is_available(self) -> bool:
        """Thiết bị có sẵn để dùng không (cổng tồn tại, thư viện đã cài...)."""
        return True
