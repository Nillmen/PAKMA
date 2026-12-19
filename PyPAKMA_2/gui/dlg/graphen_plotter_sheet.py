"""
Ánh xạ từ GraphenPlotterSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab thuộc tính "Graph" trong PropertyDialog cho GraphWidget và Plotter3DWidget.
Quản lý danh sách Thang đo (Scales) và Đường cong (Curves) kèm các nút New/Edit/Delete.
"""
from typing import List
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QGroupBox,
    QListWidget, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.dlg.skalen_properties import SkalenProperties
from gui.dlg.graphen_properties import GraphenProperties
from gui.widget.graphwidget.graph_scale import GraphScale
from gui.widget.graphwidget.graph_curve import GraphCurve
from util.constants import (
    TAB_GRAPH_TITLE, LBL_SCALE_BOX, LBL_GRAPH_BOX,
    ATTR_NUM_SCALES, ATTR_NUM_CURVES, ATTR_SCALE_PREFIX, ATTR_CURVE_PREFIX,
    ATTR_SCALE_XMIN, ATTR_SCALE_XMAX, ATTR_SCALE_YMIN, ATTR_SCALE_YMAX,
    ATTR_SCALE_AUTOSCALING,
    BTN_NEW_ELLIPSIS, BTN_EDIT_ELLIPSIS, BTN_DELETE, MSG_CANNOT_DELETE_SCALE
)
from util.i18n import tr


