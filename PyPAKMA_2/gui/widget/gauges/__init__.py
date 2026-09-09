"""
Package `gui.widget.gauges` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui.widget.gauges`).
Bao gồm các loại đồng hồ đo lường và hiển thị hoạt họa của Tab Animation:
- AnalogGaugeWidget: Đồng hồ đo kim quay vạch chia độ.
- DigitGaugeWidget: Màn hình hiển thị số điện tử LED.
- ThermometerWidget: Nhiệt kế cột thủy ngân.
- AbstractGaugeWidget: Lớp cơ sở trừu tượng.
"""
from gui.widget.gauges.abstract_gauge import AbstractGaugeWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.digit_gauge import DigitGaugeWidget
from gui.widget.gauges.thermometer import ThermometerWidget
from gui.widget.gauges.linear_gauge_widget import LinearGaugeWidget

__all__ = [
    "AbstractGaugeWidget",
    "AnalogGaugeWidget",
    "DigitGaugeWidget",
    "ThermometerWidget",
    "LinearGaugeWidget",
]

