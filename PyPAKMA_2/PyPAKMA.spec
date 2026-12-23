# -*- mode: python ; coding: utf-8 -*-
import os
import sys

block_cipher = None

project_dir = os.path.abspath(SPECPATH)
root_dir = os.path.dirname(project_dir)

datas = [
    (os.path.join(project_dir, "resources"), "resources"),
    (os.path.join(project_dir, "lib"), "lib"),
    # changelog/versions.json duoc util/app_version doc truc tiep tai luc chay
    # (duong dan tinh tu _MEIPASS), thieu no thi About hien "0.0.0".
    (os.path.join(project_dir, "changelog"), "changelog"),
]
demo_pap_dir = os.path.join(root_dir, "demo-pap")
if os.path.isdir(demo_pap_dir):
    datas.append((demo_pap_dir, "demo-pap"))

hiddenimports = [
    "PyQt6.QtCore",
    "PyQt6.QtGui",
    "PyQt6.QtWidgets",
    "PyQt6.QtSvg",
    "PyQt6.QtMultimedia",
    "PyQt6.QtPrintSupport",
    "pyqtgraph",
    "numpy",
    "openpyxl",
    "serial",
    "gui",
    "model",
    "pme",
    "util",
    "measle",
]

a = Analysis(
    [os.path.join(project_dir, "main.py")],
    pathex=[project_dir],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "scipy", "IPython", "jupyter",
              "numba", "llvmlite", "h5py"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 1. Onedir build (Mở ngay trong 1 giây, siêu ổn định)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PyPAKMA",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(project_dir, "resources", "images", "app_icon.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="PyPAKMA",
)
