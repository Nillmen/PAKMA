"""
Ánh xạ từ AbstractGauge.java.
Định nghĩa lớp cơ sở trừu tượng cho tất cả các đồng hồ đo lường và hiển thị hoạt họa (Gauges).
"""
from PyQt6.QtWidgets import QWidget
from gui.widget.widget import Widget


class AbstractGaugeWidget(Widget):
    """
    Lớp cơ sở cho toàn bộ các thiết bị đo (Ánh xạ từ AbstractGauge.java).
    Cung cấp các trường giá trị đo (value, min_val, max_val, unit) và hỗ trợ co giãn kích thước.
    """
    def __init__(self, name: str, parent: QWidget = None,
                 width: float = 100.0, height: float = 100.0,
                 min_val: float = 0.0, max_val: float = 100.0,
                 default_val: float = 0.0, unit: str = ""):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        # Đồng hồ / dụng cụ đo: kéo GÓC để phóng to/thu nhỏ ĐỒNG THỜI cả hai
        # chiều theo tỉ lệ (không kéo giãn tuỳ ý làm méo mặt chia độ / bầu thuỷ
        # ngân). Người dùng vẫn kéo cạnh giữa để tinh chỉnh khi thật cần.
        self.keep_aspect_ratio = True
        self._default_value = default_val
        self.value = default_val
        self.min_val = min_val
        self.max_val = max_val
        self.unit = unit

    def set_value(self, val: float):
        """Cập nhật giá trị hiển thị của đồng hồ đo và đồng bộ WidgetModel."""
        try:
            new_val = float(val)
        except (ValueError, TypeError):
            new_val = 0.0
        mdl = self.model if hasattr(self, "model") else None
        if new_val == self.value and (mdl is None or mdl.get("value", None) == new_val):
            return
        self.value = new_val
        if mdl is not None:
            mdl.put("value", self.value)
        self.update()

    def set_min_max(self, min_val: float, max_val: float):
        """Cập nhật dải giá trị min và max của thiết bị đo."""
        self.min_val = float(min_val)
        self.max_val = float(max_val)
        if hasattr(self, "model") and self.model:
            self.model.put("min", self.min_val)
            self.model.put("max", self.max_val)
        self.update()

    def get_value(self) -> float:
        """Lấy giá trị hiện tại."""
        if hasattr(self, "model") and self.model:
            return float(self.model.get("value", self.value))
        return self.value

    def update_from_model(self):
        """Đồng bộ giá trị đo và thang đo từ WidgetModel.

        Ánh xạ từ AbstractGauge.update() + ScaledGaugeWidget.update() của JPAKMA:
        đọc lại value/min/max (và tickstep/tickratio nếu widget có dùng) mỗi khi
        nạp file .pap, lưu PropertyDialog, hoặc reset mô phỏng - để mặt đồng hồ
        LUÔN khớp với dữ liệu, thay vì giữ giá trị cũ trong widget.
        """
        super().update_from_model()
        model = getattr(self, "model", None)
        if not model:
            return

        self.min_val = float(model.get("min", self.min_val))
        self.max_val = float(model.get("max", self.max_val))
        # Guard giống JPAKMA ScaledGaugeWidget.update
        if self.min_val == self.max_val:
            self.max_val = self.min_val + 1.0
        elif self.max_val < self.min_val:
            self.min_val, self.max_val = self.max_val, self.min_val
        # Tránh rơi vào thuộc tính mặc định WidgetModel.value == 0.0 khi model.data chưa có khoá "value",
        # đồng thời vẫn đặt lại về giá trị mặc định ban đầu của đồng hồ sau khi mô phỏng dừng/reset.
        if any(k.lower() == "value" for k in getattr(model, "data", ())):
            self.value = float(model.get("value", self.value))
        else:
            self.value = float(getattr(self, "_default_value", 0.0))

        # Vạch chia: chỉ áp dụng cho widget có trường tương ứng (Analog/Linear/Thermometer).
        if hasattr(self, "tick_spacing"):
            default_step = getattr(self, "tick_spacing", (self.max_val - self.min_val) / 10.0)
            if not default_step or default_step <= 0:
                default_step = (self.max_val - self.min_val) / 10.0
            # Key chuẩn JPAKMA là "tickstep"; đọc "tickSpacing" để tương thích file cũ.
            step = float(model.get("tickstep", model.get("tickSpacing", default_step)))
            self.tick_spacing = step if step > 0 else default_step
        if hasattr(self, "major_ticks"):
            ratio = int(float(model.get("tickratio", model.get("majorTicks", self.major_ticks))))
            self.major_ticks = ratio if ratio > 0 else 1

        self.update()
