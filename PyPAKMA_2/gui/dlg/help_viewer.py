"""
Cua so Tra cuu Tai lieu Huong dan PyPAKMA 2.0 (DocumentViewerDialog).
Giao dien phan vung hien dai, ho tro cay danh muc, tim kiem tuc thi,
lich su dieu huong Back/Forward va lien ket cheo giua cac chu de.

Chuyen tu document/viewer_dialog.py sang gui/dlg/ (buoc 2): day la lop
trinh dien (PyQt6), khong thuoc tang du lieu cua package document.
"""
from typing import Optional, List, Dict
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QSplitter, QWidget,
    QLineEdit, QPushButton, QTreeWidget, QTreeWidgetItem,
    QTextBrowser, QLabel, QFrame, QApplication
)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QIcon, QFont

from util.resource_manager import get_icon, load_stylesheet
from util.constants import Icons, FILE_DIALOG_QSS
from util.i18n import tr, bind_text, bind_tip, I18nManager
from model.help_loader import DocumentManager
from model.help_models import DocTopic, DocCategory


def make_help_button(
    parent: Optional[QWidget],
    topic_id: Optional[str] = None,
    *,
    topic_resolver=None,
    widget_resolver=None,
) -> QPushButton:
    """Tao nut '? Huong dan' dung chung mo thang chu de tai lieu dung ngu canh."""
    btn = QPushButton(parent)
    btn.setObjectName("guideHelpBtn")
    btn.setAutoDefault(False)
    btn.setDefault(False)
    bind_text(btn, "common.btn_guide", "? Guide")
    bind_tip(btn, "common.tip_guide", "Open the corresponding guide in Documentation")

    def _on_clicked():
        if callable(topic_resolver):
            tid = topic_resolver()
            if tid:
                DocumentViewerDialog.open_documentation(parent=parent, initial_topic=tid)
                return
        if callable(widget_resolver):
            w = widget_resolver()
            if w is not None:
                DocumentViewerDialog.open_widget_doc(w, parent=parent)
                return
        DocumentViewerDialog.open_documentation(parent=parent, initial_topic=topic_id)

    btn.clicked.connect(_on_clicked)
    return btn