class GraphenPlotterSheet(PropertyDialogSheet):
    """
    Tab cấu hình Thang đo và Đường cong đồ thị (Ánh xạ 1:1 từ GraphenPlotterSheet.java).
    """

    def __init__(self, owner, title: str = TAB_GRAPH_TITLE):
        super().__init__(owner, title)
        self.scales: List[GraphScale] = []
        self.curves: List[GraphCurve] = []

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(12)

        # 1. Panel bên trái: Quản lý Thang đo (Scales)
        grp_scale = QGroupBox(tr('dialog.grp_scale', LBL_SCALE_BOX), self)
        layout_scale = QVBoxLayout(grp_scale)

        self.list_scale = QListWidget(self)
        self.list_scale.currentRowChanged.connect(self._on_scale_selected)
        self.list_scale.itemDoubleClicked.connect(self._on_edit_scale)
        layout_scale.addWidget(self.list_scale)

        btn_scale_layout = QHBoxLayout()
        self.btn_new_scale = QPushButton(tr('dialog.btn_new_ellipsis', BTN_NEW_ELLIPSIS), self)
        self.btn_new_scale.clicked.connect(self._on_new_scale)
        self.btn_edit_scale = QPushButton(tr('dialog.btn_edit_ellipsis', BTN_EDIT_ELLIPSIS), self)
        self.btn_edit_scale.setEnabled(False)
        self.btn_edit_scale.clicked.connect(self._on_edit_scale)
        self.btn_del_scale = QPushButton(tr('action.delete', BTN_DELETE), self)
        self.btn_del_scale.setEnabled(False)
        self.btn_del_scale.clicked.connect(self._on_del_scale)

        btn_scale_layout.addWidget(self.btn_new_scale)
        btn_scale_layout.addWidget(self.btn_edit_scale)
        btn_scale_layout.addWidget(self.btn_del_scale)
        layout_scale.addLayout(btn_scale_layout)

        layout.addWidget(grp_scale)

        # 2. Panel bên phải: Quản lý Đường cong (Curves)
        grp_graph = QGroupBox(tr('dialog.grp_graph', LBL_GRAPH_BOX), self)
        layout_graph = QVBoxLayout(grp_graph)

        self.list_graph = QListWidget(self)
        self.list_graph.currentRowChanged.connect(self._on_curve_selected)
        self.list_graph.itemDoubleClicked.connect(self._on_edit_curve)
        layout_graph.addWidget(self.list_graph)

        btn_graph_layout = QHBoxLayout()
        self.btn_new_curve = QPushButton(tr('dialog.btn_new_ellipsis', BTN_NEW_ELLIPSIS), self)
        self.btn_new_curve.clicked.connect(self._on_new_curve)
        self.btn_edit_curve = QPushButton(tr('dialog.btn_edit_ellipsis', BTN_EDIT_ELLIPSIS), self)
        self.btn_edit_curve.setEnabled(False)
        self.btn_edit_curve.clicked.connect(self._on_edit_curve)
        self.btn_del_curve = QPushButton(tr('action.delete', BTN_DELETE), self)
        self.btn_del_curve.setEnabled(False)
        self.btn_del_curve.clicked.connect(self._on_del_curve)

        btn_graph_layout.addWidget(self.btn_new_curve)
        btn_graph_layout.addWidget(self.btn_edit_curve)
        btn_graph_layout.addWidget(self.btn_del_curve)
        layout_graph.addLayout(btn_graph_layout)

        layout.addWidget(grp_graph)

    def load_properties(self, model):
        """Nạp danh sách scales và curves từ WidgetModel."""
        self.scales.clear()
        self.curves.clear()

        # Nạp Scales
        num_scales = int(model.get(ATTR_NUM_SCALES, 0))
        if num_scales == 0 and (model.contains(f"{ATTR_SCALE_PREFIX}0_aname") or model.contains(f"{ATTR_SCALE_PREFIX}0_xmin")):
            num_scales = 1
            while model.contains(f"{ATTR_SCALE_PREFIX}{num_scales}_aname"):
                num_scales += 1

        for i in range(num_scales):
            scale = GraphScale(f"scale{i+1}")
            scale.load_from_model(model, f"{ATTR_SCALE_PREFIX}{i}")
            self.scales.append(scale)

        if not self.scales:
            self.scales.append(GraphScale("scale1"))

        # Nạp Curves
        num_curves = int(model.get(ATTR_NUM_CURVES, 0))
        if num_curves == 0 and (model.contains(f"{ATTR_CURVE_PREFIX}0_aname") or model.contains(f"{ATTR_CURVE_PREFIX}0_termxfunc")):
            num_curves = 1
            while model.contains(f"{ATTR_CURVE_PREFIX}{num_curves}_aname"):
                num_curves += 1

        for j in range(num_curves):
            curve = GraphCurve(f"curve{j+1}", attached_scale=0)
            curve.load_from_model(model, f"{ATTR_CURVE_PREFIX}{j}")
            self.curves.append(curve)

        if not self.curves:
            self.curves.append(GraphCurve("curve1", attached_scale=0))

        self._refresh_lists()

    def save_properties(self, model):
        """Lưu toàn bộ danh sách scales và curves vào WidgetModel."""
        old_num_scales = int(model.get(ATTR_NUM_SCALES, 0))
        bounds_changed = (old_num_scales != len(self.scales))
        if not bounds_changed:
            for i, scale in enumerate(self.scales):
                pref = f"{ATTR_SCALE_PREFIX}{i}"
                try:
                    old_xmin = float(model.get(f"{pref}_{ATTR_SCALE_XMIN}", scale.x_min))
                    old_xmax = float(model.get(f"{pref}_{ATTR_SCALE_XMAX}", scale.x_max))
                    old_ymin = float(model.get(f"{pref}_{ATTR_SCALE_YMIN}", scale.y_min))
                    old_ymax = float(model.get(f"{pref}_{ATTR_SCALE_YMAX}", scale.y_max))
                    old_auto_raw = model.get(
                        f"{pref}_{ATTR_SCALE_AUTOSCALING}",
                        model.get(f"{pref}_automarginon", 1 if scale.auto_scale else 0),
                    )
                    old_auto = bool(int(old_auto_raw))
                except (TypeError, ValueError):
                    bounds_changed = True
                    break
                if (abs(old_xmin - scale.x_min) > 1e-12
                        or abs(old_xmax - scale.x_max) > 1e-12
                        or abs(old_ymin - scale.y_min) > 1e-12
                        or abs(old_ymax - scale.y_max) > 1e-12
                        or old_auto != bool(scale.auto_scale)):
                    bounds_changed = True
                    break

        for k in range(len(self.scales), old_num_scales + 5):
            for key in list(model.keys() if hasattr(model, "keys") else []):
                if key.startswith(f"{ATTR_SCALE_PREFIX}{k}_"):
                    model.remove(key)

        old_num_curves = int(model.get(ATTR_NUM_CURVES, 0))
        for k in range(len(self.curves), old_num_curves + 5):
            for key in list(model.keys() if hasattr(model, "keys") else []):
                if key.startswith(f"{ATTR_CURVE_PREFIX}{k}_"):
                    model.remove(key)

        model.put(ATTR_NUM_SCALES, len(self.scales))
        for i, scale in enumerate(self.scales):
            scale.save_to_model(model, f"{ATTR_SCALE_PREFIX}{i}")

        model.put(ATTR_NUM_CURVES, len(self.curves))
        for j, curve in enumerate(self.curves):
            curve.save_to_model(model, f"{ATTR_CURVE_PREFIX}{j}")

        # Đồng bộ trực tiếp vào Widget nếu có (giữ lại điểm đã vẽ nếu là GraphWidget;
        # nếu người dùng vừa đổi min/max/autoscaling thì áp ngay biên mới).
        target_widget = getattr(self.owner, "widget", None) if self.owner else None
        if target_widget and hasattr(target_widget, "sync_from_model"):
            try:
                target_widget.sync_from_model(
                    preserve_runtime_data=True,
                    preserve_auto_bounds=not bounds_changed,
                )
            except TypeError:
                try:
                    target_widget.sync_from_model(preserve_runtime_data=True)
                except TypeError:
                    target_widget.sync_from_model()
            target_widget.update()
            # Nếu số thang đo giảm, gỡ/điều chỉnh coordsysidx vượt biên của các widget gắn vào đồ thị này.
            if len(self.scales) < old_num_scales and hasattr(target_widget, "scene"):
                sc = target_widget.scene()
                g_name = str(getattr(target_widget, "name", "") or "").strip().lower()
                if sc is not None and g_name:
                    from util.constants import ATTR_COORDSYS, ATTR_COORDSYS_IDX
                    for it in sc.items():
                        im = getattr(it, "model", None)
                        if im is None or it is target_widget:
                            continue
                        cs_v = str(im.get(ATTR_COORDSYS) or im.get("coordSys") or "").strip().lower()
                        if cs_v != g_name:
                            continue
                        raw_i = im.get(ATTR_COORDSYS_IDX, None)
                        try:
                            idx_i = int(raw_i) if raw_i is not None else -1
                        except (TypeError, ValueError):
                            idx_i = -1
                        if len(self.scales) == 0:
                            im.remove(ATTR_COORDSYS)
                            im.remove("coordSys")
                            im.remove(ATTR_COORDSYS_IDX)
                        elif idx_i >= len(self.scales):
                            im.remove(ATTR_COORDSYS_IDX)

    apply_properties = save_properties

    def _refresh_lists(self):
        """Cập nhật lại giao diện danh sách hiển thị."""
        # Refresh Scale list
        self.list_scale.clear()
        for s in self.scales:
            self.list_scale.addItem(f"{s.name}  [x: {s.x_min:.1f}..{s.x_max:.1f}, y: {s.y_min:.1f}..{s.y_max:.1f}]")

        # Refresh Curve list
        self.list_graph.clear()
        for c in self.curves:
            scale_name = self.scales[c.attached_scale].name if 0 <= c.attached_scale < len(self.scales) else tr("common.none", "None")
            self.list_graph.addItem(tr(
                "dialog.curve_list_item",
                "{name}  (Scale: {scale}, f: {func})",
                name=c.name, scale=scale_name, func=c.term_y_func or "-",
            ))

        # Tự động chọn dòng đầu tiên nếu có để kích hoạt ngay nút Edit/Delete
        if len(self.scales) > 0:
            cur_s = self.list_scale.currentRow()
            if cur_s < 0 or cur_s >= len(self.scales):
                cur_s = 0
            self.list_scale.setCurrentRow(cur_s)

        if len(self.curves) > 0:
            cur_c = self.list_graph.currentRow()
            if cur_c < 0 or cur_c >= len(self.curves):
                cur_c = 0
            self.list_graph.setCurrentRow(cur_c)

        self.btn_edit_scale.setEnabled(self.list_scale.currentRow() >= 0)
        self.btn_del_scale.setEnabled(self.list_scale.currentRow() >= 0 and len(self.scales) > 1)
        self.btn_edit_curve.setEnabled(self.list_graph.currentRow() >= 0)
        self.btn_del_curve.setEnabled(self.list_graph.currentRow() >= 0 and len(self.curves) > 1)

    def _on_scale_selected(self, row: int):
        self.btn_edit_scale.setEnabled(row >= 0)
        self.btn_del_scale.setEnabled(row >= 0 and len(self.scales) > 1)

    def _on_curve_selected(self, row: int):
        self.btn_edit_curve.setEnabled(row >= 0)
        self.btn_del_curve.setEnabled(row >= 0 and len(self.curves) > 1)

    def _on_new_scale(self):
        new_name = f"scale{len(self.scales) + 1}"
        new_scale = GraphScale(new_name)
        dlg = SkalenProperties(new_scale, parent=self)
        if dlg.exec():
            self.scales.append(new_scale)
            self._refresh_lists()
            self.list_scale.setCurrentRow(len(self.scales) - 1)

    def _on_edit_scale(self):
        row = self.list_scale.currentRow()
        if 0 <= row < len(self.scales):
            dlg = SkalenProperties(self.scales[row], parent=self)
            if dlg.exec():
                self._refresh_lists()
                self.list_scale.setCurrentRow(row)

    def _on_del_scale(self):
        row = self.list_scale.currentRow()
        if 0 <= row < len(self.scales):
            # Kiểm tra xem có đường cong nào đang gắn với thang đo này không
            attached = [c.name for c in self.curves if c.attached_scale == row]
            if attached:
                QMessageBox.warning(
                    self, tr('dialog.cannot_delete_scale_title', MSG_CANNOT_DELETE_SCALE),
                    tr('dialog.cannot_delete_scale_body',
                       "Scale '{name}' is attached to curve(s): {curves}.\nPlease reassign or delete these curves first.",
                       name=self.scales[row].name, curves=', '.join(attached))
                )
                return

            del self.scales[row]
            # Cập nhật lại chỉ mục attached_scale của các curve
            for c in self.curves:
                if c.attached_scale > row:
                    c.attached_scale -= 1

            self._refresh_lists()

    def _resolve_scene_for_curve_dialog(self):
        """Lay QGraphicsScene cua owner widget (de @o autocomplete hoat dong)."""
        owner = getattr(self, "owner", None)
        tgt = getattr(owner, "widget", None) if owner is not None else None
        if tgt is None:
            return None, None
        try:
            return tgt.scene(), tgt
        except Exception:
            return None, tgt

    def _on_new_curve(self):
        new_name = f"curve{len(self.curves) + 1}"
        new_curve = GraphCurve(new_name, attached_scale=0)
        scale_names = [s.name for s in self.scales]
        scene, owner_widget = self._resolve_scene_for_curve_dialog()
        dlg = GraphenProperties(
            new_curve, scale_names, parent=self,
            exported_vars=self.get_exported_variables(),
            model_vars=self.get_all_model_variables(),
            scene=scene, excluded_widget=owner_widget,
        )
        if dlg.exec():
            self.curves.append(new_curve)
            self._refresh_lists()
            self.list_graph.setCurrentRow(len(self.curves) - 1)

    def _on_edit_curve(self):
        row = self.list_graph.currentRow()
        if 0 <= row < len(self.curves):
            scale_names = [s.name for s in self.scales]
            scene, owner_widget = self._resolve_scene_for_curve_dialog()
            dlg = GraphenProperties(
                self.curves[row], scale_names, parent=self,
                exported_vars=self.get_exported_variables(),
                model_vars=self.get_all_model_variables(),
                scene=scene, excluded_widget=owner_widget,
            )
            if dlg.exec():
                self._refresh_lists()
                self.list_graph.setCurrentRow(row)

    def _on_del_curve(self):
        row = self.list_graph.currentRow()
        if 0 <= row < len(self.curves):
            del self.curves[row]
            self._refresh_lists()
