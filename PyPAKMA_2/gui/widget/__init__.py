"""
Package gui/widget của PyPAKMA_2 (Ánh xạ 1:1 từ de.uniwuerzburg.physik.pakma.gui.widget).
Xuất khẩu toàn bộ các lớp đối tượng đồ họa Canvas, Scene, View, Connection, PM Widgets, Animation Shapes và Gauges.
"""
from gui.widget.widget import Widget, BaseWidget, HandlePosition, ResizeHandle
from gui.widget.widget_panel import WidgetPanel, WorkspaceScene
from gui.widget.widget_view import WidgetView, WorkspaceView
from gui.widget.connection import ConnectionWidget, EffectArrow
from gui.widget.pm_widgets import (
    PMWidget, PMConstantWidget, PMFunctionWidget,
    PMCumulateWidget, PMVariationWidget, PMMeasureWidget,
    PMAdoptWidget, PMSteerWidget, PMTriggerWidget,
    PM_WIDGET_MAP
)
from gui.widget.shapes import (
    RectWidget, OvalWidget, SpringWidget, ArrowWidget
)
from gui.widget.gauges import (
    AnalogGaugeWidget, DigitGaugeWidget, ThermometerWidget
)

# Ánh xạ công cụ Animation Palette với lớp Widget tương ứng
ANIMATION_WIDGET_MAP = {
    "rect": RectWidget,
    "oval": OvalWidget,
    "spring": SpringWidget,
    "arrow": ArrowWidget,
    "gauge_analog": AnalogGaugeWidget,
    "gauge_digital": DigitGaugeWidget,
    "gauge_thermometer": ThermometerWidget,
}

__all__ = [
    "Widget", "BaseWidget", "HandlePosition", "ResizeHandle",
    "WidgetPanel", "WorkspaceScene",
    "WidgetView", "WorkspaceView",
    "ConnectionWidget", "EffectArrow",
    "PMWidget", "PMConstantWidget", "PMFunctionWidget",
    "PMCumulateWidget", "PMVariationWidget", "PMMeasureWidget",
    "PMAdoptWidget", "PMSteerWidget", "PMTriggerWidget",
    "PM_WIDGET_MAP",
    "RectWidget", "OvalWidget", "SpringWidget", "ArrowWidget",
    "AnalogGaugeWidget", "DigitGaugeWidget", "ThermometerWidget",
    "ANIMATION_WIDGET_MAP"
]
