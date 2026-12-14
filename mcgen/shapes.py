"""方块形状的粗略分类：用于渲染、光照估算、通行检查。

不追求与原版碰撞箱完全一致，只求“看起来对、判断大致对”。
"""
from __future__ import annotations

from functools import lru_cache

from .blockdata import BlockState
from .transform import OPPOSITE, ccw, cw

# ---- 发光（原版亮度，粗略） ----
_LIGHT = {
    "lantern": 15, "copper_lantern": 15, "soul_lantern": 10, "torch": 14, "wall_torch": 14,
    "soul_torch": 10, "soul_wall_torch": 10, "copper_torch": 14, "copper_wall_torch": 14,
    "redstone_torch": 7, "redstone_wall_torch": 7, "glowstone": 15, "sea_lantern": 15,
    "shroomlight": 15, "jack_o_lantern": 15, "end_rod": 14, "beacon": 15, "lava": 15, "fire": 15,
    "soul_fire": 10, "ochre_froglight": 15, "verdant_froglight": 15, "pearlescent_froglight": 15,
    "conduit": 15, "magma_block": 3, "glow_lichen": 7, "crying_obsidian": 10, "enchanting_table": 7,
    "ender_chest": 7, "brewing_stand": 1, "sculk_catalyst": 6, "amethyst_cluster": 5,
}


def light_emission(st: BlockState) -> int:
    s = st.short.removeprefix("waxed_")
    for pre in ("exposed_", "weathered_", "oxidized_"):
        s = s.removeprefix(pre)
    p = st.p
    if s.endswith("candle") and p.get("lit") == "true":
        return 3 * int(p.get("candles", "1"))
    if s.endswith("candle_cake") and p.get("lit") == "true":
        return 3
    if s in ("campfire",):
        return 15 if p.get("lit") == "true" else 0
    if s in ("soul_campfire",):
        return 10 if p.get("lit") == "true" else 0
    if s in ("furnace", "smoker", "blast_furnace", "redstone_lamp", "copper_bulb"):
        return (13 if s != "redstone_lamp" else 15) if p.get("lit") == "true" else 0
    if s in ("cave_vines", "cave_vines_plant"):
        return 14 if p.get("berries") == "true" else 0
    if s == "light":
        return int(p.get("level", "15"))
    if s.endswith("lantern") and s != "jack_o_lantern":
        return _LIGHT.get(s, 15)
    return _LIGHT.get(s, 0)


# ---- 形状类别 ----
_CROSS = ("sapling", "_tulip", "poppy", "dandelion", "orchid", "allium", "azure_bluet", "oxeye_daisy",
          "cornflower", "lily_of_the_valley", "wither_rose", "short_grass", "tall_grass", "fern",
          "dead_bush", "sweet_berry_bush", "sunflower", "lilac", "rose_bush", "peony", "torchflower",
          "pitcher_plant", "mushroom", "bush", "seagrass", "kelp", "sugar_cane", "bamboo", "wheat",
          "carrots", "potatoes", "beetroots", "cobweb", "eyeblossom", "leaf_litter", "wildflowers",
          "firefly_bush", "dry_short_grass", "dry_tall_grass", "pink_petals", "cactus_flower")
_TRANSLUCENT = ("glass", "ice", "leaves", "slime_block", "honey_block")


