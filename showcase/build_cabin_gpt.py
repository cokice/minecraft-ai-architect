"""Export the earlier cabin design separately to preserve the published cabin_gpt."""
import json
from pathlib import Path

spec = {
    "name": "cabin_gpt_legacy", "mc_version": "26.2", "ground_y": 0,
    "description": "林间生存木屋：石基云杉木构、深橡木双坡屋顶、灯笼前廊、独立卧室、储物工作间、可攀爬储物阁楼、侧边柴棚和灌溉菜圃。",
    "palette": {"wall": "spruce_planks", "post": "spruce_log", "floor": "oak_planks"},
    "shell": [], "rooms": [], "openings": [], "blocks": []
}

def box(a, b, state, tag=None):
    item = {"type": "box", "from": list(a), "to": list(b), "block": state}
    if tag:
        item["tag"] = tag
    spec["shell"].append(item)

def put(p, state, end=None, tag=None):
    item = {"pos": list(p), "state": state}
    if end is not None:
        item["to"] = list(end)
    if tag:
        item["tag"] = tag
    spec["blocks"].append(item)

def room(name, purpose, a, b):
    spec["rooms"].append({"id": name, "purpose": purpose, "from": list(a), "to": list(b)})

def window(a, b):
    spec["openings"].append({"type": "window", "from": list(a), "to": list(b), "block": "glass_pane"})

def door(p, facing, block="spruce_door"):
    spec["openings"].append({"type": "door", "pos": list(p), "facing": facing, "block": block})

# Foundation and timber frame; the porch is one stair above natural ground.
box((5, 0, 7), (17, 0, 18), "cobblestone")
box((5, 1, 7), (17, 1, 18), "cobblestone")
box((6, 1, 8), (16, 1, 17), "$floor")
spec["shell"].append({"type": "hollow_box", "from": [5, 2, 7], "to": [17, 5, 18],
    "block": "$wall", "open": ["bottom", "top"], "corners": "$post[axis=y]"})
for x in (5, 17):
    box((x, 5, 7), (x, 5, 18), "spruce_log[axis=z]")
    box((x, 6, 7), (x, 6, 18), "spruce_log[axis=z]")
    for z in (7, 13, 18):
        box((x, 1, z), (x, 5, z), "$post[axis=y]")
for z in (7, 18):
    box((5, 5, z), (17, 5, z), "spruce_log[axis=x]")
    box((11, 2, z), (11, 5, z), "stripped_spruce_log[axis=y]")
box((6, 2, 13), (16, 5, 13), "stripped_spruce_log[axis=y]")
box((11, 2, 14), (11, 5, 17), "$wall")
# Rear ceiling also forms the attic floor; front room stays vaulted.
box((6, 6, 13), (16, 6, 17), "$floor")
box((6, 6, 12), (16, 6, 12), "spruce_log[axis=x]")
# Main slopes, gable ends and ridge.
box((4, 6, 6), (4, 6, 19), "dark_oak_stairs[facing=east]", tag="roof")
box((18, 6, 6), (18, 6, 19), "dark_oak_stairs[facing=west]", tag="roof")
box((5, 6, 7), (17, 6, 7), "spruce_planks", tag="roof")
box((5, 6, 18), (17, 6, 18), "spruce_planks", tag="roof")
box((5, 7, 6), (5, 7, 19), "dark_oak_stairs[facing=east]", tag="roof")
box((17, 7, 6), (17, 7, 19), "dark_oak_stairs[facing=west]", tag="roof")
box((6, 7, 7), (16, 7, 7), "spruce_planks", tag="roof")
box((6, 7, 18), (16, 7, 18), "spruce_planks", tag="roof")
box((6, 8, 6), (6, 8, 19), "dark_oak_stairs[facing=east]", tag="roof")
box((16, 8, 6), (16, 8, 19), "dark_oak_stairs[facing=west]", tag="roof")
box((7, 8, 7), (15, 8, 7), "spruce_planks", tag="roof")
box((7, 8, 18), (15, 8, 18), "spruce_planks", tag="roof")
box((7, 9, 6), (7, 9, 19), "dark_oak_stairs[facing=east]", tag="roof")
box((15, 9, 6), (15, 9, 19), "dark_oak_stairs[facing=west]", tag="roof")
box((8, 9, 7), (14, 9, 7), "spruce_planks", tag="roof")
box((8, 9, 18), (14, 9, 18), "spruce_planks", tag="roof")
box((8, 10, 6), (8, 10, 19), "dark_oak_stairs[facing=east]", tag="roof")
box((14, 10, 6), (14, 10, 19), "dark_oak_stairs[facing=west]", tag="roof")
box((9, 10, 7), (13, 10, 7), "spruce_planks", tag="roof")
box((9, 10, 18), (13, 10, 18), "spruce_planks", tag="roof")
box((9, 11, 6), (9, 11, 19), "dark_oak_stairs[facing=east]", tag="roof")
box((13, 11, 6), (13, 11, 19), "dark_oak_stairs[facing=west]", tag="roof")
box((10, 11, 7), (12, 11, 7), "spruce_planks", tag="roof")
box((10, 11, 18), (12, 11, 18), "spruce_planks", tag="roof")
box((10, 12, 6), (10, 12, 19), "dark_oak_stairs[facing=east]", tag="roof")
box((12, 12, 6), (12, 12, 19), "dark_oak_stairs[facing=west]", tag="roof")
box((11, 12, 7), (11, 12, 7), "spruce_planks", tag="roof")
box((11, 12, 18), (11, 12, 18), "spruce_planks", tag="roof")
box((11, 13, 6), (11, 13, 19), "dark_oak_slab[type=bottom]", tag="roof")

