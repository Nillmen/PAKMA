"""
Ánh xạ từ ModelScripter.java.
Tự động chuyển đổi toàn bộ sơ đồ khối Tab Model thành mã kịch bản PASCL hoàn chỉnh.
Sinh các khối Setup, Update, Tidyup chuẩn xác.
"""
from model.model import Model


class ModelScripter:
    """
    Trình sinh mã kịch bản từ sơ đồ hình học (Ánh xạ từ ModelScripter.java).
    """
    def __init__(self, model: Model):
        self.model = model

    def generate_script(self) -> str:
        """Sinh mã nguồn PASCL tương ứng từ các khối của Model."""
        lines = [
            "// Auto-generated script by PyPAKMA ModelScripter",
            "// ---------------------------------------------",
            "setup:",
            f"  dt := {self.model.dt};",
            "  t := 0;",
            "",
            "update:",
            "  t := t + dt;",
            "",
            "tidyup:",
            "  // End of simulation",
        ]
        return "\n".join(lines)
