"""
Anh xa tu MultiImageSheet (nested trong MultiImageWidget.java).
Ke thua ImageDialogSheet, bo sung them nhom "Image matrix resource file"
cho phep chon file .ibe (zip archive chua chuoi sprite).
"""
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QPushButton
from gui.dlg.image_dialog_sheet import ImageDialogSheet
from gui.dlg.dialog_scroll_fit import fit_minimum_height
from gui.input.file_line_edit import FileLineEdit
from gui.input.formula_line_edit import FormulaLineEdit
from gui.util import file_dialog
from model.widget_model import WidgetModel
from util.constants import (
    GRP_IMAGE_MATRIX_RESOURCE, LBL_FILE, BTN_OPEN, FILE_FILTER_IBE,
    ATTR_ZIP_URL, ATTR_IMAGE_SIG_INDEX, ATTR_SCRIPT_SUFFIX,
)
from util.i18n import tr


class MultiImageSheet(ImageDialogSheet):
    """Tab Image cho MultiImageWidget: them ZIP archive URL (file .ibe) va chi so khung (index)."""

    def __init__(self, owner=None, title: str = "Image", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        # Bo tri nhom "Image matrix resource file" o duoi cung cua layout chinh
        box = self.create_sub_panel(
            tr('dialog.grp_image_matrix', GRP_IMAGE_MATRIX_RESOURCE)
        )
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)

        self.tf_zip_url = FileLineEdit(box)
        self.tf_zip_url.setMinimumHeight(24)
        self.btn_open = QPushButton(
            tr('dialog.btn_open', BTN_OPEN), box
        )
        fit_minimum_height(self.btn_open, 24)
        self.btn_open.clicked.connect(self._on_open_zip)

        row_btn = QHBoxLayout()
        row_btn.setContentsMargins(0, 0, 0, 0)
        row_btn.setSpacing(6)
        row_btn.addWidget(self.btn_open)
        row_btn.addStretch()

        self.edit_index = FormulaLineEdit(box, scope="animation")
        self.edit_index.setMinimumHeight(24)
        self.edit_index.setPlaceholderText(
            tr("formula.placeholder_num_or_formula", example="0, floor(t*10)...")
        )

        grid.addWidget(QLabel("URL:"), 0, 0)
        grid.addWidget(self.tf_zip_url, 0, 1)
        grid.addWidget(QLabel(tr('dialog.lbl_file', LBL_FILE) + ":"), 1, 0)
        grid.addLayout(row_btn, 1, 1)
        grid.addWidget(QLabel(tr('sheets.frame_index', "Frame index:")), 2, 0)
        grid.addWidget(self.edit_index, 2, 1)

        # Them vao layout cua ImageDialogSheet (layout da ton tai)
        self.layout().addWidget(box)

        # FileLineEdit chi tham gia Save Guard (is_valid), edit_index bat Input Assistance.
        self.register_validation_target(self.tf_zip_url)
        self.register_input_target(self.edit_index)

    # ------------------------------------------------------------------
    def _on_open_zip(self):
        file_path, _ = file_dialog.get_open_file_name(
            self,
            tr('dialog.choose_ibe', "Choose image matrix resource file"),
            tr('dialog.ibe_filter', FILE_FILTER_IBE),
            hint=self.tf_zip_url.text().strip()
        )
        if file_path:
            self.tf_zip_url.setText(file_path)

    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        self.bind_formula_contexts()
        url = model.get_string(ATTR_ZIP_URL, "")
        self.tf_zip_url.setText(url or "")
        idx_script = model.get_string(ATTR_IMAGE_SIG_INDEX + ATTR_SCRIPT_SUFFIX, "")
        if idx_script:
            self.edit_index.setText(idx_script)
        else:
            self.edit_index.setText(str(model.get_int(ATTR_IMAGE_SIG_INDEX, 0)))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        url = self.tf_zip_url.text().strip()
        if url:
            model.put(ATTR_ZIP_URL, url)
        else:
            model.remove(ATTR_ZIP_URL)

        idx_txt = self.edit_index.text().strip()
        script_key = ATTR_IMAGE_SIG_INDEX + ATTR_SCRIPT_SUFFIX
        if not idx_txt:
            model.put(ATTR_IMAGE_SIG_INDEX, 0)
            model.remove(script_key)
        else:
            try:
                model.put(ATTR_IMAGE_SIG_INDEX, max(0, int(float(idx_txt.replace(",", ".")))))
                model.remove(script_key)
            except ValueError:
                model.put(script_key, idx_txt)
