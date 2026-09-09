"""
Ánh xạ từ các lớp PM*Dialog.java trong de.uniwuerzburg.physik.pakma.gui.dlg:
  - PMConstantDialog.java
  - PMFunctionDialog.java
  - PMCumulateDialog.java
  - PMVariationDialog.java
  - PMMeasureDialog.java
  - PMAdoptDialog.java
  - PMSteerDialog.java
  - PMTriggerDialog.java
Module Facade tập hợp và tái xuất toàn bộ 8 lớp hộp thoại thuộc tính chuyên biệt.
"""
from gui.dlg.pm_constant_dialog import PMConstantDialog
from gui.dlg.pm_function_dialog import PMFunctionDialog
from gui.dlg.pm_cumulate_dialog import PMCumulateDialog
from gui.dlg.pm_variation_dialog import PMVariationDialog
from gui.dlg.pm_measure_dialog import PMMeasureDialog
from gui.dlg.pm_adopt_dialog import PMAdoptDialog
from gui.dlg.pm_steer_dialog import PMSteerDialog
from gui.dlg.pm_trigger_dialog import PMTriggerDialog
from gui.dlg.pm_consistency_dialog import PMConsistencyDialog

__all__ = [
    "PMConstantDialog",
    "PMFunctionDialog",
    "PMCumulateDialog",
    "PMVariationDialog",
    "PMMeasureDialog",
    "PMAdoptDialog",
    "PMSteerDialog",
    "PMTriggerDialog",
    "PMConsistencyDialog",
]