room("living_workshop", "起居、烹饪与生存工作区", (6, 2, 8), (16, 5, 12))
room("bedroom", "独立双人卧室", (6, 2, 14), (10, 5, 17))
room("storage", "工具与物资储藏间", (12, 2, 14), (16, 5, 17))
room("attic", "梯子连接的储物阁楼", (8, 7, 13), (14, 9, 17))
room("porch", "有顶前廊", (6, 2, 4), (16, 4, 6))
room("woodshed", "开放式柴棚", (18, 2, 12), (20, 3, 17))

door((11, 2, 7), "north")
door((9, 2, 13), "north", "oak_door")
door((13, 2, 13), "north", "oak_door")
door((17, 2, 15), "east")
window((7, 3, 7), (9, 4, 7))
window((13, 3, 7), (15, 4, 7))
window((5, 3, 8), (5, 4, 9))
window((17, 3, 9), (17, 4, 11))
window((5, 3, 15), (5, 4, 16))
window((7, 3, 18), (9, 4, 18))
window((13, 3, 18), (15, 4, 18))
window((10, 8, 7), (12, 9, 7))
window((10, 8, 18), (12, 9, 18))

# Narrow spruce edging makes the dark roof silhouette readable.
for k in range(7):
    for z in (6, 19):
        put((4+k, 6+k, z), "spruce_stairs[facing=east]", tag="roof")
        put((18-k, 6+k, z), "spruce_stairs[facing=west]", tag="roof")
put((11, 13, 6), "spruce_slab[type=bottom]", (11, 13, 19), "roof")
for z in (7, 18):
    put((11, 10, z), "stripped_spruce_log[axis=y]", (11, 12, z), "roof")
    put((8, 7, z), "spruce_log[axis=x]", (14, 7, z), "roof")

# Wide covered porch with a clear central approach and seating.
box((5, 0, 4), (17, 0, 6), "cobblestone")
box((5, 1, 4), (17, 1, 6), "spruce_planks")
box((10, 1, 3), (12, 1, 3), "cobblestone_stairs[facing=south]")
for x in (5, 9, 13, 17):
    box((x, 2, 4), (x, 4, 4), "spruce_log[axis=y]")
box((5, 4, 4), (17, 4, 4), "spruce_log[axis=x]")
for z, y in ((3, 5), (4, 5), (5, 6), (6, 6)):
    put((4, y, z), "dark_oak_slab[type=bottom]" if z % 2 else "dark_oak_slab[type=top]", (18, y, z), "roof")
for x in (5, 17):
    put((x, 2, 5), "spruce_fence", (x, 2, 6))
for a, b in ((6, 8), (14, 16)):
    put((a, 2, 4), "spruce_fence", (b, 2, 4))
put((6, 2, 6), "spruce_stairs[facing=south]", (8, 2, 6))
put((15, 2, 6), "barrel[facing=up]")
put((15, 3, 6), "potted_fern")
for x in (9, 13):
    put((x, 3, 5), "lantern[hanging=true]")
    put((x, 4, 5), "spruce_fence")

# Interior workbench and a masonry cooking alcove.
put((5, 2, 10), "stone_bricks", (5, 6, 12))
put((6, 1, 10), "stone_bricks", (7, 1, 12))
put((6, 2, 10), "furnace[facing=east]")
put((6, 2, 11), "smoker[facing=east]")
put((6, 2, 12), "blast_furnace[facing=east]")
put((6, 4, 10), "stone_brick_stairs[facing=west,half=top]", (6, 4, 12))
put((7, 2, 12), "crafting_table")
put((8, 2, 12), "stonecutter[facing=north]")
put((16, 2, 8), "cartography_table")
put((16, 2, 9), "barrel[facing=west]")
put((16, 3, 9), "potted_spruce_sapling")
put((16, 2, 12), "smithing_table")
put((15, 2, 12), "anvil[facing=north]")
put((12, 2, 10), "spruce_fence")
put((12, 3, 10), "spruce_pressure_plate")
put((12, 2, 9), "spruce_stairs[facing=north]")
put((12, 2, 11), "spruce_stairs[facing=south]")
put((9, 2, 9), "green_carpet", (10, 2, 11))
put((6, 7, 10), "spruce_log[axis=x]", (16, 7, 10))
put((12, 6, 10), "iron_chain[axis=y]")
put((12, 5, 10), "lantern[hanging=true]")
put((8, 5, 11), "lantern[hanging=true]")
put((8, 6, 11), "spruce_log[axis=z]", (8, 6, 12))

