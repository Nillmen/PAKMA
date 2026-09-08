"""
Ánh xạ từ package de.uniwuerzburg.physik.pakma.gui.widget trong Java JPAKMA.
Module Facade tập hợp và tái xuất toàn bộ các lớp Widget mô hình vật lý và nhãn di động:
  - PMLabelItem (<-> LabeledWidget.java)
  - PMWidget (<-> PMWidget.java)
  - PMConstantWidget (<-> PMConstantWidget.java)
  - PMFunctionWidget (<-> PMFunctionWidget.java)
  - PMCumulateWidget (<-> PMCumulateWidget.java)
  - PMVariationWidget (<-> PMVariationWidget.java)
  - PMMeasureWidget (<-> PMMeasureWidget.java)
  - PMAdoptWidget (<-> PMAdoptWidget.java)
  - PMSteerWidget (<-> PMSteerWidget.java)
  - PMTriggerWidget (<-> PMTriggerWidget.java)
  - PM_WIDGET_MAP: Bảng ánh xạ icon sang lớp widget tương ứng.
"""
from util.constants import Icons

from gui.widget.pm_label_item import PMLabelItem
from gui.widget.pm_widget import PMWidget
from gui.widget.pm_constant_widget import PMConstantWidget
from gui.widget.pm_function_widget import PMFunctionWidget
from gui.widget.pm_cumulate_widget import PMCumulateWidget
from gui.widget.pm_variation_widget import PMVariationWidget
from gui.widget.pm_measure_widget import PMMeasureWidget
from gui.widget.pm_adopt_widget import PMAdoptWidget
from gui.widget.pm_steer_widget import PMSteerWidget
from gui.widget.pm_trigger_widget import PMTriggerWidget

# Bảng ánh xạ từ mã công cụ trên Palette sang lớp Widget tương ứng
PM_WIDGET_MAP = {
    Icons.PM_CONSTANT: PMConstantWidget,
    Icons.PM_FUNCTION: PMFunctionWidget,
    Icons.PM_ACCUMULATE: PMCumulateWidget,
    Icons.PM_VARIATION: PMVariationWidget,
    Icons.PM_MEASURE: PMMeasureWidget,
    Icons.PM_ADOPT: PMAdoptWidget,
    Icons.PM_STEER: PMSteerWidget,
    Icons.PM_TRIGGER: PMTriggerWidget,
}

__all__ = [
    "PMLabelItem",
    "PMWidget",
    "PMConstantWidget",
    "PMFunctionWidget",
    "PMCumulateWidget",
    "PMVariationWidget",
    "PMMeasureWidget",
    "PMAdoptWidget",
    "PMSteerWidget",
    "PMTriggerWidget",
    "PM_WIDGET_MAP",
]
