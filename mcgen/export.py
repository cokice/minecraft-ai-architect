"""导出：Sponge Schematic v3 (.schem)、原版结构 (.nbt)、.mcfunction。

坐标统一平移到包围盒最小角 = (0,0,0)。
包围盒内、地面层以上未写入的格子导出为空气（/place 会清掉场地上的树和草）；
地面层及以下未写入的格子：.nbt 中省略（保留原地形）；.mcfunction 不清；
.schem 是稠密数组只能写空气 → 用 //paste -a 跳过空气以保留地形。
方块实体（箱子/告示牌/床/讲台…）只放方块本身，内容 TODO。
"""
from __future__ import annotations

import time
from pathlib import Path

import nbtlib
from nbtlib import ByteArray, Compound, Int, IntArray, List, Long, Short, String

from .blockdata import AIR, BlockRegistry, BlockState
from .compiler import Result
from .shapes import category

Vec = tuple[int, int, int]


def dense(res: Result, include_air=True, keep_ground=True):
    """返回 (size, {本地坐标: BlockState}, 原点偏移 lo)。

    include_air：用空气填满包围盒内未定义的格子（清场）。
    keep_ground：地面层（ground_y）及以下未定义的格子不填空气——保留原地形，
                 否则会在建筑周围挖出一圈坑、屋外花草失去支撑（实机测试发现）。"""
    lo, hi = res.bbox()
    size = tuple(hi[i] - lo[i] + 1 for i in range(3))
    cells = {}
    for p, c in res.grid.items():
        if not all(lo[i] <= p[i] <= hi[i] for i in range(3)):
            continue
        cells[(p[0] - lo[0], p[1] - lo[1], p[2] - lo[2])] = c.state
    if include_air:
        y_min = (res.ground_y - lo[1] + 1) if keep_ground else 0
        for x in range(size[0]):
            for y in range(max(0, y_min), size[1]):
                for z in range(size[2]):
                    cells.setdefault((x, y, z), AIR)
    return size, cells, lo


def _props_compound(st: BlockState) -> Compound:
    return Compound({k: String(v) for k, v in st.props})


def write_nbt(res: Result, reg: BlockRegistry, path: Path, include_air=True) -> dict:
    size, cells, lo = dense(res, include_air)
    palette: dict[BlockState, int] = {}
    blocks = []
    # 先实心方块、后附着方块，避免放置顺序问题（结构放置本身不依赖顺序，但保持整洁）
    for pos in sorted(cells, key=lambda p: (p[1], p[2], p[0])):
        st = cells[pos]
        idx = palette.setdefault(st, len(palette))
        blocks.append(Compound({"pos": List[Int]([Int(v) for v in pos]), "state": Int(idx)}))
    pal = []
    for st in palette:
        d = {"Name": String(st.name)}
        if st.props:
            d["Properties"] = _props_compound(st)
        pal.append(Compound(d))
    root = Compound({
        "DataVersion": Int(reg.data_version),
        "size": List[Int]([Int(v) for v in size]),
        "palette": List[Compound](pal),
        "blocks": List[Compound](blocks),
        "entities": List[Compound]([]),
    })
    nbtlib.File(root, gzipped=True).save(str(path))
    return {"size": size, "palette": len(pal), "blocks": len(blocks), "origin": lo}


def _varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def write_schem(res: Result, reg: BlockRegistry, path: Path, offset: Vec = (0, 0, 0)) -> dict:
    """Sponge Schematic v3。Data 按 x + z*W + y*W*L 顺序 varint 编码。
    offset：粘贴时最小角相对玩家位置的偏移（WorldEdit //paste 以玩家脚下方块为原点）。"""
    (w, h, l), cells, lo = dense(res, include_air=True, keep_ground=False)
    if max(w, h, l) > 65535:
        raise ValueError(f"建筑尺寸 {w}×{h}×{l} 超出 .schem 上限 65535")
    palette: dict[str, int] = {}
    data = bytearray()
    for y in range(h):
        for z in range(l):
            for x in range(w):
                key = cells[(x, y, z)].full()
                idx = palette.setdefault(key, len(palette))
                data += _varint(idx)
    schem = Compound({
        "Version": Int(3),
        "DataVersion": Int(reg.data_version),
        "Metadata": Compound({
            "Name": String(res.name),
            "Author": String("mcgen"),
            "Date": Long(int(time.time() * 1000)),
            "RequiredMods": List[String]([]),
        }),
        # unsigned short：按 16 位位模式写入
        "Width": Short(w - 65536 if w > 32767 else w), "Height": Short(h - 65536 if h > 32767 else h),
        "Length": Short(l - 65536 if l > 32767 else l),
        "Offset": IntArray(list(offset)),
        "Blocks": Compound({
            "Palette": Compound({k: Int(v) for k, v in palette.items()}),
            "Data": ByteArray([b if b < 128 else b - 256 for b in data]),
            "BlockEntities": List[Compound]([]),
        }),
    })
    nbtlib.File(Compound({"Schematic": schem}), gzipped=True).save(str(path))
    return {"size": (w, h, l), "palette": len(palette)}


_ATTACHED = {"wall_attached", "torch", "lantern", "chain", "carpet", "plate", "door", "bed", "cross",
             "pot", "candle", "ladder", "trapdoor"}


def write_mcfunction(res: Result, path: Path, y_offset: int = 0, clear=True) -> int:
    """纯 setblock 指令；相对执行者位置（~ ~ ~ 为包围盒最小角，y 再加 y_offset）。
    先清场（fill air，按 32768 上限分块），再放实心方块，最后放附着/多格方块。"""
    (w, h, l), cells, lo = dense(res, include_air=False)
    lines = [f"# {res.name} — 由 mcgen 生成。执行位置 = 建筑最小角（y 偏移 {y_offset}）",
             "# 箱子等方块实体内容为空（TODO）"]
    if clear:  # 只清地面层以上（保留地形）
        step = 32
        y_start = max(0, res.ground_y - lo[1] + 1)
        for x0 in range(0, w, step):
            for z0 in range(0, l, step):
                ys = max(1, 32768 // (min(step, w - x0) * min(step, l - z0)))
                for y0 in range(y_start, h, ys):
                    x1, y1, z1 = min(w, x0 + step) - 1, min(h, y0 + ys) - 1, min(l, z0 + step) - 1
                    lines.append(f"fill ~{x0} ~{y0 + y_offset} ~{z0} ~{x1} ~{y1 + y_offset} ~{z1} minecraft:air")
    ground_local = res.ground_y - lo[1]
    # 非空气方块全部放；空气只需补地面层及以下“显式写入”的（地面以上已由 fill 清空）
    items = [(p, st) for p, st in cells.items() if not st.is_air or p[1] <= ground_local]
    items.sort(key=lambda it: (category(it[1]) in _ATTACHED, it[0][1], it[1].get("half") == "upper",
                               it[1].get("part") == "head", it[0][2], it[0][0]))
    for (x, y, z), st in items:
        lines.append(f"setblock ~{x} ~{y + y_offset} ~{z} {st.full()} replace")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(items)
