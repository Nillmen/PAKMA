# -*- coding: utf-8 -*-
"""gui.input — Tầng widget nhập liệu có kiểm tra kiểu (Typed Input Validation).

Chứa các thành phần tái sử dụng được, KHONG phai dialog:
  - FormulaLineEdit : o nhap cong thuc (AST validate, scope-aware) + popup goi y.
  - NumberLineEdit  : o nhap so thuan (float/int) + helper Save Guard
                      (run_save_guard, check_min_lt_max, check_positive, is_pure_number).
  - NameLineEdit    : o nhap ten dinh danh / nhan hien thi.

Chung mot contract duck-type `is_valid()` / `get_error_message()` + dynamic
property `formulaState` (QSS valid/invalid) → Save Guard tu dong pick-up.

Layering: chi phu thuoc PyQt6 + util; duoc gui.dlg (dialog/sheet) import
mot chieu — khong duoc import nguoc lai gui.dlg de tranh vong tron.
"""
