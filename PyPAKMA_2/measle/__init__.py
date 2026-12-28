"""
Package `measle` (Anh xa 1:1 tu `de.uniwuerzburg.physik.pakma.measle`).
He thong do luong, ket noi thiet bi cam bien phan cung ngoai va luu tru
du lieu thoi gian thuc:
- MeasurementBuffer / DataBucket: Bo dem ring da kenh luu chuoi thoi gian.
- MeasleManager: Quan ly thiet bi + kenh + phien do (mac dinh Synthetic).
- NoopMeasleProvider: Nha cung cap 0.0 cho bo giai so khi khong co do luong.
- MeasleControlCenter: Trung tam dieu phoi thiet bi ngoai vi.
"""
from measle.buffer import MeasurementBuffer, DataBucket
from measle.measle_manager import (
    MeasleManager, NoopMeasleProvider,
    get_shared_measle_manager, reset_shared_measle_manager,
    BACKEND_SYNTHETIC, BACKEND_LABPRO, BACKEND_SERIAL,
)
from measle.measle_control_center import MeasleControlCenter

__all__ = [
    "MeasurementBuffer",
    "DataBucket",
    "MeasleManager",
    "NoopMeasleProvider",
    "get_shared_measle_manager",
    "reset_shared_measle_manager",
    "BACKEND_SYNTHETIC",
    "BACKEND_LABPRO",
    "BACKEND_SERIAL",
    "MeasleControlCenter",
]