class DocumentViewerDialog(QDialog):
    """Cua so hien thi tai lieu huong dan nguoi dung."""
    _active_window: Optional["DocumentViewerDialog"] = None

    def __init__(self, parent=None, initial_topic_id: Optional[str] = None):
        super().__init__(parent)
        self.doc_mgr = DocumentManager.get_instance()
        self.history: List[str] = []
        self.history_index: int = -1
        self.current_topic_id: Optional[str] = None
        self.font_zoom: int = 0

        self.setWindowTitle(tr("doc.title", "Documents"))
        self.resize(960, 680)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_EXPANDABLE
        configure_dialog_window(self, mode=WINDOW_MODE_EXPANDABLE, modal=False)

        self._build_ui()
        self._populate_tree()

        if initial_topic_id and self.doc_mgr.get_topic(initial_topic_id):
            self.navigate_to_topic(initial_topic_id)
        else:
            self.show_home()

        # Dang ky dich lai + nap lai du lieu khi doi ngon ngu (hot-switch).
        I18nManager.get_instance().register_retranslate_target(self)

    def retranslate_ui(self):
        """Ap dung lai chuoi giao dien va nap lai du lieu tai lieu theo ngon ngu hien tai."""
        app_lang = I18nManager.get_instance().get_language()
        if self.doc_mgr.get_language() != app_lang:
            self.doc_mgr.set_language(app_lang)

        self.setWindowTitle(tr("doc.title", "Documents"))
        self.btn_back.setText(tr("doc.back", "Back"))
        self.btn_back.setToolTip(tr("doc.back", "Back"))
        self.btn_forward.setText(tr("doc.forward", "Forward"))
        self.btn_forward.setToolTip(tr("doc.forward", "Forward"))
        self.btn_home.setText(tr("doc.home", "Home"))
        self.btn_home.setToolTip(tr("doc.home_tooltip", "Overview"))
        self.btn_zoom_out.setToolTip(tr("doc.zoom_out", "Zoom out"))
        self.btn_zoom_in.setToolTip(tr("doc.zoom_in", "Zoom in"))
        self.btn_close.setText(tr("doc.close", "Close"))
        self.search_edit.setPlaceholderText(tr("doc.search_placeholder", "Search..."))

        self._populate_tree()
        if self.current_topic_id:
            self.navigate_to_topic(self.current_topic_id, record_history=False)
        else:
            self.show_home()
        self._on_search_text_changed(self.search_edit.text())

    @classmethod
    def open_documentation(cls, parent=None, initial_topic: Optional[str] = None):
        if cls._active_window is not None:
            try:
                cls._active_window.activateWindow()
                cls._active_window.raise_()
                if initial_topic:
                    cls._active_window.navigate_to_topic(initial_topic)
                return cls._active_window
            except Exception:
                cls._active_window = None

        dlg = cls(parent, initial_topic_id=initial_topic)
        cls._active_window = dlg
        dlg.show()
        return dlg

    @classmethod
    def open_widget_doc(cls, widget_or_name, parent=None):
        mgr = DocumentManager.get_instance()
        topic = mgr.get_topic_for_widget(widget_or_name)
        initial_id = topic.id if topic else "intro"
        return cls.open_documentation(parent=parent, initial_topic=initial_id)

    def closeEvent(self, event):
        if DocumentViewerDialog._active_window == self:
            DocumentViewerDialog._active_window = None
        super().closeEvent(event)

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(10)

        header_bar = QHBoxLayout()
        header_bar.setSpacing(6)

        self.btn_back = QPushButton(tr("doc.back", "Back"), self)
        self.btn_back.setToolTip(tr("doc.back", "Back"))
        self.btn_back.clicked.connect(self._go_back)
        self.btn_back.setEnabled(False)
        header_bar.addWidget(self.btn_back)

        self.btn_forward = QPushButton(tr("doc.forward", "Forward"), self)
        self.btn_forward.setToolTip(tr("doc.forward", "Forward"))
        self.btn_forward.clicked.connect(self._go_forward)
        self.btn_forward.setEnabled(False)
        header_bar.addWidget(self.btn_forward)

        self.btn_home = QPushButton(tr("doc.home", "Home"), self)
        self.btn_home.setToolTip(tr("doc.home_tooltip", "Overview"))
        self.btn_home.clicked.connect(self.show_home)
        header_bar.addWidget(self.btn_home)

        sep = QFrame(self)
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        header_bar.addWidget(sep)

        self.btn_zoom_out = QPushButton("A-", self)
        self.btn_zoom_out.setToolTip(tr("doc.zoom_out", "Zoom out"))
        # 34px chi la SAN: QSS cho QPushButton padding rong nen "A-" can ~41px,
        # ep fixedWidth(34) la cat chu ngay o co chu mac dinh (nhu VersionHistory).
        self.btn_zoom_out.setMinimumWidth(34)
        self.btn_zoom_out.clicked.connect(lambda: self._adjust_font(-1))
        header_bar.addWidget(self.btn_zoom_out)

        self.btn_zoom_in = QPushButton("A+", self)
        self.btn_zoom_in.setToolTip(tr("doc.zoom_in", "Zoom in"))
        self.btn_zoom_in.setMinimumWidth(34)
        self.btn_zoom_in.clicked.connect(lambda: self._adjust_font(1))
        header_bar.addWidget(self.btn_zoom_in)

        header_bar.addStretch()

        self.btn_close = QPushButton(tr("doc.close", "Close"), self)
        self.btn_close.clicked.connect(self.close)
        header_bar.addWidget(self.btn_close)

        root_layout.addLayout(header_bar)

        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        splitter.setChildrenCollapsible(False)

        left_panel = QWidget(splitter)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(8)

        self.search_edit = QLineEdit(left_panel)
        self.search_edit.setPlaceholderText(tr("doc.search_placeholder", "Search..."))
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.textChanged.connect(self._on_search_text_changed)
        left_layout.addWidget(self.search_edit)

        self.tree_widget = QTreeWidget(left_panel)
        self.tree_widget.setHeaderHidden(True)
        self.tree_widget.setIndentation(18)
        self.tree_widget.setAnimated(True)
        self.tree_widget.itemClicked.connect(self._on_tree_item_clicked)
        left_layout.addWidget(self.tree_widget, 1)

        splitter.addWidget(left_panel)

        right_panel = QWidget(splitter)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.browser = QTextBrowser(right_panel)
        self.browser.setObjectName("helpContentBrowser")
        self.browser.setOpenLinks(False)
        self.browser.anchorClicked.connect(self._on_anchor_clicked)
        right_layout.addWidget(self.browser, 1)

        splitter.addWidget(right_panel)

        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 7)

        root_layout.addWidget(splitter, 1)

    def _populate_tree(self):
        self.tree_widget.clear()
        categories = self.doc_mgr.get_categories()

        for cat in categories:
            cat_item = QTreeWidgetItem(self.tree_widget)
            cat_item.setText(0, cat.title)
            cat_item.setData(0, Qt.ItemDataRole.UserRole, f"cat:{cat.id}")
            font = cat_item.font(0)
            font.setBold(True)
            cat_item.setFont(0, font)

            if cat.icon:
                icon = get_icon(cat.icon)
                if not icon.isNull():
                    cat_item.setIcon(0, icon)

            for tid in cat.topic_ids:
                topic = self.doc_mgr.get_topic(tid)
                if topic:
                    top_item = QTreeWidgetItem(cat_item)
                    top_item.setText(0, topic.title)
                    top_item.setData(0, Qt.ItemDataRole.UserRole, f"topic:{topic.id}")
                    if topic.icon:
                        top_icon = get_icon(topic.icon)
                        if not top_icon.isNull():
                            top_item.setIcon(0, top_icon)

            cat_item.setExpanded(True)

    def _on_search_text_changed(self, text: str):
        query = text.strip().lower()
        if not query:
            for i in range(self.tree_widget.topLevelItemCount()):
                cat_item = self.tree_widget.topLevelItem(i)
                cat_item.setHidden(False)
                for j in range(cat_item.childCount()):
                    top_item = cat_item.child(j)
                    top_item.setHidden(False)
            return

        search_results = self.doc_mgr.search(query)
        matching_topic_ids = {topic.id for topic, score in search_results}

        for i in range(self.tree_widget.topLevelItemCount()):
            cat_item = self.tree_widget.topLevelItem(i)
            has_visible_child = False

            for j in range(cat_item.childCount()):
                top_item = cat_item.child(j)
                data_val = str(top_item.data(0, Qt.ItemDataRole.UserRole) or "")
                if data_val.startswith("topic:"):
                    tid = data_val[len("topic:"):]
                    matched = (tid in matching_topic_ids) or (query in top_item.text(0).lower())
                    top_item.setHidden(not matched)
                    if matched:
                        has_visible_child = True

            cat_item.setHidden(not has_visible_child)
            if has_visible_child:
                cat_item.setExpanded(True)

    def _on_tree_item_clicked(self, item: QTreeWidgetItem, column: int):
        data_val = str(item.data(0, Qt.ItemDataRole.UserRole) or "")
        if data_val.startswith("topic:"):
            tid = data_val[len("topic:"):]
            self.navigate_to_topic(tid)
        elif data_val.startswith("cat:"):
            cat_id = data_val[len("cat:"):]
            cat = self.doc_mgr.get_category(cat_id)
            if cat and cat.topic_ids:
                self.navigate_to_topic(cat.topic_ids[0])

    def _on_anchor_clicked(self, url: QUrl):
        url_str = url.toString()
        if url_str.startswith("doc:"):
            tid = url_str[len("doc:"):]
            self.navigate_to_topic(tid)

    def navigate_to_topic(self, topic_id: str, record_history: bool = True):
        topic = self.doc_mgr.get_topic(topic_id)
        if not topic:
            return

        self.current_topic_id = topic_id
        html = self.doc_mgr.render_topic_html(topic)
        self.browser.setHtml(html)

        if record_history:
            if self.history_index < len(self.history) - 1:
                self.history = self.history[:self.history_index + 1]
            self.history.append(topic_id)
            self.history_index = len(self.history) - 1

        self._update_history_buttons()
        self._select_tree_item(topic_id)

    def show_home(self):
        self.current_topic_id = None
        html = self.doc_mgr.render_home_html()
        self.browser.setHtml(html)
        self.tree_widget.clearSelection()

    def _select_tree_item(self, topic_id: str):
        target_data = f"topic:{topic_id}"
        for i in range(self.tree_widget.topLevelItemCount()):
            cat_item = self.tree_widget.topLevelItem(i)
            for j in range(cat_item.childCount()):
                top_item = cat_item.child(j)
                if top_item.data(0, Qt.ItemDataRole.UserRole) == target_data:
                    self.tree_widget.setCurrentItem(top_item)
                    top_item.setSelected(True)
                    cat_item.setExpanded(True)
                    return

    def _go_back(self):
        if self.history_index > 0:
            self.history_index -= 1
            tid = self.history[self.history_index]
            self.navigate_to_topic(tid, record_history=False)
            self._update_history_buttons()

    def _go_forward(self):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            tid = self.history[self.history_index]
            self.navigate_to_topic(tid, record_history=False)
            self._update_history_buttons()

    def _update_history_buttons(self):
        self.btn_back.setEnabled(self.history_index > 0)
        self.btn_forward.setEnabled(self.history_index < len(self.history) - 1)

    def _adjust_font(self, delta: int):
        self.font_zoom += delta
        font = self.browser.font()
        new_size = max(9, min(22, font.pointSize() + delta))
        font.setPointSize(new_size)
        self.browser.setFont(font)
