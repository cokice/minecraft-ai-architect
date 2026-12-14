"""川濑居，专为 kawase_scan 快照设计。仅写本作品规格，不接触游戏目录。"""

import json
from pathlib import Path

from terrain import Site

ROOT = Path(__file__).resolve().parents[1]
site = Site.load(ROOT / "out/kawase_scan/site.npz")
origin = (-608, 62, 432)
assert (site.x0, site.z0) == (origin[0], origin[2])
shell, rooms, openings, blocks = [], [], [], []


def box(a, b, state, tag="shell"):
    shell.append(dict(type="box", **{"from": a}, to=b, block=state, tag=tag))


def at(x, y, z, state):
    blocks.append(dict(pos=[x, y, z], state=state))


def room(name, purpose, a, b):
    rooms.append(dict(id=name, purpose=purpose, **{"from": a}, to=b))


def door(x, y, z, side):
    openings.append(dict(type="door", pos=[x, y, z], facing=side, block="spruce_door"))


def light(x, y, z):
    at(x, y, z, "lantern[hanging=true]")


def ground(x, z):
    return site.ground_y(origin[0] + x, origin[2] + z) - origin[1]


def pier(x, z, level):
    # 这些点由设计指定，长度取自河床与坡面。保持水下基脚为整块石材。
    first = ground(x, z) + 1
    if first < level:
        box([x, first, z], [x, first, z], "andesite", "footing")
        if first + 1 < level:
            box([x, first + 1, z], [x, level - 1, z], "spruce_log", "footing")


def rail(x1, z1, x2, z2, y):
    box([x1, y, z1], [x2, y, z2], "dark_oak_fence")


def lamp(x, y, z):
    at(x, y, z, "stripped_spruce_log")
    at(x, y + 1, z, "lantern")


# 低水位的 T 形渡口。中线留给步行，东西两侧靠船。
box([10, 1, 7], [19, 1, 10], "spruce_planks")
box([13, 1, 11], [17, 1, 20], "spruce_planks")
box([14, 1, 8], [16, 1, 20], "oak_planks")
for x, z in [
    (10, 7),
    (19, 7),
    (10, 10),
    (19, 10),
    (13, 13),
    (17, 13),
    (13, 17),
    (17, 17),
    (13, 20),
    (17, 20),
]:
    pier(x, z, 1)
    at(x, 1, z, "spruce_log")
    if z in (7, 13, 20):
        lamp(x, 2, z)
    else:
        at(x, 2, z, "spruce_slab")
for x in (13, 17):
    rail(x, 14, x, 16, 2)
    rail(x, 18, x, 19, 2)
at(11, 2, 10, "barrel[facing=up]")
at(12, 2, 10, "barrel[facing=up]")
at(18, 2, 10, "barrel[facing=up]")
for z, y in [(21, 2), (22, 3)]:
    box([13, 1, z], [17, y - 1, z], "stone_bricks")
    box([14, y, z], [16, y, z], "spruce_stairs[facing=south]")
    for x in (13, 17):
        at(x, y, z, "polished_andesite")
        at(x, y + 1, z, "dark_oak_fence")

# 临水工坊，南廊收窄后转入登坡的台阶。
box([8, 3, 23], [21, 3, 35], "spruce_planks")
box([8, 3, 36], [17, 3, 40], "spruce_planks")
box([11, 3, 27], [19, 3, 33], "stripped_birch_wood")
for x in (8, 11, 15, 19, 21):
    for z in (23, 27, 33, 35):
        pier(x, z, 3)
for x in (8, 12, 17):
    pier(x, 40, 3)
rail(8, 23, 12, 23, 4)
rail(18, 23, 21, 23, 4)
rail(8, 24, 8, 40, 4)
rail(9, 40, 17, 40, 4)
rail(21, 27, 21, 35, 4)
for x, z in [(8, 23), (12, 23), (18, 23), (8, 35), (8, 40), (17, 40)]:
    lamp(x, 4, z)
room("workshop", "河岸锻造与储物工坊", [11, 4, 27], [19, 8, 33])
box([11, 4, 27], [19, 8, 33], "air")
for z in (26, 34):
    box([10, 4, z], [20, 8, z], "white_terracotta")
    box([10, 4, z], [20, 4, z], "stripped_spruce_wood")
    for x in (11, 17):
        box([x, 5, z], [x + 2, 7, z], "glass_pane")
    for x in (10, 14, 16, 20):
        box([x, 4, z], [x, 9, z], "dark_oak_log")
    box([9, 8, z], [21, 8, z], "stripped_spruce_log[axis=x]")
    for x in (10, 14, 16, 20):
        at(
            x,
            7,
            z + (-1 if z == 26 else 1),
            "spruce_stairs[half=top,facing=" + ("south" if z == 26 else "north") + "]",
        )
    door(15, 4, z, "north" if z == 26 else "south")
