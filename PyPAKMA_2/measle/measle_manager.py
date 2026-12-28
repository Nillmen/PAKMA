"""
Anh xa tu MeasleManager.java + BufferedMeasleManager.java.

MeasleManager nam giu thiet bi do luong dang hoat dong (mac dinh =
SyntheticDevice de dev/test khong can phan cung), bang anh xa kenh -> index
(guong mang redir[] trong MeasleManager.java), va cap nhat bo dem da kenh
(guong MeasurementProxy/RecordingProxy). No la diem vao duy nhat ma ca UI
(Oscilloscope, dialog Measle Setup) lan bo giai so (Phase 31) dung chung.

Lop NoopMeasleProvider o cung file la ban thay the an toan khi bo giai so
khong co ket noi do luong (tra 0.0) -> khong pha test hien hu.
"""
from typing import Dict, List, Optional

from measle.buffer import MeasurementBuffer
from measle.dev.device_base import MeasleDevice, CHANNEL_OFF
from measle.dev.synthetic_dev import SyntheticDevice

# Tu khoa backend (dung trong Document/.pap va dialog Phase 32).
BACKEND_SYNTHETIC = "synthetic"
BACKEND_LABPRO = "labpro"
BACKEND_SERIAL = "serial"


class NoopMeasleProvider:
    """Nha cung cap gia tri kenh mac dinh (tra 0.0).

    Day la gia tri mac dinh cho bo giai so o Phase 31: khi khong co dong do
    nuoc that moi ket noi, moi luong do deu chay ma khong can thiet bi.
    """

    def get_channel_value(self, name: str) -> float:
        return 0.0

    def get_measurement(self) -> List[float]:
        return []


