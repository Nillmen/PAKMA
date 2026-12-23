# -*- coding: utf-8 -*-
"""Bộ giải chạy mô phỏng theo bảng dữ liệu đã import (CSV/TSV/XLSX).

Hỗ trợ 2 chế độ:
- Từng dòng (``interpolate=False``): duyệt lần lượt các dòng của bảng, dùng cột
  thời gian (hoặc ``t0 + i * dt``) làm ``t`` và phát giá trị các cột vào ``state``.
- Nội suy theo ``dt`` cố định (``interpolate=True``): nội suy tuyến tính
  (``numpy.interp``) theo cột thời gian từ dòng đầu tới dòng cuối.

Các khối ``PMFunctionWidget`` / ``PMVariationWidget`` không trùng tên cột bảng
vẫn được đánh giá lại từ giá trị bảng (cho phép tính thêm đại lượng dẫn xuất).
"""
from __future__ import annotations

from typing import List, Optional

import numpy as np

from model.data_table import ModelDataTable
from model.document import Document
from pme.model_parameters import ModelParameters
from pme.model_topology import ModelTopology
from pme.solvers.base_solver import BaseSolver
from util.constants import ATTR_FORMULA
from util.math_util import eval_math_term


class TableSolver(BaseSolver):
    """Bộ giải phát dữ liệu từ ``ModelDataTable`` qua cùng giao diện ``BaseSolver``."""

    def __init__(
        self,
        doc: Document,
        table: ModelDataTable,
        topology: Optional[ModelTopology] = None,
        provider=None,
        gui_control_reader=None,
    ):
        self.table: ModelDataTable = table
        self._row_idx: int = 0
        self._times: List[float] = []
        self._times_arr: np.ndarray = np.empty(0, dtype=float)
        self._rows: List[List[float]] = []
        self._col_arrays: List[np.ndarray] = []
        self._table_col_keys: set[str] = set()
        self._derived_nodes: List = []
        super().__init__(doc, topology=topology, provider=provider, gui_control_reader=gui_control_reader)

    def _prepare_series(self) -> None:
        cols = list(self.table.columns)
        self._table_col_keys = {c for c in cols if c}
        tcol = (self.table.time_column or "").strip()
        t_idx = cols.index(tcol) if tcol in cols else -1

        base_t0 = float(self.params.t0)
        base_dt = float(self.params.dt) if self.params.dt > 0 else 0.1

        rows = [list(r) for r in self.table.rows]
        if t_idx >= 0:
            times = [float(r[t_idx]) for r in rows]
            if self.table.interpolate and len(rows) > 1:
                order = sorted(range(len(rows)), key=lambda i: times[i])
                times = [times[i] for i in order]
                rows = [rows[i] for i in order]
        else:
            times = [base_t0 + i * base_dt for i in range(len(rows))]

        self._times = times
        self._rows = rows
        if rows and self.table.interpolate:
            self._times_arr = np.asarray(times, dtype=float)
            self._col_arrays = [
                np.asarray([r[c] for r in rows], dtype=float)
                for c in range(len(cols))
            ]
        else:
            self._times_arr = np.empty(0, dtype=float)
            self._col_arrays = []
        self._derived_nodes = [
            wm
            for wm in (
                *self.topology.list_of_functions.models,
                *self.topology.list_of_variations.models,
            )
            if wm.display_name not in self._table_col_keys and wm.name not in self._table_col_keys
        ]

    def _apply_row_values(self, row_values: List[float], cur_t: float) -> None:
        var_t = self.params.integrator
        self.state[var_t] = float(cur_t)
        self.state["t"] = float(cur_t)
        self.state["dt"] = float(self.dt)
        self.state[f"d{var_t}"] = float(self.dt)
        for col, val in zip(self.table.columns, row_values):
            self.state[col] = float(val)

    def _eval_derived_nodes(self) -> None:
        """Tính thêm Function/Variation có tên không trùng cột bảng (nếu người dùng có đặt)."""
        for wm in self._derived_nodes:
            expr = wm.get(ATTR_FORMULA, "") or wm.expression or "0.0"
            try:
                val = float(eval_math_term(str(expr), self.state) or 0.0)
            except Exception:
                val = 0.0
            self.state[wm.display_name] = val
            self.state[wm.name] = val

    def _next_row_dt(self, idx: int) -> float:
        if idx + 1 < len(self._times):
            diff = float(self._times[idx + 1] - self._times[idx])
            if diff > 0:
                return diff
        return float(self.params.dt) if self.params.dt > 0 else 0.1

    def reset(self):
        self.params = ModelParameters(self.settings)
        self.step_count = 0
        self.state.clear()
        self._prepare_series()

        var_t = self.params.integrator
        self._row_idx = 0
        if not self._rows:
            self.time = float(self.params.t0)
            self.dt = float(self.params.dt) if self.params.dt > 0 else 0.1
            self.state[var_t] = self.time
            self.state["t"] = self.time
            return

        self.time = float(self._times[0])
        if self.table.interpolate:
            self.dt = float(self.params.dt) if self.params.dt > 0 else 0.1
        else:
            self.dt = self._next_row_dt(0)

        # Nạp hằng số Model nếu không trùng cột bảng.
        for wm in self.topology.list_of_constants.models:
            if wm.display_name in self._table_col_keys or wm.name in self._table_col_keys:
                continue
            raw_val = wm.get(ATTR_FORMULA, "") or wm.get("value", 0.0)
            try:
                val = float(eval_math_term(str(raw_val), self.state))
            except Exception:
                val = float(wm.get("value", 0.0) or 0.0)
            self.state[wm.display_name] = val
            self.state[wm.name] = val

        self._apply_row_values(self._rows[0], self.time)
        self._eval_derived_nodes()

    def is_finished(self) -> bool:
        if not self._rows:
            return True
        if self.table.interpolate:
            if self.time >= float(self._times[-1]) - 1e-12:
                return True
        else:
            if self._row_idx >= len(self._rows) - 1:
                return True
        if (
            getattr(self.params, "has_custom_break_condition", True)
            and self.params.break_condition_string
            and self.params.break_condition_string != "false"
        ):
            try:
                if eval_math_term(self.params.break_condition_string, self.state):
                    return True
            except Exception:
                pass
        return False

    def step(self) -> tuple[float, dict[str, float]]:
        if not self._rows or self.is_finished():
            return self.time, self.get_state()

        if self.table.interpolate:
            step_dt = float(self.params.dt) if self.params.dt > 0 else 0.1
            next_t = min(float(self._times[-1]), self.time + step_dt)
            self.time = next_t
            self.dt = step_dt
            t_arr = self._times_arr
            vals = [float(np.interp(next_t, t_arr, col_arr)) for col_arr in self._col_arrays]
            self._apply_row_values(vals, self.time)
        else:
            self._row_idx = min(len(self._rows) - 1, self._row_idx + 1)
            self.time = float(self._times[self._row_idx])
            self.dt = self._next_row_dt(self._row_idx)
            self._apply_row_values(self._rows[self._row_idx], self.time)

        self._eval_derived_nodes()
        self.eval_triggers_and_adopts(self.state)
        self.step_count += 1
        return self.time, self.get_state()
