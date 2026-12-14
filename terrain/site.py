"""主世界 Anvil 读取与独立快照。不会将未知区块当作空气。"""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import math
import zlib
from contextlib import ExitStack
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import nbtlib
import numpy as np

from mcgen.blockdata import AIR, BlockState, registry
from mcgen.shapes import category

Y0, Y1 = -64, 319
WATER = {"water", "bubble_column", "seagrass", "tall_seagrass", "kelp", "kelp_plant"}
SOFT = {
    "vine",
    "snow",
    "moss_carpet",
    "pale_moss_carpet",
    "lily_pad",
    "glow_lichen",
    "hanging_roots",
    "cave_vines",
    "cave_vines_plant",
    "bamboo",
    "weeping_vines",
    "twisting_vines",
    "spore_blossom",
    "big_dripleaf",
    "big_dripleaf_stem",
    "small_dripleaf",
}


def tree(s):
    return s.short.endswith(("_log", "_leaves", "_wood")) or s.short in {
        "mangrove_roots",
        "brown_mushroom_block",
        "red_mushroom_block",
        "mushroom_stem",
    }


def water(s):
    return s.short in WATER or s.get("waterlogged") == "true"


def surface(s):
    return (
        not s.is_air
        and not tree(s)
        and s.short not in SOFT | WATER | {"lava"}
        and category(s) not in {"cross", "torch", "wall_attached", "none"}
    )


