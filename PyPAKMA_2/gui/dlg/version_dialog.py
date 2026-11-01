"""
Cửa sổ Lịch sử Cập nhật & Phiên bản PyPAKMA (VersionHistoryDialog).
Danh sách phiên bản được nhóm theo bản lớn 0.x; danh sách thả xuống (mục con)
chỉ liệt kê các bản nhỏ 0.x.y thực sự tồn tại - bản lớn chỉ có một bản nhỏ
thì hiển thị phẳng, không có mục con.
Nội dung bên phải phân hai cấp:
  - Bản lớn 0.x (có nhiều bản nhỏ): trang TỔNG QUAN - tóm tắt từng bản nhỏ
    trong tuần, không đi vào chi tiết từng mục thay đổi.
  - Bản nhỏ 0.x.y: nội dung CHI TIẾT của bản phát hành đó (Added, Changed,
    Fixed, Known Issues).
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

from util.resource_manager import get_icon, load_stylesheet, scale_css_font_sizes
from util.constants import Icons, FILE_DIALOG_QSS
from util.i18n import tr
from util.app_version import changelog_dir


class VersionHistoryDialog(QDialog):
    """Hộp thoại hiển thị lịch sử cập nhật và các bản phát hành của PyPAKMA."""
    _active_window: Optional["VersionHistoryDialog"] = None

    ROLE_VERSION = Qt.ItemDataRole.UserRole
    ROLE_MAJOR = Qt.ItemDataRole.UserRole + 1
    ROLE_FALLBACK_VERSION = Qt.ItemDataRole.UserRole + 2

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

        # Mặc định mở trang TỔNG QUAN của nhóm bản lớn đang hiện hành (bản lớn
        # nhiều bản nhỏ); nếu được chỉ định cụ thể thì mở thẳng chi tiết bản nhỏ.
        if initial_version:
            self.select_version(initial_version)
        else:
            current_group = next(
                (g for g in self._group_versions()
                 if any(r.get("is_current", False) for r in g["releases"])),
                None)
            if current_group and len(current_group["releases"]) > 1:
                self.select_major(current_group["major"])
            elif self.versions_data:
                self.select_version(self.versions_data[0]["version"])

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
        """Đường dẫn đến thư mục changelog/ (dùng chung với util.app_version)."""
        return changelog_dir()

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
        lbl_title = QLabel(tr("version.release_notes", "Release Notes"), self)
        # Kieu gan lien (inline) cung dung px co dinh nen khong theo co chu
        # -> cho qua scale_css_font_sizes nhu cac file .qss.
        lbl_title.setStyleSheet(scale_css_font_sizes(
            "font-weight: bold; font-size: 15px; color: #0f172a;"))
        lbl_sub = QLabel(tr("version.history_subtitle", "PyPAKMA - Lịch sử phiên bản"), self)
        lbl_sub.setStyleSheet(scale_css_font_sizes("font-size: 11px; color: #64748b;"))
        title_vbox.addWidget(lbl_title)
        title_vbox.addWidget(lbl_sub)
        header_bar.addLayout(title_vbox)

        header_bar.addStretch()

        # Nút zoom chữ A- / A+ (34px là sàn gọn; KHÔNG đặtFixedWidth vì QSS cho
        # QPushButton padding rộng -> chữ "A-" cần ~52px, ép 34px là bị cắt).
        self.btn_zoom_out = QPushButton("A-", self)
        self.btn_zoom_out.setToolTip(tr("version.zoom_out_tip", "Decrease text size"))
        self.btn_zoom_out.setMinimumWidth(34)
        self.btn_zoom_out.clicked.connect(lambda: self._adjust_font(-1))
        header_bar.addWidget(self.btn_zoom_out)

        self.btn_zoom_in = QPushButton("A+", self)
        self.btn_zoom_in.setToolTip(tr("version.zoom_in_tip", "Increase text size"))
        self.btn_zoom_in.setMinimumWidth(34)
        self.btn_zoom_in.clicked.connect(lambda: self._adjust_font(1))
        header_bar.addWidget(self.btn_zoom_in)

        # Nút Đóng
        btn_close = QPushButton(tr("common.close", "Close"), self)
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

    def _group_versions(self) -> List[Dict[str, Any]]:
        """Nhóm danh sách phiên bản theo bản lớn (0.x), giữ nguyên thứ tự gốc."""
        groups: List[Dict[str, Any]] = []
        index: Dict[str, Dict[str, Any]] = {}
        for ver_info in self.versions_data:
            ver = str(ver_info.get("version", ""))
            parts = ver.split(".")
            major = ".".join(parts[:2]) if len(parts) >= 2 else ver
            group = index.get(major)
            if group is None:
                group = {"major": major, "releases": []}
                index[major] = group
                groups.append(group)
            group["releases"].append(ver_info)
        return groups

    def _populate_tree(self):
        """Điền danh sách phiên bản theo nhóm bản lớn vào TreeWidget."""
        self.tree_widget.clear()
        if not self.versions_data:
            empty_item = QTreeWidgetItem(self.tree_widget)
            empty_item.setText(0, tr("version.no_data", "No version data yet"))
            empty_item.setDisabled(True)
            return

        for group in self._group_versions():
            releases = group["releases"]
            major = group["major"]
            newest = releases[0]
            week = newest.get("week", 0)
            newest_ver = str(newest.get("version", ""))
            major_is_current = any(v.get("is_current", False) for v in releases)
            tag_current = f" {tr('version.current', '[Current]')}" if major_is_current else ""

            major_item = QTreeWidgetItem(self.tree_widget)
            major_item.setData(0, self.ROLE_MAJOR, major)
            major_item.setData(0, self.ROLE_FALLBACK_VERSION, newest_ver)
            major_item.setToolTip(0, newest.get("title", ""))

            if len(releases) <= 1:
                # Bản lớn chỉ có một bản nhỏ: hiển thị phẳng, không có dropdown.
                date_str = newest.get("release_date", "")
                week_label = tr("version.week", "Week {week}", week=week)
                major_item.setText(0, f"v{newest_ver}{tag_current} — {week_label} ({date_str})")
                major_item.setData(0, self.ROLE_VERSION, newest_ver)
            else:
                # Có nhiều bản nhỏ: dropdown liệt kê các bản 0.x.y.
                week_label = tr("version.week", "Week {week}", week=week)
                so_ban = tr("version.count", "{count} releases", count=len(releases))
                major_item.setText(0, f"v{major}{tag_current} — {week_label} ({so_ban})")

            if major_is_current:
                self._bold_item(major_item)

            if len(releases) > 1:
                for ver_info in releases:
                    ver = str(ver_info.get("version", ""))
                    date_str = ver_info.get("release_date", "")
                    child = QTreeWidgetItem(major_item)
                    child.setData(0, self.ROLE_VERSION, ver)
                    child.setText(0, f"v{ver} — {date_str}")
                    child.setToolTip(0, ver_info.get("title", ""))
                    if ver_info.get("is_current", False):
                        child.setText(0, f"v{ver} — {date_str} {tr('version.current', '[Current]')}")
                        self._bold_item(child)

            major_item.setExpanded(major_is_current)

    @staticmethod
    def _bold_item(item: QTreeWidgetItem):
        font = item.font(0)
        font.setBold(True)
        item.setFont(0, font)

    def _iter_tree_items(self):
        """Duyệt mọi mục (kể cả mục con) trong TreeWidget."""
        for i in range(self.tree_widget.topLevelItemCount()):
            top = self.tree_widget.topLevelItem(i)
            yield top
            for j in range(top.childCount()):
                yield top.child(j)

    def _on_tree_item_clicked(self, item: QTreeWidgetItem, column: int):
        """Mục con/bản phẳng -> chi tiết bản nhỏ; mục bản lớn -> trang tổng quan."""
        ver = item.data(0, self.ROLE_VERSION)
        if ver:
            self.select_version(ver)
            return
        major = item.data(0, self.ROLE_MAJOR)
        if major and item.childCount() > 0:
            self.select_major(major)
            return
        fallback = item.data(0, self.ROLE_FALLBACK_VERSION)
        if fallback:
            self.select_version(fallback)

    def select_major(self, major: str):
        """Hiển thị trang TỔNG QUAN của một bản lớn 0.x (gộp các bản nhỏ bên trong)."""
        group = next((g for g in self._group_versions() if g["major"] == major), None)
        if group is None:
            self.browser.setHtml(
                f"<div style='color: #ef4444; padding: 20px;'>"
                f"Không tìm thấy nhóm phiên bản <b>v{major}</b>.</div>")
            return
        self.browser.setHtml(self._render_major_overview(group))
        bar = self.browser.verticalScrollBar()
        if bar is not None:
            bar.setValue(0)
        self._sync_major_selection(major)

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
        bar = self.browser.verticalScrollBar()
        if bar is not None:
            bar.setValue(0)

        # 4. Đồng bộ chọn trên TreeWidget
        self._sync_tree_selection(version_code)

    def _sync_tree_selection(self, version_code: str):
        """Chọn đúng mục phiên bản trong cây (mục con hoặc mục phẳng)."""
        for item in self._iter_tree_items():
            if item.data(0, self.ROLE_VERSION) == version_code:
                parent = item.parent()
                if parent is not None:
                    parent.setExpanded(True)
                self.tree_widget.setCurrentItem(item)
                item.setSelected(True)
                break

    def _sync_major_selection(self, major: str):
        """Chọn đúng mục BẢN LỚN (0.x) trong cây."""
        for i in range(self.tree_widget.topLevelItemCount()):
            item = self.tree_widget.topLevelItem(i)
            if item.data(0, self.ROLE_MAJOR) == major:
                item.setExpanded(True)
                self.tree_widget.setCurrentItem(item)
                item.setSelected(True)
                break

    def _render_major_overview(self, group: Dict[str, Any]) -> str:
        """Kết xuất trang TỔNG QUAN của một bản lớn 0.x.

        Chỉ tóm tắt: mỗi bản nhỏ một thẻ gồm tiêu đề, mô tả ngắn và các điểm
        nhấn. Nội dung chi tiết (Added/Changed/Fixed/Known Issues) được để lại
        cho trang của từng bản nhỏ 0.x.y.
        """
        releases = group.get("releases") or []
        major = group.get("major", "")
        if not releases:
            return "<p style='padding:20px;'>Chưa có dữ liệu phiên bản.</p>"

        newest, oldest = releases[0], releases[-1]
        count = len(releases)
        week = newest.get("week", "")
        date_new = newest.get("release_date", "")
        date_old = oldest.get("release_date", "")
        date_span = date_new if date_old == date_new else f"{date_old} → {date_new}"
        is_current = any(r.get("is_current", False) for r in releases)
        badge_current = (
            '<span style="background-color: #2563eb; color: #ffffff; padding: 2px 8px; '
            'border-radius: 4px; font-size: 11px; font-weight: 600; margin-left: 8px;">CURRENT</span>'
            if is_current else "")

        html = [f"""
            <div style="border-bottom: 2px solid #e2e8f0; padding-bottom: 14px; margin-bottom: 16px;">
                <div style="color: #64748b; font-size: 11px; font-weight: bold; text-transform: uppercase; letter-spacing: 0.5px;">
                    TUẦN {week} • {count} BẢN NHỎ • {date_span}
                </div>
                <h1 style="color: #0f172a; font-size: 20px; margin: 4px 0 8px 0; font-family: 'Segoe UI', Arial, sans-serif;">
                    PyPAKMA — v{major} {badge_current}
                </h1>
                <div style="background-color: #f8fafc; border-left: 4px solid #3b82f6; padding: 10px 14px; border-radius: 4px; color: #334155; font-size: 13px; line-height: 1.5;">
                    <b>Tổng quan nhóm v{major}</b><br>
                    Nhóm này gồm {count} bản phát hành trong tuần {week}, mỗi bản là một bước cải tiến vừa phải.
                    Dưới đây là tóm tắt từng bản; chọn một bản ở cột bên trái để xem chi tiết đầy đủ
                    (thêm mới / cải tiến / sửa lỗi / tồn đọng).
                </div>
            </div>
            """]

        for rel in releases:
            ver = str(rel.get("version", ""))
            date_str = rel.get("release_date", "")
            tag_current = (
                ' <span style="color: #2563eb; font-weight: 600;">[Hiện tại]</span>'
                if rel.get("is_current", False) else "")
            hl_items = "".join(
                f'<li style="margin-bottom: 2px;">{hl}</li>'
                for hl in (rel.get("highlights") or [])
            )
            hl_block = (
                '<div style="color: #64748b; font-size: 10.5px; font-weight: bold; '
                'text-transform: uppercase; letter-spacing: 0.5px; margin: 8px 0 3px 0;">Điểm nhấn</div>'
                '<ul style="margin: 0 0 0 16px; padding-left: 0; font-size: 12px; '
                f'color: #334155; line-height: 1.55;">{hl_items}</ul>'
                if hl_items else "")

            html.append(f"""
            <div style="border: 1px solid #e2e8f0; border-left: 4px solid #93c5fd; border-radius: 6px; padding: 10px 14px; margin-bottom: 10px; background-color: #ffffff;">
                <div style="color: #64748b; font-size: 11px; font-weight: bold; letter-spacing: 0.4px;">
                    v{ver} • {date_str}{tag_current}
                </div>
                <div style="color: #0f172a; font-size: 13.5px; font-weight: 600; margin: 3px 0 5px 0;">
                    {rel.get('title', '')}
                </div>
                <div style="color: #334155; font-size: 12.5px; line-height: 1.55;">
                    {rel.get('summary', '')}
                </div>
                {hl_block}
            </div>
            """)

        return "\n".join(html)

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
                    PyPAKMA — v{ver_info.get('version', '')} {badge_current}
                </h1>
                <div style="background-color: #f8fafc; border-left: 4px solid #3b82f6; padding: 10px 14px; border-radius: 4px; color: #334155; font-size: 13px; line-height: 1.5;">
                    <b>{ver_info.get('title', '')}</b><br>
                    {ver_info.get('summary', '')}
                </div>
                {self._render_highlights(ver_info)}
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

    @staticmethod
    def _render_highlights(ver_info: Dict[str, Any]) -> str:
        """Khối "Điểm nhấn" nhỏ nằm dưới phần tóm tắt bản phát hành."""
        highlights = ver_info.get("highlights") or []
        if not highlights:
            return ""
        items = "".join(
            f'<li style="margin-bottom: 3px;">{hl}</li>' for hl in highlights
        )
        return (
            '<div style="margin-top: 10px; padding-left: 4px;">'
            '<div style="color: #64748b; font-size: 11px; font-weight: bold; text-transform: uppercase; '
            'letter-spacing: 0.5px; margin-bottom: 4px;">Điểm nhấn</div>'
            '<ul style="margin: 0 0 0 18px; padding-left: 0; font-size: 12.5px; color: #334155; line-height: 1.55;">'
            f'{items}</ul></div>'
        )

    def _adjust_font(self, delta: int):
        """Phóng to hoặc thu nhỏ cỡ chữ."""
        self.font_zoom += delta
        font = self.browser.font()
        new_size = max(9, min(22, font.pointSize() + delta))
        font.setPointSize(new_size)
        self.browser.setFont(font)
