"""
Anh xa tu MeasleControlCenter.java.

Facade mong: chiu trach nhiem tai mot MeasleManager (hoac dung chung cai dang
co) va cung cap diem dieu phoi thiet bi do luong cho UI. Phase 32 se mo rong
dialog Measle Setup len facade nay; o day giu nguyen voi goi no gon.
"""
from measle.measle_manager import MeasleManager


class MeasleControlCenter:
    """Trung tam dieu phoi thiet bi cam bien (anh xa MeasleControlCenter.java)."""

    def __init__(self, manager: MeasleManager = None):
        self.manager = manager or MeasleManager()

    # Dieu phoi don gian sang manager.
    def get_manager(self) -> MeasleManager:
        return self.manager

    def start(self, dt_ms: float = 100.0) -> bool:
        return self.manager.start_measurement(dt_ms)

    def stop(self) -> bool:
        return self.manager.stop_measurement()