class MeasleManager:
    """Quan tri trung tam he thong do luong (anh xa MeasleManager.java)."""

    def __init__(self, device: MeasleDevice = None, record: bool = False,
                 buffer_capacity: int = 10000):
        # Mac dinh: may phat tin hieu ao -> luon san, khong can cong.
        self._device: MeasleDevice = device or SyntheticDevice()
        self._record = bool(record)
        self._buffer = MeasurementBuffer(capacity=buffer_capacity)
        self._defined: List[str] = []     # thu tu kenh da khai bao doc
        self._channel_index: Dict[str, int] = {}
        self._latest: List[float] = []
        self._sampling_ms: float = 100.0

    # ------------------------------------------------------------------
    # Thiet bi / backend
    # ------------------------------------------------------------------
    @property
    def device(self) -> MeasleDevice:
        return self._device

    @property
    def buffer(self) -> MeasurementBuffer:
        return self._buffer

    @property
    def is_measuring(self) -> bool:
        return getattr(self, "_measuring", False)

    def activate_channel_on_device(self, channel: int, mode: int) -> bool:
        """Bat/tat kenh vat ly tren thiet bi (anh xa activateChannel cua LabPro).
        Delegation sang device; thiet bi khong ho tro thi tra False.
        """
        fn = getattr(self._device, "activate_channel", None)
        if callable(fn):
            return bool(fn(channel, mode))
        return False

    def backend_name(self) -> str:
        return self._device.label.lower()

    def attach_device(self, device: MeasleDevice) -> None:
        """Gan truc tiep mot thiet bi (vd trong unit test)."""
        self._device = device

    def set_backend(self, backend: str, port: str = "COM1",
                    baudrate: int = 9600, cancel_event=None) -> str:
        """Chon backend. 'labpro' that bai (khong mo duoc cong hoac bi huy) thi TU DONG
        fallback sang 'synthetic'. Tra ve ten backend thuc dung."""
        if backend == BACKEND_LABPRO:
            try:
                from measle.dev.labpro_dev import LabProDev
                dev = LabProDev(port=port, baudrate=baudrate)
                if dev.connect(cancel_event=cancel_event):
                    if cancel_event is not None and cancel_event.is_set():
                        dev.disconnect()
                    else:
                        self._device = dev
                        return BACKEND_LABPRO
            except Exception:
                pass
        if backend == BACKEND_SERIAL:
            try:
                from measle.dev.serial_text_dev import SerialTextDev
                old = self._device
                if hasattr(old, "disconnect"):
                    try:
                        old.disconnect()
                    except Exception:
                        pass
                dev = SerialTextDev(port=port, baudrate=baudrate)
                if dev.connect(cancel_event=cancel_event):
                    if cancel_event is not None and cancel_event.is_set():
                        dev.disconnect()
                    else:
                        self._device = dev
                        return BACKEND_SERIAL
            except Exception:
                pass
        # Duong rai mac dinh: thiet bi ao (giu nguyen neu dang la synthetic).
        if self._device.label.lower() != BACKEND_SYNTHETIC:
            self._device = SyntheticDevice()
        return BACKEND_SYNTHETIC

    # ------------------------------------------------------------------
    # Danh sach kenh (guong getChannelNames/getAllChannelNames)
    # ------------------------------------------------------------------
    def get_all_channel_names(self) -> List[str]:
        names = [CHANNEL_OFF] + self._device.get_all_channel_names()
        return names

    def get_channel_names(self) -> List[str]:
        return self._device.get_channel_names()

    def _resolve_channel_name(self, name: str) -> str:
        """Anh xa ten kenh trong .pap sang ten kenh cua thiet bi hien hanh.

        .pap cu luu ten kenh theo thiet bi goc ("LabPro:Channel#1"); khi chay
        bang backend khac (SyntheticDevice) phai khop theo phan duoi sau dau ':'
        de van doc dung du lieu, neu khong moi mau do deu tra 0.
        """
        text = str(name)
        try:
            available = [str(c) for c in (self._device.get_all_channel_names() or [])]
        except Exception:
            return text
        lowered = text.lower()
        for cand in available:
            if cand.lower() == lowered:
                return cand
        suffix = lowered.split(":", 1)[1] if ":" in lowered else lowered
        for cand in available:
            cand_low = cand.lower()
            cand_suffix = cand_low.split(":", 1)[1] if ":" in cand_low else cand_low
            if cand_suffix == suffix:
                return cand
        return text

    # ------------------------------------------------------------------
    # Dinh nghia & dieu khien phien do
    # ------------------------------------------------------------------
    def setup_measurement(self) -> None:
        """Chuan bi thiet bi (MeasleSetupMeasurementNode.setupMeasurement)."""
        self._device.setup_measurement()

    def tidyup_measurement(self) -> None:
        """Giai phong thiet bi (MeasleTidyupMeasurementNode.tidyupMeasurement)."""
        self._measuring = False
        try:
            self._device.tidyup_measurement()
        except Exception:
            try:
                self._device.stop_measurement()
            except Exception:
                pass

    def define_measurement(self, channels: List[str]) -> bool:
        """Khai bao tap kenh can doc; lap bang kenh -> index (redir[]).

        Ten duoc anh xa sang kenh that cua thiet bi (xem _resolve_channel_name)
        nhung bang tra cuu van giu ca ten goc trong .pap lan ten da anh xa, de
        get_channel_value() dung duoc voi ca hai cach dat ten.
        """
        uniq: List[str] = []
        index: Dict[str, int] = {}
        for name in channels or []:
            resolved = self._resolve_channel_name(name)
            if resolved not in index:
                index[resolved] = len(uniq)
                uniq.append(resolved)
            idx = index[resolved]
            for alias in (str(name), str(name).lower(), resolved.lower()):
                index[alias] = idx
        if not self._device.define_measurement(uniq):
            return False
        self._defined = uniq
        self._channel_index = index
        self._buffer.set_channels(uniq)
        self._latest = [0.0 for _ in uniq]
        return True

    def start_measurement(self, dt_ms: float = 100.0, samples: int = -1) -> bool:
        """Bat dau do. Neu chua khai bao kenh thi dung toan bo kenh dang bat."""
        self._sampling_ms = float(dt_ms)
        if not self._defined:
            chans = [c for c in self.get_channel_names() if c != CHANNEL_OFF]
            self.define_measurement(chans)
        self._device.setup_measurement()
        ok = self._device.start_measurement(dt_ms, samples)
        self._measuring = bool(ok)
        return ok

    def stop_measurement(self) -> bool:
        ok = self._device.stop_measurement()
        self._measuring = False
        return ok

    def get_measurement(self) -> List[float]:
        """Doc mot mau tu thiet bi, luu vao bo dem (neu bat ghi), tra vector."""
        values = self._device.get_measurement()
        # Bos sung neu thiet bi tra thieu kenh (hen hy chu nhat).
        if len(values) < len(self._defined):
            values = list(values) + [0.0] * (len(self._defined) - len(values))
        self._latest = list(values)
        if self._record:
            t = (self._buffer.size() * self._sampling_ms) / 1000.0
            self._buffer.append(t, values)
        return self._latest

    def get_channel_value(self, name: str) -> float:
        """Gia tri gan nhat cua mot kenh theo ten (provider cho Phase 31).

        Tra 0.0 neu kenh khong thuoc tap da khai bao. Khong poll thiet bi
        them lan giu cac goi trong cung mot buoc giai.
        """
        idx = self._channel_index.get(name)
        if idx is None:
            idx = self._channel_index.get(str(name).lower())
        if idx is None or idx >= len(self._latest):
            return 0.0
        return self._latest[idx]

    def poll(self) -> None:
        """Tien thiet bi them mot mau va cap nhat gia tri gan nhat."""
        self.get_measurement()

    def time_of_current_sample(self) -> Optional[float]:
        if self._record and self._buffer.size():
            return (self._buffer.size() - 1) * self._sampling_ms / 1000.0
        return None


# ----------------------------------------------------------------------
# Singleton dùng chung toàn ứng dụng (UI dialog + bộ giải số).
# Dam bao Oscilloscope va mo phong dung chung DUNG MOT thiet bi do luong.
# ----------------------------------------------------------------------
_shared_manager: Optional["MeasleManager"] = None


def get_shared_measle_manager() -> "MeasleManager":
    """Tra ve (tao neu chua co) MeasleManager toan cuc, mac dinh SyntheticDevice."""
    global _shared_manager
    if _shared_manager is None:
        _shared_manager = MeasleManager()
    return _shared_manager


def reset_shared_measle_manager() -> None:
    """Thu hoi shared manager (chu yeu dung trong don test)."""
    global _shared_manager
    if _shared_manager is not None:
        try:
            _shared_manager.stop_measurement()
        except Exception:
            pass
    _shared_manager = None
