# -*- coding: utf-8 -*-
"""Adapter hình học cho ràng buộc P1/P2 (2 điểm scene) — thuần Python, Qt-free.

P1/P2 là hai điểm điều khiển ở hệ scene (Y hướng xuống). Mỗi loại widget ánh xạ
hai điểm này sang thuộc tính hình học khác nhau:

  - ``BboxGeometry`` (rect, oval): P1 = góc trên-trái, P2 = góc dưới-phải;
    lưu bằng ``x/y/width/height``.
  - ``FromToGeometry`` (circle, arrow/vector...): P1 = ``from``, P2 = ``to``;
    lưu bằng hai điểm ``from``/``to``.

Nhờ vậy ``PointBindingSheet`` và động cơ live dùng chung, không cần biết widget
là hình gì. ``model`` là duck-type WidgetModel (get/put/remove/get_point/set_point/
get_string/get_int...). Module KHÔNG import Qt để test headless được.
"""
from util.constants import (
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_FROM, ATTR_TO,
    ATTR_TERM_X_START, ATTR_TERM_Y_START, ATTR_TERM_X_END, ATTR_TERM_Y_END,
    ATTR_FROM_X, ATTR_FROM_Y, ATTR_TO_X, ATTR_TO_Y,
)

GEOMETRY_BBOX = "bbox"
GEOMETRY_FROMTO = "fromto"
GEOMETRY_FROMTO_XY = "fromto_xy"  # MultiVector: x1/y1 (P1), x2/y2 (P2)
GEOMETRY_SINGLE = "single"        # 1 điểm (Text, Image, Video): chỉ đặt x/y, giữ w/h
GEOMETRY_SINGLE_POSXY = "single_posxy"  # 1 điểm (ChainVector): đặt posx/posy


def rect_from_points(p1, p2):
    """Chuẩn hoá 2 điểm chéo thành (x, y, width, height) của hộp bao."""
    x = min(p1[0], p2[0])
    y = min(p1[1], p2[1])
    return x, y, abs(p2[0] - p1[0]), abs(p2[1] - p1[1])


def _clean(value):
    """Số nguyên -> int (đẹp khi lưu), còn lại giữ float."""
    return int(value) if float(value).is_integer() else float(value)


class BboxGeometry:
    """Hình khối bbox: P1 = góc trên-trái, P2 = góc dưới-phải (x/y/w/h)."""

    kind = GEOMETRY_BBOX
    point_count = 2

    def read_point(self, model, point):
        x = float(model.get(ATTR_X, 0.0) or 0.0)
        y = float(model.get(ATTR_Y, 0.0) or 0.0)
        w = float(model.get(ATTR_WIDTH, 0.0) or 0.0)
        h = float(model.get(ATTR_HEIGHT, 0.0) or 0.0)
        if (point or "P1").strip().upper() == "P1":
            return x, y
        return x + w, y + h

    def apply(self, model, points):
        """Ghi x/y/w/h từ 2 điểm; xoá term vị trí/kích thước để không ghi đè."""
        p1, p2 = points[0], points[1]
        x, y, w, h = rect_from_points(p1, p2)
        model.put(ATTR_X, _clean(x))
        model.put(ATTR_Y, _clean(y))
        model.put(ATTR_WIDTH, _clean(w))
        model.put(ATTR_HEIGHT, _clean(h))
        for key in (ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT):
            model.remove(key)
        return x, y, w, h


class FromToGeometry:
    """Hai điểm điều khiển rời: P1 = from, P2 = to (circle: tâm + điểm vành)."""

    kind = GEOMETRY_FROMTO
    point_count = 2

    def read_point(self, model, point):
        key = ATTR_FROM if (point or "P1").strip().upper() == "P1" else ATTR_TO
        pt = model.get_point(key, None)
        if pt is None or len(pt) < 2:
            return None
        return float(pt[0]), float(pt[1])

    def apply(self, model, points):
        """Ghi from/to từ 2 điểm; xoá term 2 điểm mút để không ghi đè."""
        p1, p2 = points[0], points[1]
        model.set_point(ATTR_FROM, p1[0], p1[1])
        model.set_point(ATTR_TO, p2[0], p2[1])
        for key in (ATTR_TERM_X_START, ATTR_TERM_Y_START,
                    ATTR_TERM_X_END, ATTR_TERM_Y_END):
            model.remove(key)
        return (p1[0], p1[1], p2[0], p2[1])


