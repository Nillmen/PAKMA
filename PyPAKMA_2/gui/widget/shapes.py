"""
Ánh xạ từ package de.uniwuerzburg.physik.pakma.gui.widget trong Java JPAKMA.
Module Facade tập hợp và tái xuất toàn bộ các lớp đối tượng hình khối và hoạt họa trên Tab Animation:
  - RectWidget (<-> RectWidget.java)
  - OvalWidget (<-> OvalWidget.java)
  - SpringWidget (<-> SpringWidget.java)
  - ArrowWidget (<-> ArrowWidget.java)
  - VectorWidget (<-> VectorWidget.java / SimpleArrowWidget.java)
  - BarWidget (<-> BarWidget.java)
  - TextWidget (<-> TextWidget.java)
  - TextViewWidget (<-> TextViewWidget.java, khung xem HTML chi doc)
  - ButtonWidget (<-> ButtonWidget.java)
  - ScrollbarWidget (<-> ScrollbarWidget.java)
Bổ sung cho đủ bộ PAKMA Borland Delphi 5.0 (pakconst.pas):
  - LineWidget (zLinie), TriangleWidget (zDreieck), ClockWidget (zUhr),
    ResistorChainWidget (zWiderstandskette), ScaleWidget (zSkala)
"""
from gui.widget.rect_widget import RectWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.bar_widget import BarWidget
from gui.widget.text_widget import TextWidget
from gui.widget.button_widget import ButtonWidget
from gui.widget.scrollbar_widget import ScrollbarWidget
from gui.widget.choice_widget import ChoiceWidget
from gui.widget.option_widget import OptionWidget
from gui.widget.touchpad_widget import TouchpadWidget
from gui.widget.edit_widget import EditWidget
from gui.widget.labeled_widget import LabeledWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.chain_vector_widget import ChainVectorWidget
from gui.widget.multi_vector_widget import MultiVectorWidget
from gui.widget.text_area_widget import TextAreaWidget
from gui.widget.text_view_widget import TextViewWidget
from gui.widget.pin_widget import PinWidget
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.mouse_measure_widget import MouseMeasureWidget
from gui.widget.image_widget import ImageWidget, MultiImageWidget
# --- Linh kien bo sung cho du bo PAKMA Borland Delphi 5.0 ---
from gui.widget.line_widget import LineWidget
from gui.widget.triangle_widget import TriangleWidget
from gui.widget.circle_widget import CircleWidget
from gui.widget.clock_widget import ClockWidget
from gui.widget.resistor_chain_widget import ResistorChainWidget
from gui.widget.scale_widget import ScaleWidget

__all__ = [
    "RectWidget",
    "OvalWidget",
    "CircleWidget",
    "SpringWidget",
    "ArrowWidget",
    "VectorWidget",
    "BarWidget",
    "TextWidget",
    "ButtonWidget",
    "ScrollbarWidget",
    "ChoiceWidget",
    "OptionWidget",
    "TouchpadWidget",
    "EditWidget",
    "LabeledWidget",
    "PolygonWidget",
    "ChainVectorWidget",
    "MultiVectorWidget",
    "TextAreaWidget",
    "TextViewWidget",
    "PinWidget",
    "CoordinateWidget",
    "MouseMeasureWidget",
    "ImageWidget",
    "MultiImageWidget",
    "LineWidget",
    "TriangleWidget",
    "ClockWidget",
    "ResistorChainWidget",
    "ScaleWidget",
]

