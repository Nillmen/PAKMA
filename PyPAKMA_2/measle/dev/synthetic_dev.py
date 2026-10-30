"""
May phat tin hieu ao (Synthetic) - backend do luong MAC DINH.
JPAKMA khong co lop nay; day la thanh phan them vao de toan bo pipeline do
luong (kenh -> PM Measure -> bo giai so -> Oscilloscope) chay va kiem chung
duoc ma KHONG can phan cung LabPro/CASSY that.

Tinh hieu hoan toan TAT DINH theo seed: cung seed + cung so lan poll thi
chuoi gia tri tra ra giong het lan dau, giup unit test on dinh.
"""
import math
import random
from typing import Dict, List, Optional

from measle.dev.device_base import MeasleDevice, CHANNEL_OFF

# Tien to ten kenh, guong cach dat ten cua LabPro ("LabPro:Channel#1" ..).
CHANNEL_PREFIX = "Synthetic:Channel#"
TIME_CHANNEL = "Synthetic:time"

# Cac dang song ho tro.
WAVE_SINE = "sine"
WAVE_RAMP = "ramp"     # rung xa (sawtooth)
WAVE_STEP = "step"     # xung vuong
WAVE_NOISE = "noise"   # nhieu (ap white) all-dinh theo seed
WAVE_CONST = "const"   # hang so


class ChannelSpec:
    """Mo ta mot kenh tin hieu ao."""
    def __init__(self, name: str, kind: str = WAVE_SINE, amplitude: float = 1.0,
                 offset: float = 0.0, freq: float = 0.5, phase: float = 0.0,
                 value: float = 0.0, enabled: bool = True):
        self.name = name
        self.kind = kind
        self.amplitude = amplitude
        self.offset = offset
        self.freq = freq          # Hz - tan so lap lai cua sine/ramp/step
        self.phase = phase        # radian
        self.value = value        # chi dung cho WAVE_CONST
        self.enabled = enabled


class SyntheticDevice(MeasleDevice):
    """Nguon do ao sinh sin/ramp/step/noise/const theo tung kenh."""

    label = "Synthetic"

    def __init__(self, channel_count: int = 5, seed: int = 1234):
        self._seed = seed
        self._channels: Dict[str, ChannelSpec] = {}
        # 5 kenh: .pap cu tham chieu toi "...Channel#5" (vd demo zk3.pap) nen
        # thiet bi ao phai co du kenh, neu khong kenh do se luon tra 0.
        for i in range(1, channel_count + 1):
            spec = self._default_spec(i)
            self._channels[spec.name] = spec
        # Trang thai phien do
        self._defined: List[str] = []   # ten kenh da khai bao (thu tu doc)
        self._dt_ms: float = 100.0
        self._n: int = 0                # chi so mau hien hanh (bat dinh)
        self._running: bool = False
        self._rng = random.Random(self._seed)

    # ------------------------------------------------------------------
    # Cau hinh kenh (dung cho dialog Measle Setup o Phase 32)
    # ------------------------------------------------------------------
    @staticmethod
    def _default_spec(index: int) -> ChannelSpec:
        name = f"{CHANNEL_PREFIX}{index}"
        kinds = [WAVE_SINE, WAVE_RAMP, WAVE_STEP, WAVE_NOISE]
        kind = kinds[(index - 1) % len(kinds)]
        return ChannelSpec(name=name, kind=kind, amplitude=1.0,
                           offset=0.0, freq=0.5 * index, phase=0.0)

    def get_spec(self, name: str) -> Optional[ChannelSpec]:
        return self._channels.get(name)

    def set_waveform(self, name: str, kind: str, amplitude: float = None,
                     offset: float = None, freq: float = None,
                     phase: float = None, value: float = None,
                     enabled: bool = None) -> bool:
        """Doi dang song / thong so cua mot kenh. Tra ve False neu kenh khong ton tai."""
        spec = self._channels.get(name)
        if spec is None:
            return False
        if kind in (WAVE_SINE, WAVE_RAMP, WAVE_STEP, WAVE_NOISE, WAVE_CONST):
            spec.kind = kind
        if amplitude is not None:
            spec.amplitude = float(amplitude)
        if offset is not None:
            spec.offset = float(offset)
        if freq is not None:
            spec.freq = float(freq)
        if phase is not None:
            spec.phase = float(phase)
        if value is not None:
            spec.value = float(value)
        if enabled is not None:
            spec.enabled = bool(enabled)
        return True

    # ------------------------------------------------------------------
    # MeasleDevice interface
    # ------------------------------------------------------------------
    def setup_measurement(self) -> None:
        pass

    def tidyup_measurement(self) -> None:
        self.stop_measurement()

    def get_all_channel_names(self) -> List[str]:
        return [s.name for s in self._channels.values()] + [TIME_CHANNEL]

    def get_channel_names(self) -> List[str]:
        names = [CHANNEL_OFF]
        names += [s.name for s in self._channels.values() if s.enabled]
        names.append(TIME_CHANNEL)
        return names

    def define_measurement(self, channels: List[str]) -> bool:
        # Chap nhan moi ten kenh hop le (hoac "<off>" -> gia tri 0).
        self._defined = [c for c in (channels or [])]
        return True

    def start_measurement(self, dt_ms: float, samples: int = -1) -> bool:
        if dt_ms <= 0:
            dt_ms = 100.0
        self._dt_ms = float(dt_ms)
        self._n = 0
        self._rng = random.Random(self._seed)  # tai seed -> chuoi noise tai lap
        self._running = True
        return True

    def stop_measurement(self) -> bool:
        self._running = False
        return True

    def get_measurement(self) -> List[float]:
        t_s = (self._n * self._dt_ms) / 1000.0
        values = [self._value_for(name, t_s) for name in self._defined]
        self._n += 1
        return values

    # ------------------------------------------------------------------
    # Sinh gia tri
    # ------------------------------------------------------------------
    def _value_for(self, name: str, t_s: float) -> float:
        if name == TIME_CHANNEL:
            return t_s
        if name == CHANNEL_OFF:
            return 0.0
        spec = self._channels.get(name)
        if spec is None or not spec.enabled:
            return 0.0
        return self._sample(spec, t_s)

    def _sample(self, spec: ChannelSpec, t_s: float) -> float:
        kind = spec.kind
        if kind == WAVE_CONST:
            return spec.value
        if kind == WAVE_SINE:
            return spec.amplitude * math.sin(2 * math.pi * spec.freq * t_s + spec.phase) + spec.offset
        # Chu ki (giay) cho ramp/step; tranh chia 0.
        period = (1.0 / spec.freq) if spec.freq else float("inf")
        frac = ((t_s + spec.phase) % period) / period if period != float("inf") else 0.0
        if kind == WAVE_RAMP:
            return spec.amplitude * frac + spec.offset
        if kind == WAVE_STEP:
            high = frac < 0.5
            return (spec.amplitude + spec.offset) if high else spec.offset
        if kind == WAVE_NOISE:
            # Nhieu ap white bat dinh: self._rng da tai-seed luc start,
            # duoc doc theo thu tu mau -> hoan toan tai lap duoc khi test.
            return self._rng.uniform(-spec.amplitude, spec.amplitude) + spec.offset
        return spec.offset
