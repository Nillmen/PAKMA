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
from PyQt6 import sip

from gui.widget.widget import Widget
from gui.widget.widget_panel import WidgetPanel
from util.constants import (
    GROUP_FRAME_TITLE, GROUP_DEFAULT_WIDTH, GROUP_DEFAULT_HEIGHT,
    GROUP_COLUMNS, GROUP_COL_WIDTH_VIS, GROUP_COL_WIDTH_LOCK,
    GROUP_DEFAULT_PREFIX,
    GROUP_BTN_ADD, GROUP_BTN_REMOVE, GROUP_BTN_SELECT_MEMBERS,
    GROUP_TIP_ADD, GROUP_TIP_REMOVE, GROUP_TIP_SELECT_MEMBERS
)
from util.i18n import tr, I18nManager


class GroupFrame(QWidget):
    """
    Cửa sổ Quản lý nhóm đối tượng (Group List).
    Quản lý danh sách các nhóm thành phần trên Canvas.
    """
    FRAME_TITLE = GROUP_FRAME_TITLE

    def __init__(self, panel: WidgetPanel, parent=None):
        super().__init__(parent)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_EXPANDABLE
        configure_dialog_window(self, mode=WINDOW_MODE_EXPANDABLE, modal=False)
        self.panel = panel
        self._groups: Dict[str, Set[str]] = {}  # {group_name: {widget_names...}}
        self._group_counter = 1

        self.setWindowTitle(self.FRAME_TITLE)
        self.resize(GROUP_DEFAULT_WIDTH, GROUP_DEFAULT_HEIGHT)
        self.init_ui()
        self.refresh_table()
        # Dang ky hot-switch: nhan cua so / tieu de cot / nut / tooltip doi theo ngon ngu.
        I18nManager.get_instance().register_retranslate_target(self)

        # Lắng nghe các sự kiện thay đổi đối tượng trên Canvas để cập nhật bảng thời gian thực
        if self.panel:
            # Guard teardown: scene C++ có thể bị destroy khi đóng window/tab
            # trong khi frame còn sống -> unset panel ngay khi scene chết.
            self.panel.destroyed.connect(self._on_panel_destroyed)
            if hasattr(self.panel, "widget_removed"):
                self.panel.widget_removed.connect(self._on_scene_widgets_changed)
            if hasattr(self.panel, "widget_added"):
                self.panel.widget_added.connect(self._on_scene_widgets_changed)
            if hasattr(self.panel, "widget_created"):
                self.panel.widget_created.connect(self._on_scene_widgets_changed)

    def _on_panel_destroyed(self, _qobj=None):
        """WidgetPanel (C++) da bi destroy -> vo hieu hoa moi slot lien quan canvas."""
        self.panel = None

    def _panel_alive(self) -> bool:
        """Kiem tra scene van con song phia C++ (tranh RuntimeError luc teardown)."""
        return self.panel is not None and not sip.isdeleted(self.panel)

    def _on_scene_widgets_changed(self, *args):
        """Tự động làm mới bảng khi có widget được thêm/xóa/phục hồi trên Canvas."""
        table = getattr(self, "table", None)
        if table is None or sip.isdeleted(table):
            return
        self.refresh_table()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # 1. Bảng danh sách các nhóm
        self.table = QTableWidget(0, len(GROUP_COLUMNS))
        self.table.setObjectName("controlTable")
        self.table.setHorizontalHeaderLabels(GROUP_COLUMNS)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, GROUP_COL_WIDTH_VIS)
        self.table.setColumnWidth(3, GROUP_COL_WIDTH_LOCK)

        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self._on_table_selection_changed)
        layout.addWidget(self.table)

        # 2. Thanh nút chức năng
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(6)

        self.btn_add = QPushButton(GROUP_BTN_ADD)
        self.btn_add.setToolTip(GROUP_TIP_ADD)
        self.btn_add.clicked.connect(self._create_group_from_selection)
        btn_layout.addWidget(self.btn_add)

        self.btn_remove = QPushButton(GROUP_BTN_REMOVE)
        self.btn_remove.setToolTip(GROUP_TIP_REMOVE)
        self.btn_remove.clicked.connect(self._remove_selected_group)
        btn_layout.addWidget(self.btn_remove)

        self.btn_select_all = QPushButton(GROUP_BTN_SELECT_MEMBERS)
        self.btn_select_all.setToolTip(GROUP_TIP_SELECT_MEMBERS)
        self.btn_select_all.clicked.connect(self._select_group_members)
        btn_layout.addWidget(self.btn_select_all)

        from gui.dlg.help_viewer import make_help_button
        self.btn_help = make_help_button(self, topic_id="dialog_wcc_groups")
        btn_layout.addWidget(self.btn_help)

        layout.addLayout(btn_layout)

    def retranslate_ui(self):
        """Dich lai nhan de / tieu de cot / nut / tooltip cua GroupFrame theo ngon ngu hien hanh."""
        self.setWindowTitle(tr('ui.grp_title', self.FRAME_TITLE))
        self.table.setHorizontalHeaderLabels([
            tr('ui.grp_col_name', GROUP_COLUMNS[0]),
            tr('ui.grp_col_items', GROUP_COLUMNS[1]),
            tr('ui.grp_col_visible', GROUP_COLUMNS[2]),
            tr('ui.grp_col_locked', GROUP_COLUMNS[3]),
        ])
        self.btn_add.setText(tr('ui.grp_btn_add', GROUP_BTN_ADD))
        self.btn_add.setToolTip(tr('ui.grp_tip_add', GROUP_TIP_ADD))
        self.btn_remove.setText(tr('ui.grp_btn_remove', GROUP_BTN_REMOVE))
        self.btn_remove.setToolTip(tr('ui.grp_tip_remove', GROUP_TIP_REMOVE))
        self.btn_select_all.setText(tr('ui.grp_btn_select', GROUP_BTN_SELECT_MEMBERS))
        self.btn_select_all.setToolTip(tr('ui.grp_tip_select', GROUP_TIP_SELECT_MEMBERS))

    def _sync_groups_with_scene(self):
        """Quét và đồng bộ danh sách nhóm từ các Widget thực tế đang tồn tại trên Canvas."""
        if not self._panel_alive():
            return
        try:
            active_widgets = {item.name: item for item in self.panel.items() if isinstance(item, Widget)}
        except RuntimeError:
            self.panel = None
            return
        scene_groups: Dict[str, Set[str]] = {}
        for w_name, w in active_widgets.items():
            g_name = w.model.get("group")
            if g_name and str(g_name).strip():
                g_name = str(g_name).strip()
                if g_name not in scene_groups:
                    scene_groups[g_name] = set()
                scene_groups[g_name].add(w_name)

        self._groups = scene_groups

    def refresh_table(self):
        """Làm mới danh sách các nhóm trong bảng sau khi đồng bộ với Scene."""
        self._sync_groups_with_scene()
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
            cb_vis.setObjectName("tableCheckbox")
            all_vis = self._is_group_all_visible(members)
            cb_vis.setChecked(all_vis)
            cb_vis.toggled.connect(lambda checked, gn=g_name: self._toggle_group_visibility(gn, checked))
            self.table.setCellWidget(row, 2, cb_vis)

            # Cột 3: Checkbox Locked
            cb_lock = QCheckBox()
            cb_lock.setObjectName("tableCheckbox")
            all_locked = self._is_group_all_locked(members)
            cb_lock.setChecked(all_locked)
            cb_lock.toggled.connect(lambda checked, gn=g_name: self._toggle_group_lock(gn, checked))
            self.table.setCellWidget(row, 3, cb_lock)

    def _get_widgets_by_names(self, names: Set[str]) -> List[Widget]:
        """Tìm các đối tượng Widget trên Canvas khớp danh sách tên."""
        if not self._panel_alive():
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
        if g_name and g_name in self._groups and self._panel_alive():
            members = self._groups[g_name]
            try:
                self.panel.clearSelection()
                for item in self.panel.items():
                    if isinstance(item, Widget) and item.name in members:
                        item.setSelected(True)
            except RuntimeError:
                self.panel = None

    def _mark_doc_dirty(self):
        if self._panel_alive():
            doc = getattr(self.panel, "document", None)
            if doc is not None and hasattr(doc, "mark_dirty"):
                doc.mark_dirty()

    def _create_group_from_selection(self):
        """Tạo nhóm mới từ các đối tượng đang được chọn trên Canvas."""
        if not self._panel_alive():
            return
        try:
            selected_widgets = [item for item in self.panel.selectedItems() if isinstance(item, Widget)]
        except RuntimeError:
            self.panel = None
            return
        if not selected_widgets:
            QMessageBox.information(self, tr('dialog.grp_info_title', "Group Info"),
                                    tr('dialog.grp_info_body', "Please select at least 1 object on the Canvas to create a group."))
            return
        
        default_name = f"{GROUP_DEFAULT_PREFIX}{self._group_counter}"
        name, ok = QInputDialog.getText(self, tr('dialog.grp_new_title', "New Group"),
                                        tr('dialog.grp_new_label', "Enter new group name:"), text=default_name)
        if ok and name.strip():
            name = name.strip()
            self._groups[name] = set()
            for w in selected_widgets:
                self._groups[name].add(w.name)
                w.model.put("group", name)
            self._group_counter += 1
            self._mark_doc_dirty()
            self.refresh_table()

    def _remove_selected_group(self):
        """Giải tán nhóm đang chọn."""
        g_name = self._get_selected_group_name()
        if g_name and g_name in self._groups:
            for w in self._get_widgets_by_names(self._groups[g_name]):
                w.model.remove("group")
            del self._groups[g_name]
            self._mark_doc_dirty()
            self.refresh_table()

    def _toggle_group_visibility(self, group_name: str, visible: bool):
        """Bật / tắt hiển thị toàn bộ các đối tượng trong nhóm."""
        if group_name in self._groups and self.panel:
            for w in self._get_widgets_by_names(self._groups[group_name]):
                w.setVisible(visible)
                w.model.put("hidden", 0 if visible else 1)
            self._mark_doc_dirty()
            self.panel.update()

    def _toggle_group_lock(self, group_name: str, locked: bool):
        """Khóa / mở khóa di chuyển toàn bộ đối tượng trong nhóm."""
        if group_name in self._groups:
            for w in self._get_widgets_by_names(self._groups[group_name]):
                w.model.put("locked", 1 if locked else 0)
                w.setFlag(w.GraphicsItemFlag.ItemIsMovable, not locked)
            self._mark_doc_dirty()
