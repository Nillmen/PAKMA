"""
Anh xa tu LabProDev.java & LabProIO.java (de.uniwuerzburg.physik.pakma.measle.dev).
Trinh dieu khien thiet bi Vernier LabPro qua cong noi tiep (pyserial).

Giao thuc (duoc doc truc tiep tu ma Java):
  - Lenh duoc goi du dang  s{<cmd>}\\r   (vd mo ket che do: "s{1,2,2}\\r").
  - Khoi tao/nhan dien: ghi "s" (thoat che do), gui "0" hai lan (reset),
    roi gui "7" (doc loi/kenh); phan hoi bat dau bang '{' => tim thay LabPro.
  - Bat kenh:       1,<ch>,<mode>   (mode 2=ap, 3=dong, 0=tat)
  - Do freerun:     3,<t>, -1        (t = giay, thoi gian giua 2 mau)
  - Do lay mau:     3,<t>,<samples>,0
  - Xin du lieu:    'g'
  - Phan hoi la chuoi cac gia tri phan cach bang '{' , va khoang trang,
    ket thuc dong bang '\\r'.

connect() tra ve False SACH khi khong mo duoc cong (khong co phan cung) de
MeasleManager tu dong fallback sang SyntheticDevice. Cac ham thuan
build_command/parse_answer/parse_values khong dong cham serial => unit test
duoc ma khong can LabPro that.
"""
import time
from typing import List, Optional

from measle.dev.device_base import MeasleDevice, CHANNEL_OFF

CHANNEL_PREFIX = "LabPro:Channel#"
TIME_CHANNEL = "LabPro:time"
LABPRO_ANALOG_CHANNELS = 6  # LabPro co toi da 6 kenh analog (1..6)

# Mode kenh (theo Vernier LabPro Technical Manual).
MODE_OFF = 0
MODE_VOLTAGE = 2
MODE_CURRENT = 3


# ----------------------------------------------------------------------
# Ham thuan: dung & giai khung cong giao thuc (khong can serial)
# ----------------------------------------------------------------------
def build_command(cmd: str) -> bytes:
    """Dong goi mot lenh LabPro thanh khung byte: 's{<cmd>}\\r'."""
    return f"s{{{cmd}}}\r".encode("ascii")


def build_raw(cmd: str) -> bytes:
    """Gui chuoi tho (khong boc daoi) + '\\r' (dung cho 's', 'g')."""
    return f"{cmd}\r".encode("ascii")


def parse_answer(answer: str) -> List[str]:
    """Tach mot chuoi phan hoi LabPro thanh danh sach token.
    Bo qua ky tu '{', '}', ',' va moi ky tu dieu khien <= ' ' (guong
    decomposeAnswer trong LabProDev.java)."""
    if not answer:
        return []
    tokens: List[str] = []
    buf: List[str] = []
    for ch in answer:
        if ch in "{}, " or ch <= " ":
            if buf:
                tokens.append("".join(buf))
                buf = []
        else:
            buf.append(ch)
    if buf:
        tokens.append("".join(buf))
    return tokens


def parse_values(answer: str) -> List[float]:
    """Chuyen phan hoi LabPro thanh danh sach float; loi -> 0.0."""
    out: List[float] = []
    for tok in parse_answer(answer):
        try:
            out.append(float(tok))
        except (ValueError, TypeError):
            out.append(0.0)
    return out


def is_valid_labor_response(answer: Optional[str]) -> bool:
    """Kiem tra phan hoi '7' co dang cua LabPro khong (bat dau bang '{')."""
    return bool(answer) and answer.lstrip().startswith("{")


def channel_index_from_name(name: str) -> int:
    """'LabPro:Channel#3' -> 2 (chiso 0-based trong frame); khong hop le -> -1."""
    if name and name.startswith(CHANNEL_PREFIX):
        suffix = name[len(CHANNEL_PREFIX):]
        if suffix.isdigit():
            idx = int(suffix) - 1
            if 0 <= idx < LABPRO_ANALOG_CHANNELS:
                return idx
    return -1


