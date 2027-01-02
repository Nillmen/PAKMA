# -*- coding: utf-8 -*-
"""
Tao thu muc `summit` (ghi de neu da co) o ngoai cung trong PAKMA, ben trong gom:
  1. Ban copy cua document/TienTrinh_ChucNang_PyPAKMA.xlsx (neu ton tai)
  2. source.zip  -> ban ma nguon gon GIONG NHANH `main` cua repo, gom:
                      - PyPAKMA_2/ (gom PyPAKMA.spec, lib/*.inc; da loai bo
                        build/, dist/, __pycache__/, .pytest_cache/, scratch/,
                        logs/, document/, *.pyc/*.pyo/*.log, hinh test lac o goc
                        va 3 tep trung lap README.md/requirements.txt/.gitignore)
                      - demo-pap/  (bo thi nghiem mau .pap sach)
                      - README.md
                      - requirements.txt
                      - .gitignore
  3. PyPAKMA-windows-x64.zip -> nen cua PyPAKMA_2/dist/PyPAKMA (ban .exe
                    Windows 64-bit CHAY DUOC, gom PyPAKMA.exe + _internal/).

Chi dung stdlib. Chay:  py make_summit.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Cau hinh duong dan dong theo vi tri file make_summit.py
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
SOURCE_ROOT = ROOT / "PyPAKMA_2"
DEMO_PAP_DIR = ROOT / "demo-pap"
ROOT_FILES = ("README.md", "requirements.txt", ".gitignore")
XLSX_SRC = ROOT / "document" / "TienTrinh_ChucNang_PyPAKMA.xlsx"
BUILD_SRC = SOURCE_ROOT / "dist" / "PyPAKMA"
SUMMIT = ROOT / "summit"

# Ten thu muc bi loai bo o BAT KY CAP nao trong cay PyPAKMA_2/.
EXCLUDE_DIR_NAMES = {
    "__pycache__", ".git", ".idea", ".vscode", ".cursor", ".kilo",
    "build", "dist", "scratch", "logs", "agent_sessions",
    ".mypy_cache", ".pytest_cache", ".pytest_cache_v",
}
# Thu muc rac/cu nam ngay o goc PyPAKMA_2/.
EXCLUDE_PYPAKMA_ROOT_DIRS = {"document"}
# Duoi file bi loai bo o bat ky dau trong PyPAKMA_2/.
EXCLUDE_FILE_SUFFIXES = {".pyc", ".pyo", ".pyd", ".log", ".bak", ".swp", ".swo"}
# Tep trung lap ngay o goc PyPAKMA_2/ (da co ban goc tren main -> khong lap lai).
EXCLUDE_PYPAKMA_ROOT_FILES = {"README.md", "requirements.txt", ".gitignore"}
# Dinh dang hinh test lac nam ngay o goc PyPAKMA_2/ (KHONG anh huong resources/).
EXCLUDE_PYPAKMA_ROOT_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp", ".gif"}
# Tep thu nghiem cuc bo trong demo-pap/ (khong theo doi tren main).
EXCLUDE_DEMO_FILES = {"Spring-mass_2.pap", "bouncing_ball_points.pap"}

XLSX_NAME = "TienTrinh_ChucNang_PyPAKMA.xlsx"
SOURCE_ZIP_NAME = "source.zip"
BUILD_ZIP_NAME = "PyPAKMA-windows-x64.zip"


def _iter_pypakma_files(base: Path):
    """Tra ve (duong_dan_tuyet_doi, duong_dan_tuong_doi_trong_PyPAKMA_2)."""
    for dirpath, dirnames, filenames in os.walk(base):
        dp = Path(dirpath)
        rel_dir = dp.relative_to(base)
        at_root = (rel_dir == Path("."))
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in EXCLUDE_DIR_NAMES
            and not (at_root and d in EXCLUDE_PYPAKMA_ROOT_DIRS)
        )
        for fn in sorted(filenames):
            f = dp / fn
            if f.suffix.lower() in EXCLUDE_FILE_SUFFIXES:
                continue
            if at_root and fn in EXCLUDE_PYPAKMA_ROOT_FILES:
                continue
            if at_root and f.suffix.lower() in EXCLUDE_PYPAKMA_ROOT_SUFFIXES:
                continue
            yield f, Path("PyPAKMA_2") / rel_dir / fn


def _iter_demo_pap_files(base: Path):
    """Tra ve cac tep mau .pap sach trong demo-pap/ (khop nhanh main)."""
    if not base.is_dir():
        return
    for dirpath, dirnames, filenames in os.walk(base):
        dp = Path(dirpath)
        rel_dir = dp.relative_to(base)
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIR_NAMES)
        for fn in sorted(filenames):
            if fn in EXCLUDE_DEMO_FILES:
                continue
            f = dp / fn
            if f.suffix.lower() in EXCLUDE_FILE_SUFFIXES:
                continue
            yield f, Path("demo-pap") / rel_dir / fn


def _read_main_root_file(name: str) -> bytes | None:
    """Ưu tiên lấy README.md / requirements.txt / .gitignore bản công khai từ nhánh main nếu có."""
    try:
        out = subprocess.check_output(
            ["git", "-C", str(ROOT), "show", f"main:{name}"],
            stderr=subprocess.DEVNULL,
        )
        return out
    except Exception:
        p = ROOT / name
        return p.read_bytes() if p.is_file() else None


def _iter_main_style_source_files():
    """Tra ve toan bo cay ma nguon gon giong 1:1 voi nhanh main."""
    yield from _iter_demo_pap_files(DEMO_PAP_DIR)
    yield from _iter_pypakma_files(SOURCE_ROOT)


def _zip_tree(zf: zipfile.ZipFile, base: Path, arc_prefix: str):
    """Nen toan bo cay cua `base` (giu nguyen, khong loc) duoi `arc_prefix`."""
    n = 0
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames.sort()
        dp = Path(dirpath)
        rel = dp.relative_to(base)
        for fn in sorted(filenames):
            f = dp / fn
            arc = (Path(arc_prefix) / rel / fn).as_posix()
            zf.write(f, arc)
            n += 1
    return n


def main() -> int:
    # Kiem tra cac nguon bat buoc tren dia.
    for p, label in [
        (SOURCE_ROOT, "PyPAKMA_2 (nguon)"),
        (DEMO_PAP_DIR, "demo-pap (du an mau)"),
        (BUILD_SRC, "thu muc dist/PyPAKMA (ban exe chay duoc)"),
    ]:
        if not p.exists():
            print(f"[LOI] Khong thay {label}: {p}")
            return 1

    # 1) Xoa `summit` cu va tao lai moi (quy tac: co thi ghi de).
    if SUMMIT.exists():
        shutil.rmtree(SUMMIT)
        print("[OK] Da xoa `summit` cu (se tao lai).")
    SUMMIT.mkdir(parents=True)
    print(f"[OK] Tao thu muc: {SUMMIT}")

    # 2) Chep xlsx tien trinh (neu ton tai).
    if XLSX_SRC.is_file():
        shutil.copy2(XLSX_SRC, SUMMIT / XLSX_NAME)
        print(f"[OK] Copy   : {XLSX_NAME}")
    else:
        print(f"[BO QUA] Khong thay {XLSX_SRC}")

    # 3) Nen `source.zip` theo dung cau truc sach cua nhanh `main`.
    src_count = 0
    src_zip = SUMMIT / SOURCE_ZIP_NAME
    with zipfile.ZipFile(src_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in ROOT_FILES:
            raw = _read_main_root_file(name)
            if raw is not None:
                zf.writestr((Path("source") / name).as_posix(), raw)
                src_count += 1
        for f, rel in _iter_main_style_source_files():
            arc = (Path("source") / rel).as_posix()
            zf.write(f, arc)
            src_count += 1
    print(f"[OK] Nen    : {SOURCE_ZIP_NAME}  ({src_count} file, goc 'source/', cau truc giong nhanh main)")

    # 4) Nen dist/PyPAKMA (ban exe chay duoc) giu nguyen.
    build_zip = SUMMIT / BUILD_ZIP_NAME
    with zipfile.ZipFile(build_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        build_count = _zip_tree(zf, BUILD_SRC, "PyPAKMA")
    print(f"[OK] Nen    : {BUILD_ZIP_NAME}  ({build_count} file, goc 'PyPAKMA/')")

    # Tom tat kich thuoc.
    print("\n=== TOM TAT `summit` ===")
    for item in sorted(SUMMIT.iterdir()):
        kind = "DIR " if item.is_dir() else "FILE"
        size_mb = item.stat().st_size / (1024 * 1024)
        print(f"  [{kind}] {item.name:<32} {size_mb:8.2f} MB")
    print(f"\nHoan tat luc {datetime.now():%Y-%m-%d %H:%M:%S}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
