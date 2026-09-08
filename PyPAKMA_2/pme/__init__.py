"""
Package `pme` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.pme`).
Physics Modeling Engine - Động cơ mô hình hóa vật lý, tính toán vi phân và dịch sơ đồ khối sang mã kịch bản:
- ModelTopology: Phân tích sắp xếp thứ tự tô-pô biến và kiểm tra chu trình phụ thuộc.
- ModelScripter: Trình sinh mã kịch bản PASCL tự động từ sơ đồ Model.
- PMEEngine: Động cơ mô phỏng tích phân số học (Euler, RK4).
"""
from pme.model_topology import ModelTopology
from pme.model_scripter import ModelScripter
from pme.pme_engine import PMEEngine

__all__ = [
    "ModelTopology",
    "ModelScripter",
    "PMEEngine",
]
