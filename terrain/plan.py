"""编译、叠加、核查，以及只含差异方块的正向和反向 NBT。"""

from __future__ import annotations

import json
from collections import Counter, deque
from itertools import product
from pathlib import Path

import nbtlib

from mcgen.blockdata import BlockState, registry
from mcgen.compiler import Cell, Result, compile_spec
from mcgen.export import write_nbt
from mcgen.multiblock import companions
from mcgen.prefab import load_library
from mcgen.shapes import category, is_passable
from mcgen.transform import DIR_VEC, HORIZ
from mcgen.verify import verify_nbt
from .site import Site, WATER, tree, water


def add(a, b):
    return tuple(x + y for x, y in zip(a, b, strict=True))


def compile_file(path):
    reg = registry()
    errors = []
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    result = compile_spec(spec, reg, load_library(reg, errors=errors))
    if errors or result.errors:
        raise ValueError("\n".join(errors + list(map(str, result.errors))))
    return result


def solid(st):
    return category(st) in {"full", "glass", "slab_top", "stairs"} and st.short not in WATER | {"lava"}


def passable(st):
    return (
        is_passable(st) or category(st) in {"door", "fence_gate"} and st.short != "iron_door"
    ) and st.short not in WATER | {"barrier", "cobweb", "sweet_berry_bush"}


def routes(site, start):
    """保守的步行模型。脚坐标、两格净空、木门可开、上下楼梯，不跳跃。"""

    def free(p):
        return site.inside(*p) and passable(site.block(*p))

    def fits(p):
        b = add(p, (0, -1, 0))
        return free(p) and free(add(p, (0, 1, 0))) and site.inside(*b) and solid(site.block(*b))

    if not fits(start):
        return {}
    distance = {start: 0}
    queue = deque([start])
    while queue:
        p = queue.popleft()
        for d in HORIZ:
            dx, _, dz = DIR_VEC[d]
            for dy in (0, 1, -1):
                q = add(p, (dx, dy, dz))
                if q in distance or not fits(q):
                    continue
                if dy:
                    low, high = (p, q) if dy > 0 else (q, p)
                    stair = site.block(*add(high, (0, -1, 0)))
                    if not free(add(low, (0, 2, 0))) or category(stair) != "stairs":
                        continue
                    if stair.get("half") != "bottom" or DIR_VEC[stair.get("facing")] != (dx * dy, 0, dz * dy):
                        continue
                distance[q] = distance[p] + 1
                queue.append(q)
    return distance


def read_patch(path, origin):
    doc = nbtlib.load(path)
    pal = [
        BlockState.make(str(s["Name"]), {k: str(v) for k, v in s.get("Properties", {}).items()})
        for s in doc["palette"]
    ]
    return {add(origin, tuple(map(int, b["pos"]))): pal[int(b["state"])] for b in doc["blocks"]}


def write_patch(path, states):
    grid = {p: Cell(s, 0, "diff") for p, s in states.items()}
    res = Result("diff", grid, [], [], 0)
    info = write_nbt(res, registry(), path, include_air=False)
    if verify_nbt(path, registry()) or read_patch(path, info["origin"]) != states:
        raise ValueError("NBT 逐格回读失败")
    return info


