# -*- coding: utf-8 -*-
"""Hồi quy TC9-10 (0.9.0): biến mô hình đã tồn tại bị báo oan "chưa định nghĩa".

Lỗi cũ (gui/input/formula_line_edit.py, vòng phân loại tên biến):
  sau nhánh `elif name in model_vars` KHÔNG có `continue`, nên mọi biến đã
  nhận diện (trong allowed_vars hoặc model_vars) vẫn rơi xuống và bị thêm
  vào unknown_vars. Hệ quả:
    - f1 dùng `c1` (hằng số đã có trên thẻ Model, chưa nối mũi tên) → báo
      "Variable 'c1' isn't defined yet" thay vì cảnh báo nối dây thật;
    - ô Formula của chính khối Constant (`c1*2`) cũng báo oan y hệt.

Sửa: mỗi nhánh nhận diện kết thúc bằng `continue`; chỉ tên không thuộc tập
nào mới là biến chưa định nghĩa.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gui.input.formula_line_edit import (  # noqa: E402
    FormulaLineEdit, SEVERITY_OK, SEVERITY_WARN,
)


# --- TC9-10a: biến mô hình đã tồn tại, chưa nối dây → WARN nối dây -------
def test_existing_model_var_not_reported_as_undefined():
    ok, msg, sev = FormulaLineEdit.validate_formula(
        "c1", allowed_vars=["t", "dt"], model_vars=["c1"], scope="model")
    assert ok and sev == SEVERITY_WARN
    assert "isn't defined" not in msg
    assert "isn't connected" in msg


# --- TC9-10b: chính khối Constant dùng biến của nó trong giá trị ----------
def test_constant_self_value_formula_is_ok():
    ok, msg, sev = FormulaLineEdit.validate_formula(
        "c1*2", allowed_vars=["c1", "t", "dt"], model_vars=["c1"],
        scope="model")
    assert ok and sev == SEVERITY_OK and msg == ""


# --- TC9-10c: biến mô hình ở thẻ Animation → WARN xuất sang Animation ----
def test_existing_model_var_animation_scope_warns_export_not_undefined():
    ok, msg, sev = FormulaLineEdit.validate_formula(
        "c1", allowed_vars=[], model_vars=["c1"], scope="animation")
    assert ok and sev == SEVERITY_WARN
    assert "isn't defined" not in msg
    assert "isn't shown" in msg


# --- TC9-10d: biến thật sự không tồn tại vẫn phải báo "chưa định nghĩa" ---
def test_genuinely_unknown_var_still_reported():
    ok, msg, sev = FormulaLineEdit.validate_formula(
        "xyz", allowed_vars=["t", "dt"], model_vars=["c1"], scope="model")
    assert ok and sev == SEVERITY_WARN
    assert "xyz" in msg and "isn't defined" in msg
