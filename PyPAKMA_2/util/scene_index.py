"""
Chỉ mục tên vật thể theo Scene (tra cứu O(1)).

Trước đây mỗi lần giải một term tham chiếu (`<Ten>.centerx`, `Ten.x`...) mã cũ
quét toàn bộ `scene.items()` (chi phí O(N)) cho TỪNG tham chiếu, TỪNG vật thể,
TỪNG khung hình. Với bản vẽ vài trăm vật thể việc này làm tụt FPS nghiêm trọng.

Module này giữ một bảng ánh xạ `tên (lowercase) -> item` dùng chung cho:
  - Widget._eval_bound_term (giải công thức hoạt ảnh)
  - ScriptContext.get_widget (PASCL runtime)

Bảng được làm mới theo TTL ngắn (đủ để bắt thay đổi khi người dùng thêm/xoá/đổi
tên vật thể) và có thể bị vô hiệu hoá tức thì qua `invalidate()`.
"""
import time
import weakref
from typing import Any, Dict, Optional

# Thời gian sống của chỉ mục (giây). Đủ ngắn để phản ánh thay đổi khi chỉnh sửa,
# đủ dài để không phải dựng lại ở mỗi khung hình 60 FPS.
_TTL_SECONDS = 0.12

# id(scene) -> (thời điểm tạo, chỉ mục, weakref tới scene)
_CACHE: Dict[int, tuple] = {}
_MAX_ENTRIES = 8

# Item phụ trợ dùng chung `model` với widget chủ (RotateModifier/ResizeHandle...).
# `scene.items()` trả theo Z giảm dần nên các item này (z rất cao) đứng TRƯỚC
# và sẽ che mất widget thật nếu được index theo tên model.
_SKIP_CLASS_NAMES = frozenset((
    "ResizeHandle", "RotateModifier", "RotatePolygonModifier", "ArrowWidgetModifier",
))


def _is_auxiliary_item(item: Any) -> bool:
    """True nếu item là handle/modifier (không phải vật thể đích để tra cứu)."""
    if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
        return True
    return item.__class__.__name__ in _SKIP_CLASS_NAMES


def invalidate(scene: Any = None):
    """Xoá chỉ mục của một scene (hoặc toàn bộ nếu scene=None)."""
    if scene is None:
        _CACHE.clear()
        return
    try:
        _CACHE.pop(id(scene), None)
    except Exception:
        _CACHE.clear()


def name_index(scene) -> Dict[str, Any]:
    """Trả về bảng `tên -> item` của scene (dựng lại nếu quá TTL)."""
    if scene is None:
        return {}

    key = id(scene)
    now = time.monotonic()
    entry = _CACHE.get(key)
    if entry is not None:
        created, index, ref = entry
        if ref() is scene and (now - created) < _TTL_SECONDS:
            return index

    index: Dict[str, Any] = {}
    try:
        items = scene.items()
    except (RuntimeError, AttributeError):
        items = []

    for item in items:
        if _is_auxiliary_item(item):
            continue
        name = (getattr(item, "name", "") or "").strip().lower()
        if name:
            index.setdefault(name, item)
        model = getattr(item, "model", None)
        model_name = (getattr(model, "name", "") or "").strip().lower() if model else ""
        if model_name:
            index.setdefault(model_name, item)

    if len(_CACHE) >= _MAX_ENTRIES:
        _CACHE.clear()
    try:
        _CACHE[key] = (now, index, weakref.ref(scene))
    except TypeError:
        # Scene không hỗ trợ weakref -> dùng TTL không kiểm chứng danh tính.
        _CACHE[key] = (now, index, lambda s=scene: s)
    return index


def find_widget(scene, name: str) -> Optional[Any]:
    """Tra cứu nhanh một vật thể theo tên (không phân biệt hoa/thường)."""
    if not scene or not name:
        return None
    return name_index(scene).get(str(name).strip().lower())
