"""
Panel nhập vị trí kiểu "Đơn giản" của tab Geometry (0.7.17).

Người dùng chọn: bám theo vật nào, điểm neo nào của vật đó, và khoảng dời bao
nhiêu. Panel sinh ra chuỗi công thức tương ứng (``<Ten>.centerx + 10``) và
hiện luôn chuỗi đó ở dòng xem trước để thấy mình đang tạo ra gì.

Panel KHÔNG lưu trữ gì: OrtSheet ghi kết quả vào cặp ô xterm/yterm, nên chế độ
Đơn giản và Công thức dùng chung một nguồn dữ liệu, một đường lưu và một bộ
kiểm tra (Save Guard, chống vòng tham chiếu) như trước.
"""
from typing import Iterable, Sequence

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QWidget,
)

from gui.input.number_line_edit import make_number_validator
from gui.dlg.dialog_scroll_fit import fit_fixed_width
from util.coord_convention import y_scene_to_user, y_user_to_scene
from util.constants import (
    LBL_ANCHOR_POINT, LBL_FOLLOW_OBJECT, LBL_NO_FOLLOW, LBL_OFFSET,
    LOCATION_AXIS_ANCHORS, LOCATION_DEFAULT_ANCHOR,
)
from util.i18n import tr
from util.resource_manager import scale_css_font_sizes
from util.location_term import AxisTerm, build_axis_term, parse_axis_term
from util.math_util import format_number

# Nhan diem neo theo truc: (khoa i18n, chuoi du phong tieng Anh).
_ANCHOR_LABELS = {
    "leftx": ("dialog.anchor_left", "Left"),
    "centerx": ("dialog.anchor_center", "Center"),
    "rightx": ("dialog.anchor_right", "Right"),
    "topy": ("dialog.anchor_top", "Top"),
    "centery": ("dialog.anchor_middle", "Middle"),
    "bottomy": ("dialog.anchor_bottom", "Bottom"),
}

_HEADER_STYLE = "color:#64748B;font-size:11px;"
_PREVIEW_STYLE = "color:#475569;font-size:11px;"

_ANCHOR_WIDTH = 104
_OFFSET_WIDTH = 78


