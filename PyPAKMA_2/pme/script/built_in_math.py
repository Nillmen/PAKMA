"""
Bảng hàm toán học tích hợp sẵn (Built-in Math Functions) cho máy ảo PASCL.
Tương ứng với BuiltInFunctions.java trong JPAKMA.
"""
import math
import random
from typing import Any, Callable, Dict


def get_builtin_math_funcs() -> Dict[str, Callable]:
    """Trả về bảng ánh xạ các hàm toán học tích hợp cho kịch bản PASCL."""
    return {
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "asin": math.asin,
        "arcsin": math.asin,
        "acos": math.acos,
        "arccos": math.acos,
        "atan": math.atan,
        "arctan": math.atan,
        "atan2": math.atan2,
        "arctan2": math.atan2,
        "sqrt": math.sqrt,
        "exp": math.exp,
        "log": math.log,
        "log10": math.log10,
        "ln": math.log,
        "abs": abs,
        "sgn": lambda x: (1 if x > 0 else (-1 if x < 0 else 0)),
        "round": round,
        "floor": math.floor,
        "ceil": math.ceil,
        "min": min,
        "max": max,
        "int": int,
        "real": float,
        "str": str,
        "string": str,
        "sqr": lambda x: x * x,
        "rad": math.radians,
        "deg": math.degrees,
        "typeof": lambda x: type(x).__name__,
        "length": lambda x: len(x) if hasattr(x, "__len__") else 0,
        "len": lambda x: len(x) if hasattr(x, "__len__") else 0,
        "random": lambda n=1.0: random.random() * n if isinstance(n, (int, float)) else random.random(),
        "randomize": lambda: random.seed(),
    }
