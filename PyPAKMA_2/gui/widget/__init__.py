"""
Package gui/widget của PyPAKMA_2 (Ánh xạ 1:1 từ de.uniwuerzburg.physik.pakma.gui.widget).
Toàn bộ các lớp đối tượng đồ họa Canvas, Scene, View, Connection, PM Widgets, Animation Shapes và Gauges
được phân chia thành từng file module riêng biệt chuẩn 1:1 theo kiến trúc Java JPAKMA.
"""
from util.constants import Icons
from gui.widget.widget import Widget, HandlePosition, ResizeHandle
from gui.widget.widget_panel import (
    WidgetPanel, ANIMATION_WIDGET_MAP, ANIMATION_WIDGET_LABELS, ANIMATION_WIDGET_GROUPS,
    PM_WIDGET_LABELS, PM_WIDGET_GROUPS,
)
from gui.widget.widget_view import WidgetView
from gui.widget.connection import ConnectionWidget, ConnectionRubberBandWidget, PylonWidget
from gui.widget.pm_widgets import (
    PMWidget, PMLabelItem, PMConstantWidget, PMFunctionWidget,
    PMCumulateWidget, PMVariationWidget, PMMeasureWidget,
    PMAdoptWidget, PMSteerWidget, PMTriggerWidget,
    PM_WIDGET_MAP
)
from gui.widget.rotate_modifier import RotateModifier
from gui.widget.arrow_widget_modifier import ArrowWidgetModifier, ArrowHandle
from gui.widget.shapes import (
    RectWidget, OvalWidget, CircleWidget, SpringWidget, ArrowWidget,
    VectorWidget, BarWidget, TextWidget, ButtonWidget, ScrollbarWidget,
    ChoiceWidget, OptionWidget, TouchpadWidget, EditWidget,
    LabeledWidget, PolygonWidget, ChainVectorWidget, MultiVectorWidget,
    TextAreaWidget, PinWidget, CoordinateWidget, MouseMeasureWidget,
    ImageWidget, MultiImageWidget, TextViewWidget
)
from gui.widget.gauges import (
    AnalogGaugeWidget, DigitGaugeWidget, ThermometerWidget, LinearGaugeWidget
)
from gui.widget.graphwidget import GraphWidget
from gui.widget.plotter3d import Plotter3DWidget
from gui.widget.video_widget import VideoWidget
from gui.widget.axis_hint_overlay import AxisHintOverlay
from gui.widget.cursor_coord_overlay import CursorCoordOverlay
from gui.widget.element_name_tag import ElementNameTagItem

__all__ = [
    "Widget", "HandlePosition", "ResizeHandle",
    "RotateModifier", "ArrowWidgetModifier", "ArrowHandle",
    "WidgetPanel",
    "WidgetView",
    "AxisHintOverlay",
    "CursorCoordOverlay",
    "ElementNameTagItem",
    "ConnectionWidget", "ConnectionRubberBandWidget", "PylonWidget",
    "PMWidget", "PMLabelItem", "PMConstantWidget", "PMFunctionWidget",
    "PMCumulateWidget", "PMVariationWidget", "PMMeasureWidget",
    "PMAdoptWidget", "PMSteerWidget", "PMTriggerWidget",
    "PM_WIDGET_MAP",
    "RectWidget", "OvalWidget", "CircleWidget", "SpringWidget", "ArrowWidget",
    "VectorWidget", "BarWidget", "TextWidget", "ButtonWidget", "ScrollbarWidget",
    "ChoiceWidget", "OptionWidget", "TouchpadWidget", "EditWidget",
    "LabeledWidget", "PolygonWidget", "ChainVectorWidget", "MultiVectorWidget",
    "TextAreaWidget", "PinWidget", "CoordinateWidget", "MouseMeasureWidget",
    "ImageWidget", "MultiImageWidget", "TextViewWidget",
    "AnalogGaugeWidget", "DigitGaugeWidget", "ThermometerWidget", "LinearGaugeWidget",
    "GraphWidget", "Plotter3DWidget",
    "VideoWidget",
    "ANIMATION_WIDGET_MAP", "ANIMATION_WIDGET_LABELS", "ANIMATION_WIDGET_GROUPS",
    "PM_WIDGET_LABELS", "PM_WIDGET_GROUPS"
]


