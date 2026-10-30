# -*- coding: utf-8 -*-
"""
Tao thu muc `summit` (de cua ghi de neu da co) o ngoi cung trong PAKMA, ben trong gom:
  1. Ban copy cua document/TienTrinh_ChucNang_PyPAKMA.xlsx
  2. source.zip        -> nen cua thu mục `source` (ban sach cua PyPAKMA_2,
                          da loai bo build/, dist/, __pycache__/, scratch/,
                          *.pyc/*.pyo, .gitignore, PyPAKMA.spec va cac hinh
                          test lac o goc PyPAKMA_2).
  3. PyPAKMA.zip   -> nen cua PyPAKMA_2/dist/PyPAKMA (ban .exe CHAY DUOC,
                          gom PyPAKMA.exe + thu muc _internal/ canh no).

Chi dung stdlib. Chay:  py make_summit.py
"""
from __future__ import annotations

import os
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Cau hinh duong dan (dieu chinh o day neu cay thu muc doi cho)
# ---------------------------------------------------------------------------
ROOT = Path(r"D:\tam\stu\reverse\PAKMA")
SOURCE_ROOT = ROOT / "PyPAKMA_2"
XLSX_SRC = ROOT / "document" / "TienTrinh_ChucNang_PyPAKMA.xlsx"
BUILD_SRC = SOURCE_ROOT / "dist" / "PyPAKMA"
SUMMIT = ROOT / "summit"

# Ten thu muc bi loai bo o BAT KY CAP nao trong cay source.
EXCLUDE_DIR_NAMES = {
    "__pycache__", ".git", ".idea", ".vscode",
    "build", "dist", "scratch",
    ".mypy_cache", ".pytest_cache", ".pytest_cache_v",
}
# Duoi file bi loai bo o bat ky dau.
EXCLUDE_FILE_SUFFIXES = {".pyc", ".pyo", ".pyd", ".log"}
# Ten file cu the bi loai bo o bat ky dau.
EXCLUDE_FILE_NAMES = {".gitignore", "PyPAKMA.spec"}
# Dinh dang bi loai bo khi nam NGAY o goc PyPAKMA_2 (hinh test lac),
# KHONG anh huong resources/ ben trong goi.
EXCLUDE_ROOT_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp", ".gif"}

XLSX_NAME = "TienTrinh_ChucNang_PyPAKMA.xlsx"
SOURCE_ZIP_NAME = "source.zip"
BUILD_ZIP_NAME = "PyPAKMA.zip"


def _iter_source_files(base: Path):
    """Yeu (duong_dan_tuydoi, duong_dan_tuong_doi_trong_zip)."""
    for dirpath, dirnames, filenames in os.walk(base):
        # Cat tuy bao tai cho cac thu muc bi loai (khong buoc vao nua).
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIR_NAMES]
        dp = Path(dirpath)
        rel_dir = dp.relative_to(base)
        at_root = (rel_dir == Path("."))
        for fn in sorted(filenames):
            f = dp / fn
            if f.suffix.lower() in EXCLUDE_FILE_SUFFIXES:
                continue
            if fn in EXCLUDE_FILE_NAMES:
                continue
            # Hinh lac o goc PyPAKMA_2 -> bo; hinh trong resources/ van giu.
            if at_root and f.suffix.lower() in EXCLUDE_ROOT_SUFFIXES:
                continue
            yield f, rel_dir / Path(fn)


def _zip_tree(zf: zipfile.ZipFile, base: Path, arc_prefix: str, log_title: str):
    """Nen toan bo cay cua `base` (giu nguyen, khong loc) duoi `arc_prefix`."""
    n = 0
    for dirpath, dirnames, filenames in os.walk(base):
        dp = Path(dirpath)
        rel = dp.relative_to(base)
        for fn in sorted(filenames):
            f = dp / fn
            arc = (Path(arc_prefix) / rel / fn).as_posix()
            zf.write(f, arc)
            n += 1
    return n


def main() -> int:
    # Kiem tra bang dia.
    for p, label in [(SOURCE_ROOT, "PyPAKMA_2 (nguon)"),
                     (XLSX_SRC, "file xlsx tien trinh"),
                     (BUILD_SRC, "thu muc dist/PyPAKMA (ban exe chay duoc)")]:
        if not p.exists():
            print(f"[LOI] Khong thay {label}: {p}")
            return 1

    # 1) De cua `summit` va tao lai moi (quy tac: co thi ghi de).
    if SUMMIT.exists():
        shutil.rmtree(SUMMIT)
        print(f"[OK] Da xoa `summit` cu (se tao lai).")
    SUMMIT.mkdir(parents=True)
    print(f"[OK] Tao thu muc: {SUMMIT}")

    # 2) Chep xlsx tien trinh.
    shutil.copy2(XLSX_SRC, SUMMIT / XLSX_NAME)
    print(f"[OK] Copy   : {XLSX_NAME}")

    # 3) Nen `source` (ban sach cua PyPAKMA_2).
    src_count = 0
    src_zip = SUMMIT / SOURCE_ZIP_NAME
    with zipfile.ZipFile(src_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for f, rel in _iter_source_files(SOURCE_ROOT):
            arc = (Path("source") / rel).as_posix()
            zf.write(f, arc)
            src_count += 1
    print(f"[OK] Nen    : {SOURCE_ZIP_NAME}  ({src_count} file, goc 'source/')")

    # 4) Nen dist/PyPAKMA (ban exe chay duoc) giu nguyen.
    build_count = 0
    build_zip = SUMMIT / BUILD_ZIP_NAME
    with zipfile.ZipFile(build_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        build_count = _zip_tree(zf, BUILD_SRC, "PyPAKMA", "dist")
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
