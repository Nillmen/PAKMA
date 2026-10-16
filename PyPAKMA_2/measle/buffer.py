"""
Anh xa tu MeasurementBuffer.java + DataBucket (trong BufferedMeasleManager.java).
Bo dem du lieu mang vong tron (ring buffer) luu tru nhieu kenh theo thoi
gian thuc. Moi mau (DataBucket) giu mot timestamp + vector gia tri cho tap
kenh da khai bao, khong phai chi mot gia tri don le nhu ban cu.

to_dict/from_dict cho phep luu va doc lai cac chuoi do vao Document/.pap
(giong saveBuffers/loadBuffers cua BufferedMeasleManager.java).
"""
from collections import deque
from typing import Dict, Iterator, List, Sequence


class DataBucket:
    """Mot mau do: thoi diem t + cac gia tri (theo thu tu kenh da dinh nghia).

    Anh xa lop DataBucket trong BufferedMeasleManager.java.
    """

    __slots__ = ("t", "values")

    def __init__(self, t: float, values: Sequence[float]):
        self.t = float(t)
        self.values: List[float] = [float(v) for v in values]

    def to_dict(self) -> Dict:
        return {"t": self.t, "values": list(self.values)}

    @staticmethod
    def from_dict(data: Dict) -> "DataBucket":
        return DataBucket(data.get("t", 0.0), data.get("values", []))


class MeasurementBuffer:
    """Ring buffer da kenh (anh xa MeasurementBuffer.java).

    `channels` la danh sach ten kenh (tu define_measurement); neu truong thi
    se suy ra so kenh tu mau dau tien duoc append.
    """

    def __init__(self, capacity: int = 10000,
                 channels: Sequence[str] = None):
        self.capacity = int(capacity)
        self._buckets: deque = deque(maxlen=self.capacity)
        self._channels: List[str] = list(channels) if channels else []

    # ------------------------------------------------------------------
    # Truy cap sieu thi
    # ------------------------------------------------------------------
    @property
    def channels(self) -> List[str]:
        return list(self._channels)

    def set_channels(self, channels: Sequence[str]) -> None:
        self._channels = list(channels)

    def size(self) -> int:
        """So mau dang luu (guong cach dung size() cua lop cu)."""
        return len(self._buckets)

    def __len__(self) -> int:
        return len(self._buckets)

    def __iter__(self) -> Iterator[DataBucket]:
        return iter(self._buckets)

    # ------------------------------------------------------------------
    # Ghi
    # ------------------------------------------------------------------
    def append(self, t: float, values) -> None:
        """Them mot mau. `values` co the la float don le (1 kenh) hoac
        danh sach float (da kenh) - thu tu khop define_measurement."""
        if isinstance(values, (list, tuple)):
            vec = [float(v) for v in values]
        else:
            vec = [float(values)]
        if not self._channels:
            self._channels = [f"ch{i}" for i in range(len(vec))]
        self._buckets.append(DataBucket(t, vec))

    def clear(self) -> None:
        """Xoa trang bo dem."""
        self._buckets.clear()

    # ------------------------------------------------------------------
    # Doc (phuc vu ReplayProxy tuong lai va Oscilloscope)
    # ------------------------------------------------------------------
    def times(self) -> List[float]:
        return [b.t for b in self._buckets]

    def values_of(self, channel_name: str) -> List[float]:
        """Chuoi gia tri cua mot kenh theo ten ([] neu khong co)."""
        if channel_name not in self._channels:
            return []
        idx = self._channels.index(channel_name)
        return [b.values[idx] for b in self._buckets if idx < len(b.values)]

    def latest(self):
        """Gia tri gan nhat (tra ve vector, hoac None neu rong)."""
        if not self._buckets:
            return None
        return list(self._buckets[-1].values)

    # ------------------------------------------------------------------
    # Truc tiep hoa cho .pap / Document
    # ------------------------------------------------------------------
    def to_dict(self) -> Dict:
        return {
            "capacity": self.capacity,
            "channels": list(self._channels),
            "buckets": [b.to_dict() for b in self._buckets],
        }

    @staticmethod
    def from_dict(data: Dict) -> "MeasurementBuffer":
        buf = MeasurementBuffer(
            capacity=int(data.get("capacity", 10000)),
            channels=data.get("channels", []),
        )
        for bd in data.get("buckets", []):
            buf._buckets.append(DataBucket.from_dict(bd))
        return buf