class LabProDev(MeasleDevice):
    """Trinh dieu khien Vernier LabPro qua pyserial (Lightweight, poll-based)."""

    label = "LabPro"

    def __init__(self, port: str = "COM1", baudrate: int = 9600):
        self.port = port
        self.baudrate = baudrate
        self.is_connected = False
        self._ser = None
        self._modes = {i: MODE_OFF for i in range(1, LABPRO_ANALOG_CHANNELS + 1)}
        self._defined: List[str] = []
        self._dt_ms = 100.0
        self._timeout_s = 1.0
        self._line_buf = ""

    # ------------------------------------------------------------------
    # Ket noi / handshake
    # ------------------------------------------------------------------
    def connect(self, cancel_event=None) -> bool:
        """Mo cong serial va chay handshake nhan dien LabPro.
        Ho tro cancel_event (threading.Event) de ngat som tu luong nen (BUG-03).
        Tra ve False oan (khong ngoai lai) neu khong co pyserial/cong/thiet bi."""
        if cancel_event is not None and cancel_event.is_set():
            self.is_connected = False
            return False
        try:
            import serial  # pyserial; bao tron neu thieu
        except Exception:
            self.is_connected = False
            return False
        try:
            # Dung slice timeout ngan (<= 0.15s) de vong doc kiem tra cancel_event kip thoi.
            read_slice = min(max(float(self._timeout_s), 0.05), 0.15)
            self._ser = serial.Serial(port=self.port, baudrate=self.baudrate,
                                      timeout=read_slice)
            if cancel_event is not None and cancel_event.is_set():
                self._close_serial()
                self.is_connected = False
                return False
            self.setup_measurement()
            self.is_connected = self._handshake(cancel_event=cancel_event)
            if not self.is_connected:
                self._close_serial()
            return self.is_connected
        except Exception:
            self._close_serial()
            self.is_connected = False
            return False

    def _close_serial(self) -> None:
        if self._ser is not None:
            try:
                self._ser.close()
            except Exception:
                pass
        self._ser = None

    def disconnect(self) -> None:
        try:
            if self._ser is not None:
                self._write(build_raw("s"))
                self._write(build_command("0"))
        except Exception:
            pass
        self._close_serial()
        self.is_connected = False

    def _handshake(self, cancel_event=None) -> bool:
        """Gui 's', '0', '0' roi '7'; nhan du phan hoi bat dau '{' la co LabPro."""
        if self._ser is None or (cancel_event is not None and cancel_event.is_set()):
            return False
        self._write(build_raw("s"))
        time.sleep(0.01)
        if cancel_event is not None and cancel_event.is_set():
            return False
        self._write(build_command("0"))
        self._write(build_command("0"))
        time.sleep(0.01)
        if cancel_event is not None and cancel_event.is_set():
            return False
        self._drain()
        self._write(build_command("7"))
        answer = self._read_line(cancel_event=cancel_event)
        if cancel_event is not None and cancel_event.is_set():
            return False
        if not is_valid_labor_response(answer):
            self._write(build_command("7"))
            answer = self._read_line(cancel_event=cancel_event)
        return is_valid_labor_response(answer)

    def is_available(self) -> bool:
        return self.is_connected

    # ------------------------------------------------------------------
    # MeasleDevice interface
    # ------------------------------------------------------------------
    def setup_measurement(self) -> None:
        self._line_buf = ""

    def tidyup_measurement(self) -> None:
        self.stop_measurement()

    def activate_channel(self, channel: int, mode: int) -> bool:
        """Bat/tat mot kenh analog. channel 1..6, mode 0/2/3. Anh xa activateChannel."""
        if not (1 <= channel <= LABPRO_ANALOG_CHANNELS) or not (0 <= mode <= 31):
            return False
        self._modes[channel] = mode
        if not self.is_connected:
            return False
        return self._write(build_command(f"1,{channel},{mode}"))

    def get_all_channel_names(self) -> List[str]:
        return [f"{CHANNEL_PREFIX}{i}" for i in range(1, LABPRO_ANALOG_CHANNELS + 1)] + [TIME_CHANNEL]

    def get_channel_names(self) -> List[str]:
        names = [CHANNEL_OFF]
        names += [f"{CHANNEL_PREFIX}{i}" for i in range(1, LABPRO_ANALOG_CHANNELS + 1)
                  if self._modes.get(i, MODE_OFF) != MODE_OFF]
        names.append(TIME_CHANNEL)
        return names

    def define_measurement(self, channels: List[str]) -> bool:
        self._defined = [c for c in (channels or [])]
        return True

    def start_measurement(self, dt_ms: float, samples: int = -1) -> bool:
        """Khoi dong do freerunning (samples<=0) hoac lay mau. Anh xa startRealtime."""
        if not self.is_connected or self._ser is None:
            return False
        if dt_ms <= 0:
            return False
        self._dt_ms = float(dt_ms)
        t = dt_ms / 1000.0
        if samples and samples > 0:
            cmd = f"3,{t},{samples},0"
        else:
            cmd = f"3,{t},-1"
        return self._write(build_command(cmd))

    def stop_measurement(self) -> bool:
        if not self.is_connected or self._ser is None:
            return True
        # Reset ve trang thai nghi: thoat che do ('s') + '0'.
        self._write(build_raw("s"))
        self._write(build_command("0"))
        return True

    def get_measurement(self) -> List[float]:
        """Doc mot frame du lieu va remap theo thu tu kenh da khai bao."""
        if not self.is_connected or self._ser is None:
            return [0.0 for _ in self._defined]
        answer = self._read_line()
        raw = parse_values(answer) if answer else []
        out: List[float] = []
        for name in self._defined:
            if name == TIME_CHANNEL or name == CHANNEL_OFF:
                out.append(0.0)
                continue
            idx = channel_index_from_name(name)
            # Thu tu frame LabPro theo kenh bat (mode!=0) tang dan.
            frame_pos = self._frame_position_for(idx)
            out.append(raw[frame_pos] if 0 <= frame_pos < len(raw) else 0.0)
        return out

    def _frame_position_for(self, analog_idx: int) -> int:
        """V_tri cua kenh analog (0-based) trong frame = hang tu trong so kenh dang bat."""
        if analog_idx < 0:
            return -1
        pos = 0
        for ch in range(1, LABPRO_ANALOG_CHANNELS + 1):
            if self._modes.get(ch, MODE_OFF) == MODE_OFF:
                continue
            if ch - 1 == analog_idx:
                return pos
            pos += 1
        return -1

    # ------------------------------------------------------------------
    # I/O serial thap cap
    # ------------------------------------------------------------------
    def _write(self, data: bytes) -> bool:
        if self._ser is None:
            return False
        try:
            self._ser.write(data)
            return True
        except Exception:
            return False

    def _drain(self) -> None:
        if self._ser is None:
            return
        try:
            while self._ser.in_waiting:
                self._ser.read(self._ser.in_waiting)
        except Exception:
            pass
        self._line_buf = ""

    def _read_line(self, cancel_event=None) -> Optional[str]:
        """Doc toi khi gap '\\r' (ket thuc frame), het timeout, hoac cancel_event duoc bat."""
        if self._ser is None:
            return None
        deadline = time.time() + self._timeout_s
        while time.time() < deadline:
            if cancel_event is not None and cancel_event.is_set():
                return None
            try:
                chunk = self._ser.read(1)
            except Exception:
                return None
            if not chunk:
                continue
            ch = chunk.decode("ascii", errors="ignore")
            if ch == "\r":
                line = self._line_buf
                self._line_buf = ""
                if line:
                    return line
            elif ch != "\n":
                self._line_buf += ch
        return self._line_buf or None
