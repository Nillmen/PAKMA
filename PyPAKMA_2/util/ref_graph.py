"""
Do thi phthuoc cua cac term vi tri/kich thuoc GIUA cac object + phat hien chu trinh.

Muc dich (backlog G): chan cac thao tac tao VONG LAP cross-object kieu
A.location = <B>.center  VA  B.location = <A>.right  =>  A->B->A. Bo may da co
`normalize_self_refs` chan TY quy (A->A) va BFS `seen` chong treo may, nhung
KHONG bat duoc chu trinh khac object -> giai don luot, ket qua phu thuoc thu tu.

Module THUAN Python (khong import Qt) de test headless duoc.
"""
import re
from typing import Dict, Iterable, List, Optional, Set

# <Ten Doi Tuong>: ngoac dai, cho phep khoang trang, khong chua '<' '>'.
_BRACKET_RE = re.compile(r'<\s*([^<>]+?)\s*>')
# ten.<prop>: dau cham sau mot danh dien (chi giu neu khop ten object da biet).
_DOTTED_RE = re.compile(r'\b([A-Za-z_]\w*)\s*\.')


def extract_refs(term: str, known_names: Iterable[str]) -> Set[str]:
    """Tra ve tap ten object (chu hoa thuong-hoa hoa) ma `term` tham chieu.

    Khop dung 2 dang ma engine dung: ``<Ten Object>`` (ngoac dai) hoac
    ``ten.<prop>`` (dau cham). Chi tra ve nhung nam trong `known_names` nen
    khong ham dinh cac ham toan hoc (Math., abs., ...) thanh tham chieu object.
    """
    term = term or ""
    known = {n.strip().lower() for n in known_names if n and n.strip()}
    refs: Set[str] = set()
    for tok in _BRACKET_RE.findall(term):
        t = tok.strip().lower()
        if t in known:
            refs.add(t)
    for tok in _DOTTED_RE.findall(term):
        t = tok.strip().lower()
        if t in known:
            refs.add(t)
    return refs


def find_cycle(edges: Dict[str, Set[str]], start: str) -> Optional[List[str]]:
    """DFS co hue tim chu trinh bat dau va ket thuc TAI `start`.

    `edges`: node (lowercase) -> tap node ke (node nay tham chieu node kia).
    Tra ve duong di [start, ..., start] neu co vong quay ve `start`, nguoc lai
    None. Chi tim vong CHUA `start` (du de chan khi sua term cua `start`); vong
    o noi khac khong lien quan den phep sua hien tai.
    """
    start = (start or "").strip().lower()
    path: List[str] = [start]
    onstack: Set[str] = {start}

    def dfs(node: str) -> Optional[List[str]]:
        for nxt in sorted(edges.get(node, ())):
            n = (nxt or "").strip().lower()
            if n == start:
                return path + [start]
            if n in onstack:
                continue
            onstack.add(n)
            path.append(n)
            res = dfs(n)
            if res:
                return res
            path.pop()
            onstack.discard(n)
        return None

    return dfs(start)
