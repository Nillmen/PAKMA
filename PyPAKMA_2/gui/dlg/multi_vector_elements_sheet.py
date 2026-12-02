"""
Anh xa tu MultiVectorElementsSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab "Vectors": bang liet ke tham so cua tung vector thanh phoa trong MultiVectorWidget
va ChainVectorWidget.

Cau truc 6 cot (khop 1:1 MultiVectorTableModel.java):
  0. Vector   : so thu tu (chi dan)
  1. Polar    : checkbox - toa do cuc (length/angle) hay Descartes (posx/posy)
  2. Relative : checkbox - vector phu thuoc vector truoc do (relative{i})
  3. Length/x : gia tri length{i} (neu Polar) hoac posx{i} (neu Descartes)
  4. Angle/y  : gia tri angle{i} (neu Polar) hoac posy{i} (neu Descartes)
  5. Color    : o mau color{i} (nhap vao de mo hop thoai chon mau)

Cac khoa model duoc giu nguyen nhu JPAKMA: length{i}, angle{i}, posx{i}, posy{i},
color{i}, relative{i}, ~polar{i}. Gia tri chua khoi tao hien thi la "*" (EMPTY_ENTRY).
"""
from typing import Optional
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QAbstractItemView, QColorDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QBrush

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import parse_number
from gui.util.color_codec import get_color
from model.widget_model import WidgetModel
from util.constants import (
    TAB_VECTORS, LBL_COL_VECTOR, LBL_COL_POLAR, LBL_COL_RELATIVE,
    LBL_COL_LENGTH_X, LBL_COL_ANGLE_Y, LBL_COL_COLOR, BTN_RESET_VECTORS,
    VEC_EMPTY_ENTRY, ATTR_COUNT, ATTR_RELATIVE, ATTR_REL_ANGLES, ATTR_COLOR,
    PREFIX_LENGTH, PREFIX_ANGLE, PREFIX_COLOR, PREFIX_RELATIVE,
    ATTR_POS_X, ATTR_POS_Y, ATTR_SCRIPT_SUFFIX,
)
from util.i18n import tr

COL_VECTOR = 0
COL_POLAR = 1
COL_RELATIVE = 2
COL_LENGTH_X = 3
COL_ANGLE_Y = 4
COL_COLOR = 5
COL_TOTAL = 6
MAX_ROWS = 128


