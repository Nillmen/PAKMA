"""
Widget chon gan ket dai luong vo huong kieu PAKMA 2002 (Co dinh / Bien Model * Factor + Goc).

Dung chung cho cac sheet vo huong (kich thuoc, goc xoay, dong ho do, diem mut P2)
ma KHONG thay doi dinh dang luu tru .pap (tu bien dich ngam ra chuoi term).
"""
from typing import Iterable, Optional, Sequence
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QWidget

from gui.input.number_line_edit import make_number_validator
from util.animation_binding import (
    MODE_FIXED, MODE_VARIABLE, ScalarBinding,
    build_scalar_binding, parse_scalar_binding,
)
from util.i18n import tr
from util.math_util import format_number


class SimpleScalarBindingRow(QWidget):
    """Hang chon: (Co dinh | Bien Model) + He so (Factor) + Gia tri/Goc (Offset)."""

    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._syncing = False
        self._variables: list[str] = []

        self.combo_source = QComboBox(self)
        self.combo_source.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo_source.setMinimumWidth(110)

        self.lbl_mul = QLabel("×", self)
        self.edit_factor = QLineEdit(self)
        self.edit_factor.setFixedWidth(64)
        self.edit_factor.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.edit_factor.setValidator(make_number_validator(self.edit_factor, "float"))
        self.edit_factor.setPlaceholderText("1")
        self.edit_factor.setText("1")

        self.lbl_plus = QLabel("+", self)
        self.edit_offset = QLineEdit(self)
        self.edit_offset.setFixedWidth(74)
        self.edit_offset.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.edit_offset.setValidator(make_number_validator(self.edit_offset, "float"))
        self.edit_offset.setPlaceholderText("0")

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        lay.addWidget(self.combo_source, 1)
        lay.addWidget(self.lbl_mul)
        lay.addWidget(self.edit_factor)
        lay.addWidget(self.lbl_plus)
        lay.addWidget(self.edit_offset)

        self.set_variables(())
        self.combo_source.currentIndexChanged.connect(self._on_changed)
        self.edit_factor.textEdited.connect(self._on_changed)
        self.edit_offset.textEdited.connect(self._on_changed)
        self._update_state()

    def set_variables(self, var_names: Sequence[str]):
        current = self.variable_name()
        self._variables = [str(v).strip() for v in var_names if str(v).strip()]
        self._syncing = True
        try:
            self.combo_source.clear()
            self.combo_source.addItem(tr("dialog.binding_fixed", "(Fixed)"), "")
            for v in self._variables:
                self.combo_source.addItem(f"{tr('dialog.binding_var_prefix', 'Var:')} {v}", v)
            idx = self.combo_source.findData(current) if current else 0
            self.combo_source.setCurrentIndex(max(idx, 0))
        finally:
            self._syncing = False
        self._update_state()

    def variable_name(self) -> str:
        return str(self.combo_source.currentData() or "").strip()

    def _float_of(self, edit: QLineEdit, default: float) -> float:
        txt = edit.text().strip()
        if not txt:
            return default
        try:
            return float(txt.replace(",", "."))
        except ValueError:
            return default

    def binding(self) -> ScalarBinding:
        var = self.variable_name()
        if not var:
            return ScalarBinding(MODE_FIXED, self._float_of(self.edit_offset, 0.0))
        return ScalarBinding(
            MODE_VARIABLE,
            offset=self._float_of(self.edit_offset, 0.0),
            var_name=var,
            factor=self._float_of(self.edit_factor, 1.0),
        )

    def term(self) -> str:
        return build_scalar_binding(self.binding())

    def set_term(self, term_text: str, known_vars: Optional[Iterable[str]] = None) -> bool:
        vars_pool = list(known_vars) if known_vars is not None else self._variables
        parsed = parse_scalar_binding(term_text, vars_pool)
        if parsed is None:
            return False
        self._syncing = True
        try:
            if parsed.is_fixed:
                self.combo_source.setCurrentIndex(0)
                self.edit_factor.setText("1")
                self.edit_offset.setText(format_number(parsed.offset))
            else:
                idx = self.combo_source.findData(parsed.var_name)
                if idx < 0:
                    return False
                self.combo_source.setCurrentIndex(idx)
                self.edit_factor.setText(format_number(parsed.factor))
                self.edit_offset.setText(format_number(parsed.offset))
        finally:
            self._syncing = False
        self._update_state()
        return True

    def _on_changed(self, *_args):
        self._update_state()
        if not self._syncing:
            self.changed.emit()

    def _update_state(self):
        is_var = bool(self.variable_name())
        self.lbl_mul.setVisible(is_var)
        self.edit_factor.setVisible(is_var)
        self.lbl_plus.setVisible(is_var)
        self.edit_offset.setToolTip(
            tr("dialog.binding_offset_tip", "Base offset added to Variable × Factor.")
            if is_var
            else tr("dialog.binding_fixed_tip", "Fixed numeric value.")
        )

