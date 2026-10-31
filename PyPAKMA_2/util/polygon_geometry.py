"""
Hình học đa giác thuần Python (không phụ thuộc Qt) dùng chung cho gui/model/tests.

Ánh xạ ý tưởng từ JPAKMA: EditPathModifier (kéo đỉnh), InsertVertexCommand
(chèn đỉnh trên cạnh) và ReplaceVertexCommand (đổi toạ độ một đỉnh) chỉ làm
việc với danh sách điểm, nên phần toán được tách khỏi Widget cho dễ kiểm thử.
"""
import math
from typing import Iterable, List, Optional, Sequence, Tuple

Point = Tuple[float, float]

# Sai số coi như trùng điểm / độ dài bằng 0.
_EPS = 1e-9


def point_distance(p: Point, q: Point) -> float:
    """Khoảng cách Euclid giữa hai điểm."""
    return math.hypot(p[0] - q[0], p[1] - q[1])


def distance_to_segment(px: float, py: float,
                        ax: float, ay: float,
                        bx: float, by: float) -> Tuple[float, float, float]:
    """Khoảng cách từ P tới đoạn AB kèm hình chiếu gần nhất (đã kẹp trong đoạn).

    Trả về (khoảng_cách, x_gần_nhất, y_gần_nhất). Đoạn suy biến (A == B)
    được xử lý như một điểm để tránh chia cho 0.
    """
    vx = bx - ax
    vy = by - ay
    denom = vx * vx + vy * vy
    if denom <= _EPS:
        return math.hypot(px - ax, py - ay), ax, ay

    t = ((px - ax) * vx + (py - ay) * vy) / denom
    t = max(0.0, min(1.0, t))
    cx = ax + t * vx
    cy = ay + t * vy
    return math.hypot(px - cx, py - cy), cx, cy


def edge_indices(count: int, closed: bool) -> Iterable[int]:
    """Chỉ số các cạnh: đa giác kín có thêm cạnh nối đỉnh cuối về đỉnh đầu."""
    if count < 2:
        return range(0)
    last = count if closed else count - 1
    return range(last)


def find_closest_edge(points: Sequence[Point], x: float, y: float,
                      closed: bool,
                      max_distance: float) -> Optional[Tuple[int, Point, float]]:
    """Tìm cạnh gần (x, y) nhất trong phạm vi max_distance.

    Trả về (chỉ_số_cạnh, điểm_hình_chiếu, khoảng_cách) hoặc None. Chỉ số cạnh
    i nằm giữa điểm i và điểm (i + 1) % n (đa giác kín) / i + 1 (đường hở).
    """
    if len(points) < 2:
        return None
    best: Optional[Tuple[int, Point, float]] = None
    for i in edge_indices(len(points), closed):
        ax, ay = points[i]
        bx, by = points[(i + 1) % len(points)]
        dist, cx, cy = distance_to_segment(x, y, ax, ay, bx, by)
        if dist <= max_distance and (best is None or dist < best[2]):
            best = (i, (cx, cy), dist)
    return best


def insert_vertex(points: Sequence[Point], edge_index: int,
                  point: Point) -> List[Point]:
    """Chèn một đỉnh mới ngay sau đỉnh đầu của cạnh edge_index."""
    result = list(points)
    result.insert(edge_index + 1, (float(point[0]), float(point[1])))
    return result


def split_longest_edge(points: Sequence[Point],
                       closed: bool) -> Tuple[List[Point], float]:
    """Chèn đỉnh mới tại trung điểm cạnh dài nhất (không đổi hình dáng).

    Trả về (danh_sách_điểm_mới, độ_dài_cạnh_vừa_chia). Độ dài ~0 nghĩa là
    không còn cạnh nào chia được (các đỉnh trùng nhau).
    """
    result = list(points)
    if len(result) < 2:
        return result, 0.0

    best_index = -1
    best_length = -1.0
    for i in edge_indices(len(result), closed):
        ax, ay = result[i]
        bx, by = result[(i + 1) % len(result)]
        length = math.hypot(bx - ax, by - ay)
        if length > best_length:
            best_index = i
            best_length = length

    if best_index < 0 or best_length <= _EPS:
        return result, 0.0

    ax, ay = result[best_index]
    bx, by = result[(best_index + 1) % len(result)]
    midpoint = ((ax + bx) / 2.0, (ay + by) / 2.0)
    return insert_vertex(result, best_index, midpoint), best_length


def add_vertices_to_count(points: Sequence[Point], count: int,
                          closed: bool) -> List[Point]:
    """Tăng số đỉnh bằng cách chia cạnh dài nhất: hình dáng giữ nguyên."""
    result = list(points)
    while len(result) < count:
        result, length = split_longest_edge(result, closed)
        if length <= _EPS:
            break
    return result


def removable_collinear_index(points: Sequence[Point], closed: bool,
                              tolerance: float) -> Optional[int]:
    """Tìm đỉnh nằm (gần) thẳng hàng trên cạnh nối hai đỉnh kề.

    Chỉ các đỉnh như vậy mới bỏ được mà không đổi hình. Đỉnh đầu/cuối của
    đường hở không xét vì bỏ sẽ làm ngắn đường.
    """
    n = len(points)
    if n <= 3:
        return None

    best_index: Optional[int] = None
    best_dist = None
    for i in range(n):
        if not closed and (i == 0 or i == n - 1):
            continue
        prev = points[(i - 1) % n]
        nxt = points[(i + 1) % n]
        dist, _cx, _cy = distance_to_segment(points[i][0], points[i][1],
                                             prev[0], prev[1], nxt[0], nxt[1])
        if dist <= tolerance and (best_dist is None or dist < best_dist):
            best_index = i
            best_dist = dist
    return best_index


def reduce_to_count(points: Sequence[Point], count: int, closed: bool,
                    tolerance: float) -> Tuple[List[Point], bool]:
    """Giảm số đỉnh mà không đổi hình: chỉ bỏ đỉnh thẳng hàng.

    Trả về (danh_sách_điểm, đạt_được_số_lượng). Nếu không đủ đỉnh thẳng hàng
    thì trả nguyên danh sách kèm False để nơi gọi báo người dùng thay vì phá hình.
    """
    result = list(points)
    target = max(3, int(count))
    while len(result) > target:
        idx = removable_collinear_index(result, closed, tolerance)
        if idx is None:
            return list(points), False
        del result[idx]
    return result, True


def points_bounds(points: Sequence[Point]) -> Optional[Tuple[float, float, float, float]]:
    """Bao ngoài của các điểm: (min_x, min_y, max_x, max_y) hoặc None."""
    if not points:
        return None
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def polygon_area(points: Sequence[Point]) -> float:
    """Diện tích (trị tuyệt đối) theo công thức shoelace, dùng cho kiểm thử."""
    n = len(points)
    if n < 3:
        return 0.0
    total = 0.0
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2.0