for x in (10, 20):
    box([x, 4, 27], [x, 8, 33], "stripped_spruce_wood")
    for z in (27, 31):
        box([x, 5, z], [x, 7, z + 2], "glass_pane")
    box([x, 4, 30], [x, 12, 30], "dark_oak_log")
    for dz, h in enumerate([12, 11, 10, 9, 8]):
        for sign in (-1, 1):
            z = 30 + dz * sign
            if dz and h >= 9:
                box([x, 9, z], [x, h, z], "calcite")
    box([x, 8, 25], [x, 8, 35], "dark_oak_log[axis=z]")
    box([x, 9, 30], [x, 11, 30], "white_stained_glass")
for z in (26, 30, 34):
    box([10, 8, z], [20, 8, z], "dark_oak_log[axis=x]")
for x in (12, 18):
    for z in (26, 30, 34):
        light(x, 7, z if z == 30 else z + (1 if z == 26 else -1))
        if z != 30:
            box([x, 8, z - 1], [x, 8, z + 1], "stripped_spruce_log[axis=z]")
for x in (12, 18):
    light(x, 7, 25)
    light(x, 7, 35)
# 横向长脊，青铜瓦面和深灰色封边。
for dz, h in enumerate([13, 12, 11, 10, 9, 9, 8]):
    for sign in (-1, 1) if dz else (1,):
        z = 30 + sign * dz
        facing = "south" if sign < 0 else "north"
        roof = "waxed_oxidized_cut_copper_stairs[facing=" + facing + "]"
        if dz in (0, 5):
            roof = "deepslate_tiles" if not dz else "waxed_oxidized_cut_copper_slab"
        box([8, h, z], [22, h, z], roof, "roof")
        if dz in (1, 2, 3, 4, 6):
            box([9, h - 1, z], [21, h - 1, z], "spruce_slab[type=top]", "roof")
        for x in (8, 22):
            edge = "deepslate_tile_stairs[facing=" + facing + "]" if dz not in (0, 5) else "deepslate_tiles"
            box([x, h, z], [x, h, z], edge, "roof")
box([7, 13, 30], [23, 13, 30], "deepslate_tiles", "roof")
for x in (7, 23):
    box([x, 14, 30], [x, 14, 30], "polished_blackstone_brick_slab", "roof")
for z, block in enumerate(
    [
        "crafting_table",
        "smithing_table",
        "stonecutter",
        "anvil",
        "grindstone[facing=east]",
        "cartography_table",
        "fletching_table",
    ],
    27,
):
    at(11, 4, z, block)
for z, block in enumerate(
    ["barrel", "furnace", "blast_furnace", "smoker", "furnace", "barrel", "barrel"], 27
):
    at(19, 4, z, block + "[facing=west]")
for x in (12, 13, 17, 18):
    at(x, 4, 33, "barrel[facing=north]")
    at(x, 5, 33, "barrel[facing=north]")
at(13, 4, 30, "crafting_table")
at(17, 4, 30, "copper_chest[facing=west]")

# 贴着等高线向东的廊桥，尽头是主屋地板下嵌进坡地的储藏室。
box([22, 3, 24], [34, 3, 26], "spruce_planks")
box([30, 3, 27], [34, 3, 32], "spruce_planks")
rail(22, 24, 34, 24, 4)
rail(22, 26, 30, 26, 4)
rail(30, 27, 30, 31, 4)
rail(34, 25, 34, 31, 4)
for x, z in [(22, 24), (26, 24), (26, 26), (30, 24), (34, 24), (30, 28), (34, 28)]:
    pier(x, z, 3)
    if z == 24:
        lamp(x, 4, z)
box([29, 3, 32], [35, 6, 39], "stone_bricks")
box([30, 4, 33], [34, 6, 38], "air")
room("cellar", "坡内酒窖与库房", [30, 4, 33], [34, 6, 38])
door(32, 4, 32, "north")
for x in (30, 34):
    box([x, 4, 34], [x, 5, 38], "barrel[facing=" + ("east" if x == 30 else "west") + "]")
