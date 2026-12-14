"""家具预制件库（prefabs/*.json）。

约定：局部坐标 x 东 / y 上 / z 南，家具“正面”（使用者所在一侧）统一朝北（-z），
背面贴着 z 最大一侧的墙。放置时 facing = 正面在世界中的朝向。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .blockdata import BlockRegistry, BlockState, StateError
from .multiblock import companions
from .transform import Transform, facing_to_rot

PREFAB_DIR = Path(__file__).resolve().parent.parent / "prefabs"

Vec = tuple[int, int, int]


class PrefabError(ValueError):
    pass


@dataclass
class Prefab:
    name: str
    size: Vec
    anchor: Vec
    tags: list[str]
    description: str
    blocks: list[tuple[Vec, BlockState]]
    replaces_shell: bool = False
    meta: dict = field(default_factory=dict)

    def placed(self, pos: Vec, facing: str = "north", mirror: str | None = None,
               complete: bool = False, align: str = "corner") -> list[tuple[Vec, BlockState]]:
        """返回放置到世界后的 [(世界坐标, 状态)]。

        align="corner"（默认）：pos = 旋转后整个 size 包围盒的最小角（x/y/z 都最小）。
        align="anchor"：pos = 预制件 anchor 点的世界坐标，绕 anchor 旋转。
        """
        t = Transform(facing_to_rot(facing), mirror)
        ax, ay, az = self.anchor
        src = self.completed() if complete else self.blocks
        shift = (0, 0, 0)
        if align == "corner":
            sx, sy, sz = self.size
            corners = [t.vec((x - ax, y - ay, z - az)) for x in (0, sx - 1) for y in (0, sy - 1) for z in (0, sz - 1)]
            shift = tuple(-min(c[i] for c in corners) for i in range(3))
        elif align != "anchor":
            raise ValueError(f"align 只能是 corner 或 anchor，收到 {align!r}")
        out = []
        for (x, y, z), st in src:
            dx, dy, dz = t.vec((x - ax, y - ay, z - az))
            out.append(((pos[0] + dx + shift[0], pos[1] + dy + shift[1], pos[2] + dz + shift[2]), t.state(st)))
        return out

    def footprint(self, facing: str = "north") -> Vec:
        """旋转后的包围盒尺寸 (x, y, z)。"""
        sx, sy, sz = self.size
        return (sz, sy, sx) if facing in ("east", "west") else (sx, sy, sz)

    def completed(self) -> list[tuple[Vec, BlockState]]:
        """补全多格方块后的局部方块表（测试/预览用；编译器在世界坐标里另做一次）。"""
        cells = dict(self.blocks)
        for (x, y, z), st in list(self.blocks):
            for (dx, dy, dz), cst in companions(st):
                cells.setdefault((x + dx, y + dy, z + dz), cst)
        return list(cells.items())


def _expand(entry: dict, reg: BlockRegistry, where: str) -> list[tuple[Vec, BlockState]]:
    if "state" not in entry or "pos" not in entry:
        raise PrefabError(f"{where}: 需要 pos 和 state")
    try:
        st = reg.parse(entry["state"])
    except StateError as e:
        raise PrefabError(f"{where}: {e}") from None
    x0, y0, z0 = entry["pos"]
    x1, y1, z1 = entry.get("to", entry["pos"])
    out = []
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                out.append(((x, y, z), st))
    return out


def _vec3(v, what: str):
    if not (isinstance(v, list) and len(v) == 3 and all(isinstance(c, int) for c in v)):
        raise PrefabError(f"{what} 应为 [x, y, z] 整数数组，收到 {v!r}")
    return tuple(v)


def load_prefab(path: Path, reg: BlockRegistry) -> Prefab:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise PrefabError(f"{path.name}: JSON 语法错误（第 {e.lineno} 行第 {e.colno} 列）: {e.msg}") from None
    if not isinstance(d, dict):
        raise PrefabError(f"{path.name}: 顶层应为 JSON 对象")
    name = d.get("name", path.stem)
    if not isinstance(name, str) or not name:
        raise PrefabError(f"{path.name}: name 应为非空字符串")
    if "size" not in d:
        raise PrefabError(f"{path.name}: 缺少 size")
    size = _vec3(d["size"], f"{path.name} size")
    if min(size) < 1:
        raise PrefabError(f"{path.name}: size 每一维至少为 1")
    anchor = _vec3(d.get("anchor", [0, 0, 0]), f"{path.name} anchor")
    entries = d.get("blocks", [])
    if not isinstance(entries, list):
        raise PrefabError(f"{path.name}: blocks 应为数组")
    blocks: dict[Vec, BlockState] = {}
    for i, e in enumerate(entries):
        where = f"{path.name} blocks[{i}]"
        if not isinstance(e, dict):
            raise PrefabError(f"{where}: 条目应为对象")
        _vec3(e.get("pos"), f"{where} pos")
        if "to" in e:
            _vec3(e["to"], f"{where} to")
        if not isinstance(e.get("state"), str):
            raise PrefabError(f"{where}: state 应为字符串")
        for pos, st in _expand(e, reg, where):
            blocks[pos] = st  # 后写覆盖先写
    for (x, y, z) in blocks:
        if not (0 <= x < size[0] and 0 <= y < size[1] and 0 <= z < size[2]):
            raise PrefabError(f"{path.name}: 方块 {(x, y, z)} 超出 size {list(size)}")
    p = Prefab(name=name, size=size, anchor=anchor,
               tags=d.get("tags", []) if isinstance(d.get("tags", []), list) else [],
               description=str(d.get("description", "")),
               blocks=list(blocks.items()), replaces_shell=bool(d.get("replaces_shell", False)),
               meta={k: v for k, v in d.items() if k not in ("blocks",)})
    for (x, y, z), st in p.completed():
        if not (0 <= x < size[0] and 0 <= y < size[1] and 0 <= z < size[2]):
            raise PrefabError(f"{path.name}: 多格方块补全后 {(x, y, z)} ({st}) 超出 size {list(size)}")
    return p


def load_library(reg: BlockRegistry, directory: Path = PREFAB_DIR,
                 errors: list[str] | None = None) -> dict[str, Prefab]:
    """加载目录下全部预制件。给了 errors 列表时，坏文件记入列表并跳过；否则直接抛 PrefabError。"""
    lib: dict[str, Prefab] = {}
    for f in sorted(directory.glob("*.json")):
        try:
            p = load_prefab(f, reg)
            if p.name in lib:
                raise PrefabError(f"{f.name}: 预制件重名 {p.name!r}")
        except PrefabError as e:
            if errors is None:
                raise
            errors.append(str(e))
            continue
        lib[p.name] = p
    return lib
