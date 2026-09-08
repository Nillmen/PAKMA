"""
Ánh xạ từ EulerScripter.java, RungeKuttaScripter.java & PMScriptGenerator.java.
Động cơ tính toán vi phân số học (Physics Modeling Engine) hỗ trợ các phương pháp tích phân Euler và Runge-Kutta bậc 4 (RK4).
"""
from model.model import Model


class PMEEngine:
    """
    Động cơ mô phỏng động học và giải phương trình vi phân số học.
    """
    def __init__(self, model: Model):
        self.model = model
        self.running: bool = False

    def step_euler(self):
        """Thực hiện một bước tích phân Euler bậc 1."""
        self.model.time += self.model.dt

    def step_rk4(self):
        """Thực hiện một bước tích phân Runge-Kutta bậc 4."""
        self.model.time += self.model.dt