for x in (31, 33):
    at(x, 5, 32, "iron_bars")
    at(x, 6, 32, "stripped_spruce_log[axis=x]")
    at(x, 4, 38, "chest[facing=north]")
for z in (34, 37):
    light(32, 6, z)

# 四级折转楼梯从低处南廊接主屋的西廊。
for x in range(18, 22):
    y = x - 14
    box([x, 3, 36], [x, y - 1, 40], "stone_bricks")
    box([x, y, 37], [x, y, 39], "spruce_stairs[facing=east]")
    for z in (36, 40):
        at(x, y, z, "polished_andesite")
        at(x, y + 1, z, "dark_oak_fence")

# 主屋挑台北缘高出地面四至七格，南缘直接落在坡顶草地上。
box([22, 7, 28], [41, 7, 45], "spruce_planks")
for z in (38, 42):
    box([25, 6, z], [25, 6, z], "air")
box([26, 7, 33], [38, 7, 42], "oak_planks")
box([22, 8, 28], [41, 10, 45], "air")
for x in (22, 25, 29, 35, 39, 41):
    for z in (28, 32, 37, 43, 45):
        if 29 <= x <= 35 and 32 <= z <= 39:
            continue
        pier(x, z, 7)
for z in (28, 32):
    box([22, 6, z], [41, 6, z], "dark_oak_log[axis=x]")
for x in (22, 25, 39, 41):
    box([x, 6, 28], [x, 6, 36], "dark_oak_log[axis=z]")
rail(22, 28, 41, 28, 8)
rail(22, 29, 22, 36, 8)
rail(22, 40, 22, 45, 8)
rail(23, 45, 28, 45, 8)
rail(41, 29, 41, 37, 8)
for x, z in [(22, 28), (27, 28), (37, 28), (41, 28), (22, 36), (22, 40), (22, 45), (28, 45), (41, 37)]:
    lamp(x, 8, z)
for x in (31, 32, 33):
    for z in range(46, 50):
        at(x, 7, z, "andesite" if (x + z) % 3 == 0 else "gravel" if ground(x, z) == 7 else "stone_bricks")
        box([x, 8, z], [x, 10, z], "air")
room("great_room", "临河起居厅与开放厨房", [26, 8, 33], [38, 12, 37])
room("suite", "卧室", [26, 8, 39], [30, 12, 42])
room("hall", "贯通南北的门厅", [31, 8, 38], [33, 12, 42])
room("library", "附魔书房", [34, 8, 39], [38, 12, 42])
for z in (32, 43):
    box([25, 8, z], [39, 12, z], "calcite")
    box([25, 8, z], [39, 8, z], "stripped_spruce_log[axis=x]")
    for x in (26, 35):
        box([x, 9, z], [x + 3, 11, z], "white_stained_glass_pane")
    for x in (25, 30, 34, 39):
        box([x, 8, z], [x, 13, z], "dark_oak_log")
    for x in (31, 33):
        box([x, 8, z], [x, 11, z], "stripped_spruce_log")
    at(32, 10, z, "stripped_spruce_wood")
    at(32, 11, z, "white_stained_glass")
    door(32, 8, z, "north" if z == 32 else "south")
    box([24, 12, z], [40, 12, z], "dark_oak_log[axis=x]")
    for x in (25, 30, 34, 39):
        ext = z + (-1 if z == 32 else 1)
        box([x, 12, ext], [x, 13, ext], "stripped_spruce_wood")
        light(x, 11, ext)
    # 山墙三角窗、中柱和木格栅。
    for x in range(26, 39):
        high = 19 - abs(x - 32)
        material = (
            "stripped_spruce_log" if x % 3 == 2 else "calcite" if abs(x - 32) > 3 else "white_stained_glass"
        )
        box([x, 13, z], [x, high, z], material)
    box([28, 15, z], [36, 15, z], "dark_oak_log[axis=x]")
    box([32, 13, z], [32, 19, z], "dark_oak_log")
for x in (25, 39):
    box([x, 8, 33], [x, 12, 42], "calcite")
    box([x, 8, 33], [x, 8, 42], "stripped_spruce_log[axis=z]")
    for z in (33, 39):
        box([x, 9, z], [x, 11, z + 3], "glass_pane")
    for z in (37, 38):
        box([x, 8, z], [x, 13, z], "dark_oak_log")
    box([x, 12, 31], [x, 12, 44], "dark_oak_log[axis=z]")
door(25, 8, 37, "west")
for z in (32, 37, 43):
    box([25, 13, z], [39, 13, z], "stripped_spruce_log[axis=x]")
