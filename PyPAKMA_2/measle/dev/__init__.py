"""
Package `measle.dev` (Anh xa 1:1 tu `de.uniwuerzburg.physik.pakma.measle.dev`).
Trinh dieu khien thiet bi do luong:
- MeasleDevice: hop dong (interface) chung cho moi nguon do.
- SyntheticDevice: may phat tin hieu ao (backend mac dinh, khong can phan cung).
- LabProDev: giao tiep cam bien Vernier LabPro qua RS232 / USB Serial.
- MouseDev: do toa do chuot lam cam bien vi tri thuc nghiem.
"""
from measle.dev.device_base import MeasleDevice, CHANNEL_OFF
from measle.dev.synthetic_dev import SyntheticDevice, ChannelSpec
from measle.dev.labpro_dev import LabProDev
from measle.dev.mouse_dev import MouseDev

__all__ = [
    "MeasleDevice",
    "CHANNEL_OFF",
    "SyntheticDevice",
    "ChannelSpec",
    "LabProDev",
    "MouseDev",
]
