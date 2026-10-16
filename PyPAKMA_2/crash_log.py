# -*- coding: utf-8 -*-
"""
Crash logger độc lập (CHỈ dùng stdlib) cho PyPAKMA.

Đặt ở top-level (không trong `util`) để `main.py` import nó TRUOC TIEN, cài
xong logger mới tới lượt import PyQt6/gui - nhờ vậy bắt được cả crash ngay lúc
đang nạp PyQt6. Build windowed / double-click hay làm mất dấu lỗi; module này
ghi mọi thất bại vào file `pakma_crash.log` dat CANH file exe/script (fallback
ve Home neu thu muc app chi doc), gom 3 loai:
  (1) exception Python chua xu ly  -> sys.excepthook
  (2) crash NATIVE (SEGV/access violation, loai "tat im lang") -> faulthandler
  (3) loi ngay luc khoi dong/run   -> try/except bao quanh ham entry
Moi lan chay ghi mot header (thoi gian, ban Python/PyQt, platform, argv, cwd)
va dau "[exit] clean"; lan nao co START ma khong co exit = lan do crash.
"""
import os
import sys
import platform
import datetime
import traceback
import faulthandler

LOG_NAME = "pakma_crash.log"


def _log_dir() -> str:
    """Thu muc dat log: canh file exe khi dong goi, nguoc lai canh source."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _candidate_log_paths():
    yield os.path.join(_log_dir(), LOG_NAME)
    # Fallback khi thu muc app chi doc (Program Files): ve Home nguoi dung.
    yield os.path.join(os.path.expanduser("~"), LOG_NAME)


class CrashLog:
    """File log mo che do append, giu handle song suot vong doi process."""

    def __init__(self):
        self.path = None
        self.fh = None
        for cand in _candidate_log_paths():
            try:
                self.fh = open(cand, "a", encoding="utf-8")
                self.path = cand
                break
            except OSError:
                continue

    def write(self, text: str):
        if self.fh is None:
            return
        try:
            self.fh.write(text)
            self.fh.flush()
            os.fsync(self.fh.fileno())
        except Exception:
            pass


def _qt_versions() -> str:
    try:
        from PyQt6.QtCore import PYQT_VERSION_STR, QT_VERSION_STR
        return f"PyQt6={PYQT_VERSION_STR} Qt={QT_VERSION_STR}"
    except BaseException as exc:  # logger khong duoc bao gio gay loi phu
        return f"PyQt6 IMPORT FAILED: {exc!r}"


def install_crash_log() -> CrashLog:
    """Cai excepthook + faulthandler + ghi header. Tra ve doi tuong CrashLog."""
    log = CrashLog()
    stamp = datetime.datetime.now().isoformat(timespec="seconds")
    log.write(
        "\n" + "=" * 72 + "\n"
        f"[{stamp}] START  python={sys.version.split()[0]}  "
        f"frozen={getattr(sys, 'frozen', False)}\n"
        f"  platform={platform.platform()}\n"
        f"  {_qt_versions()}\n"
        f"  argv={sys.argv!r}\n"
        f"  cwd={os.getcwd()!r}\n"
        f"  logfile={log.path!r}\n"
    )

    # (2) Bat crash native: dump traceback cua MOI THREAD khi SEGV/ABRT/FPE...
    try:
        if log.fh is not None:
            faulthandler.enable(file=log.fh, all_threads=True)
    except Exception:
        pass

    # (1) Bat moi exception Python chua xu ly (ke ca lot noi bay len tu su kien Qt).
    def _hook(exc_type, exc, tb):
        log.write("---- UNHANDLED EXCEPTION ----\n"
                  + "".join(traceback.format_exception(exc_type, exc, tb)))
        try:
            sys.__excepthook__(exc_type, exc, tb)  # in ra console neu dang mo
        except Exception:
            pass

    sys.excepthook = _hook
    return log


def run_guarded(entry):
    """Cai crash logger roi chay `entry()`; tra ve ma thoat. Bat ca loi khoi dong."""
    log = install_crash_log()
    try:
        rc = entry()
        log.write(f"[exit] clean, rc={rc}\n")
        return rc
    except SystemExit:
        raise
    except BaseException:
        # (3) Crash/loi ngay trong luc khoi dong (import, setup, warmup...).
        log.write("---- FATAL DURING STARTUP/RUN ----\n" + traceback.format_exc())
        raise