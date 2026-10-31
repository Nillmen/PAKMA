# -*- coding: utf-8 -*-
"""
Kiểm thử số liệu: nhãn trục và ô nhập số (0.7.15, TC7-58 -> TC7-60).

  TC7-58  Quét AST toàn bộ gui/: không còn `float(x.text())` trần và không
          dùng QDoubleValidator (nuốt dấu chấm theo locale).
  TC7-59  NumberLineEdit / parse_number / normalize_number_text nhận cả "."
          và ","; gõ chữ thì báo lỗi chứ không ném ValueError.
  TC7-60  format_axis_label không sinh nhãn trùng khi bước chia nhỏ
          (góp ý "số bị trùng so với đồ thị").
"""
import ast
from pathlib import Path

from gui.input.number_line_edit import (
    NumberLineEdit, normalize_number_text, parse_number)
from util.math_util import format_axis_label

GUI_DIR = Path(__file__).resolve().parent.parent / "gui"


def _text_call(node) -> bool:
    """True nếu node là lời gọi `<widget>.text()`."""
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "text")


# ---------------------------------------------------------------- TC7-58

def test_tc7_58_no_raw_text_to_float_in_gui():
    """TC7-58: ô nhập số phải đi qua NumberLineEdit/parse_number."""
    raw_conversions = []
    locale_validators = []
    for path in GUI_DIR.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        rel = path.relative_to(GUI_DIR).as_posix()
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id in ("float", "int")
                    and node.args and _text_call(node.args[0])):
                raw_conversions.append(f"{rel}:{node.lineno}")
            if isinstance(node, ast.Name) and node.id == "QDoubleValidator":
                locale_validators.append(f"{rel}:{node.lineno}")

    assert not raw_conversions, (
        "Dùng float(x.text()) trần sẽ bỏ im lặng giá trị khi người dùng gõ "
        f"dấu phẩy: {raw_conversions}")
    assert not locale_validators, (
        f"QDoubleValidator phụ thuộc locale, dùng make_number_validator: {locale_validators}")


# ---------------------------------------------------------------- TC7-59

def test_tc7_59_number_line_edit_accepts_both_separators(qtbot):
    """TC7-59: "0,52" và "0.52" đều ra 0.52; chữ thì báo lỗi, không ném."""
    edit = NumberLineEdit()
    qtbot.addWidget(edit)

    for typed, expected in (("0.52", 0.52), ("0,52", 0.52), ("1e-3", 0.001),
                            ("-7", -7.0)):
        edit.setText(typed)
        assert edit.is_valid() is True, typed
        assert abs(edit.value() - expected) < 1e-9, typed

    edit.setText("abc")
    assert edit.is_valid() is False
    assert edit.get_error_message(), "Phải có thông báo lỗi dưới ô"

    # Helper dùng ở các save_properties.
    assert parse_number("0,52") == 0.52
    assert parse_number("hong-phai-so", 9) == 9
    assert normalize_number_text(" 0,52 ") == "0.52"
    assert normalize_number_text("abc") == "0.0"


# ---------------------------------------------------------------- TC7-60

def test_tc7_60_axis_labels_never_collide(qapp):
    """TC7-60: bước chia nhỏ vẫn ra nhãn khác nhau (bản cũ trùng "0.1")."""
    assert [format_axis_label(i * 0.02, 0.02) for i in range(4)] == \
        ["0", "0.02", "0.04", "0.06"]
    assert [format_axis_label(i * 0.05, 0.05) for i in range(3)] == \
        ["0", "0.05", "0.1"]
    assert [format_axis_label(i * 0.25, 0.25) for i in range(4)] == \
        ["0", "0.25", "0.5", "0.75"]
    # Số nguyên lớn không bị cắt số 0 cuối ("100" phải giữ nguyên).
    assert format_axis_label(100, 1) == "100"
    assert format_axis_label(-2.5, 0.5) == "-2.5"

    for step in (0.001, 0.02, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5):
        labels = [format_axis_label(i * step, step) for i in range(6)]
        assert len(set(labels)) == 6, f"bước {step} sinh nhãn trùng: {labels}"
