"""
Package gui/widget của PyPAKMA_2 (Ánh xạ 1:1 từ de.uniwuerzburg.physik.pakma.gui.widget).
Xuất khẩu toàn bộ các lớp đối tượng đồ họa Canvas, Scene, View, Connection và PM Widgets.
"""
from gui.widget.widget import Widget, BaseWidget
from gui.widget.widget_panel import WidgetPanel, WorkspaceScene
from gui.widget.widget_view import WidgetView, WorkspaceView
from gui.widget.connection import ConnectionWidget, EffectArrow
from gui.widget.pm_widgets import (
    PMWidget, PMConstantWidget, PMFunctionWidget,
    PMCumulateWidget, PMVariationWidget, PMMeasureWidget,
    PMAdoptWidget, PMSteerWidget, PMTriggerWidget,
    PM_WIDGET_MAP
)

__all__ = [
    "Widget", "BaseWidget",
    "WidgetPanel", "WorkspaceScene",
    "WidgetView", "WorkspaceView",
    "ConnectionWidget", "EffectArrow",
    "PMWidget", "PMConstantWidget", "PMFunctionWidget",
    "PMCumulateWidget", "PMVariationWidget", "PMMeasureWidget",
    "PMAdoptWidget", "PMSteerWidget", "PMTriggerWidget",
    "PM_WIDGET_MAP"
]
