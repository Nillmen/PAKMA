"""
Ánh xạ từ WidgetControlFrame.java và WidgetControlView.java trong de.uniwuerzburg.physik.pakma.gui.
Cửa sổ Trung tâm điều khiển đối tượng (Object Control Center - nút wccenter.gif).
Quản lý danh sách đối tượng trên Canvas: phân tầng Z-order, ẩn/hiện, khóa/mở khóa và thuộc tính.
"""
from typing import Optional, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QCheckBox, QAbstractItemView, QLabel
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QColor, QFont, QIcon

from gui.widget.widget import Widget
from gui.widget.widget_panel import WidgetPanel
from util.constants import Icons
from util.resource_manager import get_icon


class WidgetControlFrame(QWidget):
    """
    Cửa sổ Trung tâm điều khiển đối tượng (Object Control Center).
    Hiển thị dạng bảng đồng bộ thời gian thực với Canvas hoạt họa.
    """
    FRAME_TITLE = "Object Control Center"

    def __init__(self, panel: WidgetPanel, parent=None):
        super().__init__(parent, Qt.WindowType.Tool)
        self.panel = panel
        self._syncing_selection = False

        self.setWindowTitle(self.FRAME_TITLE)
        self.resize(460, 320)
        self.init_ui()
        self.refresh_table()

        # Kết nối sự kiện thay đổi lựa chọn trên Scene
        if self.panel:
            self.panel.selectionChanged.connect(self._on_scene_selection_changed)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # 1. Bảng danh sách đối tượng
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Object", "Class", "Visible", "Locked", "Z-Order"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, 60)
        self.table.setColumnWidth(3, 60)
        self.table.setColumnWidth(4, 60)

        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self._on_table_selection_changed)
        self.table.itemDoubleClicked.connect(self._on_item_double_clicked)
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

        # 2. Thanh công cụ thao tác nhanh (Toolbar / Buttons)
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(6)

        self.btn_front = QPushButton("▲ Bring Front")
        self.btn_front.setToolTip("Đưa đối tượng lên lớp trên cùng (Bring to Front)")
        self.btn_front.clicked.connect(self._bring_to_front)
        btn_layout.addWidget(self.btn_front)

        self.btn_back = QPushButton("▼ Send Back")
        self.btn_back.setToolTip("Đưa đối tượng xuống lớp dưới cùng (Send to Back)")
        self.btn_back.clicked.connect(self._send_to_back)
        btn_layout.addWidget(self.btn_back)

        self.btn_toggle_vis = QPushButton("👁 Visible")
        self.btn_toggle_vis.setToolTip("Bật / tắt hiển thị đối tượng đang chọn")
        self.btn_toggle_vis.clicked.connect(self._toggle_selected_visibility)
        btn_layout.addWidget(self.btn_toggle_vis)

        self.btn_toggle_lock = QPushButton("🔒 Lock")
        self.btn_toggle_lock.setToolTip("Khóa / mở khóa di chuyển đối tượng đang chọn")
        self.btn_toggle_lock.clicked.connect(self._toggle_selected_lock)
        btn_layout.addWidget(self.btn_toggle_lock)

        self.btn_props = QPushButton("⚙ Props")
        self.btn_props.setToolTip("Mở hộp thoại thuộc tính của đối tượng đang chọn")
        self.btn_props.clicked.connect(self._open_selected_properties)
        btn_layout.addWidget(self.btn_props)

        layout.addLayout(btn_layout)

    def _get_canvas_widgets(self) -> List[Widget]:
        """Lấy danh sách tất cả các Widget đang có trên Canvas."""
        if not self.panel:
            return []
        items = [item for item in self.panel.items() if isinstance(item, Widget)]
        items.sort(key=lambda w: w.name)
        return items

    def refresh_table(self):
        """Làm mới toàn bộ dữ liệu bảng theo trạng thái hiện tại của Canvas."""
        target_w = self._get_selected_widget()
        self._syncing_selection = True
        self.table.setRowCount(0)
        widgets = self._get_canvas_widgets()

        for row, w in enumerate(widgets):
            self.table.insertRow(row)

            # Cột 0: Tên đối tượng (Object)
            item_name = QTableWidgetItem(w.name)
            item_name.setFlags(item_name.flags() & ~Qt.ItemFlag.ItemIsEditable)
            item_name.setData(Qt.ItemDataRole.UserRole, w)
            self.table.setItem(row, 0, item_name)

            # Cột 1: Tên lớp (Class / Loại widget)
            cls_name = w.__class__.__name__
            item_cls = QTableWidgetItem(cls_name)
            item_cls.setFlags(item_cls.flags() & ~Qt.ItemFlag.ItemIsEditable)
            item_cls.setForeground(QColor("#64748B"))
            self.table.setItem(row, 1, item_cls)

            # Cột 2: Checkbox Visible (Ẩn/Hiện)
            cb_vis = QCheckBox()
            cb_vis.setChecked(w.isVisible())
            cb_vis.setStyleSheet("margin-left: 20px;")
            cb_vis.toggled.connect(lambda checked, widget=w: self._on_visibility_toggled(widget, checked))
            self.table.setCellWidget(row, 2, cb_vis)

            # Cột 3: Checkbox Locked (Khóa/Mở khóa)
            is_locked = bool(w.model.get("locked", 0))
            cb_lock = QCheckBox()
            cb_lock.setChecked(is_locked)
            cb_lock.setStyleSheet("margin-left: 20px;")
            cb_lock.toggled.connect(lambda checked, widget=w: self._on_lock_toggled(widget, checked))
            self.table.setCellWidget(row, 3, cb_lock)

            # Cột 4: Giá trị phân tầng Z (Z-Order)
            item_z = QTableWidgetItem(f"{w.zValue():.1f}")
            item_z.setFlags(item_z.flags() & ~Qt.ItemFlag.ItemIsEditable)
            item_z.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 4, item_z)

        # Khôi phục dòng chọn trước đó
        if target_w:
            for row in range(self.table.rowCount()):
                item = self.table.item(row, 0)
                if item and item.data(Qt.ItemDataRole.UserRole) == target_w:
                    self.table.selectRow(row)
                    break

        self._syncing_selection = False
        self._on_scene_selection_changed()

    def _get_selected_widget(self) -> Optional[Widget]:
        """Lấy đối tượng Widget tương ứng với dòng đang chọn trong bảng hoặc đang chọn trên Canvas."""
        row = self.table.currentRow()
        if row >= 0:
            item = self.table.item(row, 0)
            if item:
                return item.data(Qt.ItemDataRole.UserRole)
        if self.panel:
            sel = self.panel.selectedItems()
            if sel and isinstance(sel[0], Widget):
                return sel[0]
        return None

    def _on_table_selection_changed(self):
        """Khi người dùng nhấp chọn một dòng trên bảng -> Đồng bộ chọn trên Canvas."""
        if self._syncing_selection or not self.panel:
            return
        widget = self._get_selected_widget()
        if widget:
            self._syncing_selection = True
            self.panel.clearSelection()
            widget.setSelected(True)
            self._syncing_selection = False

    def _on_scene_selection_changed(self):
        """Khi vùng chọn trên Canvas thay đổi -> Đồng bộ dòng tương ứng trên bảng."""
        if self._syncing_selection or not self.panel:
            return
        selected = self.panel.selectedItems()
        if selected and isinstance(selected[0], Widget):
            target_w = selected[0]
            for row in range(self.table.rowCount()):
                item = self.table.item(row, 0)
                if item and item.data(Qt.ItemDataRole.UserRole) == target_w:
                    self._syncing_selection = True
                    self.table.selectRow(row)
                    self._syncing_selection = False
                    break

    def _on_item_double_clicked(self, item: QTableWidgetItem):
        """Nhấp đúp chuột vào dòng bảng -> Mở hộp thoại thuộc tính PropertyDialog."""
        widget = self._get_selected_widget()
        if widget and hasattr(widget, "open_properties_dialog"):
            widget.open_properties_dialog()

    def _on_visibility_toggled(self, widget: Widget, visible: bool):
        """Bật / tắt hiển thị widget và lưu cờ 'hidden' vào model."""
        widget.setVisible(visible)
        widget.model.put("hidden", 0 if visible else 1)
        if self.panel:
            self.panel.update()

    def _on_lock_toggled(self, widget: Widget, locked: bool):
        """Khóa / mở khóa di chuyển widget và lưu cờ 'locked' vào model."""
        widget.model.put("locked", 1 if locked else 0)
        movable_flag = not locked
        widget.setFlag(widget.GraphicsItemFlag.ItemIsMovable, movable_flag)

    def _bring_to_front(self):
        """Tăng Z-Value đưa đối tượng lên lớp trên cùng."""
        widget = self._get_selected_widget()
        if widget:
            widget.setZValue(widget.zValue() + 1.0)
            self.refresh_table()

    def _send_to_back(self):
        """Giảm Z-Value đưa đối tượng xuống lớp dưới cùng."""
        widget = self._get_selected_widget()
        if widget:
            widget.setZValue(widget.zValue() - 1.0)
            self.refresh_table()

    def _toggle_selected_visibility(self):
        widget = self._get_selected_widget()
        if widget:
            new_vis = not widget.isVisible()
            self._on_visibility_toggled(widget, new_vis)
            self.refresh_table()

    def _toggle_selected_lock(self):
        widget = self._get_selected_widget()
        if widget:
            curr_locked = bool(widget.model.get("locked", 0))
            self._on_lock_toggled(widget, not curr_locked)
            self.refresh_table()

    def _open_selected_properties(self):
        widget = self._get_selected_widget()
        if widget and hasattr(widget, "open_properties_dialog"):
            widget.open_properties_dialog()
