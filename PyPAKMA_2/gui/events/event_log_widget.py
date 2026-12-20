"""
Bang Event Log truc quan (ring buffer deque(maxlen=200)) lang nghe signal
`pme_engine.rule_fired(t, rule_id, summary)`.
"""
from __future__ import annotations

from collections import deque
from typing import Deque, Tuple

from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from util.i18n import tr


class EventLogWidget(QWidget):
    """Hien thi nhat ky cac luat da ban trong phien chay (gioi han 200 dong)."""

    def __init__(self, parent=None, maxlen: int = 200):
        super().__init__(parent)
        self._entries: Deque[Tuple[float, str, str]] = deque(maxlen=maxlen)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        top = QHBoxLayout()
        self.lbl_count = QLabel(tr("events.log_empty", "0 events"), self)
        self.btn_clear = QPushButton(tr("events.btn_clear_log", "Clear"), self)
        self.btn_clear.clicked.connect(self.clear)
        top.addWidget(self.lbl_count)
        top.addStretch()
        top.addWidget(self.btn_clear)
        layout.addLayout(top)

        self.view = QPlainTextEdit(self)
        self.view.setReadOnly(True)
        self.view.setMaximumBlockCount(maxlen)
        layout.addWidget(self.view, 1)

    def append_event(self, t: float, rule_id: str, summary: str) -> None:
        self._entries.append((float(t), str(rule_id), str(summary)))
        self.view.appendPlainText(f"t={t:.2f}s  [{rule_id}]  {summary}")
        self.lbl_count.setText(
            tr("events.log_count", "{n} event(s)").format(n=len(self._entries))
        )

    def clear(self) -> None:
        self._entries.clear()
        self.view.clear()
        self.lbl_count.setText(tr("events.log_empty", "0 events"))

    def retranslate_ui(self) -> None:
        """Cập nhật nhãn số sự kiện và nút xóa khi đổi ngôn ngữ."""
        self.btn_clear.setText(tr("events.btn_clear_log", "Clear"))
        if not self._entries:
            self.lbl_count.setText(tr("events.log_empty", "0 events"))
        else:
            self.lbl_count.setText(
                tr("events.log_count", "{n} event(s)").format(n=len(self._entries))
            )

    def entries(self):
        return list(self._entries)