# Bedroom: complete beds, rug, reading corner and bedside light.
for x in (7, 8):
    put((x, 2, 16), "green_bed[facing=south,part=foot]")
put((6, 2, 17), "barrel[facing=north]")
put((6, 3, 17), "lantern")
put((10, 2, 17), "bookshelf", (10, 3, 17))
put((10, 2, 15), "oak_stairs[facing=east]")
put((7, 2, 14), "white_carpet", (8, 2, 15))
put((7, 5, 15), "lantern[hanging=true]")
# Storage containers have free space above chest lids and clear access.
for z in (14, 16, 17):
    put((12, 2, z), "barrel[facing=east]", (12, 3, z))
put((15, 2, 17), "chest[facing=north,type=left]")
put((16, 2, 17), "chest[facing=north,type=right]")
put((16, 2, 14), "grindstone[face=floor,facing=west]")
put((14, 5, 16), "lantern[hanging=true]")
put((14, 2, 12), "ladder[facing=north]", (14, 6, 12))
put((9, 7, 16), "barrel[facing=north]", (9, 7, 17))
put((13, 7, 16), "barrel[facing=north]", (13, 7, 17))
put((11, 7, 17), "lantern")
put((8, 7, 12), "spruce_fence", (13, 7, 12))

# External stone chimney: contained campfire provides smoke without open fire.
put((4, 0, 11), "cobblestone", (4, 10, 12))
put((4, 5, 11), "mossy_cobblestone")
put((4, 8, 12), "mossy_cobblestone")
put((4, 11, 11), "campfire[lit=true,signal_fire=false]")
put((4, 11, 12), "cobblestone_wall")
put((4, 12, 11), "iron_bars")
put((4, 12, 12), "iron_bars")
put((4, 13, 11), "stone_brick_slab[type=bottom]", (4, 13, 12))

# East woodshed: a low lean-to, firewood and a rear exit.
box((18, 0, 11), (21, 1, 18), "cobblestone")
box((18, 1, 12), (20, 1, 17), "spruce_planks")
for z in (11, 18):
    box((21, 2, z), (21, 4, z), "spruce_log[axis=y]")
    box((18, 2, z), (20, 3, z), "spruce_fence")
for x, y, half in ((18, 6, "top"), (19, 6, "bottom"), (20, 5, "top"), (21, 5, "bottom"), (22, 4, "top")):
    put((x, y, 10), f"spruce_slab[type={half}]", (x, y, 19), "roof")
put((19, 2, 16), "spruce_log[axis=z]", (20, 3, 17))
put((20, 2, 12), "barrel[facing=north]")
put((19, 4, 13), "lantern[hanging=true]")
put((19, 5, 13), "spruce_fence")
put((21, 1, 14), "cobblestone_stairs[facing=west]", (21, 1, 15))

# Small irrigated kitchen garden; water is contained and covered with lily pads.
for x in range(1, 4):
    for z in range(2, 7):
        if x == 2:
            put((x, 0, z), "water[level=0]")
            put((x, 1, z), "lily_pad")
        else:
            put((x, 0, z), "farmland[moisture=7]")
            put((x, 1, z), "wheat[age=7]" if x == 1 else "carrots[age=7]")
put((2, -1, 2), "dirt", (2, -1, 6))
for x in (0, 4):
    put((x, 0, 1), "spruce_log[axis=z]", (x, 0, 7))
for z in (1, 7):
    put((1, 0, z), "spruce_log[axis=x]", (3, 0, z))
put((4, 1, 2), "composter[level=0]")
put((0, 1, 1), "spruce_fence")
put((0, 2, 1), "lantern")
put((4, 1, 7), "spruce_fence")
put((4, 2, 7), "lantern")

# Ground-level stepping stones, planter boxes and modest native landscaping.
for z in range(0, 3):
    for x in range(10, 13):
        put((x, 0, z), "gravel" if (x+z) % 3 else "cobblestone")
for x in range(5, 10):
    put((x, 0, 2), "coarse_dirt")
for x in (7, 8, 14, 15):
    put((x, 2, 19), "grass_block")
    put((x, 1, 19), "cobblestone")
    put((x, 3, 19), "fern" if x % 2 else "azure_bluet")
    put((x, 2, 20), "spruce_trapdoor[facing=south,half=bottom,open=true]")
for p in ((2, 1, 10), (2, 1, 15), (3, 1, 18), (7, 1, 21), (16, 1, 21), (20, 1, 3)):
    put((p[0], 0, p[2]), "grass_block")
    put(p, "fern")
for x, z in ((6, 2), (16, 2), (21, 8)):
    put((x, 0, z), "cobblestone")
    put((x, 1, z), "spruce_fence", (x, 2, z))
    put((x, 3, z), "lantern")
for x, z in ((18, 2), (19, 2), (20, 2), (19, 3)):
    put((x, 0, z), "grass_block")
    put((x, 1, z), "oak_leaves[persistent=true]")

target = Path(__file__).resolve().parents[1] / "out" / "design_drafts" / "cabin_gpt_legacy.json"
target.parent.mkdir(exist_ok=True, parents=True)
target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {target}: {len(spec['blocks'])} detail entries, {len(spec['rooms'])} rooms")
