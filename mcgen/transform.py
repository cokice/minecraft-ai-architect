"""坐标与方块状态的旋转 / 镜像。

目标是“几何正确”：变换后的方块形状 = 原形状做同样的空间变换（tests/test_transform.py 逐状态验证）。
旋转与原版 Block.rotate 一致；镜像在少数方块上与原版 Block.mirror 的实现不同——
例如原版 ShelfBlock.mirror 不交换 side_chain、楼梯的部分镜像组合不同，这里统一按几何反射处理。

坐标系：x 东、y 上、z 南（原版一致）。
旋转 rot ∈ {0,1,2,3}：俯视顺时针 90°×rot，north→east→south→west。
镜像 mirror ∈ {None, "x", "z"}："x" 翻转 x 坐标（东西互换，原版 FRONT_BACK），
                                 "z" 翻转 z 坐标（南北互换，原版 LEFT_RIGHT）。
复合变换的顺序：先镜像，再旋转。
"""
from __future__ import annotations

from dataclasses import dataclass

from .blockdata import BlockState

HORIZ = ["north", "east", "south", "west"]  # 顺时针顺序
DIR_VEC = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0),
           "up": (0, 1, 0), "down": (0, -1, 0)}
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}

RAIL_SHAPES = {"north_south", "east_west", "ascending_east", "ascending_west", "ascending_north",
               "ascending_south", "south_east", "south_west", "north_west", "north_east"}
STAIR_SHAPES = {"straight", "inner_left", "inner_right", "outer_left", "outer_right"}


def rotate_dir(d: str, rot: int) -> str:
    if d in HORIZ:
        return HORIZ[(HORIZ.index(d) + rot) % 4]
    return d


def mirror_dir(d: str, mirror: str | None) -> str:
    if mirror == "x" and d in ("east", "west"):
        return OPPOSITE[d]
    if mirror == "z" and d in ("north", "south"):
        return OPPOSITE[d]
    return d


def cw(d: str) -> str:
    return rotate_dir(d, 1)


def ccw(d: str) -> str:
    return rotate_dir(d, 3)


def facing_to_rot(facing: str) -> int:
    """把“朝北的预制件”转到 facing 方向所需的顺时针旋转次数。"""
    if facing not in HORIZ:
        raise ValueError(f"facing 必须是 {HORIZ} 之一，收到 {facing!r}")
    return HORIZ.index(facing)


def _swap_lr(v: str) -> str:
    if "left" in v:
        return v.replace("left", "right")
    if "right" in v:
        return v.replace("right", "left")
    return v


def _rail_canon(dirs: list[str]) -> str:
    a, b = dirs
    for cand in (f"{a}_{b}", f"{b}_{a}"):
        if cand in RAIL_SHAPES:
            return cand
    raise AssertionError(f"非法铁轨形状 {dirs}")


def _map_rail(shape: str, f) -> str:
    if shape.startswith("ascending_"):
        return "ascending_" + f(shape[len("ascending_"):])
    return _rail_canon([f(d) for d in shape.split("_")])


def _map_orientation(v: str, f) -> str:
    return "_".join(f(p) for p in v.split("_"))


def mirror_state(st: BlockState, mirror: str | None) -> BlockState:
    if not mirror or not st.props:
        return st
    p = st.p
    out = dict(p)
    f = lambda d: mirror_dir(d, mirror)  # noqa: E731
    if "facing" in p:
        out["facing"] = f(p["facing"])
    if "rotation" in p:
        r = int(p["rotation"])
        out["rotation"] = str((16 - r) % 16 if mirror == "x" else (8 - r) % 16)
    if "hinge" in p:
        out["hinge"] = _swap_lr(p["hinge"])
    if "type" in p and p["type"] in ("left", "right"):  # 箱子
        out["type"] = _swap_lr(p["type"])
    if "side_chain" in p:  # 26.x 架子
        out["side_chain"] = _swap_lr(p["side_chain"])
    if "shape" in p:
        s = p["shape"]
        if s in STAIR_SHAPES:
            out["shape"] = _swap_lr(s)
        elif s in RAIL_SHAPES:
            out["shape"] = _map_rail(s, f)
    if "orientation" in p:
        out["orientation"] = _map_orientation(p["orientation"], f)
    # 连接属性（栅栏/墙/玻璃板/红石线/藤蔓…）：交换键
    for d in HORIZ:
        if d in p:
            out[f(d)] = p[d]
    return st.with_props(out)


def rotate_state(st: BlockState, rot: int) -> BlockState:
    rot %= 4
    if rot == 0 or not st.props:
        return st
    p = st.p
    out = dict(p)
    f = lambda d: rotate_dir(d, rot)  # noqa: E731
    if "facing" in p:
        out["facing"] = f(p["facing"])
    if "axis" in p and rot % 2 == 1:
        out["axis"] = {"x": "z", "z": "x"}.get(p["axis"], p["axis"])
    if "rotation" in p:
        out["rotation"] = str((int(p["rotation"]) + 4 * rot) % 16)
    if "shape" in p and p["shape"] in RAIL_SHAPES:
        out["shape"] = _map_rail(p["shape"], f)
    if "orientation" in p:
        out["orientation"] = _map_orientation(p["orientation"], f)
    for d in HORIZ:
        if d in p:
            out[f(d)] = p[d]
    return st.with_props(out)


@dataclass(frozen=True)
class Transform:
    rot: int = 0
    mirror: str | None = None

    def vec(self, v: tuple[int, int, int]) -> tuple[int, int, int]:
        """变换一个相对向量（绕原点）。"""
        x, y, z = v
        if self.mirror == "x":
            x = -x
        elif self.mirror == "z":
            z = -z
        for _ in range(self.rot % 4):
            x, z = -z, x  # 顺时针：north(0,-1) -> east(1,0)
        return (x, y, z)

    def state(self, st: BlockState) -> BlockState:
        return rotate_state(mirror_state(st, self.mirror), self.rot)

    def dir(self, d: str) -> str:
        return rotate_dir(mirror_dir(d, self.mirror), self.rot)


def transform_in_box(blocks: list[tuple[tuple[int, int, int], BlockState]],
                     size: tuple[int, int, int], t: Transform):
    """在 size 盒子内变换，结果平移回非负坐标；返回 (blocks, new_size)。"""
    sx, sy, sz = size
    out = []
    for (x, y, z), st in blocks:
        if t.mirror == "x":
            x = sx - 1 - x
        elif t.mirror == "z":
            z = sz - 1 - z
        cx, cz = sx, sz
        for _ in range(t.rot % 4):
            x, z = cz - 1 - z, x
            cx, cz = cz, cx
        out.append(((x, y, z), t.state(st)))
    nsx, nsz = (sz, sx) if t.rot % 2 else (sx, sz)
    return out, (nsx, sy, nsz)
