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
  - ButtonWidget (<-> ButtonWidget.java)
  - ScrollbarWidget (<-> ScrollbarWidget.java)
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

__all__ = [
    "RectWidget",
    "OvalWidget",
    "SpringWidget",
    "ArrowWidget",
    "VectorWidget",
    "BarWidget",
    "TextWidget",
    "ButtonWidget",
    "ScrollbarWidget",
]
