"""
Package Dialogs của PyPAKMA_2.
Ánh xạ từ package de.uniwuerzburg.physik.pakma.gui.dlg.
Chứa toàn bộ các Hộp thoại Thuộc tính (Properties Dialogs) cho các Widget.
"""
from gui.dlg.base_dialog import BasePropertyDialog
from gui.dlg.pm_dialogs import (
    PMConstantDialog, PMFunctionDialog, PMCumulateDialog,
    PMVariationDialog, PMMeasureDialog, PMAdoptDialog,
    PMSteerDialog, PMTriggerDialog, PMConsistencyDialog
)
from gui.dlg.property_dialog import PropertyDialog
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.farb_sheet import FarbSheet
from gui.dlg.text_sheet import TextSheet
from gui.dlg.fusspunkt_sheet import FusspunktSheet
from gui.dlg.spring_sheet import SpringSheet
from gui.dlg.clock_sheet import ClockSheet
from gui.dlg.triangle_sheet import TriangleSheet
from gui.dlg.labels_sheet import LabelsSheet
from gui.dlg.graphen_plotter_sheet import GraphenPlotterSheet
from gui.dlg.skalen_properties import SkalenProperties
from gui.dlg.graphen_properties import GraphenProperties

from gui.dlg.color_button import ColorButton
from gui.dlg.project_options_dialog import ProjectOptionsDialog
from gui.dlg.scrollbar_dialog_sheet import ScrollBarDialogSheet
from gui.dlg.button_group_sheet import ButtonGroupSheet
from gui.dlg.button_dialog_sheet import ButtonDialogSheet
from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

from gui.dlg.simple_arrow_sheet import SimpleArrowSheet, ArrowSheet
from gui.dlg.point_binding_sheet import PointBindingSheet
from gui.dlg.polygon_points_sheet import PolygonPointsSheet
from gui.dlg.polygon_vertex_picker import PolygonVertexPicker, PolygonZoomPickerDialog
from gui.dlg.point_picker_widget import PointPickerWidget

__all__ = [
    "BasePropertyDialog", "ColorButton",
    "PMConstantDialog", "PMFunctionDialog", "PMCumulateDialog",
    "PMVariationDialog", "PMMeasureDialog", "PMAdoptDialog",
    "PMSteerDialog", "PMTriggerDialog", "PMConsistencyDialog",
    "PropertyDialog", "PropertyDialogSheet",
    "OrtSheet", "FarbSheet", "TextSheet",
    "PointBindingSheet", "PolygonPointsSheet", "PolygonVertexPicker",
    "PolygonZoomPickerDialog", "PointPickerWidget",
    "FusspunktSheet", "SpringSheet",
    "ClockSheet", "TriangleSheet", "LabelsSheet",
    "SimpleArrowSheet", "ArrowSheet",
    "GraphenPlotterSheet", "SkalenProperties", "GraphenProperties",
    "ProjectOptionsDialog", "ScrollBarDialogSheet", "ButtonGroupSheet",
    "ButtonDialogSheet", "OnChangeScriptSheet"
]

