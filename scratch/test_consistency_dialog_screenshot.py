import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPixmap

pakma_root = "d:/tam/stu/reverse/PAKMA/PyPAKMA_2"
if pakma_root not in sys.path:
    sys.path.insert(0, pakma_root)

from gui.dlg import PMConsistencyDialog

app = QApplication.instance()
if app is None:
    app = QApplication(sys.argv)

dlg = PMConsistencyDialog(iCS=2, iTI=1, iSE=0, iTL=3)
dlg.show()
app.processEvents()

# Chụp ảnh dialog
pix = dlg.grab()
out_path = "C:/Users/nguye/.gemini/antigravity-ide/brain/f83368f3-55e9-476b-88dd-72a03befa0fa/pm_consistency_dialog_screenshot.png"
pix.save(out_path)
print("Saved screenshot to:", out_path)
dlg.close()
