# -*- coding: utf-8 -*-
"""Mô hình bảng dữ liệu import cho tab Model (chạy mô phỏng theo bảng CSV/TSV/XLSX).

Thuần Python (không phụ thuộc Qt) để ``SettingsModel``, ``TableSolver``,
``execution_mode`` và unit test dùng chung trực tiếp.
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
import re
from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple

_IDENT_INVALID_RE = re.compile(r"[^0-9A-Za-z_]+")
_UNIT_SUFFIX_RE = re.compile(r"\s*[\(\[].*?[\)\]]\s*$")


@dataclass
class ModelDataTable:
    """Bảng dữ liệu số lưu trong ``__SETTINGS__.modelDataTable``."""

    enabled: bool = False
    source_name: str = ""
    columns: List[str] = field(default_factory=list)
    time_column: str = ""
    rows: List[List[float]] = field(default_factory=list)
    interpolate: bool = False

    def is_active(self) -> bool:
        """True khi người dùng bật chạy theo bảng và bảng có ít nhất 1 cột & 1 dòng."""
        return bool(self.enabled and self.columns and self.rows)

    def has_data(self) -> bool:
        return bool(self.columns and self.rows)

    def variable_names(self) -> List[str]:
        """Danh sách tên biến dữ liệu (trừ cột thời gian nếu đã chọn)."""
        tcol = (self.time_column or "").strip()
        return [c for c in self.columns if c and c != tcol]

    def to_dict(self) -> dict[str, Any]:
        return {
            "enabled": bool(self.enabled),
            "source_name": str(self.source_name or ""),
            "columns": [str(c) for c in self.columns],
            "time_column": str(self.time_column or ""),
            "rows": [[float(v) for v in r] for r in self.rows],
            "interpolate": bool(self.interpolate),
        }

    @classmethod
    def from_dict(cls, data: Any) -> Optional["ModelDataTable"]:
        if not isinstance(data, dict):
            return None
        raw_cols = data.get("columns")
        raw_rows = data.get("rows")
        if not isinstance(raw_cols, list) or not isinstance(raw_rows, list):
            return None
        used: set[str] = set()
        cols = [sanitize_column_name(str(c), i, used) for i, c in enumerate(raw_cols)]
        if not cols:
            return None
        ncols = len(cols)
        rows: List[List[float]] = []
        for r in raw_rows:
            if not isinstance(r, list) or len(r) < ncols:
                continue
            try:
                vals = [float(r[i]) for i in range(ncols)]
            except (TypeError, ValueError):
                continue
            if all(math.isfinite(v) for v in vals):
                rows.append(vals)
        time_col = str(data.get("time_column") or "").strip()
        if time_col and time_col not in cols:
            time_col = ""
        return cls(
            enabled=bool(data.get("enabled", False)),
            source_name=str(data.get("source_name") or ""),
            columns=cols,
            time_column=time_col,
            rows=rows,
            interpolate=bool(data.get("interpolate", False)),
        )


def sanitize_column_name(raw: str, index: int, used: set[str]) -> str:
    """Chuẩn hoá tiêu đề cột thành tên biến hợp lệ cho công thức (vd 'x (m)' -> 'x')."""
    txt = str(raw or "").strip().lstrip("\ufeff")
    # Bỏ hậu tố đơn vị kiểu "v (m/s)" hoặc "t [s]" nếu phần trước vẫn còn chữ.
    stripped = _UNIT_SUFFIX_RE.sub("", txt).strip()
    if stripped:
        txt = stripped
    txt = _IDENT_INVALID_RE.sub("_", txt).strip("_")
    if not txt:
        txt = f"col{index + 1}"
    if txt[0].isdigit():
        txt = f"c_{txt}"
    cand = txt
    suffix = 2
    while cand.lower() in used:
        cand = f"{txt}_{suffix}"
        suffix += 1
    used.add(cand.lower())
    return cand


def guess_time_column(columns: List[str], integrator: str = "t") -> str:
    """Đoán cột thời gian phù hợp nhất (ưu tiên khớp tên biến thời gian, 't', 'time')."""
    if not columns:
        return ""
    targets = [str(integrator or "t").strip().lower(), "t", "time", "thoi_gian", "zeit"]
    by_low = {c.lower(): c for c in columns}
    for key in targets:
        if key and key in by_low:
            return by_low[key]
    return ""


def _parse_float_cell(raw: Any, decimal: str) -> Optional[float]:
    if isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        val = float(raw)
        return val if math.isfinite(val) else None
    s = str(raw or "").strip().lstrip("\ufeff")
    if not s:
        return None
    if decimal == ",":
        s = s.replace(",", ".")
    elif decimal == "auto" and "," in s and "." not in s:
        s = s.replace(",", ".")
    try:
        val = float(s)
    except ValueError:
        return None
    return val if math.isfinite(val) else None


def detect_delimiter(sample: str) -> str:
    """Tự nhận diện dấu phân cách cột phổ biến (';', ',', '\\t')."""
    lines = [ln for ln in sample.splitlines() if ln.strip()][:10]
    if not lines:
        return ","
    candidates = (";", ",", "\t")
    best = ","
    best_score = -1
    for delim in candidates:
        counts = [ln.count(delim) for ln in lines]
        first = counts[0]
        if first <= 0:
            continue
        consistent = sum(1 for c in counts if c == first)
        score = consistent * 100 + first
        if score > best_score:
            best_score = score
            best = delim
    return best


def _rows_to_table(
    raw_rows: List[List[Any]],
    *,
    decimal: str = "auto",
    has_header: bool = True,
) -> Tuple[List[str], List[List[float]], int]:
    non_empty = [r for r in raw_rows if any(str(c if c is not None else "").strip() for c in r)]
    if not non_empty:
        raise ValueError("File contains no data rows.")

    if has_header:
        header_row = non_empty[0]
        data_rows = non_empty[1:]
        ncols = len(header_row)
    else:
        ncols = max(len(r) for r in non_empty[:20])
        header_row = [f"col{i + 1}" for i in range(ncols)]
        data_rows = non_empty

    if ncols <= 0:
        raise ValueError("File contains no columns.")

    # Cắt các cột rỗng thừa ở cuối header (vd dấu ';' dư cuối dòng CSV).
    while ncols > 1 and not str(header_row[ncols - 1] if header_row[ncols - 1] is not None else "").strip():
        if all(len(r) < ncols or not str(r[ncols - 1] if r[ncols - 1] is not None else "").strip() for r in data_rows[:20]):
            ncols -= 1
            header_row = header_row[:ncols]
        else:
            break

    used: set[str] = set()
    columns = [sanitize_column_name(header_row[i], i, used) for i in range(ncols)]

    parsed_rows: List[List[float]] = []
    skipped = 0
    for r in data_rows:
        if len(r) < ncols:
            skipped += 1
            continue
        vals: List[float] = []
        ok = True
        for i in range(ncols):
            v = _parse_float_cell(r[i], decimal)
            if v is None:
                ok = False
                break
            vals.append(v)
        if ok:
            parsed_rows.append(vals)
        else:
            skipped += 1

    if not parsed_rows:
        raise ValueError("No valid numeric rows found. Check delimiter, decimal separator, or header option.")
    return columns, parsed_rows, skipped


def parse_csv_text(
    text: str,
    *,
    delimiter: str = "auto",
    decimal: str = "auto",
    has_header: bool = True,
) -> Tuple[List[str], List[List[float]], int]:
    """Đọc nội dung CSV/TSV thành ``(columns, rows, skipped_count)``."""
    delim = detect_delimiter(text) if delimiter == "auto" else delimiter
    dec = decimal
    if dec == "auto":
        dec = "," if delim in (";", "\t") else "."
    reader = csv.reader(io.StringIO(text), delimiter=delim)
    raw_rows = list(reader)
    return _rows_to_table(raw_rows, decimal=dec, has_header=has_header)


def load_table_file(
    file_path: str,
    *,
    delimiter: str = "auto",
    decimal: str = "auto",
    has_header: bool = True,
) -> Tuple[List[str], List[List[float]], int]:
    """Nạp bảng dữ liệu từ tệp ``.csv``, ``.tsv``, ``.txt`` hoặc ``.xlsx``."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".xlsx":
        try:
            import openpyxl
        except ImportError as exc:
            raise RuntimeError(
                "openpyxl is required to import .xlsx files. Please install it or export as CSV."
            ) from exc
        wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
        try:
            ws = wb.active
            if ws is None:
                raise ValueError("Workbook has no active sheet.")
            raw_rows = [list(row) for row in ws.iter_rows(values_only=True)]
        finally:
            wb.close()
        dec = "." if decimal == "auto" else decimal
        return _rows_to_table(raw_rows, decimal=dec, has_header=has_header)

    text = None
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            with open(file_path, "r", encoding=enc, newline="") as fh:
                text = fh.read()
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        raise ValueError("Could not decode file text encoding.")
    if ext == ".tsv" and delimiter == "auto":
        delimiter = "\t"
    return parse_csv_text(text, delimiter=delimiter, decimal=decimal, has_header=has_header)


