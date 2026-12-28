"""
Thiet bi do luong noi tiep tong quat (Generic Serial):
  Arduino / ESP32 / USB-TTL (CH340, FT232) / Bluetooth SPP (qua cong COM ao).

Giao thuc don gian, de tu viet firmware:
  - Moi dong (ket thuc '\\n' hoac '\\r') la mot frame du lieu.
  - Cac gia tri cach nhau bang dau phay ',', cham phay ';' hoac khoang trang.
  - Thu tu gia tri ung voi Channel#1, Channel#2, ... (thieu thi 0.0).
  - Token khong phai so bi bo qua; token dang 'ten=gia_tri' lay phan sau '='.
  - Dong bat dau bang '#' la chu thich, bi bo qua.

Vi du mot dong hop le: "1.25, 2.50, 3.10"  hoac  "0.5 1.5 2.5".
Khong can handshake; connect() chi mo cong serial. That bai -> MeasleManager
tu dong fallback Synthetic.
"""
import time
from typing import List, Optional

from measle.dev.device_base import MeasleDevice, CHANNEL_OFF

CHANNEL_PREFIX = "Serial:Channel#"
TIME_CHANNEL = "Serial:time"
SERIAL_CHANNEL_COUNT = 8


def parse_serial_line(line: str) -> List[float]:
    """Tach mot dong du lieu thanh danh sach float (bo qua token khong hop le)."""
    text = (line or "").strip()
    if not text or text.startswith("#"):
        return []
    out: List[float] = []
    for raw in text.replace(";", ",").replace("\t", " ").split(","):
        for tok in raw.split():
            if "=" in tok:
                tok = tok.split("=", 1)[1].strip()
            try:
                out.append(float(tok))
            except (ValueError, TypeError):
                continue
    return out


def channel_index_from_name(name: str) -> int:
    """'Serial:Channel#3' -> 2 (0-based); khong hop le -> -1."""
    if name and name.startswith(CHANNEL_PREFIX):
        suffix = name[len(CHANNEL_PREFIX):]
        if suffix.isdigit():
            idx = int(suffix) - 1
            if 0 <= idx < SERIAL_CHANNEL_COUNT:
                return idx
    return -1


class SerialTextDev(MeasleDevice):
    """Nguon do tu cong serial nhan chuoi so lieu dang text (moi dong mot frame)."""

    label = "Serial"

    def __init__(self, port: str = "COM3", baudrate: int = 9600,
                 channel_count: int = SERIAL_CHANNEL_COUNT,
                 timeout_s: float = 0.10, serial_factory=None):
        self.port = port
        self.baudrate = baudrate
        self._channel_count = int(channel_count) if channel_count and channel_count > 0 else SERIAL_CHANNEL_COUNT
        self._timeout_s = float(timeout_s)
        self._serial_factory = serial_factory
        self.is_connected = False
        self._ser = None
        self._defined: List[str] = []
        self._line_buf = ""
        self._last_frame: List[float] = []
        self._dt_ms = 100.0

    # ------------------------------------------------------------------
    # Ket noi / ngat ket noi
    # ------------------------------------------------------------------
    def connect(self, cancel_event=None) -> bool:
        if cancel_event is not None and cancel_event.is_set():
            self.is_connected = False
            return False
        try:
            factory = self._serial_factory
            if factory is None:
                import serial  # pyserial
                factory = serial.Serial
            read_timeout = min(max(self._timeout_s, 0.02), 0.2)
            self._ser = factory(port=self.port, baudrate=self.baudrate, timeout=read_timeout)
        except Exception:
            self._ser = None
            self.is_connected = False
            return False
        self.is_connected = True
        self._line_buf = ""
        self._last_frame = []
        return True

    def disconnect(self) -> None:
        try:
            if self._ser is not None:
                self._ser.close()
        except Exception:
            pass
        self._ser = None
        self.is_connected = False

    def is_available(self) -> bool:
        return self.is_connected

    # ------------------------------------------------------------------
    # MeasleDevice interface
    # ------------------------------------------------------------------
    def setup_measurement(self) -> None:
        self._line_buf = ""

    def tidyup_measurement(self) -> None:
        self.stop_measurement()

    def get_all_channel_names(self) -> List[str]:
        return [f"{CHANNEL_PREFIX}{i}" for i in range(1, self._channel_count + 1)] + [TIME_CHANNEL]

    def get_channel_names(self) -> List[str]:
        names = [CHANNEL_OFF]
        names += [f"{CHANNEL_PREFIX}{i}" for i in range(1, self._channel_count + 1)]
        names.append(TIME_CHANNEL)
        return names

    def define_measurement(self, channels: List[str]) -> bool:
        self._defined = [c for c in (channels or [])]
        return True

    def start_measurement(self, dt_ms: float, samples: int = -1) -> bool:
        if not self.is_connected or self._ser is None:
            return False
        if dt_ms and dt_ms > 0:
            self._dt_ms = float(dt_ms)
        self._line_buf = ""
        self._last_frame = []
        return True

    def stop_measurement(self) -> bool:
        if self._ser is not None:
            try:
                if hasattr(self._ser, "reset_input_buffer"):
                    self._ser.reset_input_buffer()
            except Exception:
                pass
        self._line_buf = ""
        return True

    def get_measurement(self) -> List[float]:
        """Doc frame moi nhat (neu co); khong co frame moi thi giu frame cu."""
        self._pump()
        raw = self._last_frame or []
        out: List[float] = []
        for name in self._defined:
            if name == TIME_CHANNEL or name == CHANNEL_OFF:
                out.append(0.0)
                continue
            idx = channel_index_from_name(name)
            out.append(raw[idx] if 0 <= idx < len(raw) else 0.0)
        return out

    # ------------------------------------------------------------------
    # Doc bo dem serial
    # ------------------------------------------------------------------
    def _pump(self) -> None:
        if self._ser is None:
            return
        try:
            waiting = int(getattr(self._ser, "in_waiting", 0) or 0)
        except Exception:
            waiting = 0
        if waiting <= 0:
            return
        try:
            data = self._ser.read(waiting)
        except Exception:
            return
        if not data:
            return
        if isinstance(data, (bytes, bytearray)):
            text = data.decode("ascii", errors="ignore")
        else:
            text = str(data)
        self._line_buf += text
        if len(self._line_buf) > 8192:
            self._line_buf = self._line_buf[-1024:]
        norm = self._line_buf.replace("\r\n", "\n").replace("\r", "\n")
        lines = norm.split("\n")
        self._line_buf = lines[-1]
        for line in lines[:-1]:
            vals = parse_serial_line(line)
            if vals:
                self._last_frame = vals
