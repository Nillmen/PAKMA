"""
Cửa sổ Lịch sử Cập nhật & Phiên bản PyPAKMA 2.0 (VersionHistoryDialog).
Hiển thị danh sách các phiên bản từ 1.0.0 đến 1.7.0 (skip 1.6.x),
phân loại Added, Changed, Fixed, Known Issues và chi tiết kỹ thuật.
"""
import os
import json
import re
from typing import Optional, List, Dict, Any

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QSplitter, QWidget,
    QTreeWidget, QTreeWidgetItem, QTextBrowser, QPushButton,
    QLabel, QFrame, QApplication
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon

from util.resource_manager import get_icon, load_stylesheet
from util.constants import Icons, FILE_DIALOG_QSS
from util.i18n import tr


class VersionHistoryDialog(QDialog):
    """Hộp thoại hiển thị lịch sử cập nhật và các bản phát hành của PyPAKMA 2.0."""
    _active_window: Optional["VersionHistoryDialog"] = None

    def __init__(self, parent=None, initial_version: Optional[str] = None):
        super().__init__(parent)
        self.setWindowTitle(tr("version.title", "Versions"))
        self.resize(900, 620)

        # Áp dụng stylesheet hệ thống
        app = QApplication.instance()
        if app and not app.styleSheet():
            css = load_stylesheet(FILE_DIALOG_QSS)
            if css:
                self.setStyleSheet(css)

        self.changelog_dir = self._resolve_changelog_dir()
        self.versions_data = self._load_versions_json()
        self.font_zoom = 0

        self._build_ui()
        self._populate_tree()

        # Chọn phiên bản đầu tiên (mới nhất) hoặc phiên bản chỉ định
        target_ver = initial_version or (self.versions_data[0]["version"] if self.versions_data else None)
        if target_ver:
            self.select_version(target_ver)

    @classmethod
    def open_versions(cls, parent=None, initial_version: Optional[str] = None):
        """Mở cửa sổ Version History (tái sử dụng nếu đã mở)."""
        if cls._active_window is not None:
            try:
                cls._active_window.activateWindow()
                cls._active_window.raise_()
                if initial_version:
                    cls._active_window.select_version(initial_version)
                return cls._active_window
            except Exception:
                cls._active_window = None

        dlg = cls(parent, initial_version=initial_version)
        cls._active_window = dlg
        dlg.show()
        return dlg

    def closeEvent(self, event):
        if VersionHistoryDialog._active_window == self:
            VersionHistoryDialog._active_window = None
        super().closeEvent(event)

    def _resolve_changelog_dir(self) -> str:
        """Đường dẫn đến thư mục changelog/."""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
        return os.path.join(root_dir, "changelog")

    def _load_versions_json(self) -> List[Dict[str, Any]]:
        """Nạp danh sách phiên bản từ changelog/versions.json."""
        json_path = os.path.join(self.changelog_dir, "versions.json")
        if not os.path.exists(json_path):
            return []
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("versions", [])
        except Exception as e:
            print(f"[VersionHistoryDialog] Error reading versions.json: {e}")
            return []

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(10)

        # --- Header bar ---
        header_bar = QHBoxLayout()
        header_bar.setSpacing(8)

        title_vbox = QVBoxLayout()
        title_vbox.setSpacing(2)
        lbl_title = QLabel("Release Notes", self)
        lbl_title.setStyleSheet("font-weight: bold; font-size: 15px; color: #0f172a;")
        lbl_sub = QLabel("PyPAKMA 2.0 Version History", self)
        lbl_sub.setStyleSheet("font-size: 11px; color: #64748b;")
        title_vbox.addWidget(lbl_title)
        title_vbox.addWidget(lbl_sub)
        header_bar.addLayout(title_vbox)

        header_bar.addStretch()

        # Nút zoom chữ A- / A+
        self.btn_zoom_out = QPushButton("A-", self)
        self.btn_zoom_out.setToolTip("Thu nhỏ cỡ chữ")
        self.btn_zoom_out.setFixedWidth(34)
        self.btn_zoom_out.clicked.connect(lambda: self._adjust_font(-1))
        header_bar.addWidget(self.btn_zoom_out)

        self.btn_zoom_in = QPushButton("A+", self)
        self.btn_zoom_in.setToolTip("Phóng to cỡ chữ")
        self.btn_zoom_in.setFixedWidth(34)
        self.btn_zoom_in.clicked.connect(lambda: self._adjust_font(1))
        header_bar.addWidget(self.btn_zoom_in)

        # Nút Đóng
        btn_close = QPushButton("Close", self)
        btn_close.clicked.connect(self.close)
        header_bar.addWidget(btn_close)

        root_layout.addLayout(header_bar)

        # --- Splitter (Trái: Danh sách phiên bản, Phải: Chi tiết Markdown/HTML) ---
        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        splitter.setChildrenCollapsible(False)

        # Cột trái: TreeWidget danh sách phiên bản
        left_widget = QWidget(splitter)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(6)

        self.tree_widget = QTreeWidget(left_widget)
        self.tree_widget.setHeaderHidden(True)
        self.tree_widget.setIndentation(14)
        self.tree_widget.setAnimated(True)
        self.tree_widget.itemClicked.connect(self._on_tree_item_clicked)
        left_layout.addWidget(self.tree_widget)

        splitter.addWidget(left_widget)

        # Cột phải: QTextBrowser hiển thị nội dung bản phát hành
        right_widget = QWidget(splitter)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.browser = QTextBrowser(right_widget)
        self.browser.setOpenLinks(False)
        self.browser.setStyleSheet("""
            QTextBrowser {
                background-color: #ffffff;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 18px 24px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        right_layout.addWidget(self.browser)

        splitter.addWidget(right_widget)

        splitter.setStretchFactor(0, 32)
        splitter.setStretchFactor(1, 68)

        root_layout.addWidget(splitter, 1)

    def _populate_tree(self):
        """Điền danh sách phiên bản vào TreeWidget."""
        self.tree_widget.clear()
        if not self.versions_data:
            empty_item = QTreeWidgetItem(self.tree_widget)
            empty_item.setText(0, "Chưa có dữ liệu phiên bản")
            empty_item.setDisabled(True)
            return

        for ver_info in self.versions_data:
            ver = ver_info.get("version", "")
            week = ver_info.get("week", 0)
            date_str = ver_info.get("release_date", "")
            is_current = ver_info.get("is_current", False)

            item = QTreeWidgetItem(self.tree_widget)
            item.setData(0, Qt.ItemDataRole.UserRole, ver)

            # Tiêu đề hiển thị
            tag_current = " [Hiện tại]" if is_current else ""
            item.setText(0, f"v{ver}{tag_current} — Tuần {week} ({date_str})")
            if is_current:
                font = item.font(0)
                font.setBold(True)
                item.setFont(0, font)

            # Thêm các highlight làm mục con
            highlights = ver_info.get("highlights", [])
            for hl in highlights:
                sub_item = QTreeWidgetItem(item)
                sub_item.setText(0, f"• {hl}")
                sub_item.setData(0, Qt.ItemDataRole.UserRole, ver)
                sub_font = sub_item.font(0)
                sub_font.setPointSize(max(8, sub_font.pointSize() - 1))
                sub_item.setFont(0, sub_font)

            item.setExpanded(is_current)

    def _on_tree_item_clicked(self, item: QTreeWidgetItem, column: int):
        ver = item.data(0, Qt.ItemDataRole.UserRole)
        if ver:
            self.select_version(ver)

    def select_version(self, version_code: str):
        """Hiển thị nội dung chi tiết của một phiên bản."""
        # 1. Tìm thông tin trong versions.json
        ver_info = next((v for v in self.versions_data if v.get("version") == version_code), None)
        if not ver_info:
            self.browser.setHtml(f"<div style='color: #ef4444; padding: 20px;'>Không tìm thấy phiên bản <b>{version_code}</b>.</div>")
            return

        # 2. Đọc file Markdown chi tiết
        rel_file = ver_info.get("file", f"releases/{version_code}.md")
        md_path = os.path.join(self.changelog_dir, rel_file)

        raw_md = ""
        if os.path.exists(md_path):
            try:
                with open(md_path, "r", encoding="utf-8") as f:
                    raw_md = f.read()
            except Exception as e:
                raw_md = f"Lỗi đọc tệp {rel_file}: {e}"
        else:
            raw_md = f"Tệp chi tiết `{rel_file}` chưa được tạo."

        # 3. Chuyển Markdown sang HTML chuyên nghiệp
        html_content = self._render_markdown_to_html(raw_md, ver_info)
        self.browser.setHtml(html_content)

        # 4. Đồng bộ chọn trên TreeWidget
        for i in range(self.tree_widget.topLevelItemCount()):
            top_item = self.tree_widget.topLevelItem(i)
            if top_item.data(0, Qt.ItemDataRole.UserRole) == version_code:
                self.tree_widget.setCurrentItem(top_item)
                top_item.setSelected(True)
                break

    def _render_markdown_to_html(self, md_text: str, ver_info: Dict[str, Any]) -> str:
        """Kết xuất Markdown sang HTML có các badge màu bắt mắt."""
        is_current = ver_info.get("is_current", False)
        badge_current = '<span style="background-color: #2563eb; color: #ffffff; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; margin-left: 8px;">CURRENT</span>' if is_current else ""

        html = [
            f"""
            <div style="border-bottom: 2px solid #e2e8f0; padding-bottom: 14px; margin-bottom: 18px;">
                <div style="color: #64748b; font-size: 11px; font-weight: bold; text-transform: uppercase; letter-spacing: 0.5px;">
                    TUẦN {ver_info.get('week', '')} • PHÁT HÀNH: {ver_info.get('release_date', '')}
                </div>
                <h1 style="color: #0f172a; font-size: 20px; margin: 4px 0 8px 0; font-family: 'Segoe UI', Arial, sans-serif;">
                    PyPAKMA 2.0 — v{ver_info.get('version', '')} {badge_current}
                </h1>
                <div style="background-color: #f8fafc; border-left: 4px solid #3b82f6; padding: 10px 14px; border-radius: 4px; color: #334155; font-size: 13px; line-height: 1.5;">
                    <b>{ver_info.get('title', '')}</b><br>
                    {ver_info.get('summary', '')}
                </div>
            </div>
            """
        ]

        # Xử lý các đoạn trong Markdown
        lines = md_text.splitlines()
        in_list = False

        for line in lines:
            line_str = line.strip()
            if not line_str or line_str.startswith("# ") or line_str.startswith("- **Tuần") or line_str.startswith("- **Ngày") or line_str.startswith("- **Trạng thái") or line_str == "---":
                continue

            # Header cấp 2
            if line_str.startswith("## "):
                if in_list:
                    html.append("</ul>")
                    in_list = False
                h2_text = line_str[3:].strip()
                html.append(f'<h2 style="color: #0f172a; font-size: 15px; border-bottom: 1px solid #cbd5e1; padding-bottom: 4px; margin-top: 18px; margin-bottom: 10px;">{h2_text}</h2>')
                continue

            # Header cấp 3 (Added, Changed, Fixed, Known Issues)
            if line_str.startswith("### "):
                if in_list:
                    html.append("</ul>")
                    in_list = False
                h3_text = line_str[4:].strip()

                # Phân loại màu badge không dùng emoji
                badge = ""
                if "Added" in h3_text or "Thêm mới" in h3_text:
                    badge = '<span style="background-color: #dcfce7; color: #15803d; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; margin-right: 6px;">ADDED</span>'
                elif "Changed" in h3_text or "Cải tiến" in h3_text:
                    badge = '<span style="background-color: #dbeafe; color: #1e40af; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; margin-right: 6px;">CHANGED</span>'
                elif "Fixed" in h3_text or "Sửa lỗi" in h3_text:
                    badge = '<span style="background-color: #fef3c7; color: #b45309; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; margin-right: 6px;">FIXED</span>'
                elif "Known Issues" in h3_text or "Tồn đọng" in h3_text:
                    badge = '<span style="background-color: #fee2e2; color: #b91c1c; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; margin-right: 6px;">KNOWN ISSUES</span>'

                html.append(f'<h3 style="color: #1e293b; font-size: 13.5px; margin-top: 14px; margin-bottom: 8px;">{badge} {h3_text}</h3>')
                continue

            # Mục danh sách
            if line_str.startswith("- ") or line_str.startswith("* "):
                if not in_list:
                    html.append('<ul style="margin: 4px 0 10px 18px; padding-left: 0; line-height: 1.6; font-size: 12.5px; color: #1e293b;">')
                    in_list = True
                item_content = line_str[2:].strip()
                # Highlight bold `**text**`
                item_content = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", item_content)
                item_content = re.sub(r"`([^`]+)`", r"<code style='background-color: #f1f5f9; padding: 1px 4px; border-radius: 3px; font-family: monospace;'>\1</code>", item_content)
                html.append(f'<li style="margin-bottom: 6px;">{item_content}</li>')
                continue

            # Dòng văn bản bình thường
            if in_list:
                html.append("</ul>")
                in_list = False

            para = line_str
            para = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", para)
            para = re.sub(r"`([^`]+)`", r"<code style='background-color: #f1f5f9; padding: 1px 4px; border-radius: 3px; font-family: monospace;'>\1</code>", para)
            html.append(f'<p style="font-size: 12.5px; line-height: 1.6; color: #334155; margin: 6px 0;">{para}</p>')

        if in_list:
            html.append("</ul>")

        return "\n".join(html)

    def _adjust_font(self, delta: int):
        """Phóng to hoặc thu nhỏ cỡ chữ."""
        self.font_zoom += delta
        font = self.browser.font()
        new_size = max(9, min(22, font.pointSize() + delta))
        font.setPointSize(new_size)
        self.browser.setFont(font)
