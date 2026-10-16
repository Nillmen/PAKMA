"""
Ánh xạ tu InspectorFrame.java (cua so inspector doi tuong).

Liệt kê toàn bộ widget tren canvas (panel/scene): ten, lop, vi tri. Chon một
dong se chon doi tuong tuong ung tren canvas (va nguoc lai khi Refresh). Day la
ban nhe, khong can model phuc tap nhu Java.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
    QPushButton, QLabel, QDialogButtonBox, QApplication,
)
from PyQt6.QtCore import Qt

from util.i18n import tr
from util.resource_manager import load_stylesheet
from util.constants import FILE_DIALOG_QSS, ACTION_INSPECTOR


class InspectorDialog(QDialog):
    """Cua so inspector doi tuong tren canvas (anh xa InspectorFrame.java)."""

    def __init__(self, panel=None, parent=None):
        super().__init__(parent)
        self.panel = panel
        self._syncing = False

        self.setWindowTitle(tr("action.inspector", ACTION_INSPECTOR))
        self.setModal(False)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        app = QApplication.instance()
        if app and not app.styleSheet():
            css = load_stylesheet(FILE_DIALOG_QSS)
            if css:
                self.setStyleSheet(css)

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        self.lbl_info = QLabel("", self)
        root.addWidget(self.lbl_info)

        self.tree = QTreeWidget(self)
        self.tree.setColumnCount(3)
        self.tree.setHeaderLabels([
            tr("inspector.col_name", "Name"),
            tr("inspector.col_class", "Class"),
            tr("inspector.col_pos", "Position"),
        ])
        self.tree.itemSelectionChanged.connect(self._on_selection_changed)
        root.addWidget(self.tree, 1)

        btn_row = QHBoxLayout()
        self.btn_refresh = QPushButton(tr("inspector.refresh", "Refresh"), self)
        self.btn_refresh.clicked.connect(self.refresh)
        btn_row.addWidget(self.btn_refresh)
        btn_row.addStretch()
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        buttons.accepted.connect(self.close)
        btn_row.addWidget(buttons)
        root.addLayout(btn_row)

        self.resize(420, 360)
        self.refresh()

    def set_panel(self, panel) -> None:
        self.panel = panel
        self.refresh()

    def refresh(self) -> None:
        """Nap lai danh sach widget tren panel hien tai."""
        self._syncing = True
        self.tree.clear()
        count = 0
        panel = self.panel
        if panel is not None:
            try:
                items = list(panel.items())
            except RuntimeError:
                items = []
            for it in items:
                if not _is_widget(it):
                    continue
                count += 1
                name = str(getattr(it, "name", "") or "")
                cls = it.__class__.__name__
                try:
                    pos = f"{int(it.x())},{int(it.y())}"
                except Exception:
                    pos = ""
                node = QTreeWidgetItem([name, cls, pos])
                node.setData(0, Qt.ItemDataRole.UserRole, id(it))
                # Gian lien he item de chon lai tren canvas.
                node._item_ref = it
                self.tree.addTopLevelItem(node)
        self.lbl_info.setText(tr("inspector.count", "Objects") + f": {count}")
        self._syncing = False

    def _on_selection_changed(self):
        if self._syncing:
            return
        nodes = self.tree.selectedItems()
        if not nodes or self.panel is None:
            return
        target = getattr(nodes[0], "_item_ref", None)
        if target is None:
            return
        try:
            self.panel.clearSelection()
            target.setSelected(True)
            # Cu tam nhin cua view len doi tuong (neu co view).
            if self.panel.views():
                view = self.panel.views()[0]
                view.centerOn(target)
        except Exception:
            pass


def _is_widget(item) -> bool:
    """Item la Widget cua canvas (co .name va .setSelected), khong phai handle/phu."""
    return hasattr(item, "name") and hasattr(item, "setSelected") and hasattr(item, "x")
