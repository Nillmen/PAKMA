"""
Mảng động đa chiều (Dynamic Multi-Dimensional Array) cho máy ảo PASCL.
Tương ứng với ArrayDataObj.java trong JPAKMA.
"""
from typing import Any, Dict, List, Optional


class DynamicArray:
    """
    Cấu trúc dữ liệu mảng linh hoạt cho PASCL.
    Hỗ trợ cả chỉ mục số nguyên tự co giãn (list-like) và chỉ mục bất kỳ (dict-like),
    đồng thời hỗ trợ lồng nhau đa chiều a[x][y] tự khởi tạo khi truy xuất/gán.
    """
    def __init__(self, initial_items: Optional[List[Any]] = None):
        self._data: Dict[Any, Any] = {}
        if initial_items:
            for idx, it in enumerate(initial_items):
                self._data[idx] = it

    def __getitem__(self, key: Any) -> Any:
        try:
            k = int(key) if isinstance(key, float) and key.is_integer() else key
        except Exception:
            k = key
        if k not in self._data:
            self._data[k] = DynamicArray()
        return self._data[k]

    def __setitem__(self, key: Any, value: Any):
        try:
            k = int(key) if isinstance(key, float) and key.is_integer() else key
        except Exception:
            k = key
        self._data[k] = value

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        # Trả về các giá trị sắp xếp theo khóa nếu là số nguyên
        keys = list(self._data.keys())
        try:
            keys.sort()
        except Exception:
            pass
        for k in keys:
            yield self._data[k]

    def pop(self) -> Any:
        if not self._data:
            return None
        k = list(self._data.keys())[-1]
        return self._data.pop(k)

    def push(self, val: Any):
        keys = [k for k in self._data.keys() if isinstance(k, int)]
        next_idx = max(keys) + 1 if keys else 0
        self._data[next_idx] = val

    def to_list(self) -> list:
        keys = list(self._data.keys())
        try:
            keys.sort()
            return [self._data[k] for k in keys]
        except Exception:
            return list(self._data.values())

    def __repr__(self) -> str:
        return f"DynamicArray({self._data})"