class MultiVectorElementsSheet(PropertyDialogSheet):
    """Tab Vectors (anh xa MultiVectorElementsSheet.java + MultiVectorTableModel.java)."""

    def __init__(self, owner=None, title: str = TAB_VECTORS, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        self._model: Optional[WidgetModel] = None
        self._loading = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        self.table = QTableWidget(0, COL_TOTAL, self)
        self.table.setObjectName("multiVectorElementsTable")
        self.table.setHorizontalHeaderLabels([
            tr("dialog.lbl_col_vector", LBL_COL_VECTOR),
            tr("dialog.lbl_col_polar", LBL_COL_POLAR),
            tr("dialog.lbl_col_relative", LBL_COL_RELATIVE),
            tr("dialog.lbl_col_length_x", LBL_COL_LENGTH_X),
            tr("dialog.lbl_col_angle_y", LBL_COL_ANGLE_Y),
            tr("dialog.lbl_col_color", LBL_COL_COLOR),
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.btn_reset = QPushButton(tr("dialog.btn_reset_vectors", BTN_RESET_VECTORS), self)
        self.btn_reset.setObjectName("btnResetVectors")
        self.btn_reset.setMinimumHeight(26)
        self.btn_reset.clicked.connect(self._on_reset)
        btn_row.addWidget(self.btn_reset)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.table.cellChanged.connect(self._on_cell_changed)
        self.table.cellClicked.connect(self._on_cell_clicked)

    # ------------------------------------------------------------------
    # Tro giup doc model (anh xa MultiVectorTableModel.java)
    # ------------------------------------------------------------------
    def _row_count(self, model: WidgetModel) -> int:
        # Ưu tiên đọc live `tf_count` từ tab General nếu người dùng vừa đổi số lượng vector
        owner = getattr(self, "owner", None)
        if owner is not None and hasattr(owner, "sheets"):
            for sh in owner.sheets:
                tf = getattr(sh, "tf_count", None)
                if tf is not None:
                    num = parse_number(tf.text(), None)
                    if num is not None:
                        return min(max(0, int(num)), MAX_ROWS)
        c = model.get_int(ATTR_COUNT, 0)
        if c < 0:
            c = 0
        return min(c, MAX_ROWS)

    def _effective_base_color(self, model: WidgetModel) -> QColor:
        owner = getattr(self, "owner", None)
        if owner is not None and hasattr(owner, "sheets"):
            for sh in owner.sheets:
                vc = getattr(sh, "_vec_color", None)
                if isinstance(vc, QColor) and vc.isValid():
                    return vc
        return get_color(model, ATTR_COLOR, None) or QColor(0, 0, 255)

    def sheet_enter(self):
        """Tự động làm mới bảng khi người dùng vừa đổi `count` hoặc màu chính ở tab General."""
        if self._model is not None:
            self._rebuild(self._model)
        return super().sheet_enter()

    def _is_polar(self, model: WidgetModel, row: int) -> bool:
        key = f"~polar{row}"
        if model.contains(key):
            return model.get_bool(key, True)
        return (not model.contains(ATTR_POS_X + str(row))
                and not model.contains(ATTR_POS_Y + str(row)))

    def _global_relative(self, model: WidgetModel) -> bool:
        rel = model.get_bool(ATTR_REL_ANGLES, True)
        return model.get_bool(ATTR_RELATIVE, rel)

    def _load_double(self, model: WidgetModel, prefix: str, row: int) -> str:
        """Uu tien bieu thuc script (khop loadDouble cua JPAKMA), roi moi den so."""
        key = f"{prefix}{row}"
        term = model.get_string(key + ATTR_SCRIPT_SUFFIX, "")
        if term:
            return term
        if model.contains(key):
            return str(model.get_double(key, 0.0))
        return VEC_EMPTY_ENTRY

    # ------------------------------------------------------------------
    # Nạp / dựng bảng
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self._model = model
        self._rebuild(model)

    def _rebuild(self, model: WidgetModel):
        self._loading = True
        try:
            count = self._row_count(model)
            self.table.setRowCount(count)
            base_color = self._effective_base_color(model)

            for row in range(count):
                polar = self._is_polar(model, row)

                it0 = QTableWidgetItem(str(row + 1))
                it0.setFlags(it0.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row, COL_VECTOR, it0)

                it1 = self._make_check_item(polar)
                self.table.setItem(row, COL_POLAR, it1)

                rel = model.get_bool(PREFIX_RELATIVE + str(row), self._global_relative(model))
                it2 = self._make_check_item(rel)
                self.table.setItem(row, COL_RELATIVE, it2)

                key3 = PREFIX_LENGTH if polar else ATTR_POS_X
                it3 = QTableWidgetItem(self._load_double(model, key3, row))
                self.table.setItem(row, COL_LENGTH_X, it3)

                key4 = PREFIX_ANGLE if polar else ATTR_POS_Y
                it4 = QTableWidgetItem(self._load_double(model, key4, row))
                self.table.setItem(row, COL_ANGLE_Y, it4)

                col = get_color(model, PREFIX_COLOR + str(row), base_color)
                self.table.setItem(row, COL_COLOR, self._make_color_item(col))
        finally:
            self._loading = False

    @staticmethod
    def _make_check_item(checked: bool) -> QTableWidgetItem:
        item = QTableWidgetItem()
        item.setFlags(
            Qt.ItemFlag.ItemIsEnabled |
            Qt.ItemFlag.ItemIsSelectable |
            Qt.ItemFlag.ItemIsUserCheckable
        )
        item.setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
        return item

    @staticmethod
    def _make_color_item(col: QColor) -> QTableWidgetItem:
        item = QTableWidgetItem(f"{col.red()}/{col.green()}/{col.blue()}")
        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
        item.setBackground(QBrush(col))
        lum = (col.red() + col.green() + col.blue()) / 3
        item.setForeground(QBrush(QColor(0, 0, 0) if lum > 128 else QColor(255, 255, 255)))
        return item

    # ------------------------------------------------------------------
    # Xu ly bien tap
    # ------------------------------------------------------------------
    def _on_cell_changed(self, row: int, col: int):
        if self._loading or self._model is None:
            return
        model = self._model
        item = self.table.item(row, col)
        if item is None:
            return

        if col == COL_POLAR:
            polar = item.checkState() == Qt.CheckState.Checked
            if polar != self._is_polar(model, row):
                self._set_polar(model, row, polar)
                self._rebuild(model)
            return

        if col == COL_RELATIVE:
            rel = item.checkState() == Qt.CheckState.Checked
            model.put(PREFIX_RELATIVE + str(row), 1 if rel else 0)
            return

        if col == COL_LENGTH_X:
            key = (PREFIX_LENGTH if self._is_polar(model, row) else ATTR_POS_X) + str(row)
            self._save_double(model, key, item.text())
            return

        if col == COL_ANGLE_Y:
            key = (PREFIX_ANGLE if self._is_polar(model, row) else ATTR_POS_Y) + str(row)
            self._save_double(model, key, item.text())
            return

    def _on_cell_clicked(self, row: int, col: int):
        if col != COL_COLOR or self._model is None:
            return
        model = self._model
        key = PREFIX_COLOR + str(row)
        current = get_color(model, key, None) or get_color(model, ATTR_COLOR, None) or QColor(0, 0, 255)
        chosen = QColorDialog.getColor(
            current, self, tr("dialog.lbl_col_color", LBL_COL_COLOR),
            QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if not chosen.isValid():
            return
        model.set_color(key, chosen)
        self._loading = True
        try:
            self.table.setItem(row, COL_COLOR, self._make_color_item(chosen))
        finally:
            self._loading = False

    def _on_reset(self):
        if self._model is None:
            return
        model = self._model
        for row in range(self._row_count(model)):
            model.remove(f"~polar{row}")
            model.remove(f"relative{row}")
        self._clear_unused(model, 0, PREFIX_LENGTH)
        self._clear_unused(model, 0, PREFIX_ANGLE)
        self._clear_unused(model, 0, PREFIX_COLOR)
        self._rebuild(model)

    # ------------------------------------------------------------------
    # Thao tac model (anh xa moveAttr / saveDouble / clearUnusedAttributes)
    # ------------------------------------------------------------------
    def _set_polar(self, model: WidgetModel, row: int, polar: bool):
        model.put(f"~polar{row}", 1 if polar else 0)
        if polar:
            self._move_attr(model, row, ATTR_POS_X, PREFIX_LENGTH)
            self._move_attr(model, row, ATTR_POS_Y, PREFIX_ANGLE)
        else:
            self._move_attr(model, row, PREFIX_LENGTH, ATTR_POS_X)
            self._move_attr(model, row, PREFIX_ANGLE, ATTR_POS_Y)

    @staticmethod
    def _move_attr(model: WidgetModel, row: int, attr_from: str, attr_to: str):
        src = f"{attr_from}{row}"
        dst = f"{attr_to}{row}"
        val = model.get(src, None)
        if val is not None:
            model.put(dst, val)
            model.remove(src)
        else:
            model.remove(dst)
        # Di chuyen ca bien theu (script) neu co (khop SCRIPT_SUFFIX cua JPAKMA)
        src_s = src + ATTR_SCRIPT_SUFFIX
        dst_s = dst + ATTR_SCRIPT_SUFFIX
        sval = model.get(src_s, None)
        if sval is not None:
            model.put(dst_s, sval)
            model.remove(src_s)
        else:
            model.remove(dst_s)

    @staticmethod
    def _save_double(model: WidgetModel, key: str, text: str):
        """So -> luu vao key + xoa script; cong thuc -> luu vao key+"-script"
        (giu nguyen gia tri so cu). Khop saveDouble cua JPAKMA."""
        val = str(text).strip()
        if val and val != VEC_EMPTY_ENTRY:
            num = parse_number(val, None)
            if num is not None:
                model.put(key, num)
                model.remove(key + ATTR_SCRIPT_SUFFIX)
            else:
                # Khong phai so -> luu nhu bieu thuc script (dinh dung cua JPAKMA)
                model.put(key + ATTR_SCRIPT_SUFFIX, val)
        else:
            model.remove(key)
            model.remove(key + ATTR_SCRIPT_SUFFIX)

    @staticmethod
    def _clear_unused(model: WidgetModel, index: int, prefix: str):
        for key in list(model.keys()):
            if len(key) > len(prefix) and key.startswith(prefix):
                suffix = key[len(prefix):]
                num_part = ""
                for ch in suffix:
                    if ch.isdigit():
                        num_part += ch
                    else:
                        break
                if num_part and int(num_part) >= index:
                    model.remove(key)

    def validate_all_inputs(self):
        """Save Guard: kiểm tra cú pháp toàn bộ công thức nhập trong bảng Vectors."""
        from gui.input.formula_line_edit import FormulaLineEdit, SEVERITY_BLOCK
        exported = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        for row in range(self.table.rowCount()):
            for col in (COL_LENGTH_X, COL_ANGLE_Y):
                item = self.table.item(row, col)
                if item is None:
                    continue
                txt = (item.text() or "").strip()
                if not txt or txt == VEC_EMPTY_ENTRY:
                    continue
                if parse_number(txt, None) is not None:
                    continue
                ok, msg, sev = FormulaLineEdit.validate_formula(
                    txt, allowed_vars=exported, model_vars=all_vars, scope="animation",
                )
                if not ok or sev == SEVERITY_BLOCK:
                    self.table.setCurrentCell(row, col)
                    hdr = self.table.horizontalHeaderItem(col)
                    col_name = hdr.text() if hdr else str(col)
                    return False, self.table, f"Vector #{row + 1} ({col_name}): {msg}"
        return super().validate_all_inputs()

    # ------------------------------------------------------------------
    def save_properties(self, model: WidgetModel):
        count = self._row_count(model)
        self._clear_unused(model, count, PREFIX_LENGTH)
        self._clear_unused(model, count, PREFIX_ANGLE)
        self._clear_unused(model, count, PREFIX_COLOR)
