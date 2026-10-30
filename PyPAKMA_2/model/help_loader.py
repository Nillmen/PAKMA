"""
Trình quản lý Tài liệu Hướng dẫn PyPAKMA_2 (DocumentManager).
Chịu trách nhiệm nạp dữ liệu JSON, quản lý cây phân cấp, ánh xạ Widget -> Chủ đề
và cung cấp công cụ tìm kiếm toàn văn (Full-Text Search) tức thời.

Chuyển từ document/manager.py sang model/ (buoc 3): chi dung util.i18n,
util.resource_manager (Business Logic -> Utility, dung chieu phu thuoc).
"""
import os
import json
import re
from typing import List, Dict, Optional, Tuple, Any

from model.help_models import DocCategory, DocTopic, DocSection, DocItem
from util.i18n import tr
from util.resource_manager import get_resources_dir

DEFAULT_LANG = "en"
# Thu tu fallback khi file cua ngon ngu duoc chon khong ton tai.
FALLBACK_LANGS = ("en", "vi")


class DocumentManager:
    """Singleton quản lý dữ liệu tài liệu người dùng."""
    _instance: Optional["DocumentManager"] = None

    def __init__(self):
        self._categories: List[DocCategory] = []
        self._categories_by_id: Dict[str, DocCategory] = {}
        self._topics_by_id: Dict[str, DocTopic] = {}
        self._widget_class_to_topic: Dict[str, str] = {}
        self._search_index: List[Tuple[DocTopic, str, str]] = []  # (topic, searchable_text, title_tags)
        self._current_lang = DEFAULT_LANG
        self._loaded = False

    @classmethod
    def get_instance(cls) -> "DocumentManager":
        if cls._instance is None:
            cls._instance = cls()
            cls._instance.load()
            cls._instance._subscribe_language_changes()
        return cls._instance

    def _subscribe_language_changes(self) -> None:
        """Tu dong nap lai du lieu khi I18nManager doi ngon ngu (hot-switch)."""
        try:
            from util.i18n import I18nManager
            I18nManager.get_instance().language_changed.connect(self._on_app_language_changed)
        except Exception as e:
            print(f"[DocumentManager] i18n hook unavailable: {e}")

    def _on_app_language_changed(self, lang_code: str) -> None:
        if lang_code and lang_code.lower() != self._current_lang:
            self.load(lang_code)

    def get_data_dir(self) -> str:
        """Thư mục dữ liệu tài liệu theo ngôn ngữ: resources/i18n/doc."""
        return os.path.join(get_resources_dir(), "i18n", "doc")

    def get_legacy_data_dir(self) -> str:
        """Vị trí cũ (document/data) - giữ để tương thích khi nâng cấp."""
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(project_root, "document", "data")

    def load(self, lang_code: Optional[str] = None) -> bool:
        """Nạp dữ liệu tài liệu theo ngôn ngữ.

        - lang_code=None: theo ngôn ngữ hiện tại của I18nManager.
        - Mặc định 'en'; nếu thiếu file thì fallback lần lượt sang 'en' rồi 'vi'.
        """
        if not lang_code:
            lang_code = self._app_language()
        lang_code = (lang_code or DEFAULT_LANG).lower()
        self._categories.clear()
        self._categories_by_id.clear()
        self._topics_by_id.clear()
        self._widget_class_to_topic.clear()
        self._search_index.clear()

        data_dir = self.get_data_dir()
        legacy_dir = self.get_legacy_data_dir()
        candidates = [lang_code] + [c for c in FALLBACK_LANGS if c != lang_code]
        file_path = ""
        loaded_code = lang_code
        for code in candidates:
            # Vị trí mới: resources/i18n/doc/<lang>.json
            candidate = os.path.join(data_dir, f"{code}.json")
            if not os.path.exists(candidate):
                # Vị trí cũ: document/data/user_guide_<lang>.json
                candidate = os.path.join(legacy_dir, f"user_guide_{code}.json")
            if os.path.exists(candidate):
                file_path = candidate
                loaded_code = code
                break
        if not file_path:
            print(f"[DocumentManager] Warning: no document data found in {data_dir} (legacy: {legacy_dir})")
            return False
        # Phan anh dung ngon ngu da nap (co the la fallback), khong phai ma yeu cau.
        self._current_lang = loaded_code

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                root_data = json.load(f)

            # 1. Đọc categories
            raw_cats = root_data.get("categories", [])
            for cat_dict in raw_cats:
                cat = DocCategory.from_dict(cat_dict)
                self._categories.append(cat)
                self._categories_by_id[cat.id] = cat

            # 2. Đọc topics
            raw_topics = root_data.get("topics", {})
            for topic_id, top_dict in raw_topics.items():
                topic = DocTopic.from_dict(topic_id, top_dict)
                self._topics_by_id[topic.id] = topic

                # Gắn topic vào category nếu category chưa liệt kê
                if topic.category_id in self._categories_by_id:
                    cat = self._categories_by_id[topic.category_id]
                    if topic.id not in cat.topic_ids:
                        cat.topic_ids.append(topic.id)

                # Ánh xạ widget_classes sang topic_id
                for w_cls in topic.widget_classes:
                    self._widget_class_to_topic[w_cls.lower()] = topic.id
                    self._widget_class_to_topic[w_cls] = topic.id

                # Xây dựng chỉ mục tìm kiếm
                title_tags = f"{topic.title} {' '.join(topic.tags)} {' '.join(topic.widget_classes)}".lower()
                body_parts = [topic.summary]
                for sec in topic.sections:
                    body_parts.append(sec.heading)
                    body_parts.append(sec.content_html)
                    for item in sec.items:
                        body_parts.append(f"{item.name} {item.description} {item.note}")
                    body_parts.extend(sec.tips)
                body_text = " ".join(body_parts).lower()
                # Loại bỏ thẻ html khi tìm kiếm
                body_text_clean = re.sub(r"<[^>]+>", " ", body_text)
                self._search_index.append((topic, body_text_clean, title_tags))

            self._loaded = True
            return True
        except Exception as e:
            print(f"[DocumentManager] Error loading document data: {e}")
            import traceback
            traceback.print_exc()
            return False

    def get_language(self) -> str:
        """Mã ngôn ngữ của dữ liệu tài liệu đang nạp."""
        return self._current_lang

    def set_language(self, lang_code: str) -> bool:
        """Đổi ngôn ngữ tài liệu và nạp lại dữ liệu tương ứng."""
        return self.load(lang_code)

    @staticmethod
    def _app_language() -> str:
        """Lấy ngôn ngữ hiện hành của ứng dụng (fallback 'en' nếu i18n chưa sẵn sàng)."""
        try:
            from util.i18n import I18nManager
            return I18nManager.get_instance().get_language()
        except Exception:
            return DEFAULT_LANG

    def get_categories(self) -> List[DocCategory]:
        """Lấy toàn bộ danh mục theo thứ tự sắp xếp."""
        return list(self._categories)

    def get_category(self, cat_id: str) -> Optional[DocCategory]:
        """Lấy một danh mục theo ID."""
        return self._categories_by_id.get(cat_id)

    def get_topic(self, topic_id: str) -> Optional[DocTopic]:
        """Lấy một chủ đề theo ID."""
        return self._topics_by_id.get(topic_id)

    def get_topic_for_widget(self, widget_or_name: Any) -> Optional[DocTopic]:
        """
        Tìm chủ đề hướng dẫn tương ứng với một Widget (hỗ trợ object hoặc tên class).
        Hỗ trợ click chuột phải -> Hướng dẫn sử dụng cho Widget đó.
        """
        if widget_or_name is None:
            return None

        class_name = ""
        if isinstance(widget_or_name, str):
            class_name = widget_or_name
        else:
            class_name = widget_or_name.__class__.__name__

        # 1. Tìm chính xác theo tên class
        topic_id = self._widget_class_to_topic.get(class_name)
        if not topic_id:
            topic_id = self._widget_class_to_topic.get(class_name.lower())

        # 2. Thử tìm qua các thuộc tính định danh nếu có
        if not topic_id and hasattr(widget_or_name, "WIDGET_TYPE"):
            topic_id = self._widget_class_to_topic.get(str(getattr(widget_or_name, "WIDGET_TYPE")).lower())

        if not topic_id and hasattr(widget_or_name, "display_name"):
            disp = str(getattr(widget_or_name, "display_name", "")).lower()
            topic_id = self._widget_class_to_topic.get(disp)

        if topic_id:
            return self.get_topic(topic_id)

        # 3. Fallback: tìm theo MRO lớp cơ sở
        if not isinstance(widget_or_name, str):
            for base_cls in widget_or_name.__class__.__mro__:
                name = base_cls.__name__
                if name in self._widget_class_to_topic:
                    return self.get_topic(self._widget_class_to_topic[name])

        return None

    def search(self, query: str) -> List[Tuple[DocTopic, int]]:
        """
        Tìm kiếm toàn văn trong toàn bộ tài liệu.
        Trả về danh sách (DocTopic, relevance_score) sắp xếp giảm dần theo độ phù hợp.
        """
        if not query or not query.strip():
            return []

        q = query.strip().lower()
        q_tokens = q.split()
        results: List[Tuple[DocTopic, int]] = []

        for topic, body_text, title_tags in self._search_index:
            score = 0

            # Khớp chính xác trong tên hoặc tags
            if q in title_tags:
                score += 100
            elif all(tok in title_tags for tok in q_tokens):
                score += 60

            # Khớp trong nội dung
            if q in body_text:
                score += 40
            else:
                matched_tokens = sum(1 for tok in q_tokens if tok in body_text)
                if matched_tokens > 0:
                    score += matched_tokens * 10

            # Khớp trong widget_classes
            for w in topic.widget_classes:
                if q in w.lower():
                    score += 80
                    break

            if score > 0:
                results.append((topic, score))

        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def render_topic_html(self, topic: DocTopic) -> str:
        """
        Tạo mã HTML hoàn chỉnh và định dạng chuyên nghiệp cho một chủ đề tài liệu,
        phù hợp hiển thị trên QTextBrowser của PyQt6.
        """
        cat_title = ""
        cat = self.get_category(topic.category_id)
        if cat:
            cat_title = cat.title

        # Header card
        html = [
            f"""
            <div style="margin-bottom: 16px; border-bottom: 2px solid #e2e8f0; padding-bottom: 12px;">
                <div style="color: #64748b; font-size: 11px; font-weight: bold; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">
                    {cat_title}
                </div>
                <h1 style="color: #0f172a; font-size: 20px; margin: 0 0 8px 0; font-family: 'Segoe UI', Arial, sans-serif;">
                    {topic.title}
                </h1>
                <div style="background-color: #f1f5f9; border-left: 4px solid #3b82f6; padding: 8px 12px; border-radius: 4px; color: #334155; font-size: 13px; line-height: 1.5;">
                    {topic.summary}
                </div>
            </div>
            """
        ]

        # Tags / Component Badges
        if topic.widget_classes or topic.tags:
            html.append('<div style="margin-bottom: 16px;">')
            for w in topic.widget_classes:
                html.append(f'<span style="background-color: #dbeafe; color: #1e40af; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: bold; margin-right: 6px; font-family: monospace;">Class: {w}</span>')
            for t in topic.tags:
                html.append(f'<span style="background-color: #f1f5f9; color: #475569; padding: 2px 8px; border-radius: 12px; font-size: 11px; margin-right: 4px;">#{t}</span>')
            html.append('</div>')

        # Các Sections
        for sec in topic.sections:
            html.append(f"""
            <div style="margin-top: 18px; margin-bottom: 16px;">
                <h2 style="color: #1e293b; font-size: 15px; border-bottom: 1px solid #cbd5e1; padding-bottom: 4px; margin-bottom: 8px;">
                    {sec.heading}
                </h2>
            """)

            if sec.content_html:
                html.append(f'<div style="font-size: 12.5px; line-height: 1.6; color: #1e293b; margin-bottom: 10px;">{sec.content_html}</div>')

            # Bảng danh sách Items / Parameters nếu có
            if sec.items:
                html.append(f"""
                <table style="width: 100%; border-collapse: collapse; margin-top: 8px; margin-bottom: 12px; font-size: 12px;">
                    <thead>
                        <tr style="background-color: #f8fafc; border-bottom: 2px solid #cbd5e1; text-align: left;">
                            <th style="padding: 6px 10px; color: #475569; font-weight: 600; width: 28%;">{tr('doc.table_property', 'Property / Component')}</th>
                            <th style="padding: 6px 10px; color: #475569; font-weight: 600;">{tr('doc.table_meaning', 'Meaning & Description')}</th>
                            <th style="padding: 6px 10px; color: #475569; font-weight: 600; width: 22%;">{tr('doc.table_type', 'Type / Default')}</th>
                        </tr>
                    </thead>
                    <tbody>
                """)
                for idx, it in enumerate(sec.items):
                    bg = "#ffffff" if idx % 2 == 0 else "#f8fafc"
                    type_str = it.item_type or ""
                    if it.default_val:
                        type_str += f" ({tr('doc.default_prefix', 'Default: {v}', v=it.default_val)})"
                    html.append(f"""
                        <tr style="background-color: {bg}; border-bottom: 1px solid #e2e8f0;">
                            <td style="padding: 6px 10px; font-weight: 600; color: #0f172a; font-family: monospace;">{it.name}</td>
                            <td style="padding: 6px 10px; color: #334155; line-height: 1.4;">{it.description}</td>
                            <td style="padding: 6px 10px; color: #64748b; font-size: 11px;">{type_str}</td>
                        </tr>
                    """)
                html.append("</tbody></table>")

            # Khối Code / Cú pháp nếu có
            if sec.code_sample:
                html.append(f"""
                <div style="background-color: #0f172a; color: #f8fafc; padding: 10px 14px; border-radius: 6px; font-family: 'Consolas', 'Courier New', monospace; font-size: 12px; margin: 8px 0; overflow-x: auto; white-space: pre-wrap;">
{sec.code_sample}
                </div>
                """)

            # Mẹo / Tips nếu có
            if sec.tips:
                for tip in sec.tips:
                    html.append(f"""
                    <div style="background-color: #fefce8; border-left: 4px solid #eab308; padding: 8px 12px; border-radius: 4px; color: #713f12; font-size: 12px; margin: 8px 0;">
                        <b>{tr('doc.note_label', 'Note:')}</b> {tip}
                    </div>
                    """)

            html.append("</div>")

        # Các chủ đề liên quan (Cross links)
        if topic.related_topics:
            html.append(f"""
            <div style="margin-top: 24px; padding-top: 12px; border-top: 1px dashed #cbd5e1;">
                <div style="font-size: 12px; font-weight: bold; color: #475569; margin-bottom: 6px;">{tr('doc.see_also', 'See also')}</div>
                <div style="font-size: 12px;">
            """)
            links = []
            for rel_id in topic.related_topics:
                rel_topic = self.get_topic(rel_id)
                if rel_topic:
                    links.append(f'<a href="doc:{rel_topic.id}" style="color: #2563eb; text-decoration: none; font-weight: 500;">- {rel_topic.title}</a>')
            html.append(" &nbsp; | &nbsp; ".join(links))
            html.append("</div></div>")

        return "\n".join(html)

    def render_home_html(self) -> str:
        """Tạo trang chủ tài liệu hướng dẫn khi chưa chọn chủ đề cụ thể."""
        html = [
            f"""
            <div style="text-align: center; padding: 20px 10px; border-bottom: 2px solid #e2e8f0; margin-bottom: 20px;">
                <h1 style="color: #1e3a8a; font-size: 22px; margin-bottom: 6px; font-family: 'Segoe UI', Arial, sans-serif;">
                    {tr('doc.home_title', 'PyPAKMA Documentation')}
                </h1>
                <p style="color: #64748b; font-size: 12.5px; margin: 0;">
                    {tr('doc.home_subtitle', 'User guide and reference for functions, components and simulation scripts')}
                </p>
            </div>
            <div style="display: flex; flex-direction: column; gap: 14px;">
            """
        ]

        for cat in self.get_categories():
            html.append(f"""
            <div style="border: 1px solid #cbd5e1; border-radius: 6px; padding: 12px 16px; background-color: #ffffff; margin-bottom: 12px;">
                <h3 style="color: #0f172a; font-size: 15px; margin: 0 0 6px 0;">{cat.title}</h3>
                <p style="color: #475569; font-size: 12px; margin: 0 0 10px 0;">{cat.summary}</p>
                <div style="font-size: 12px; line-height: 1.8;">
            """)
            topic_links = []
            for tid in cat.topic_ids:
                top = self.get_topic(tid)
                if top:
                    topic_links.append(f'<a href="doc:{top.id}" style="color: #2563eb; text-decoration: none; font-weight: 500;">• {top.title}</a>')
            html.append("<br>".join(topic_links))
            html.append("</div></div>")

        html.append("</div>")
        return "\n".join(html)