for x in (25, 30, 34, 39):
    box([x, 13, 30], [x, 13, 45], "dark_oak_log[axis=z]")
for x in (30, 34):
    box([x, 8, 38], [x, 13, 38], "dark_oak_log")
for x in (31, 33):
    box([x, 8, 39], [x, 12, 42], "white_terracotta")
for x in (26, 34):
    box([x, 8, 38], [x + 4, 12, 38], "stripped_oak_wood")
for x in (28, 36):
    door(x, 8, 38, "north")
for x in (26, 30, 34, 38):
    at(x, 10, 38, "shroomlight")
box([26, 13, 39], [38, 13, 42], "spruce_planks")
for x in (28, 36):
    light(x, 12, 41)
    for z in (34, 37):
        at(x, 12, z, "iron_chain")
        light(x, 11, z)
box([26, 13, 34], [38, 13, 34], "stripped_spruce_log[axis=x]")
light(32, 12, 40)
box([32, 13, 30], [32, 13, 45], "dark_oak_log[axis=z]")
for z in (30, 45):
    light(32, 12, z)
# 深灰大屋面，低坡出檐，正脊下铜绿收边。
for dx, h in enumerate([20, 19, 18, 17, 16, 15, 14, 14, 13, 13]):
    for sign in (-1, 1) if dx else (1,):
        x = 32 + dx * sign
        face = "east" if sign < 0 else "west"
        roof = "deepslate_tile_stairs[facing=" + face + "]"
        if dx in (7, 9):
            roof = "deepslate_tile_slab"
        if dx == 0:
            roof = "deepslate_tiles"
        box([x, h, 30], [x, h, 45], roof, "roof")
        if 0 < dx < 7:
            box([x, h - 1, 30], [x, h - 1, 45], "spruce_slab[type=top]", "roof")
        for z in (30, 45):
            trim = "waxed_oxidized_cut_copper_stairs[facing=" + face + "]"
            if dx in (0, 7, 9):
                trim = "waxed_oxidized_cut_copper_slab"
            box([x, h, z], [x, h, z], trim, "roof")
for x in (23, 41):
    for z in (30, 45):
        box([x, 13, z], [x, 13, z], "deepslate_tiles", "roof")
        box([x, 14, z], [x, 14, z], "deepslate_tile_slab", "roof")
box([32, 20, 29], [32, 20, 46], "polished_blackstone_bricks", "roof")
for z in (29, 46):
    box([32, 21, z], [32, 21, z], "waxed_oxidized_cut_copper_slab", "roof")

# 起居室、餐桌、厨房、双床卧室和三面书架。
for x in (27, 28):
    at(x, 8, 41, "red_bed[facing=south]")
for x in (26, 29):
    at(x, 8, 42, "barrel[facing=north]")
at(26, 9, 42, "lantern")
at(29, 9, 42, "potted_fern")
at(30, 8, 39, "ender_chest[facing=west]")
box([26, 8, 39], [26, 9, 40], "bookshelf")
box([27, 8, 39], [29, 8, 40], "red_carpet")
for x in (34, 38):
    box([x, 8, 39], [x, 9, 42], "bookshelf")
box([35, 8, 42], [37, 9, 42], "bookshelf")
at(36, 8, 40, "enchanting_table")
for z, item in enumerate(["barrel", "smoker", "furnace", "crafting_table", "cauldron"], 33):
    at(38, 8, z, item + ("[facing=west]" if z < 36 else ""))
for x in (34, 35, 36):
    at(x, 8, 35, "spruce_slab[type=top]")
    at(x, 8, 34, "oak_stairs[facing=north]")
at(35, 9, 35, "potted_poppy")
for z in (34, 35, 36):
    at(26, 8, z, "spruce_stairs[facing=west]")
    at(28, 8, z, "oak_slab")
    at(29, 8, z, "cyan_carpet")
at(26, 8, 33, "barrel[facing=east]")
at(26, 9, 33, "potted_bamboo")
for x in (26, 38):
    at(x, 8, 29, "flowering_azalea_leaves[persistent=true]")
    at(x, 9, 29, "potted_azalea_bush")

spec = dict(
    name="kawase",
    mc_version="26.2",
    ground_y=0,
    description="川濑居 · 河埠、工坊、坡内库房与山上主屋，按原址放置。",
    shell=shell,
    rooms=rooms,
    openings=openings,
    blocks=blocks,
)
if __name__ == "__main__":
    (ROOT / "specs/kawase.json").write_text(
        json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