class FromToXYGeometry:
    """Hai điểm rời lưu bằng ``x1/y1`` (P1) và ``x2/y2`` (P2) — MultiVector.

    MultiVector giữ x1..y2 là **toạ độ scene tuyệt đối** (pos luôn 0), nên đọc/
    ghi trực tiếp, không cần quy đổi.
    """

    kind = GEOMETRY_FROMTO_XY
    point_count = 2

    def read_point(self, model, point):
        if (point or "P1").strip().upper() == "P1":
            return (float(model.get(ATTR_FROM_X, 0.0) or 0.0),
                    float(model.get(ATTR_FROM_Y, 0.0) or 0.0))
        return (float(model.get(ATTR_TO_X, 0.0) or 0.0),
                float(model.get(ATTR_TO_Y, 0.0) or 0.0))

    def apply(self, model, points):
        p1, p2 = points[0], points[1]
        model.put(ATTR_FROM_X, _clean(p1[0]))
        model.put(ATTR_FROM_Y, _clean(p1[1]))
        model.put(ATTR_TO_X, _clean(p2[0]))
        model.put(ATTR_TO_Y, _clean(p2[1]))
        return (p1[0], p1[1], p2[0], p2[1])


class SinglePointGeometry:
    """Một điểm neo vị trí (P1): chỉ đặt x/y, GIỮ NGUYÊN kích thước w/h.

    Dùng cho nhóm 1-điểm kiểu PAKMA 2002: Text, TextArea, Image, MultiImage, Video.
    """

    kind = GEOMETRY_SINGLE
    point_count = 1

    def read_point(self, model, point="P1"):
        return (float(model.get(ATTR_X, 0.0) or 0.0),
                float(model.get(ATTR_Y, 0.0) or 0.0))

    def apply(self, model, points):
        p1 = points[0]
        model.put(ATTR_X, _clean(p1[0]))
        model.put(ATTR_Y, _clean(p1[1]))
        for key in (ATTR_TERM_X, ATTR_TERM_Y):
            model.remove(key)
        return (p1[0], p1[1])


class SinglePosXYGeometry:
    """Một điểm neo gốc lưu bằng ``posx/posy`` — ChainVectorWidget."""

    kind = GEOMETRY_SINGLE_POSXY
    point_count = 1

    def read_point(self, model, point="P1"):
        x = model.get("posx", None)
        if x is None:
            x = model.get(ATTR_X, 0.0)
        y = model.get("posy", None)
        if y is None:
            y = model.get(ATTR_Y, 0.0)
        return float(x or 0.0), float(y or 0.0)

    def apply(self, model, points):
        p1 = points[0]
        model.put("posx", _clean(p1[0]))
        model.put("posy", _clean(p1[1]))
        for key in (ATTR_TERM_X, ATTR_TERM_Y):
            model.remove(key)
        return (p1[0], p1[1])


_GEOMETRIES = {
    GEOMETRY_BBOX: BboxGeometry(),
    GEOMETRY_FROMTO: FromToGeometry(),
    GEOMETRY_FROMTO_XY: FromToXYGeometry(),
    GEOMETRY_SINGLE: SinglePointGeometry(),
    GEOMETRY_SINGLE_POSXY: SinglePosXYGeometry(),
}

# Các thực thể dùng chung (stateless) — an toàn vì không giữ trạng thái.
BBOX = _GEOMETRIES[GEOMETRY_BBOX]
FROMTO = _GEOMETRIES[GEOMETRY_FROMTO]
FROMTO_XY = _GEOMETRIES[GEOMETRY_FROMTO_XY]
SINGLE = _GEOMETRIES[GEOMETRY_SINGLE]
SINGLE_POSXY = _GEOMETRIES[GEOMETRY_SINGLE_POSXY]


def get_geometry(kind):
    """Trả adapter theo tên loại; mặc định bbox nếu không rõ."""
    return _GEOMETRIES.get(kind or GEOMETRY_BBOX, BBOX)
