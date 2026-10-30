"""
Mô hình dữ liệu Tài liệu Hướng dẫn PyPAKMA_2.
Định nghĩa các thực thể dữ liệu phân cấp: Danh mục (Category), Chủ đề (Topic),
Phần nội dung (Section), Tham số (Item/Parameter).

Chuyển từ document/models.py sang model/ (buoc 3): đây là mô hình dữ liệu
thuần Python, không phụ thuộc GUI.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class DocItem:
    """Mô tả một tham số, thuộc tính hoặc thành phần con trong chủ đề."""
    name: str
    description: str
    item_type: str = ""
    default_val: str = ""
    note: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DocItem":
        return cls(
            name=str(data.get("name", "")),
            description=str(data.get("description", data.get("desc", ""))),
            item_type=str(data.get("item_type", data.get("type", ""))),
            default_val=str(data.get("default_val", data.get("default", ""))),
            note=str(data.get("note", ""))
        )


@dataclass
class DocSection:
    """Một mục nội dung chi tiết bên trong chủ đề."""
    heading: str
    content_html: str = ""
    items: List[DocItem] = field(default_factory=list)
    tips: List[str] = field(default_factory=list)
    code_sample: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DocSection":
        raw_items = data.get("items", [])
        items = [DocItem.from_dict(it) if isinstance(it, dict) else DocItem(name=str(it), description="") for it in raw_items]
        raw_tips = data.get("tips", [])
        tips = [str(t) for t in raw_tips]
        return cls(
            heading=str(data.get("heading", "")),
            content_html=str(data.get("content_html", data.get("content", ""))),
            items=items,
            tips=tips,
            code_sample=str(data.get("code_sample", data.get("code", "")))
        )


@dataclass
class DocTopic:
    """Một chủ đề hướng dẫn chi tiết (vd: về một widget, một tab, hoặc một tính năng)."""
    id: str
    category_id: str
    title: str
    summary: str = ""
    icon: str = "help.gif"
    tags: List[str] = field(default_factory=list)
    widget_classes: List[str] = field(default_factory=list)
    sections: List[DocSection] = field(default_factory=list)
    related_topics: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, topic_id: str, data: Dict[str, Any]) -> "DocTopic":
        raw_sections = data.get("sections", [])
        sections = [DocSection.from_dict(s) for s in raw_sections if isinstance(s, dict)]
        return cls(
            id=topic_id,
            category_id=str(data.get("category_id", "")),
            title=str(data.get("title", topic_id)),
            summary=str(data.get("summary", data.get("desc", ""))),
            icon=str(data.get("icon", "help.gif")),
            tags=[str(t) for t in data.get("tags", [])],
            widget_classes=[str(w) for w in data.get("widget_classes", [])],
            sections=sections,
            related_topics=[str(r) for r in data.get("related_topics", [])]
        )


@dataclass
class DocCategory:
    """Một nhóm danh mục lớn (vd: Tổng quan, Tab, Component, Hộp thoại, Động cơ PME)."""
    id: str
    title: str
    icon: str = "help.gif"
    summary: str = ""
    topic_ids: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DocCategory":
        return cls(
            id=str(data.get("id", "")),
            title=str(data.get("title", "")),
            icon=str(data.get("icon", "help.gif")),
            summary=str(data.get("summary", "")),
            topic_ids=[str(tid) for tid in data.get("topics", [])]
        )
