"""
Package gui/widget của PyPAKMA_2 (Ánh xạ 1:1 từ de.uniwuerzburg.physik.pakma.gui.widget).
Xuất khẩu toàn bộ các lớp đối tượng đồ họa Canvas, Scene, View, Connection, PM Widgets, Animation Shapes và Gauges.
"""
from util.constants import Icons
from gui.widget.widget import Widget, HandlePosition, ResizeHandle
from gui.widget.widget_panel import WidgetPanel, WorkspaceScene, ANIMATION_WIDGET_MAP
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

__all__ = [
    "Widget", "HandlePosition", "ResizeHandle",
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
