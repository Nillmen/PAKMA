"""
Phiên bản ứng dụng PyPAKMA (nguồn duy nhất: changelog/versions.json).

Quy ước đánh số: 0.x.y (x = tuần/bản lớn, y = bản nhỏ trong tuần).
Mọi nơi cần hiển thị phiên bản (About, tiêu đề...) đều đọc qua module này
thay vì hard-code chuỗi, tránh lệch giữa code và changelog.
"""
import json
import os
from typing import Optional

_FALLBACK_VERSION = "0.0.0"
_cached_version: Optional[str] = None


def changelog_dir() -> str:
    """Đường dẫn thư mục changelog/ của dự án."""
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "changelog")


def get_app_version() -> str:
    """Chuỗi phiên bản hiện tại (vd: "0.7.1"), đọc lazy và cache lại.

    Đọc `current_version` trong changelog/versions.json; nếu file thiếu hoặc
    lỗi định dạng thì rơi về giá trị mặc định để UI không bao giờ trống.
    """
    global _cached_version
    if _cached_version is not None:
        return _cached_version
    version = ""
    json_path = os.path.join(changelog_dir(), "versions.json")
    try:
        with open(json_path, "r", encoding="utf-8") as fh:
            version = str(json.load(fh).get("current_version", "")).strip()
    except (OSError, ValueError):
        version = ""
    _cached_version = version or _FALLBACK_VERSION
    return _cached_version


def get_app_version_label() -> str:
    """Nhãn ngắn hiển thị cho người dùng, vd: "PyPAKMA 0.7.1"."""
    return f"PyPAKMA {get_app_version()}"
