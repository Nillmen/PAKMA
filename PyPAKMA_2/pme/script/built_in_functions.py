"""
Ánh xạ từ BuiltInFunctions.java.
Tập hợp các hàm toán học và vật lý tích hợp sẵn trong PASCL: sin, cos, tan, exp, ln, sqrt, abs, v.v.
"""
import math


BUILT_IN_FUNCS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sqrt": math.sqrt,
    "exp": math.exp,
    "log": math.log,
    "abs": abs,
    "rad": math.radians,
    "deg": math.degrees,
}
