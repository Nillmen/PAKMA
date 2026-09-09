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

__all__ = [
    "BasePropertyDialog",
    "PMConstantDialog", "PMFunctionDialog", "PMCumulateDialog",
    "PMVariationDialog", "PMMeasureDialog", "PMAdoptDialog",
    "PMSteerDialog", "PMTriggerDialog", "PMConsistencyDialog"
]
