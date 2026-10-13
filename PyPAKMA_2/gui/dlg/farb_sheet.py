"""
Ánh xạ từ FarbSheet.java / FarbDialog.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Màu sắc (Fill Color, Border Color), Độ trong suốt (Alpha) và Kiểu nét vẽ.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QColorDialog, QSlider, QComboBox, QFrame, QGroupBox
)
from PyQt6.QtGui import QColor, QPainter, QPixmap, QIcon, QPen
from PyQt6.QtCore import Qt

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_COLOR, LBL_FILL_COLOR, LBL_BORDER_COLOR, LBL_OPACITY,
    LBL_LINE_STYLE, LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT,
    ATTR_COLOR, ATTR_BORDER_COLOR, ATTR_ALPHA, ATTR_DASHES, ATTR_BORDER,
    SWATCH_PALETTE_COLORS, DEFAULT_FILL_COLOR, DEFAULT_BORDER_COLOR,
    COLOR_TEXT_WHITE, COLOR_TEXT_BLACK, COLOR_CHECKER_LIGHT, COLOR_CHECKER_DARK,
    BTN_CUSTOM_COLOR, BTN_CHOOSE_BORDER_COLOR,
    DLG_TITLE_CHOOSE_FILL_COLOR, DLG_TITLE_CHOOSE_BORDER_COLOR
)


from gui.dlg.color_preview_widget import ColorPreviewWidget
from util.i18n import tr

__all__ = ["FarbSheet", "ColorPreviewWidget"]


class FarbSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Màu sắc & Trong suốt (Ánh xạ 1:1 từ FarbSheet.java).
    """
    PRESET_COLORS = SWATCH_PALETTE_COLORS

    def __init__(self, owner=None, title: str = TAB_COLOR, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.current_fill = QColor(DEFAULT_FILL_COLOR)
        self.current_border = QColor(DEFAULT_BORDER_COLOR)
        self.current_alpha = 255

        # Trang thai goc nap tu model - dung de phat hien user co thuc su thay doi
        # hay khong khi save_properties (tranh round-trip loi: model['alpha'] bi
        # ghi 255 du truoc do khong ton tai; model['dashes']=2,2 bi doi thanh 4,4).
        self._loaded_alpha = None       # None == model chua tung co alpha
        self._loaded_dashes = ""        # string goc cua ATTR_DASHES
        self._loaded_style = LINE_STYLE_SOLID
        self._loaded_fill = None        # QColor goc cua ATTR_COLOR (None == chua co)
        self._loaded_border = None      # QColor goc cua ATTR_BORDER_COLOR
        # Gia tri color hien thi trong dialog khi load (co the tu model hoac tu
        # getattr fallback cua widget). save so sanh voi no de biet user doi khong.
        self._initial_fill = None       # QColor
        self._initial_border = None     # QColor

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Màu nền (Fill Color)
        box_fill = self.create_sub_panel(tr('dialog.lbl_fill_color', LBL_FILL_COLOR))
        v_fill = QVBoxLayout(box_fill)
        v_fill.setContentsMargins(12, 14, 12, 10)
        v_fill.setSpacing(8)

        # Bảng màu mẫu (Swatches)
        grid_swatches = QGridLayout()
        grid_swatches.setSpacing(4)
        for i, hex_c in enumerate(self.PRESET_COLORS):
            btn = QPushButton(box_fill)
            btn.setObjectName("swatchButton")
            btn.setFixedSize(24, 24)
            pix = QPixmap(18, 18)
            pix.fill(QColor(hex_c))
            btn.setIcon(QIcon(pix))
            btn.clicked.connect(lambda _, c=hex_c: self._set_fill_from_preset(c))
            grid_swatches.addWidget(btn, i // 6, i % 6)

        v_fill.addLayout(grid_swatches)

        # Nút chọn màu tùy ý và Xem trước
        h_custom = QHBoxLayout()
        self.btn_custom_fill = QPushButton(tr('dialog.btn_custom_color', BTN_CUSTOM_COLOR), box_fill)
        self.btn_custom_fill.clicked.connect(self._choose_custom_fill)
        h_custom.addWidget(self.btn_custom_fill)

        self.preview = ColorPreviewWidget(box_fill)
        h_custom.addWidget(self.preview)
        v_fill.addLayout(h_custom)

        layout.addWidget(box_fill)

        # 2. Khung Độ trong suốt (Opacity / Alpha)
        box_alpha = self.create_sub_panel(tr('dialog.lbl_opacity', LBL_OPACITY))
        h_alpha = QHBoxLayout(box_alpha)
        h_alpha.setContentsMargins(12, 14, 12, 10)
        h_alpha.setSpacing(10)

        self.slider_alpha = QSlider(Qt.Orientation.Horizontal, box_alpha)
        self.slider_alpha.setRange(0, 255)
        self.slider_alpha.setValue(255)
        self.slider_alpha.valueChanged.connect(self._on_alpha_changed)

        self.lbl_alpha_val = QLabel("100%", box_alpha)
        self.lbl_alpha_val.setFixedWidth(40)

        h_alpha.addWidget(self.slider_alpha)
        h_alpha.addWidget(self.lbl_alpha_val)
        layout.addWidget(box_alpha)

        # 3. Khung Viền & Nét vẽ (Border & Line Style)
        box_border = self.create_sub_panel(tr('dialog.lbl_border_color', LBL_BORDER_COLOR))
        h_border = QHBoxLayout(box_border)
        h_border.setContentsMargins(12, 14, 12, 10)
        h_border.setSpacing(10)

        self.btn_border_color = QPushButton(tr('dialog.btn_choose_border_color', BTN_CHOOSE_BORDER_COLOR), box_border)
        self.btn_border_color.clicked.connect(self._choose_border_color)
        h_border.addWidget(self.btn_border_color)

        lbl_style = QLabel(tr('dialog.lbl_line_style', LBL_LINE_STYLE), box_border)
        h_border.addWidget(lbl_style)

        self.combo_style = QComboBox(box_border)
        self.combo_style.addItems([LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT])
        h_border.addWidget(self.combo_style)

        layout.addWidget(box_border)
        layout.addStretch()

        self._refresh_preview()

    def _set_fill_from_preset(self, hex_color: str):
        self.current_fill = QColor(hex_color)
        self.current_fill.setAlpha(self.current_alpha)
        self._refresh_preview()

    def _choose_custom_fill(self):
        col = QColorDialog.getColor(self.current_fill, self, tr('dialog.dlg_choose_fill_color', DLG_TITLE_CHOOSE_FILL_COLOR))
        if col.isValid():
            self.current_fill = col
            self.current_fill.setAlpha(self.current_alpha)
            self._refresh_preview()

    def _choose_border_color(self):
        col = QColorDialog.getColor(self.current_border, self, tr('dialog.dlg_choose_border_color', DLG_TITLE_CHOOSE_BORDER_COLOR))
        if col.isValid():
            self.current_border = col
            self._refresh_preview()

    def _on_alpha_changed(self, value: int):
        self.current_alpha = value
        self.current_fill.setAlpha(value)
        pct = int((value / 255.0) * 100)
        self.lbl_alpha_val.setText(f"{pct}%")
        self._refresh_preview()

    def _refresh_preview(self):
        self.preview.set_colors(self.current_fill, self.current_border)

    def load_properties(self, model: WidgetModel):
        target_widget = getattr(self.owner, "widget", None) if self.owner else None

        # 1. Fill color / màu vẽ chính
        raw_c = model.get(ATTR_COLOR, None)   # key co ton tai trong model khong?
        c = model.get_color(ATTR_COLOR, None)
        if not c and target_widget:
            c = getattr(target_widget, "spring_color", None) or \
                getattr(target_widget, "line_color", None) or \
                getattr(target_widget, "fill_color", None) or \
                getattr(target_widget, "color", None)
            if not c and hasattr(target_widget, "curves"): # GraphWidget
                from util.constants import GRAPH_COLOR_BG
                c = GRAPH_COLOR_BG

        if c:
            self.current_fill = QColor(c)
        else:
            self.current_fill = QColor(DEFAULT_FILL_COLOR)
        # _loaded_fill chi la QColor neu MODEL CO key 'color'. Neu khong -> None.
        # save_properties dua vao do quyet dinh co ghi model['color'] hay khong.
        self._loaded_fill = QColor(c) if raw_c is not None else None
        # _initial_fill = gia tri dialog dang hien thi (bat ke nguon goc).
        self._initial_fill = QColor(self.current_fill)

        # 2. Alpha
        raw_alpha = model.get(ATTR_ALPHA, None)
        a = model.get_int(ATTR_ALPHA, -1)
        if a >= 0:
            self.current_alpha = a
            self._loaded_alpha = a
        else:
            self.current_alpha = self.current_fill.alpha()
            self._loaded_alpha = None if raw_alpha is None else a
        self.slider_alpha.setValue(self.current_alpha)
        self.current_fill.setAlpha(self.current_alpha)

        # 3. Border color / màu viền
        # Doc ca 2 key: 'border_color' (Chuang PyPAKMA) hoac 'bordercolor' (nht
        # truyen thong JPAKMA). VectorWidget va loaded .pap dung 'bordercolor'.
        raw_bc = model.get(ATTR_BORDER_COLOR, None) or model.get("bordercolor", None)
        bc = model.get_color(ATTR_BORDER_COLOR, None) or model.get_color("bordercolor", None)
        if not bc and target_widget:
            bc = getattr(target_widget, "head_color", None) or \
                 getattr(target_widget, "border_color", None)
            if not bc and hasattr(target_widget, "curves"): # GraphWidget
                from util.constants import GRAPH_COLOR_BORDER
                bc = GRAPH_COLOR_BORDER

        if bc:
            self.current_border = QColor(bc)
        else:
            self.current_border = QColor(DEFAULT_BORDER_COLOR)
        # _loaded_border chi la QColor neu MODEL CO key. Neu khong -> None.
        self._loaded_border = QColor(bc) if raw_bc is not None else None
        # _initial_border = gia tri dialog dang hien thi.
        self._initial_border = QColor(self.current_border)

        # 4. Dashes - phan biet DOT ("2,2") va DASH ("4,4") theo pattern goc
        dashes = model.get_string(ATTR_DASHES, "")
        self._loaded_dashes = dashes
        if dashes:
            try:
                first = float(str(dashes).split(',')[0].strip())
                if first <= 2.5:
                    self._loaded_style = LINE_STYLE_DOT
                else:
                    self._loaded_style = LINE_STYLE_DASH
            except (ValueError, IndexError):
                self._loaded_style = LINE_STYLE_DASH
            self.combo_style.setCurrentText(self._loaded_style)
        else:
            self._loaded_style = LINE_STYLE_SOLID
            self.combo_style.setCurrentText(LINE_STYLE_SOLID)

        self._refresh_preview()


    def save_properties(self, model: WidgetModel):
        # Mau sac: chi ghi neu (a) model DA TUNG co key (idempotent), hoac
        # (b) user THAY DOI gia tri trong dialog so voi gia tri ban dau.
        # Dieu nay tranh viec mo Properties ROI roi OK gay them key 'color' /
        # 'border_color' vao model cua widget fresh workspace.
        fill_changed = (self._initial_fill is None
                        or self.current_fill != self._initial_fill)
        if self._loaded_fill is not None or fill_changed:
            model.set_color(ATTR_COLOR, self.current_fill)
        border_changed = (self._initial_border is None
                          or self.current_border != self._initial_border)
        if self._loaded_border is not None or border_changed:
            model.set_color(ATTR_BORDER_COLOR, self.current_border)
            # Ghi ca key 'bordercolor' (khong dau) de tuong thich JPAKMA.
            # VectorWidget doc 'bordercolor' trong update_from_model de lay head_color.
            model.set_color("bordercolor", self.current_border)
            # Khi user chon mau vien ma border width = 0 -> khong ai thay vien.
            # Dat width = 1 de vien hien ra (match ky vong UI).
            if border_changed and model.get_int(ATTR_BORDER, 0) == 0:
                model.put(ATTR_BORDER, 1)

        # Alpha: chi ghi neu user THAY DOI slider, hoac model DA TUNG co alpha.
        # Dieu nay tranh viec model['alpha'] bi them 255 sau khi OK ma khong sua gi.
        if self._loaded_alpha is not None or self.current_alpha != 255:
            model.put(ATTR_ALPHA, self.current_alpha)

        # Kieu net: neu user khong doi combo_style -> GI NGUYEN pattern goc
        # (giup giu ven "2,2" cua DOT, "4,4" cua DASH, hoac chuoi phuc tap khac).
        current_style = self.combo_style.currentText()
        if current_style == self._loaded_style:
            pass  # khong dong model['dashes']
        elif current_style == LINE_STYLE_DASH:
            model.put(ATTR_DASHES, "4,4")
        elif current_style == LINE_STYLE_DOT:
            model.put(ATTR_DASHES, "2,2")
        else:  # LINE_STYLE_SOLID
            model.remove(ATTR_DASHES)
