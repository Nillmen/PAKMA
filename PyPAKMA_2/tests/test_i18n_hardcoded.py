# -*- coding: utf-8 -*-
"""Chặn chuỗi viết cứng trong các API hiển thị chữ.

Test không chạy GUI: nó đọc mã nguồn bằng AST rồi báo lỗi khi ``setText`` /
``setToolTip`` / ``QMessageBox.*`` nhận một chuỗi viết cứng thay vì đi qua
``tr(...)``. Chuỗi viết cứng sẽ đứng yên khi người dùng đổi ngôn ngữ, nên đây là
lỗi i18n chứ không phải lỗi hiển thị.

Phạm vi: chỉ 3 API trên. Nhãn tạo bằng constructor (``QLabel("...")``) chưa bị
chặn vì constructor còn nhận nhiều tham số khác (parent, cờ...).
"""
import ast
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]

TEXT_METHODS = {"setText", "setToolTip"}
MESSAGE_BOX_METHODS = {"warning", "critical", "information", "question", "about"}

# Chuỗi chỉ có ký hiệu/số/đơn vị ("A-", "100%", "t0", "x:") thì không cần dịch;
# có từ 2 chữ cái liền nhau (kể cả tiếng Việt) mới coi là chữ hiển thị.
LETTERS = re.compile(r"[A-Za-z\u00C0-\u024F\u1EA0-\u1EF9]{2,}")

# Ngoại lệ có lý do: {đường dẫn tương đối: {chuỗi được phép}}.
# Chỉ thêm khi chuỗi cố ý không dịch (mã thiết bị, tên định dạng, ký hiệu riêng).
ALLOWED = {}


def _string_parts(node) -> list:
    """Các đoạn chữ của một hằng chuỗi hoặc f-string; rỗng nếu không phải chuỗi."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.JoinedStr):
        return [
            part.value for part in node.values
            if isinstance(part, ast.Constant) and isinstance(part.value, str)
        ]
    return []


def _text_args(call: ast.Call) -> list:
    """Tham số mang chữ của lời gọi, rỗng nếu không thuộc phạm vi cần kiểm."""
    func = call.func
    if not isinstance(func, ast.Attribute):
        return []
    if func.attr in TEXT_METHODS:
        # setText(col, "...") của QTreeWidgetItem: chữ có thể nằm ở tham số sau.
        return list(call.args)
    if (
        func.attr in MESSAGE_BOX_METHODS
        and isinstance(func.value, ast.Name)
        and func.value.id == "QMessageBox"
    ):
        # QMessageBox.warning(parent, title, text, ...): bỏ parent.
        return list(call.args[1:3])
    return []


def _violations() -> list:
    found = []
    for path in sorted(ROOT.rglob("*.py")):
        rel = path.relative_to(ROOT)
        if rel.parts[0] == "tests" or "__pycache__" in rel.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8", errors="ignore"))
        for call in ast.walk(tree):
            if not isinstance(call, ast.Call):
                continue
            for arg in _text_args(call):
                for text in _string_parts(arg):
                    if not LETTERS.search(text):
                        continue
                    if text in ALLOWED.get(rel.as_posix(), set()):
                        continue
                    found.append(
                        f"{rel.as_posix()}:{call.lineno} "
                        f"{call.func.attr}() -> {text.strip()[:60]!r}"
                    )
    return found


def test_khong_viet_cung_chu_trong_api_hien_thi():
    vi_pham = _violations()
    assert not vi_pham, (
        "Có chuỗi viết cứng trong API hiển thị chữ (sẽ không đổi theo ngôn ngữ):\n  "
        + "\n  ".join(vi_pham)
        + "\nDùng tr(\"khoa\", \"mặc định\") hoặc bind_text()/bind_tip(); "
        "nếu chuỗi cố ý không dịch thì thêm vào ALLOWED kèm lý do."
    )