class SimpleAxisRow(QWidget):
    """Một trục của vị trí: bám theo vật + điểm neo + khoảng dời."""

    changed = pyqtSignal()

    def __init__(self, axis: str, parent=None):
        super().__init__(parent)
        self.axis = axis
        self._syncing = False
        # 0.8.5: theo doi lan truoc do row dang "bam vat" hay khong, de phat
        # hien buoc chuyen TUYET DOI -> BAM VAT (phai xoa khoang doi cu).
        self._was_ref = False

        self.combo_object = QComboBox(self)
        self.combo_object.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo_object.setMinimumWidth(110)

        self.combo_anchor = QComboBox(self)
        for prop in LOCATION_AXIS_ANCHORS[axis]:
            key, default = _ANCHOR_LABELS[prop]
            self.combo_anchor.addItem(tr(key, default), prop)
        # Do rong SAU khi da nap du an (Center/Middle/...) de minimumSizeHint
        # tinh theo ten dai nhat, chu khong phai o trong.
        fit_fixed_width(self.combo_anchor, _ANCHOR_WIDTH)

        self.edit_offset = QLineEdit(self)
        self.edit_offset.setFixedWidth(_OFFSET_WIDTH)
        self.edit_offset.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.edit_offset.setValidator(
            make_number_validator(self.edit_offset, "float"))
        self.edit_offset.setPlaceholderText("0")

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        row.addWidget(self.combo_object, 1)
        row.addWidget(self.combo_anchor)
        row.addWidget(self.edit_offset)

        self.combo_object.currentIndexChanged.connect(self._on_changed)
        self.combo_anchor.currentIndexChanged.connect(self._on_changed)
        self.edit_offset.textEdited.connect(self._on_changed)
        self._update_state()

    # ------------------------------------------------------------- dữ liệu
    def object_name(self) -> str:
        """Tên vật đang bám theo ("" = không bám vật nào)."""
        return str(self.combo_object.currentData() or "").strip()

    def has_reference(self) -> bool:
        """Trục này có đang bám theo vật khác không."""
        return bool(self.object_name())

    def term(self) -> str:
        """Chuỗi công thức của trục này (dùng luôn cho ô xterm/yterm).

        0.8.11: ô dời trục Y nhập theo quy ước Y-hướng-lên (dương = lên trên),
        nhưng yterm lưu vào file được engine tính theo scene (cộng = xuống).
        Chỉ khoảng dời KHI BÁM VẬT phải lật dấu khi sinh công thức; số tuyệt
        đối thuần để nguyên vì OrtSheet sẽ lật một lần duy nhất lúc lưu.
        """
        name = self.object_name()
        prop = (self.combo_anchor.currentData()
                or LOCATION_DEFAULT_ANCHOR[self.axis]) if name else ""
        offset = self._offset_value()
        if name and self.axis == "y":
            offset = y_user_to_scene(offset)
        return build_axis_term(AxisTerm(name or None, prop, offset))

    def set_objects(self, names: Sequence[str]):
        """Nạp danh sách vật chọn được (giữ lựa chọn cũ nếu còn)."""
        current = self.object_name()
        self._syncing = True
        try:
            self.combo_object.clear()
            self.combo_object.addItem(tr("dialog.location_no_follow", LBL_NO_FOLLOW), "")
            for name in names:
                self.combo_object.addItem(name, name)
            index = self.combo_object.findData(current) if current else 0
            self.combo_object.setCurrentIndex(max(index, 0))
        finally:
            self._syncing = False
        self._update_state()

    def set_term(self, term: AxisTerm) -> bool:
        """Điền các ô từ một trục đã phân tích; False nếu không biểu diễn được."""
        if not self.can_show(term):
            return False
        self._syncing = True
        try:
            if term.is_absolute:
                self.combo_object.setCurrentIndex(0)
                self.combo_anchor.setCurrentIndex(
                    self.combo_anchor.findData(LOCATION_DEFAULT_ANCHOR[self.axis]))
                self.edit_offset.setText(format_number(term.offset))
            else:
                self.combo_object.setCurrentIndex(self._find_object(term.object_name))
                self.combo_anchor.setCurrentIndex(
                    self.combo_anchor.findData(term.prop))
                # 0.8.11: khoảng dời trong yterm lưu theo scene -> hiện lại
                # theo Y-hướng-lên cho đúng dấu người dùng mong đợi.
                shown = (y_scene_to_user(term.offset) if self.axis == "y"
                         else term.offset)
                self.edit_offset.setText(format_number(shown))
        finally:
            self._syncing = False
        self._update_state()
        return True

    def can_show(self, term: AxisTerm) -> bool:
        """Trục này có biểu diễn được bằng các ô của hàng không (không đổi gì)."""
        if term.is_absolute:
            return True
        return (self._find_object(term.object_name) >= 0
                and self.combo_anchor.findData(term.prop) >= 0)

    # -------------------------------------------------------------- nội bộ
    def _find_object(self, name: str) -> int:
        """Chỉ số của vật trong combo (không phân biệt hoa/thường); -1 nếu không có."""
        target = (name or "").strip().lower()
        for index in range(self.combo_object.count()):
            if str(self.combo_object.itemData(index) or "").strip().lower() == target:
                return index
        return -1

    def _offset_value(self) -> float:
        text = self.edit_offset.text().strip()
        if not text:
            return 0.0
        try:
            return float(text.replace(",", "."))
        except ValueError:
            return 0.0

    def _on_changed(self, *args):
        # 0.8.5: khi chuyen tu "(khong - tuyet doi)" sang bam mot vat, gia tri
        # trong o khoang doi VAN la toa do tuyet doi cu (vi du 620). Neu giu
        # lai no bi cong vao diem neo cua vat -> `<vat>.centerx + 620` day
        # vat bay ra khoi man hinh (khong bao loi). Do khoang doi ve 0 de
        # vat nam ngay tren diem neo, nhin thay duoc; muon lech bao nhieu
        # thi go them so. Khong ap dung khi nap term (syncing) hoac khi doi
        # vat/diem neo giua cac lan bam (khoang doi tuong duoc giu).
        now_ref = self.has_reference()
        if now_ref and not self._was_ref and not self._syncing:
            self.edit_offset.clear()
        self._was_ref = now_ref
        self._update_state()
        if self._syncing:
            return
        self.changed.emit()

    def _update_state(self):
        """Khoá combo điểm khi không bám vật nào + đổi tooltip cho đúng nghĩa."""
        has_ref = self.has_reference()
        self._was_ref = has_ref
        self.combo_anchor.setEnabled(has_ref)
        self.edit_offset.setToolTip(
            tr("dialog.location_offset_rel_tip",
               "Distance from the anchor of the object above.")
            if has_ref else
            tr("dialog.location_offset_abs_tip",
               "No object followed: this value is the absolute coordinate."))


