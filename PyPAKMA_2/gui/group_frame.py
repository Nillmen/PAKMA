"""
Ánh xạ từ GroupFrame.java và GroupView.java trong de.uniwuerzburg.physik.pakma.gui.
Cửa sổ Quản lý nhóm đối tượng (Group List - nút groups.gif).
Cho phép gom nhóm đối tượng (Group), giải tán nhóm (Ungroup), ẩn/hiện và khóa đồng loạt các đối tượng trong nhóm.
"""
from typing import Optional, Dict, List, Set
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QCheckBox, QAbstractItemView, QInputDialog, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from gui.widget.widget import Widget
from gui.widget.widget_panel import WidgetPanel


class GroupFrame(QWidget):
    """
    Cửa sổ Quản lý nhóm đối tượng (Group List).
    Quản lý danh sách các nhóm thành phần trên Canvas.
    """
    FRAME_TITLE = "Group List"

    def __init__(self, panel: WidgetPanel, parent=None):
        super().__init__(parent, Qt.WindowType.Tool)
        self.panel = panel
        self._groups: Dict[str, Set[str]] = {}  # {group_name: {widget_names...}}
        self._group_counter = 1

        self.setWindowTitle(self.FRAME_TITLE)
        self.resize(420, 280)
        self.init_ui()
        self._load_existing_groups_from_scene()
        self.refresh_table()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # 1. Bảng danh sách các nhóm
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Group Name", "Items", "Visible", "Locked"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, 60)
        self.table.setColumnWidth(3, 60)

        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self._on_table_selection_changed)
        self.table.setStyleSheet(
            "QTableWidget {"
            "  background-color: #FFFFFF;"
            "  gridline-color: #E2E8F0;"
            "  font-family: 'Segoe UI';"
            "  font-size: 11px;"
            "}"
            "QHeaderView::section {"
            "  background-color: #F8FAFC;"
            "  color: #334155;"
            "  font-weight: bold;"
            "  border: 1px solid #E2E8F0;"
            "  padding: 3px;"
            "}"
        )
        layout.addWidget(self.table)

        # 2. Thanh nút chức năng
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(6)

        self.btn_add = QPushButton("+ Add Group")
        self.btn_add.setToolTip("Tạo nhóm mới từ các đối tượng đang được chọn trên Canvas")
        self.btn_add.clicked.connect(self._create_group_from_selection)
        btn_layout.addWidget(self.btn_add)

        self.btn_remove = QPushButton("- Ungroup")
        self.btn_remove.setToolTip("Xóa nhóm đang chọn (không xóa đối tượng)")
        self.btn_remove.clicked.connect(self._remove_selected_group)
        btn_layout.addWidget(self.btn_remove)

        self.btn_select_all = QPushButton("Select Members")
        self.btn_select_all.setToolTip("Chọn đồng loạt tất cả đối tượng trong nhóm này trên Canvas")
        self.btn_select_all.clicked.connect(self._select_group_members)
        btn_layout.addWidget(self.btn_select_all)

        layout.addLayout(btn_layout)

    def _load_existing_groups_from_scene(self):
        """Quét và gom nhóm các widget có thuộc tính 'group' trong model."""
        if not self.panel:
            return
        for item in self.panel.items():
            if isinstance(item, Widget):
                g_name = item.model.get("group")
                if g_name and str(g_name).strip():
                    g_name = str(g_name).strip()
                    if g_name not in self._groups:
                        self._groups[g_name] = set()
                    self._groups[g_name].add(item.name)

    def refresh_table(self):
        """Làm mới danh sách các nhóm trong bảng."""
        self.table.setRowCount(0)
        for row, (g_name, members) in enumerate(sorted(self._groups.items())):
            self.table.insertRow(row)

            # Cột 0: Tên nhóm
            item_name = QTableWidgetItem(g_name)
            item_name.setFlags(item_name.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, 0, item_name)

            # Cột 1: Số lượng đối tượng thành viên
            item_count = QTableWidgetItem(str(len(members)))
            item_count.setFlags(item_count.flags() & ~Qt.ItemFlag.ItemIsEditable)
            item_count.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 1, item_count)

            # Cột 2: Checkbox Visible
            cb_vis = QCheckBox()
            all_vis = self._is_group_all_visible(members)
            cb_vis.setChecked(all_vis)
            cb_vis.setStyleSheet("margin-left: 20px;")
            cb_vis.toggled.connect(lambda checked, gn=g_name: self._toggle_group_visibility(gn, checked))
            self.table.setCellWidget(row, 2, cb_vis)

            # Cột 3: Checkbox Locked
            cb_lock = QCheckBox()
            all_locked = self._is_group_all_locked(members)
            cb_lock.setChecked(all_locked)
            cb_lock.setStyleSheet("margin-left: 20px;")
            cb_lock.toggled.connect(lambda checked, gn=g_name: self._toggle_group_lock(gn, checked))
            self.table.setCellWidget(row, 3, cb_lock)

    def _get_widgets_by_names(self, names: Set[str]) -> List[Widget]:
        """Tìm các đối tượng Widget trên Canvas khớp danh sách tên."""
        if not self.panel:
            return []
        found = []
        for item in self.panel.items():
            if isinstance(item, Widget) and item.name in names:
                found.append(item)
        return found

    def _is_group_all_visible(self, members: Set[str]) -> bool:
        widgets = self._get_widgets_by_names(members)
        if not widgets:
            return True
        return all(w.isVisible() for w in widgets)

    def _is_group_all_locked(self, members: Set[str]) -> bool:
        widgets = self._get_widgets_by_names(members)
        if not widgets:
            return False
        return all(bool(w.model.get("locked", 0)) for w in widgets)

    def _get_selected_group_name(self) -> Optional[str]:
        row = self.table.currentRow()
        if row >= 0:
            item = self.table.item(row, 0)
            if item:
                return item.text()
        return None

    def _on_table_selection_changed(self):
        """Khi chọn dòng một nhóm -> Tự động chọn các thành viên trên Canvas."""
        self._select_group_members()

    def _select_group_members(self):
        g_name = self._get_selected_group_name()
        if g_name and g_name in self._groups and self.panel:
            members = self._groups[g_name]
            self.panel.clearSelection()
            for item in self.panel.items():
                if isinstance(item, Widget) and item.name in members:
                    item.setSelected(True)

    def _create_group_from_selection(self):
        """Tạo nhóm mới từ các đối tượng đang được chọn trên Canvas."""
        if not self.panel:
            return
        selected_widgets = [item for item in self.panel.selectedItems() if isinstance(item, Widget)]
        if not selected_widgets:
            QMessageBox.information(self, "Group Info", "Vui lòng chọn ít nhất 1 đối tượng trên Canvas để tạo nhóm.")
            return

        default_name = f"Group_{self._group_counter}"
        name, ok = QInputDialog.getText(self, "New Group", "Nhập tên nhóm mới:", text=default_name)
        if ok and name.strip():
            name = name.strip()
            self._groups[name] = set()
            for w in selected_widgets:
                self._groups[name].add(w.name)
                w.model.put("group", name)
            self._group_counter += 1
            self.refresh_table()

    def _remove_selected_group(self):
        """Giải tán nhóm đang chọn."""
        g_name = self._get_selected_group_name()
        if g_name and g_name in self._groups:
            for w in self._get_widgets_by_names(self._groups[g_name]):
                w.model.remove("group")
            del self._groups[g_name]
            self.refresh_table()

    def _toggle_group_visibility(self, group_name: str, visible: bool):
        """Bật / tắt hiển thị toàn bộ các đối tượng trong nhóm."""
        if group_name in self._groups and self.panel:
            for w in self._get_widgets_by_names(self._groups[group_name]):
                w.setVisible(visible)
                w.model.put("hidden", 0 if visible else 1)
            self.panel.update()

    def _toggle_group_lock(self, group_name: str, locked: bool):
        """Khóa / mở khóa di chuyển toàn bộ đối tượng trong nhóm."""
        if group_name in self._groups:
            for w in self._get_widgets_by_names(self._groups[group_name]):
                w.model.put("locked", 1 if locked else 0)
                w.setFlag(w.GraphicsItemFlag.ItemIsMovable, not locked)