@lru_cache(maxsize=None)
def category(st: BlockState) -> str:
    """返回形状类别：
    none / full / slab_bottom / slab_top / stairs / carpet / plate / pane / fence / wall / door /
    trapdoor / bed / torch / wall_attached / lantern / chain / cross / pot / candle / low /
    ladder / small / glass(full 半透明) / leaves(full 半透明)
    """
    s = st.short
    p = st.p
    if st.is_air or s in ("light", "structure_void", "barrier"):
        return "none"
    if s.endswith("_slab"):
        return {"bottom": "slab_bottom", "top": "slab_top"}.get(p.get("type"), "full")
    if s.endswith("_stairs"):
        return "stairs"
    if s.endswith("_carpet") or s in ("moss_carpet", "pale_moss_carpet", "snow") and s != "snow_block":
        return "carpet"
    if s.endswith("pressure_plate"):
        return "plate"
    if s.endswith("_pane") or s in ("iron_bars",) or s.endswith("_bars"):
        return "pane"
    if s.endswith("_fence"):
        return "fence"
    if s.endswith("_wall") and not s.endswith("wall_torch") and "sign" not in s and "banner" not in s \
            and "head" not in s and "skull" not in s and "fan" not in s:
        return "wall"
    if s.endswith("_fence_gate"):
        return "fence_gate"
    if s.endswith("_door"):
        return "door"
    if s.endswith("_trapdoor"):
        return "trapdoor"
    if s.endswith("_bed"):
        return "bed"
    if s.endswith("wall_torch"):
        return "wall_attached"
    if s.endswith("torch") or s == "end_rod" or s.endswith("lightning_rod"):  # 含 waxed_/oxidized_ 等变种
        return "torch"
    if s.endswith("_button") or s in ("lever", "tripwire_hook") or s.endswith("wall_sign") \
            or s.endswith("wall_banner") or s.endswith("wall_hanging_sign"):
        return "wall_attached"
    if s == "ladder" or s == "vine":
        return "ladder"
    if s.endswith("lantern") and s not in ("jack_o_lantern", "sea_lantern"):
        return "lantern"
    if s.endswith("chain"):
        return "chain"
    if s.startswith("potted_") or s == "flower_pot":
        return "pot"
    if s.endswith("candle"):
        return "candle"
    if s.endswith("_sign") or s.endswith("_banner") or s.endswith("hanging_sign"):
        return "small"
    if s.endswith("rail"):
        return "carpet"
    if s in ("campfire", "soul_campfire", "daylight_detector", "stonecutter", "sculk_sensor",
             "calibrated_sculk_sensor"):
        return "low"
    if s in ("chest", "trapped_chest", "ender_chest") or s.endswith("copper_chest") \
            or s in ("lectern", "enchanting_table", "anvil", "chipped_anvil", "damaged_anvil",
                     "grindstone", "bell", "brewing_stand", "cake", "decorated_pot", "hopper",
                     "conduit", "flower_pot") or s.endswith("_head") or s.endswith("_skull") \
            or s.endswith("_shelf") or "golem_statue" in s:
        return "small"
    if any(k in s for k in _CROSS):
        return "cross"
    if any(k in s for k in _TRANSLUCENT):
        return "leaves" if "leaves" in s else "glass"
    if s in ("water", "lava", "bubble_column"):
        return "glass"
    return "full"


def is_opaque(st: BlockState) -> bool:
    """是否完整不透光方块（光照传播、渲染面剔除用）。"""
    return category(st) == "full"


def is_solid_support(st: BlockState) -> bool:
    """能否给玻璃板/栅栏提供连接面（完整实心方块）。"""
    return category(st) in ("full", "glass") and not st.short.endswith("leaves")


PASSABLE = {"none", "carpet", "plate", "torch", "wall_attached", "cross", "ladder", "small_plant"}


def is_passable(st: BlockState) -> bool:
    c = category(st)
    if c in PASSABLE:
        return True
    if c == "door" and st.get("open") == "true":
        return True
    if c == "trapdoor" and st.get("open") == "true":
        return True
    if c == "fence_gate" and st.get("open") == "true":
        return True
    if c == "slab_top" or c == "trapdoor" and st.get("half") == "top":
        return False
    return False


