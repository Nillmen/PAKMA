"""
Ánh xạ từ OrtSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Tọa độ (X, Y) và Kích thước (Width, Height) của Animation Widget.
Hỗ trợ cả giá trị số tĩnh lẫn biểu thức toán học động theo thời gian (xterm, yterm, widthterm, heightterm).
"""
from typing import Optional
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_LOCATION, LBL_LOCATION, LBL_SIZE,
    LBL_COORD_X, LBL_COORD_Y, LBL_WIDTH, LBL_HEIGHT,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT
)


from gui.input.formula_line_edit import FormulaLineEdit
from util.i18n import tr
from util.math_util import format_number


class OrtSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Vị trí & Kích thước (Ánh xạ 1:1 từ OrtSheet.java).
    """
    def __init__(self, owner=None, title: str = TAB_LOCATION, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Vị trí (Location: X, Y)
        box_loc = self.create_sub_panel(tr('dialog.location', LBL_LOCATION))
        grid_loc = QGridLayout(box_loc)
        grid_loc.setContentsMargins(12, 16, 12, 12)
        grid_loc.setHorizontalSpacing(10)
        grid_loc.setVerticalSpacing(8)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), box_loc)
        self.edit_x = FormulaLineEdit(box_loc, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="100, x(t)..."))
        self.res_x = QLabel("", box_loc)
        self.res_x.setObjectName("formulaResultLabel")
        grid_loc.addWidget(lbl_x, 0, 0)
        grid_loc.addWidget(self.edit_x, 0, 1)
        grid_loc.addWidget(self.res_x, 0, 2)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), box_loc)
        self.edit_y = FormulaLineEdit(box_loc, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="150, y(t)..."))
        self.res_y = QLabel("", box_loc)
        self.res_y.setObjectName("formulaResultLabel")
        grid_loc.addWidget(lbl_y, 1, 0)
        grid_loc.addWidget(self.edit_y, 1, 1)
        grid_loc.addWidget(self.res_y, 1, 2)

        layout.addWidget(box_loc)

        # 2. Khung Kích thước (Size: Width, Height)
        box_dim = self.create_sub_panel(tr('dialog.size', LBL_SIZE))
        grid_dim = QGridLayout(box_dim)
        grid_dim.setContentsMargins(12, 16, 12, 12)
        grid_dim.setHorizontalSpacing(10)
        grid_dim.setVerticalSpacing(8)

        lbl_w = QLabel(tr('dialog.width', LBL_WIDTH), box_dim)
        self.edit_w = FormulaLineEdit(box_dim, scope="animation")
        self.edit_w.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="60, w(t)..."))
        self.res_w = QLabel("", box_dim)
        self.res_w.setObjectName("formulaResultLabel")
        grid_dim.addWidget(lbl_w, 0, 0)
        grid_dim.addWidget(self.edit_w, 0, 1)
        grid_dim.addWidget(self.res_w, 0, 2)

        lbl_h = QLabel(tr('dialog.height', LBL_HEIGHT), box_dim)
        self.edit_h = FormulaLineEdit(box_dim, scope="animation")
        self.edit_h.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="40, h(t)..."))
        self.res_h = QLabel("", box_dim)
        self.res_h.setObjectName("formulaResultLabel")
        grid_dim.addWidget(lbl_h, 1, 0)
        grid_dim.addWidget(self.edit_h, 1, 1)
        grid_dim.addWidget(self.res_h, 1, 2)

        layout.addWidget(box_dim)
        layout.addStretch()

        # Đăng ký các ô nhập liệu vào PropertyDialogSheet để hỗ trợ Input Assistant & Save Guard
        self.register_input_target(self.edit_x)
        self.register_input_target(self.edit_y)
        self.register_input_target(self.edit_w)
        self.register_input_target(self.edit_h)

        # Xem trước SỐNG: khi một ô Location được định vị hợp lệ (đã validate xong),
        # dời ngay widget trên Canvas tới vị trí biểu thức trỏ tới (không cần bấm OK).
        self.edit_x.validation_changed.connect(self._live_preview_location)
        self.edit_y.validation_changed.connect(self._live_preview_location)

        # Nhan ket qua 3 trang thai (Part D): hien gia tri DETERMINED / bao
        # chua xac dinh khi UNDETERMINED, cap nhat qua validation_changed.
        self.edit_x.set_result_label(self.res_x)
        self.edit_y.set_result_label(self.res_y)
        self.edit_w.set_result_label(self.res_w)
        self.edit_h.set_result_label(self.res_h)

    def _live_preview_location(self, *args):
        """Gọi preview trên widget chủ từ chính văn bản đang gõ (chưa lưu).

        Bôi trơn qua validation_changed của FormulaLineEdit (đã debounce +
        chặn khi cú pháp sai). Widget khối mới áp dụng; các loại khác bỏ qua.
        """
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is None or not hasattr(widget, "preview_location_from_text"):
            return
        widget.preview_location_from_text(self.edit_x.text(), self.edit_y.text())

    @staticmethod
    def _fmt(v: float) -> str:
        """Format so: bo du thua so 0 / dau . (100.0 -> '100', 2.5 -> '2.5')."""
        return format_number(v)

    def load_properties(self, model: WidgetModel):
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        for edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            edit.set_allowed_variables(exported_vars, model_variables=all_vars)

        # Model luu ATTR_X/Y = goc TREN-TRAI (dung dinh dang .pap cua Java), dong co
        # update_from_model quy tam = x + w/2. Nhung theo OrtSheet.java (JPAKMA), o
        # Location HIEN VA LAP THEO TAM (center): getCenterFromModel = (x + w/2,
        # y + h/2), save dung getMoveCenterCommand + getResizeCommand nen DOI CHIEU
        # DIEN RA QUANH TAM (giu tam co dinh). Ban porttruong day hien top-left ->
        # khi doi Width/Height thi tam DI DONG (hinh 'nhay vi tri'). Sua: hien TAM.
        w0 = float(model.get(ATTR_WIDTH, 50))
        h0 = float(model.get(ATTR_HEIGHT, 50))

        # Gia tri HIEN TAI tren workspace (tam + kich thuoc): dung lam phuong an
        # hien thi khi term UNDETERMINED (vd tham chieu vat da bi xoa).
        self.edit_x.set_current_value(float(model.get(ATTR_X, 0)) + w0 / 2.0)
        self.edit_y.set_current_value(float(model.get(ATTR_Y, 0)) + h0 / 2.0)
        self.edit_w.set_current_value(w0)
        self.edit_h.set_current_value(h0)

        # 1. Nạp Tọa độ X (CENTER = top-left + w/2)
        xterm = model.get_string(ATTR_TERM_X, "")
        if xterm:
            self.edit_x.setText(xterm)
        else:
            self.edit_x.setText(self._fmt(float(model.get(ATTR_X, 0)) + w0 / 2.0))

        # 2. Nạp Tọa độ Y (CENTER = top-left + h/2)
        yterm = model.get_string(ATTR_TERM_Y, "")
        if yterm:
            self.edit_y.setText(yterm)
        else:
            self.edit_y.setText(self._fmt(float(model.get(ATTR_Y, 0)) + h0 / 2.0))

        # 3. Nạp Chiều rộng Width
        wterm = model.get_string(ATTR_TERM_WIDTH, "")
        if wterm:
            self.edit_w.setText(wterm)
        else:
            self.edit_w.setText(self._fmt(w0))

        # 4. Nạp Chiều cao Height
        hterm = model.get_string(ATTR_TERM_HEIGHT, "")
        if hterm:
            self.edit_h.setText(hterm)
        else:
            self.edit_h.setText(self._fmt(h0))

        # Ep moi tham chieu <chinh-no>.<token> (symbolic vong tron, vd o vi tri
        # cua rect tham chieu chinh width/height/neo cua no) ve HANG SO hien tai.
        for _edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            _edit.normalize_self_refs()

    def save_properties(self, model: WidgetModel):
        # Chan term TU-THAM-CHIEU symbolic ve HANG SO truoc khi luu (parity
        # fusspunkt/endpunkt sheet): '<rect1>.width' trong Width cua rect1 la
        # vong tron -> khong giai duoc luc runtime/preview.
        for _edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            _edit.normalize_self_refs()
        # XU LY Width/Height TRUOC de co kich thuoc dang dung cho quy doi TAM ->
        # top-left, va de DOI CHIEU GIU CO DINH TAM (parity getResizeCommand):
        # khi chi thay doi chieu rong/cao ma tam (o X/Y) khong doi -> goc top-left
        # tu dong tinh lai = center - moi_size/2 nen tam standing yen.
        tw = self.edit_w.text().strip()
        try:
            w_val = float(tw)
            model.put(ATTR_WIDTH, int(w_val) if w_val.is_integer() else w_val)
            model.remove(ATTR_TERM_WIDTH)
            w_used = w_val
        except ValueError:
            if tw:
                model.put(ATTR_TERM_WIDTH, tw)
            else:
                model.remove(ATTR_TERM_WIDTH)
            w_used = float(model.get(ATTR_WIDTH, 50))

        th = self.edit_h.text().strip()
        try:
            h_val = float(th)
            model.put(ATTR_HEIGHT, int(h_val) if h_val.is_integer() else h_val)
            model.remove(ATTR_TERM_HEIGHT)
            h_used = h_val
        except ValueError:
            if th:
                model.put(ATTR_TERM_HEIGHT, th)
            else:
                model.remove(ATTR_TERM_HEIGHT)
            h_used = float(model.get(ATTR_HEIGHT, 50))

        # Luu X: nguoi dung nhap TAM -> luu goc tren-trai = cx - w/2 (Attr_X van top-left)
        tx = self.edit_x.text().strip()
        try:
            cx = float(tx)
            tl_x = cx - w_used / 2.0
            model.put(ATTR_X, int(tl_x) if tl_x.is_integer() else tl_x)
            model.remove(ATTR_TERM_X)
        except ValueError:
            if tx:
                model.put(ATTR_TERM_X, tx)
            else:
                model.remove(ATTR_TERM_X)

        # Luu Y: tu tu, center -> top-left = cy - h/2
        ty = self.edit_y.text().strip()
        try:
            cy = float(ty)
            tl_y = cy - h_used / 2.0
            model.put(ATTR_Y, int(tl_y) if tl_y.is_integer() else tl_y)
            model.remove(ATTR_TERM_Y)
        except ValueError:
            if ty:
                model.put(ATTR_TERM_Y, ty)
            else:
                model.remove(ATTR_TERM_Y)