class SimpleLocationPanel(QWidget):
    """Hai trục X/Y của chế độ Đơn giản + dòng xem trước công thức."""

    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.row_x = SimpleAxisRow("x", self)
        self.row_y = SimpleAxisRow("y", self)

        layout = QGridLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setHorizontalSpacing(6)
        layout.setVerticalSpacing(6)

        layout.addWidget(self._build_header(), 0, 1)
        layout.addWidget(self._axis_label("X"), 1, 0)
        layout.addWidget(self.row_x, 1, 1)
        layout.addWidget(self._axis_label("Y"), 2, 0)
        layout.addWidget(self.row_y, 2, 1)

        self.lbl_preview = QLabel(self)
        self.lbl_preview.setStyleSheet(scale_css_font_sizes(_PREVIEW_STYLE))
        self.lbl_preview.setWordWrap(True)
        # Cột 1: thẳng hàng với các ô nhập ở trên, không thò ra dưới nhãn trục.
        layout.addWidget(self.lbl_preview, 3, 1)
        layout.setColumnStretch(1, 1)

        self.row_x.changed.connect(self._on_row_changed)
        self.row_y.changed.connect(self._on_row_changed)
        self._update_preview()

    # ------------------------------------------------------------- dữ liệu
    def set_objects(self, names: Iterable[str]):
        """Nạp danh sách vật cho cả hai trục."""
        names = list(names)
        self.row_x.set_objects(names)
        self.row_y.set_objects(names)

    def set_terms(self, term_x: str, term_y: str, known_names: Iterable[str]) -> bool:
        """Điền hai trục từ chuỗi công thức; False nếu có trục không rút gọn được.

        Kiểm tra CẢ HAI trục trước khi ghi để không bao giờ rơi vào trạng thái
        nửa vời (X đã đổi, Y vẫn là công thức cũ).
        """
        known = list(known_names)
        axis_x = parse_axis_term(term_x, known)
        axis_y = parse_axis_term(term_y, known)
        if axis_x is None or axis_y is None:
            return False
        if not self.row_x.can_show(axis_x) or not self.row_y.can_show(axis_y):
            return False
        self.row_x.set_term(axis_x)
        self.row_y.set_term(axis_y)
        self._update_preview()
        return True

    def term_x(self) -> str:
        return self.row_x.term()

    def term_y(self) -> str:
        return self.row_y.term()

    # -------------------------------------------------------------- nội bộ
    def _build_header(self) -> QWidget:
        """Hàng nhãn cột, canh theo bề rộng cố định của combo điểm / ô dời."""
        header = QWidget(self)
        row = QHBoxLayout(header)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)

        lbl_follow = self._header_label(tr("dialog.location_follow", LBL_FOLLOW_OBJECT))
        lbl_point = self._header_label(tr("dialog.location_point", LBL_ANCHOR_POINT))
        lbl_point.setFixedWidth(_ANCHOR_WIDTH)
        lbl_offset = self._header_label(tr("dialog.location_offset", LBL_OFFSET))
        lbl_offset.setFixedWidth(_OFFSET_WIDTH)
        lbl_offset.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        row.addWidget(lbl_follow, 1)
        row.addWidget(lbl_point)
        row.addWidget(lbl_offset)
        return header

    @staticmethod
    def _header_label(text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(scale_css_font_sizes(_HEADER_STYLE))
        return label

    @staticmethod
    def _axis_label(text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet("color:#334155;")
        label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return label

    def _on_row_changed(self):
        self._update_preview()
        self.changed.emit()

    def _update_preview(self):
        """Dòng xám '= ...' cho thấy đúng chuỗi sẽ ghi vào xterm/yterm."""
        self.lbl_preview.setText(f"= {self.term_x()}    ·    {self.term_y()}")
