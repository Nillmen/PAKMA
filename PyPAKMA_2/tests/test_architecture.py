# -*- coding: utf-8 -*-
"""Kiểm tra kiến trúc PyPAKMA_2 bằng cách đọc mã nguồn (không chạy ứng dụng).

Mục đích: biến sơ đồ phân tầng (EA/PyPAKMA Layer Architecture) thành thứ máy tự
kiểm tra được. Chạy chung với bộ test khác:

    pytest tests/test_architecture.py -q

Chiều phụ thuộc hợp lệ (theo sơ đồ tầng):

    gui (Presentation)
      ├── gui.dlg / gui.widget / gui.command ...   (trong cùng tầng)
      ├── model (Business Logic)
      ├── pme   (PME Engine)
      ├── measle (Measurement)
      ├── svg   (Graphic)
      └── util  (Utility)

    model  -> util            (Business Logic chỉ dùng Utility)
    pme    -> model, util     (PME chỉ dùng Business Logic + Utility)
    measle -> util
    svg    -> util

Tức là: các tầng dưới KHÔNG được trỏ ngược lên `gui`.

Nợ kiến trúc đã biết: vài chỗ sai hiện có (phần lớn kế thừa từ JPAKMA gốc, hoặc
đang chờ xử lý) được ghi thành allowlist. Test vẫn xanh hôm nay, nhưng sẽ ĐỎ
ngay khi phát sinh vi phạm mới. Khi sửa xong một mục trong allowlist thì phải
xoá nó khỏi đây — test sẽ nhắc.
"""
import ast
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Các tầng không được import `gui`.
LOWER_LAYERS = ("model", "pme", "measle", "util", "svg")

# Package được phép tồn tại ở thư mục gốc (thư mục có chứa file .py).
KNOWN_PACKAGES = {"gui", "model", "pme", "measle", "util", "svg", "tests"}

# Vi phạm đã biết: file -> lý do.
# Hiện đã sạch: model/, pme/, measle/, util/, svg/ không còn import gui.
KNOWN_UPWARD_IMPORTS = {}

# model/ không còn dùng Qt: màu được giải mã ở gui/util/color_codec.py.
KNOWN_QT_IN_MODEL = {}

# pme/ không chạm MainView: PMEEngine chỉ dùng cầu nối gui/pme_view_bridge.py.
KNOWN_MAIN_VIEW_USERS = {}


def _py_files(package: str):
    """Mọi file .py trong một package (bỏ qua __pycache__)."""
    base = ROOT / package
    if not base.is_dir():
        return []
    return sorted(
        p for p in base.rglob("*.py")
        if "__pycache__" not in p.parts
    )


def _imports(path: pathlib.Path):
    """Danh sách (module, số dòng) của mọi import tuyệt đối trong file."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.append((alias.name, node.lineno))
        elif isinstance(node, ast.ImportFrom):
            # level > 0 là import tương đối, không thể vượt tầng.
            if node.level == 0 and node.module:
                found.append((node.module, node.lineno))
    return found


def _rel(path: pathlib.Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _calls_attr(path: pathlib.Path, attr: str):
    """Các dòng có lời gọi dạng `xxx.<attr>(...)` (không tính khai báo hàm)."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return [
        node.lineno for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == attr
    ]


def _files_importing(prefix: str, packages=LOWER_LAYERS):
    """Gom {file: [(module, dòng)]} cho các file có import bắt đầu bằng prefix."""
    hits = {}
    for package in packages:
        for path in _py_files(package):
            matched = [
                (module, line) for module, line in _imports(path)
                if module == prefix or module.startswith(prefix + ".")
            ]
            if matched:
                hits[_rel(path)] = matched
    return hits


def test_khong_import_nguoc_len_gui():
    """Các tầng dưới không được import gui (trừ nợ đã biết)."""
    offenders = _files_importing("gui")

    moi = {f: v for f, v in offenders.items() if f not in KNOWN_UPWARD_IMPORTS}
    assert not moi, (
        "Phát hiện import mới từ tầng dưới lên gui:\n"
        + "\n".join(f"  {f}: {v}" for f, v in sorted(moi.items()))
    )

    # Giữ allowlist chính xác: sửa xong thì phải xoá khỏi danh sách.
    da_sua = sorted(set(KNOWN_UPWARD_IMPORTS) - set(offenders))
    assert not da_sua, (
        f"Các file sau đã hết import gui: {da_sua}. "
        "Hãy xoá chúng khỏi KNOWN_UPWARD_IMPORTS."
    )


def test_khong_co_package_ngoai_so_do():
    """Chỉ tồn tại các package đã khai báo trong sơ đồ kiến trúc."""
    found = set()
    for entry in ROOT.iterdir():
        if entry.is_dir() and _py_files(entry.name):
            found.add(entry.name)
    la = sorted(found - KNOWN_PACKAGES)
    assert not la, f"Package không có trong sơ đồ kiến trúc: {la}"


def test_document_khong_con_ma_nguon():
    """Package `document/` cũ đã giải thể (không còn file .py)."""
    con_lai = [_rel(p) for p in _py_files("document")]
    assert not con_lai, f"Package document/ vẫn còn mã nguồn: {con_lai}"


def test_model_khong_dung_qt():
    """Tầng Business Logic phải thuần Python, không phụ thuộc PyQt6."""
    offenders = _files_importing("PyQt6", packages=("model",))

    moi = sorted(set(offenders) - set(KNOWN_QT_IN_MODEL))
    assert not moi, f"model/ mới import PyQt6: {moi}"

    da_sua = sorted(set(KNOWN_QT_IN_MODEL) - set(offenders))
    assert not da_sua, (
        f"Các file sau đã sạch PyQt6: {da_sua}. "
        "Hãy xoá chúng khỏi KNOWN_QT_IN_MODEL."
    )


def test_notification_center_co_nguoi_dang_ky():
    """Kênh Observer phải thực sự được dùng, không phải code chết."""
    center = ROOT / "model" / "notification_center.py"
    callers = []
    for package in KNOWN_PACKAGES:
        if package == "tests":
            continue  # không tính chính bộ test
        for path in _py_files(package):
            if path == center:
                continue
            if _calls_attr(path, "add_observer"):
                callers.append(_rel(path))
    assert callers, "Không có file nào add_observer -> NotificationCenter là code chết"


def test_pme_khong_cham_main_view():
    """PME Engine không được điều khiển trực tiếp lớp trình diễn."""
    offenders = [
        _rel(path) for path in _py_files("pme")
        if "main_view" in path.read_text(encoding="utf-8")
    ]

    moi = sorted(set(offenders) - set(KNOWN_MAIN_VIEW_USERS))
    assert not moi, f"pme/ mới tham chiếu main_view: {moi}"

    da_sua = sorted(set(KNOWN_MAIN_VIEW_USERS) - set(offenders))
    assert not da_sua, (
        f"Các file sau đã tách khỏi main_view: {da_sua}. "
        "Hãy xoá chúng khỏi KNOWN_MAIN_VIEW_USERS."
    )
