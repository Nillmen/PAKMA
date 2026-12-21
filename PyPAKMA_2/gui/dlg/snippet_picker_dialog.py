"""
Hop thoai Thu vien mau PASCL (Snippet Gallery - Phan H-G1).
Doc danh sach mau tu `resources/snippets/pascl_snippets.json`, ho tro loc theo nhom,
xem truoc ma va tu dong chen `include "lib/pakma_events.inc";` neu chua co.
"""
from __future__ import annotations

import json
import os
import re
from typing import Dict, List, Optional

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from util.i18n import tr

_SNIPPETS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "resources",
    "snippets",
    "pascl_snippets.json",
)


def load_pascl_snippets(path: Optional[str] = None) -> List[Dict[str, str]]:
    """Doc danh sach snippet PASCL tu JSON."""
    target = path or _SNIPPETS_PATH
    try:
        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [item for item in data if isinstance(item, dict)] if isinstance(data, list) else []
    except Exception:
        return []


def ensure_include_line(source: str, include_path: str) -> str:
    """Them `include "<include_path>";` len dau `source` neu chua co."""
    inc = (include_path or "").strip()
    if not inc:
        return source
    pattern = re.compile(r'include\s+"[^"]*' + re.escape(os.path.basename(inc)) + r'"', re.IGNORECASE)
    if pattern.search(source or ""):
        return source
    header = f'include "{inc}";\n'
    return header + (source or "")


def substitute_snippet_widgets(
    code: str,
    widgets_by_kind: Optional[Dict[str, List[str]]] = None,
) -> str:
    """The ten widget gia (<ButtonWidget1>, <TextWidget1>...) bang ten widget that
    dang co tren canvas (giu nguyen placeholder neu canvas chua co loai tuong ung)."""
    if not code or not widgets_by_kind:
        return code

    def _pick(kind: str, idx: int) -> Optional[str]:
        pool = widgets_by_kind.get(kind) or []
        if 0 <= idx < len(pool):
            return pool[idx]
        return pool[0] if (idx == 0 and pool) else None

    replacements = {
        "<ButtonWidget1>": _pick("button", 0),
        "<Scrollbar1>": _pick("scrollbar", 0),
        "<TextWidget1>": _pick("text", 0),
        "<TextWidget2>": _pick("text", 1),
        "<RectWidget1>": _pick("rect", 0),
        "<RectWidget2>": _pick("rect", 1),
        "<OvalWidget1>": _pick("oval", 0),
    }
    out = code
    for placeholder, real_name in replacements.items():
        if real_name and placeholder in out:
            out = out.replace(placeholder, f"<{real_name}>")
    return out


class SnippetPickerDialog(QDialog):
    """Hop thoai chon mau PASCL de chen vao ScriptView."""

    def __init__(
        self,
        parent=None,
        snippets: Optional[List[Dict[str, str]]] = None,
        widgets_by_kind: Optional[Dict[str, List[str]]] = None,
    ):
        super().__init__(parent)
        raw_snippets = snippets if snippets is not None else load_pascl_snippets()
        self._widgets_by_kind = widgets_by_kind or {}
        self._snippets = []
        for s in raw_snippets:
            copied = dict(s)
            copied["code"] = substitute_snippet_widgets(copied.get("code", ""), self._widgets_by_kind)
            self._snippets.append(copied)
        self.selected_snippet: Optional[Dict[str, str]] = None

        self.setWindowTitle(tr("script.snippet_title", "Insert PASCL Snippet"))
        self.resize(620, 400)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_COMPACT
        configure_dialog_window(self, mode=WINDOW_MODE_COMPACT, modal=True)

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        top = QHBoxLayout()
        top.addWidget(QLabel(tr("script.snippet_group", "Category:"), self))
        self.cmb_group = QComboBox(self)
        self.cmb_group.addItem(tr("script.snippet_all", "All"), "")
        groups = sorted({s.get("group", "") for s in self._snippets if s.get("group")})
        for g in groups:
            self.cmb_group.addItem(g, g)
        self.cmb_group.currentIndexChanged.connect(self._refresh_list)
        top.addWidget(self.cmb_group, 1)
        root.addLayout(top)

        body = QHBoxLayout()
        self.list_widget = QListWidget(self)
        self.list_widget.currentRowChanged.connect(self._on_row_changed)
        self.list_widget.itemDoubleClicked.connect(lambda _it: self._accept_current())
        body.addWidget(self.list_widget, 2)

        right = QVBoxLayout()
        self.lbl_desc = QLabel("", self)
        self.lbl_desc.setWordWrap(True)
        right.addWidget(self.lbl_desc)

        self.preview = QPlainTextEdit(self)
        self.preview.setReadOnly(True)
        self.preview.setFont(QFont("Consolas", 10))
        right.addWidget(self.preview, 1)
        body.addLayout(right, 3)
        root.addLayout(body, 1)

        btns = QHBoxLayout()
        btns.addStretch()
        self.btn_cancel = QPushButton(tr("dialog.btn_cancel", "Cancel"), self)
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_insert = QPushButton(tr("script.btn_insert_snippet", "Insert"), self)
        self.btn_insert.setDefault(True)
        self.btn_insert.clicked.connect(self._accept_current)
        btns.addWidget(self.btn_cancel)
        btns.addWidget(self.btn_insert)
        root.addLayout(btns)

        self._filtered: List[Dict[str, str]] = []
        self._refresh_list()

    def _refresh_list(self) -> None:
        grp = self.cmb_group.currentData() or ""
        self._filtered = [s for s in self._snippets if not grp or s.get("group") == grp]
        self.list_widget.clear()
        for s in self._filtered:
            item = QListWidgetItem(f"[{s.get('group', '')}] {s.get('title', s.get('id', ''))}")
            self.list_widget.addItem(item)
        if self._filtered:
            self.list_widget.setCurrentRow(0)
        else:
            self.lbl_desc.setText("")
            self.preview.setPlainText("")

    def _on_row_changed(self, row: int) -> None:
        if 0 <= row < len(self._filtered):
            s = self._filtered[row]
            self.lbl_desc.setText(s.get("description", ""))
            self.preview.setPlainText(s.get("code", ""))
            self.btn_insert.setEnabled(True)
        else:
            self.btn_insert.setEnabled(False)

    def _accept_current(self) -> None:
        row = self.list_widget.currentRow()
        if 0 <= row < len(self._filtered):
            self.selected_snippet = self._filtered[row]
            self.accept()