def serialize_model_data_table(table: Optional[ModelDataTable]) -> str:
    if table is None or not table.has_data():
        return ""
    return json.dumps(table.to_dict(), ensure_ascii=False, separators=(",", ":"))


def parse_model_data_table(raw: str) -> Optional[ModelDataTable]:
    text = str(raw or "").strip()
    if not text:
        return None
    try:
        data = json.loads(text)
    except Exception:
        return None
    return ModelDataTable.from_dict(data)


def load_model_data_table(doc: Any) -> Optional[ModelDataTable]:
    if doc is None:
        return None
    settings = getattr(doc, "settings", None)
    if settings is None:
        return None
    raw = getattr(settings, "model_data_table_json", None)
    if raw is None and hasattr(settings, "get"):
        from util.constants import ATTR_MODEL_DATA_TABLE
        raw = settings.get(ATTR_MODEL_DATA_TABLE, "")
    return parse_model_data_table(str(raw or ""))


def save_model_data_table(doc: Any, table: Optional[ModelDataTable]) -> None:
    if doc is None:
        return
    settings = getattr(doc, "settings", None)
    if settings is None:
        return
    raw = serialize_model_data_table(table)
    if hasattr(settings, "model_data_table_json"):
        settings.model_data_table_json = raw
    elif hasattr(settings, "put"):
        from util.constants import ATTR_MODEL_DATA_TABLE
        if raw:
            settings.put(ATTR_MODEL_DATA_TABLE, raw)
        elif hasattr(settings, "remove"):
            settings.remove(ATTR_MODEL_DATA_TABLE)
