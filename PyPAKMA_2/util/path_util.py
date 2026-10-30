"""
Tiện ích đường dẫn dùng chung cho tầng hiển thị (không phụ thuộc PyQt6).

Tách khỏi gui/ để model/, pme/ và test đều dùng lại được mà không kéo theo GUI.
"""
import os
import re
from typing import Optional
from urllib.parse import unquote, urlparse

# Giao thức mạng: canvas phải vẽ tức thời nên KHÔNG tải nội dung qua mạng.
REMOTE_SCHEMES = ("http", "https", "ftp", "ftps")

# Đường dẫn Windows tuyệt đối: "C:\..." / "C:/...". urlparse coi "C" là
# scheme nên phải nhận diện trước khi phân tích.
_WINDOWS_DRIVE = re.compile(r"^[A-Za-z]:[\\/]")


def local_path_from_source(source: str) -> Optional[str]:
    """Đổi chuỗi nguồn (thuộc tính ``url``) thành đường dẫn tệp cục bộ.

    Nhận: ``file:///C:/tai-lieu/a.html``, ``C:\\tai-lieu\\a.html``,
    ``a.html`` (tương đối với thư mục chạy), ``~/a.html``.
    Trả ``None`` với địa chỉ mạng (http/https/ftp) hoặc giao thức không phải
    tệp (``mailto:``, ``data:``...).
    """
    text = (source or "").strip().strip('"').strip("'")
    if not text:
        return None

    if _WINDOWS_DRIVE.match(text):
        return os.path.abspath(os.path.expanduser(text))

    parsed = urlparse(text)
    if parsed.scheme in REMOTE_SCHEMES:
        return None
    if parsed.scheme == "file":
        path = unquote(parsed.path)
        # Windows: file:///C:/x -> "/C:/x", bỏ dấu "/" đầu để os.path hiểu ổ đĩa.
        if len(path) > 2 and path[0] == "/" and path[2] == ":":
            path = path[1:]
    elif parsed.scheme:
        return None
    else:
        path = text

    return os.path.abspath(os.path.expanduser(path))
