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
from PyQt6 import sip

from gui.widget.widget import Widget
from gui.widget.widget_panel import WidgetPanel
from util.constants import (
    Icons,
    WCC_FRAME_TITLE, WCC_DEFAULT_WIDTH, WCC_DEFAULT_HEIGHT,
    WCC_COLUMNS, WCC_COL_WIDTH_VIS, WCC_COL_WIDTH_LOCK, WCC_COL_WIDTH_Z,
    WCC_COLOR_CLASS_TEXT,
    WCC_BTN_BRING_FRONT, WCC_BTN_SEND_BACK, WCC_BTN_TOGGLE_VIS, WCC_BTN_TOGGLE_LOCK,
    WCC_BTN_PROPS,
    WCC_TIP_BRING_FRONT, WCC_TIP_SEND_BACK, WCC_TIP_TOGGLE_VIS, WCC_TIP_TOGGLE_LOCK,
    WCC_TIP_PROPS
)
from util.resource_manager import get_icon
from util.i18n import tr, I18nManager


class WidgetControlFrame(QWidget):
    """
    Cửa sổ Trung tâm điều khiển đối tượng (Object Control Center).
    Hiển thị dạng bảng đồng bộ thời gian thực với Canvas hoạt họa.
    """
    FRAME_TITLE = WCC_FRAME_TITLE

    def __init__(self, panel: WidgetPanel, parent=None):
        super().__init__(parent)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_EXPANDABLE
        configure_dialog_window(self, mode=WINDOW_MODE_EXPANDABLE, modal=False)
        self.panel = panel
        self._syncing_selection = False

        self.setWindowTitle(self.FRAME_TITLE)
        self.resize(WCC_DEFAULT_WIDTH, WCC_DEFAULT_HEIGHT)
        self.init_ui()
        self.refresh_table()
        # Dang ky hot-switch: nhan cua so / tieu de cot / nut / tooltip doi theo ngon ngu.
        I18nManager.get_instance().register_retranslate_target(self)

        # Kết nối sự kiện thay đổi lựa chọn trên Scene
        if self.panel:
            # Scene là QGraphicsScene C++-khong-parent bi destroy khi dong window/tab;
            # selectionChanged luc teardown co the bay vao slot khi object da chet
            # -> tranh RuntimeError bang cach unset self.panel ngay khi scene chet.
            self.panel.destroyed.connect(self._on_panel_destroyed)
            self.panel.selectionChanged.connect(self._on_scene_selection_changed)
            if hasattr(self.panel, "widget_removed"):
                self.panel.widget_removed.connect(lambda _: self.refresh_table())
            if hasattr(self.panel, "widget_added"):
                self.panel.widget_added.connect(lambda _: self.refresh_table())
            if hasattr(self.panel, "widget_created"):
                self.panel.widget_created.connect(lambda _: self.refresh_table())

    def _on_panel_destroyed(self, _qobj=None):
        """WidgetPanel (C++) da bi destroy -> vo hieu hoa moi slot lien quan canvas."""
        self.panel = None

    def _ui_alive(self) -> bool:
        """Kiem tra ca frame (table) lan scene van con song phia C++ (teardown an toan)."""
        if self.panel is not None and sip.isdeleted(self.panel):
            return False
        table = getattr(self, "table", None)
        if table is None or sip.isdeleted(table):
            return False
        return True

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # 1. Bảng danh sách đối tượng
        self.table = QTableWidget(0, len(WCC_COLUMNS))
        self.table.setObjectName("controlTable")
        self.table.setHorizontalHeaderLabels(WCC_COLUMNS)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, WCC_COL_WIDTH_VIS)
        self.table.setColumnWidth(3, WCC_COL_WIDTH_LOCK)
        self.table.setColumnWidth(4, WCC_COL_WIDTH_Z)

        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self._on_table_selection_changed)
        self.table.itemDoubleClicked.connect(self._on_item_double_clicked)
        layout.addWidget(self.table)

        # 2. Thanh công cụ thao tác nhanh (Toolbar / Buttons)
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(6)

        self.btn_front = QPushButton(WCC_BTN_BRING_FRONT)
        self.btn_front.setToolTip(WCC_TIP_BRING_FRONT)
        self.btn_front.clicked.connect(self._bring_to_front)
        btn_layout.addWidget(self.btn_front)

        self.btn_back = QPushButton(WCC_BTN_SEND_BACK)
        self.btn_back.setToolTip(WCC_TIP_SEND_BACK)
        self.btn_back.clicked.connect(self._send_to_back)
        btn_layout.addWidget(self.btn_back)

        self.btn_toggle_vis = QPushButton(WCC_BTN_TOGGLE_VIS)
        self.btn_toggle_vis.setToolTip(WCC_TIP_TOGGLE_VIS)
        self.btn_toggle_vis.clicked.connect(self._toggle_selected_visibility)
        btn_layout.addWidget(self.btn_toggle_vis)

        self.btn_toggle_lock = QPushButton(WCC_BTN_TOGGLE_LOCK)
        self.btn_toggle_lock.setToolTip(WCC_TIP_TOGGLE_LOCK)
        self.btn_toggle_lock.setIcon(get_icon(Icons.LOCKED))
        self.btn_toggle_lock.clicked.connect(self._toggle_selected_lock)
        btn_layout.addWidget(self.btn_toggle_lock)

        self.btn_props = QPushButton(WCC_BTN_PROPS)
        self.btn_props.setToolTip(WCC_TIP_PROPS)
        self.btn_props.setIcon(get_icon(Icons.PRJ_OPTIONS))
        self.btn_props.clicked.connect(self._open_selected_properties)
        btn_layout.addWidget(self.btn_props)

        from gui.dlg.help_viewer import make_help_button
        self.btn_help = make_help_button(self, topic_id="dialog_wcc_groups")
        btn_layout.addWidget(self.btn_help)

        layout.addLayout(btn_layout)

    def retranslate_ui(self):
        """Dich lai nhan de / tieu de cot / nut / tooltip cua WidgetControlFrame theo ngon ngu hien hanh."""
        self.setWindowTitle(tr('ui.wcc_title', self.FRAME_TITLE))
        self.table.setHorizontalHeaderLabels([
            tr('ui.wcc_col_object', WCC_COLUMNS[0]),
            tr('ui.wcc_col_class', WCC_COLUMNS[1]),
            tr('ui.wcc_col_visible', WCC_COLUMNS[2]),
            tr('ui.wcc_col_locked', WCC_COLUMNS[3]),
            tr('ui.wcc_col_zorder', WCC_COLUMNS[4]),
        ])
        self.btn_front.setText(tr('ui.wcc_btn_front', WCC_BTN_BRING_FRONT))
        self.btn_front.setToolTip(tr('ui.wcc_tip_front', WCC_TIP_BRING_FRONT))
        self.btn_back.setText(tr('ui.wcc_btn_back', WCC_BTN_SEND_BACK))
        self.btn_back.setToolTip(tr('ui.wcc_tip_back', WCC_TIP_SEND_BACK))
        self.btn_toggle_vis.setText(tr('ui.wcc_btn_vis', WCC_BTN_TOGGLE_VIS))
        self.btn_toggle_vis.setToolTip(tr('ui.wcc_tip_vis', WCC_TIP_TOGGLE_VIS))
        self.btn_toggle_lock.setText(tr('ui.wcc_btn_lock', WCC_BTN_TOGGLE_LOCK))
        self.btn_toggle_lock.setToolTip(tr('ui.wcc_tip_lock', WCC_TIP_TOGGLE_LOCK))
        self.btn_props.setText(tr('ui.wcc_btn_props', WCC_BTN_PROPS))
        self.btn_props.setToolTip(tr('ui.wcc_tip_props', WCC_TIP_PROPS))

    def _get_canvas_widgets(self) -> List[Widget]:
        """Lấy danh sách tất cả các Widget đang có trên Canvas."""
        if not self.panel or sip.isdeleted(self.panel):
            return []
        try:
            items = [item for item in self.panel.items() if isinstance(item, Widget)]
        except RuntimeError:
            self.panel = None
            return []
        items.sort(key=lambda w: w.name)
        return items

    def refresh_table(self):
        """Làm mới toàn bộ dữ liệu bảng theo trạng thái hiện tại của Canvas."""
        if not self._ui_alive():
            return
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
            item_cls.setForeground(QColor(WCC_COLOR_CLASS_TEXT))
            self.table.setItem(row, 1, item_cls)

            # Cột 2: Checkbox Visible (Ẩn/Hiện)
            cb_vis = QCheckBox()
            cb_vis.setObjectName("tableCheckbox")
            cb_vis.setChecked(w.isVisible())
            cb_vis.toggled.connect(lambda checked, widget=w: self._on_visibility_toggled(widget, checked))
            self.table.setCellWidget(row, 2, cb_vis)

            # Cột 3: Checkbox Locked (Khóa/Mở khóa)
            is_locked = bool(w.model.get("locked", 0))
            cb_lock = QCheckBox()
            cb_lock.setObjectName("tableCheckbox")
            cb_lock.setChecked(is_locked)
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
        try:
            row = self.table.currentRow()
            if row >= 0:
                item = self.table.item(row, 0)
                if item:
                    return item.data(Qt.ItemDataRole.UserRole)
            if self.panel:
                sel = self.panel.selectedItems()
                if sel and isinstance(sel[0], Widget):
                    return sel[0]
        except RuntimeError:
            # C++ object (table/scene) vua bi destroy giua chung dong lenh
            return None
        return None

    def _on_table_selection_changed(self):
        """Khi người dùng nhấp chọn một dòng trên bảng -> Đồng bộ chọn trên Canvas."""
        if self._syncing_selection or not self.panel or not self._ui_alive():
            return
        widget = self._get_selected_widget()
        if widget:
            self._syncing_selection = True
            try:
                self.panel.clearSelection()
                widget.setSelected(True)
            except RuntimeError:
                pass
            finally:
                self._syncing_selection = False

    def _on_scene_selection_changed(self):
        """Khi vùng chọn trên Canvas thay đổi -> Đồng bộ dòng tương ứng trên bảng.
        Slot nay co the bi scene kich hoat ngay trong luc no dang bi destroy
        (dong window/tab) -> phai check _ui_alive va chet im RuntimeError."""
        if self._syncing_selection or not self.panel or not self._ui_alive():
            return
        try:
            selected = self.panel.selectedItems()
        except RuntimeError:
            self.panel = None
            return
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