class Plan:
    """origin 是 spec 的 (0,0,0) 在世界中的位置，和包围盒最小角无关。"""

    def __init__(self, site: Site, result: Result, origin, start=None, goals=None):
        if result.errors:
            raise ValueError("不能使用编译失败的规格")
        if not result.grid:
            raise ValueError("规格无方块")
        for point in (origin, *([start] if start is not None else []), *(goals or {}).values()):
            if len(point) != 3 or not all(type(v) is int for v in point):
                raise ValueError("位置需为三个整数")
        self.site, self.origin = site, tuple(origin)
        self.cells = {add(p, origin): c for p, c in result.grid.items()}
        self.before, self.after = {}, {}
        self.issues = []
        self.supports, self.doors = [], []
        self.room_hits, self.wet_edges = [], []
        self.destinations = {}
        for p, c in self.cells.items():
            old = site.block(*p)
            if old == c.state or (old.is_air and c.state.is_air):
                continue
            self.before[p], self.after[p] = old, c.state
            if p in site.protected or old.short in {"bedrock", "end_portal_frame", "barrier"}:
                self.issues.append(["protected", p])
            if tree(old):
                self.issues.append(["tree", p])
            if old.short == "lava":
                self.issues.append(["lava", p])
        for p, old in self.before.items():
            for delta, _ in companions(old):
                mate = add(p, delta)
                if mate not in self.after:
                    self.issues.append(["partial_multiblock", mate])
        self.merged = merged = site.overlay(self.after)
        for p, c in self.cells.items():
            below = add(p, (0, -1, 0))
            if c.tag == "footing" and (below not in self.cells or self.cells[below].tag != "footing"):
                self.supports.append(p)
                if not solid(merged.block(*below)):
                    self.issues.append(["unsupported", p])
            if category(c.state) == "door" and c.state.get("half") == "lower":
                self.doors.append(p)
                dx, _, dz = DIR_VEC[c.state.get("facing")]
                for sign in (-1, 1):
                    q = add(p, (dx * sign, 0, dz * sign))
                    if not all(passable(merged.block(*add(q, (0, j, 0)))) for j in (0, 1)):
                        self.issues.append(["blocked_door", q])
            if c.state.is_air and p in self.after:
                above = add(p, (0, 1, 0))
                if merged.inside(*above):
                    block = merged.block(*above)
                    if block.short in {
                        "gravel",
                        "sand",
                        "red_sand",
                        "suspicious_gravel",
                        "suspicious_sand",
                    } or block.short.endswith("_concrete_powder"):
                        self.issues.append(["falling_block", above])
                for d in (*HORIZ, "up"):
                    q = add(p, DIR_VEC[d] if d != "up" else (0, 1, 0))
                    if not merged.inside(*q):
                        self.issues.append(["unknown_edge", q])
                    elif water(merged.block(*q)) or merged.block(*q).short == "lava":
                        self.wet_edges.append(p)
                        self.issues.append(["liquid_edge", p])
                        break
        for room in result.rooms:
            for pos in product(*(range(a, b + 1) for a, b in zip(room.lo, room.hi))):
                p = add(pos, origin)
                if p not in self.cells and not merged.block(*p).is_air:
                    self.room_hits.append(p)
                    self.issues.append(["uncleared_room", p])
        if start is not None:
            reach = routes(merged, add(start, origin))
            if not reach:
                self.issues.append(["blocked_start", add(start, origin)])
            for name, target in (goals or {}).items():
                p = add(target, origin)
                self.destinations[name] = reach.get(p)
                if p not in reach:
                    self.issues.append(["unreachable:" + name, p])
            for room in result.rooms:
                if not any(
                    add((x, room.lo[1], z), origin) in reach
                    for x in range(room.lo[0], room.hi[0] + 1)
                    for z in range(room.lo[2], room.hi[2] + 1)
                ):
                    self.issues.append(["unreachable_room:" + room.id, add(room.lo, origin)])
            for p in self.doors:
                if p not in reach:
                    self.issues.append(["unreachable_door", p])
        elif goals:
            raise ValueError("指定目标时也需提供 start")
        self.start = add(start, origin) if start is not None else None

    def summary(self):
        return dict(
            world=self.site.world,
            dimension="minecraft:overworld",
            scan_sha256=self.site.digest(),
            origin=self.origin,
            changed=len(self.after),
            added=sum(s.is_air for s in self.before.values()),
            replaced=sum(not self.before[p].is_air and not s.is_air for p, s in self.after.items()),
            carved=sum(s.is_air for s in self.after.values()),
            water_replaced=sum(water(s) for s in self.before.values()),
            original_non_air=Counter(s.short for s in self.before.values() if not s.is_air),
            footings=len(self.supports),
            doors=len(self.doors),
            start=self.start,
            walk_steps=self.destinations,
            issues=self.issues,
        )

    def export(self, directory):
        if self.issues or not self.after:
            raise ValueError("存在冲突或未产生改动，不导出")
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        if any((directory / name).exists() for name in ("build.nbt", "restore.nbt")):
            raise FileExistsError("输出目录已有放置或还原文件")
        info = write_patch(directory / "build.nbt", self.after)
        undo = write_patch(directory / "restore.nbt", self.before)
        if info["origin"] != undo["origin"] or info["size"] != undo["size"]:
            raise ValueError("恢复文件坐标不匹配")
        recovered = self.merged.overlay(read_patch(directory / "restore.nbt", undo["origin"]))
        if any(recovered.block(*p) != st for p, st in self.before.items()):
            raise ValueError("还原校验失败")
        return info