def unpack(packed, count, n, min_bits):
    """26.2 的每个 long 独立装填，末端不足一个索引的 bit 空置。"""
    if n == 1:
        return np.zeros(count, dtype=np.int32)
    if n < 1 or packed is None:
        raise ValueError("缺失 palette 或 data")
    bits = max(min_bits, (n - 1).bit_length())
    per = 64 // bits
    if len(packed) != (count + per - 1) // per:
        raise ValueError("区段 data 长度异常")
    i = np.arange(count, dtype=np.int64)
    values = (np.asarray(packed, dtype=np.int64)[i // per] >> (i % per * bits)) & ((1 << bits) - 1)
    if values.max() >= n:
        raise ValueError("区段调色板索引越界")
    return values


def chunk(file, cx, cz):
    file.seek(4 * (cx % 32 + cz % 32 * 32))
    entry = file.read(4)
    sector = int.from_bytes(entry[:3], "big")
    if len(entry) != 4 or sector < 2 or not entry[3]:
        raise ValueError(f"区块 ({cx}, {cz}) 尚未生成或位置表异常")
    file.seek(sector * 4096)
    length = int.from_bytes(file.read(4), "big")
    if not 1 < length <= entry[3] * 4096 - 4:
        raise ValueError(f"区块 ({cx}, {cz}) 长度异常或使用外置区块")
    method = file.read(1)
    raw = file.read(length - 1)
    if len(raw) != length - 1:
        raise ValueError("区块不完整")
    codecs = {b"\x01": gzip.decompress, b"\x02": zlib.decompress, b"\x03": lambda b: b}
    if method not in codecs:
        raise ValueError(f"不支持的区块压缩类型 {method.hex()}")
    root = nbtlib.File.parse(io.BytesIO(codecs[method](raw)))
    if (root["xPos"], root["zPos"]) != (cx, cz) or root["Status"] != "minecraft:full":
        raise ValueError(f"区块 ({cx}, {cz}) 坐标异常或未完整生成")
    if root["DataVersion"] != registry().data_version or root["yPos"] != -4:
        raise ValueError(f"区块 ({cx}, {cz}) 不是已升级的 26.2 主世界区块")
    return root


def player_center(world):
    path = Path(world) / "players" / "data"
    files = list(path.glob("*.dat"))
    if len(files) != 1:
        raise ValueError("没有唯一玩家记录，请用 --center X Z 指定坐标")
    player = nbtlib.load(files[0])
    if player["Dimension"] != "minecraft:overworld":
        raise ValueError("玩家不在主世界，请指定主世界坐标")
    return tuple(math.floor(player["Pos"][i]) for i in (0, 2))


@dataclass
class Site:
    world: str
    x0: int
    z0: int
    ids: np.ndarray  # [y,z,x]，覆盖主世界完整高度
    palette: tuple[BlockState, ...]
    biomes: np.ndarray  # [y//4,z,x]，横向已展开
    names: tuple[str, ...]
    protected: frozenset  # 只保存方块实体位置，不提取容器内容

    def __post_init__(self):
        h, d, w = self.ids.shape
        if h != Y1 - Y0 + 1 or self.biomes.shape != (h // 4, d, w):
            raise ValueError("快照尺寸异常")
        if self.ids.dtype != np.uint16 or self.biomes.dtype != np.uint16:
            raise ValueError("快照索引类型异常")
        if self.ids.max() >= len(self.palette) or self.biomes.max() >= len(self.names):
            raise ValueError("快照索引越界")
        self.ids.setflags(write=False)
        self.biomes.setflags(write=False)
        self.x1, self.z1 = self.x0 + w - 1, self.z0 + d - 1

    def metadata(self):
        return dict(
            format=1,
            world=self.world,
            version=registry().data_version,
            dimension="minecraft:overworld",
            lo=[self.x0, Y0, self.z0],
            hi=[self.x1, Y1, self.z1],
            protected=sorted(self.protected),
            palette=[s.full() for s in self.palette],
            biomes=self.names,
        )

    def digest(self):
        h = hashlib.sha256(json.dumps(self.metadata(), sort_keys=True).encode())
        for a in (self.ids, self.biomes):
            h.update(a.astype("<u2", copy=False).tobytes())
        return h.hexdigest()

    def save(self, path):
        with Path(path).open("wb") as f:
            np.savez_compressed(
                f, ids=self.ids, biomes=self.biomes, meta=json.dumps(self.metadata()), sha=self.digest()
            )

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            m = json.loads(str(data["meta"]))
            if m["format"] != 1 or m["version"] != registry().data_version:
                raise ValueError("快照版本不匹配")
            obj = cls(
                m["world"],
                m["lo"][0],
                m["lo"][2],
                data["ids"],
                tuple(registry().parse(s) for s in m["palette"]),
                data["biomes"],
                tuple(m["biomes"]),
                frozenset(map(tuple, m["protected"])),
            )
            if obj.digest() != str(data["sha"]):
                raise ValueError("快照校验失败")
            return obj

    def inside(self, x, y, z):
        return self.x0 <= x <= self.x1 and Y0 <= y <= Y1 and self.z0 <= z <= self.z1

    def index(self, x, y, z):
        if not self.inside(x, y, z):
            raise ValueError(f"超出快照范围 {(x, y, z)}")
        return y - Y0, z - self.z0, x - self.x0

    def block(self, x, y, z):
        return self.palette[self.ids[self.index(x, y, z)]]

    def biome(self, x, y, z):
        j, k, i = self.index(x, y, z)
        return self.names[self.biomes[j // 4, k, i]]

    def region(self, start, end):
        a, b = self.index(*start), self.index(*end)
        if any(i > j for i, j in zip(a, b)):
            raise ValueError("区域起点必须小于等于终点")
        return self.ids[tuple(slice(i, j + 1) for i, j in zip(a, b))]

    def column(self, x, z):
        ids = self.region((x, Y0, z), (x, Y1, z))[:, 0, 0]
        return [self.palette[v] for v in ids]

    def slice(self, axis, value):
        if axis not in "xyz" or len(axis) != 1:
            raise ValueError("axis 只能是 x/y/z")
        a, b = [self.x0, Y0, self.z0], [self.x1, Y1, self.z1]
        dim = "xyz".index(axis)
        a[dim] = b[dim] = value
        return self.region(a, b).squeeze(axis=(2, 0, 1)[dim])

    @cached_property
    def levels(self):
        def top(predicate):
            mask = np.array([predicate(s) for s in self.palette])[self.ids]
            return np.where(mask.any(axis=0), Y1 - mask[::-1].argmax(axis=0), Y0 - 1)

        return dict(
            ground=top(surface),
            water=top(water),
            canopy=top(tree),
            top=top(lambda s: not s.is_air),
            lava=top(lambda s: s.short == "lava"),
        )

    def heightmap(self, x1, z1, x2, z2, kind="ground"):
        a, b = self.index(x1, Y0, z1), self.index(x2, Y0, z2)
        if x1 > x2 or z1 > z2:
            raise ValueError("高度图范围无效")
        return self.levels[kind][a[1] : b[1] + 1, a[2] : b[2] + 1].copy()

    def ground_y(self, x, z):
        _, k, i = self.index(x, Y0, z)
        value = int(self.levels["ground"][k, i])
        if value < Y0:
            raise ValueError(f"此列无地面 {(x, z)}")
        return value

    def overlay(self, edits):
        ids = self.ids.copy()
        lut = {s: i for i, s in enumerate(self.palette)}
        for pos, state in edits.items():
            ids[self.index(*pos)] = lut.setdefault(state, len(lut))
        return Site(self.world, self.x0, self.z0, ids, tuple(lut), self.biomes, self.names, self.protected)


def scan(world, center=None, radius=32):
    """对关闭的本地世界进行一次只读扫描，区块缺失时明确报错。"""
    world = Path(world).resolve()
    reg = registry()
    if nbtlib.load(world / "level.dat")["Data"]["DataVersion"] != reg.data_version:
        raise ValueError("需要 Minecraft Java 26.2 存档")
    if not 0 <= radius <= 128:
        raise ValueError("半径应在 0 至 128 之间")
    x, z = center if center is not None else player_center(world)
    x0, z0, x1, z1 = x - radius, z - radius, x + radius, z + radius
    n = radius * 2 + 1
    ids = np.zeros((384, n, n), dtype=np.uint16)
    biomes = np.zeros((96, n, n), dtype=np.uint16)
    palette, names, protected = {AIR: 0}, {}, set()
    files, stamps = {}, {}
    with ExitStack() as stack:
        for cz in range(z0 // 16, z1 // 16 + 1):
            for cx in range(x0 // 16, x1 // 16 + 1):
                path = world / "dimensions/minecraft/overworld/region" / f"r.{cx // 32}.{cz // 32}.mca"
                if path not in files:
                    stamps[path] = path.stat().st_mtime_ns
                    files[path] = stack.enter_context(path.open("rb"))
                root = chunk(files[path], cx, cz)
                xs, xe = max(x0, cx * 16), min(x1 + 1, cx * 16 + 16)
                zs, ze = max(z0, cz * 16), min(z1 + 1, cz * 16 + 16)
                src = (slice(None), slice(zs - cz * 16, ze - cz * 16), slice(xs - cx * 16, xe - cx * 16))
                dst = (slice(zs - z0, ze - z0), slice(xs - x0, xe - x0))
                for obj in root["block_entities"]:
                    p = tuple(int(obj[k]) for k in "xyz")
                    if xs <= p[0] < xe and zs <= p[2] < ze:
                        protected.add(p)
                seen = set()
                for sec in root["sections"]:
                    j = int(sec["Y"]) + 4
                    if not 0 <= j < 24:
                        continue
                    if j in seen:
                        raise ValueError("重复的区段")
                    seen.add(j)
                    blocks = sec["block_states"]
                    codes = []
                    for part in blocks["palette"]:
                        props = {k: str(v) for k, v in part.get("Properties", {}).items()}
                        st = reg.normalize(BlockState.make(str(part["Name"]), props))
                        codes.append(palette.setdefault(st, len(palette)))
                    values = unpack(blocks.get("data"), 4096, len(codes), 4).reshape(16, 16, 16)
                    ids[(slice(j * 16, j * 16 + 16), *dst)] = np.asarray(codes)[values[src]]
                    bio = sec["biomes"]
                    codes = [names.setdefault(str(s), len(names)) for s in bio["palette"]]
                    values = unpack(bio.get("data"), 64, len(codes), 1).reshape(4, 4, 4)
                    expanded = np.asarray(codes)[values].repeat(4, 1).repeat(4, 2)
                    biomes[(slice(j * 4, j * 4 + 4), *dst)] = expanded[src]
                if len(seen) != 24:
                    raise ValueError(f"区块 ({cx},{cz}) 区段不全")
        if any(p.stat().st_mtime_ns != stamp for p, stamp in stamps.items()):
            raise ValueError("扫描时区域文件发生变化，请退出存档后重试")
    return Site(world.name, x0, z0, ids, tuple(palette), biomes, tuple(names), frozenset(protected))
