"""外壳原语：box / hollow_box / line。

每个生成器返回 [(pos, state_string, tag)]；状态字符串交给编译器统一校验。
tag 用于渲染（例如 "roof" 在掀顶视图里被移除）。
"""
from __future__ import annotations

Vec = tuple[int, int, int]


def _rng(a: int, b: int):
    return range(min(a, b), max(a, b) + 1)


def box(frm: Vec, to: Vec, block: str, tag="shell"):
    return [((x, y, z), block, tag) for x in _rng(frm[0], to[0]) for y in _rng(frm[1], to[1])
            for z in _rng(frm[2], to[2])]


FACES = ("top", "bottom", "north", "south", "east", "west")


def hollow_box(frm: Vec, to: Vec, block: str, floor=None, ceiling=None, corners=None,
               open_faces=(), tag="shell"):
    """空心盒：四面墙 + 地板 + 天花板。floor/ceiling 为 False 表示不要，None 表示用 block。
    corners：竖向四条棱的方块（如原木柱）。open_faces：省略的面。"""
    x0, x1 = sorted((frm[0], to[0]))
    y0, y1 = sorted((frm[1], to[1]))
    z0, z1 = sorted((frm[2], to[2]))
    out: dict[Vec, str] = {}
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                face = None
                if y == y0 and "bottom" not in open_faces and floor is not False:
                    face = floor or block
                elif y == y1 and "top" not in open_faces and ceiling is not False:
                    face = ceiling or block
                elif (z == z0 and "north" not in open_faces) or (z == z1 and "south" not in open_faces) \
                        or (x == x0 and "west" not in open_faces) or (x == x1 and "east" not in open_faces):
                    face = block
                    if corners and x in (x0, x1) and z in (z0, z1):
                        face = corners
                if face:
                    out[(x, y, z)] = face
    return [(p, s, tag) for p, s in out.items()]


def line(frm: Vec, to: Vec, block: str, tag="shell"):
    """3D 直线（Bresenham 式取整）。轴对齐时就是一排方块。"""
    (x0, y0, z0), (x1, y1, z1) = frm, to
    n = max(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    pts = []
    for i in range(n + 1):
        t = i / n if n else 0
        p = (round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), round(z0 + (z1 - z0) * t))
        if not pts or pts[-1][0] != p:
            pts.append((p, block, tag))
    return pts