# ---- 渲染用子盒子（单位格内 0..1） ----
def boxes(st: BlockState) -> list[tuple[float, float, float, float, float, float]]:
    """返回方块的近似几何（若干轴对齐盒子 x0,y0,z0,x1,y1,z1）。"""
    c = category(st)
    p = st.p
    F = (0, 0, 0, 1, 1, 1)
    if c == "none":
        return []
    if c in ("full", "glass", "leaves"):
        return [F]
    if c == "slab_bottom":
        return [(0, 0, 0, 1, .5, 1)]
    if c == "slab_top":
        return [(0, .5, 0, 1, 1, 1)]
    if c == "stairs":
        return stair_boxes(p.get("facing", "north"), p.get("half", "bottom"), p.get("shape", "straight"))
    if c in ("carpet", "plate"):
        return [(0, 0, 0, 1, .07, 1)]
    if c == "bed":
        return [(0, 0, 0, 1, .56, 1)]
    if c == "low":
        return [(0, 0, 0, 1, .44, 1)]
    if c == "small":
        return [(.06, 0, .06, .94, .88, .94)]
    if c == "pot":
        return [(.31, 0, .31, .69, .45, .69)]
    if c == "candle":
        return [(.4, 0, .4, .6, .4, .6)]
    if c == "cross":
        return [(.2, 0, .2, .8, .8, .8)]
    if c == "torch":
        return [(.42, 0, .42, .58, .65, .58)]
    if c == "lantern":
        return [(.3, .1, .3, .7, .6, .7)] if p.get("hanging") == "true" else [(.3, 0, .3, .7, .5, .7)]
    if c == "chain":
        a = p.get("axis", "y")
        return {"y": [(.44, 0, .44, .56, 1, .56)], "x": [(0, .44, .44, 1, .56, .56)],
                "z": [(.44, .44, 0, .56, .56, 1)]}[a]
    if c in ("wall_attached", "ladder"):
        f = p.get("facing", "north")
        if p.get("face") == "floor":
            return [(.3, 0, .3, .7, .12, .7)]
        if p.get("face") == "ceiling":
            return [(.3, .88, .3, .7, 1, .7)]
        return [_side_panel(OPPOSITE.get(f, "south"), .15, (.2, .9) if c == "wall_attached" else (0, 1))]
    if c == "door":
        f = p.get("facing", "north")
        if p.get("open") == "true":
            side = cw(f) if p.get("hinge") == "right" else ccw(f)
        else:
            side = OPPOSITE[f]
        return [_side_panel(side, .19)]
    if c == "trapdoor":
        f = p.get("facing", "north")
        if p.get("open") == "true":
            return [_side_panel(OPPOSITE[f], .19)]
        return [(0, .81, 0, 1, 1, 1)] if p.get("half") == "top" else [(0, 0, 0, 1, .19, 1)]
    if c in ("pane", "fence", "wall"):
        w = {"pane": .06, "fence": .125, "wall": .25}[c]
        h0, h1 = {"pane": (0, 1), "fence": (.38, .94), "wall": (0, .81)}[c]
        post = [(.5 - w, 0, .5 - w, .5 + w, 1 if c != "wall" or p.get("up") == "true" else .81, .5 + w)]
        arms = []
        aw = w if c == "pane" else w * .6
        for d in ("north", "south", "east", "west"):
            v = p.get(d)
            if v and v not in ("false", "none"):
                arms.append(_arm(d, aw, h0, h1 if v != "low" else .81))
        return post + arms
    if c == "fence_gate":
        f = p.get("facing", "north")
        if f in ("north", "south"):
            return [(0, .3, .44, 1, .94, .56)]
        return [(.44, .3, 0, .56, .94, 1)]
    return [F]


def _side_panel(side: str, t: float, yr=(0, 1)):
    y0, y1 = yr
    return {"north": (0, y0, 0, 1, y1, t), "south": (0, y0, 1 - t, 1, y1, 1),
            "west": (0, y0, 0, t, y1, 1), "east": (1 - t, y0, 0, 1, y1, 1)}[side]


def _arm(d: str, w: float, y0: float, y1: float):
    return {"north": (.5 - w, y0, 0, .5 + w, y1, .5), "south": (.5 - w, y0, .5, .5 + w, y1, 1),
            "west": (0, y0, .5 - w, .5, y1, .5 + w), "east": (.5, y0, .5 - w, 1, y1, .5 + w)}[d]


def stair_quadrants(facing: str, shape: str) -> set[tuple[int, int]]:
    """楼梯“高半层”占据的象限集合，(dx,dz)∈{-1,1}²（dx: -1 西 / 1 东，dz: -1 北 / 1 南）。

    原版语义：facing = 高的一侧；left = facing 的逆时针方向（面朝 facing 时的左手边）。
    outer_* 只有 facing 半边与侧半边的交集；inner_* 是两半边的并集。
    """
    from .transform import DIR_VEC
    all_q = {(a, b) for a in (-1, 1) for b in (-1, 1)}

    def half(d):
        vx, _, vz = DIR_VEC[d]
        return {(a, b) for a, b in all_q if (vx and a == vx) or (vz and b == vz)}

    front = half(facing)
    if shape == "straight":
        return front
    side = half(ccw(facing) if shape.endswith("left") else cw(facing))
    return front & side if shape.startswith("outer") else front | side


def stair_boxes(facing: str, half: str, shape: str):
    top = half == "top"
    base = (0, .5, 0, 1, 1, 1) if top else (0, 0, 0, 1, .5, 1)
    y0, y1 = (0, .5) if top else (.5, 1)
    out = [base]
    for a, b in stair_quadrants(facing, shape):
        x0 = 0 if a < 0 else .5
        z0 = 0 if b < 0 else .5
        out.append((x0, y0, z0, x0 + .5, y1, z0 + .5))
    return out
