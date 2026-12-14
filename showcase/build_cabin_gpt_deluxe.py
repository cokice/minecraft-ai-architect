"""Build an original, fully annotated survival chalet for the mcgen compiler."""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RNG = random.Random(2612)
S = {"name": "cabin_gpt_deluxe", "mc_version": "26.2", "ground_y": 0,
     "description": "松影庄：不对称三翼林地生存宅。双阳台、楼梯与阁楼老虎窗、三路漏斗熔炼、仓储工坊、15书架附魔、酿造、温室、灌溉菜园及睡莲池。",
     "palette": {"wall": "spruce_planks", "frame": "spruce_log", "light": "stripped_spruce_log", "floor": "oak_planks"},
     "shell": [], "rooms": [], "openings": [], "blocks": []}

def box(a, b, state, tag=None):
    item = {"type": "box", "from": list(a), "to": list(b), "block": state}
    if tag:
        item["tag"] = tag
    S["shell"].append(item)

def put(p, state, end=None, tag=None):
    v = {"pos": list(p), "state": state}
    if end is not None:
        v["to"] = list(end)
    if tag:
        v["tag"] = tag
    S["blocks"].append(v)

def room(name, purpose, a, b):
    S["rooms"].append({"id": name, "purpose": purpose, "from": list(a), "to": list(b)})

def window(a, b, block="glass_pane"):
    S["openings"].append({"type": "window", "from": list(a), "to": list(b), "block": block})

def door(p, facing, double=False, block="spruce_door"):
    S["openings"].append({"type": "door", "pos": list(p), "facing": facing, "double": double, "block": block})

def hole(a, b):
    S["openings"].append({"type": "hole", "from": list(a), "to": list(b)})

def body(x0,z0,x1,z1, top):
    box((x0,0,z0), (x1,1,z1), "cobblestone")
    box((x0+1,1,z0+1), (x1-1,1,z1-1), "$floor")
    S["shell"].append({"type":"hollow_box", "from":[x0,2,z0], "to":[x1,top,z1],
                       "block":"$wall", "corners":"spruce_log[axis=y]", "open":["bottom","top"]})
    for x in (x0,x1):
        box((x,top,z0), (x,top,z1), "spruce_log[axis=z]")
    for z in (z0,z1):
        box((x0,top,z), (x1,top,z), "spruce_log[axis=x]")
    for x,z in ((x0,z0),(x1,z0),(x0,z1),(x1,z1)):
        box((x,1,z), (x,top,z), "spruce_log[axis=y]")

def pendant(x,y,z, anchor):
    if y+1 <= anchor-1:
        put((x,y+1,z), "iron_chain[axis=y]", (x,anchor-1,z))
    put((x,y,z), "lantern[hanging=true]")

def lamp(x,z):
    put((x,0,z), "mossy_cobblestone")
    put((x,1,z), "cobblestone_wall")
    put((x,2,z), "spruce_fence", (x,3,z))
    put((x,4,z), "lantern")

def chest_pair(x,y,z):
    put((x,y,z), "chest[facing=north,type=left]")
    put((x+1,y,z), "chest[facing=north,type=right]")

# A slightly irregular garden footprint gives the house a coherent setting.
for x in range(1,39):
    for z in range(1,37):
        if (x < 4 and z < 4) or (x > 35 and z < 3) or (x < 3 and z > 34) or (x > 36 and z > 34):
            continue
        box((x,0,z), (x,0,z), "grass_block")

# Main house and lower wings are built before their roofs, preserving junctions.
body(14,10,26,25,11)
body(5,14,14,24,6)
body(26,16,34,26,6)
box((15,6,11), (25,6,24), "$floor")
box((17,11,11), (23,11,24), "$floor")
box((15,11,16), (16,11,18), "$floor")
for x in (14,26):
    for z in (10,15,20,25):
        box((x,2,z), (x,11,z), "spruce_log[axis=y]")
    box((x,6,10), (x,6,25), "spruce_log[axis=z]")
for z in (10,25):
    for x in (14,20,26):
        box((x,2,z), (x,11,z), "spruce_log[axis=y]")
    box((14,6,z), (26,6,z), "spruce_log[axis=x]")
    box((15,7,z), (19,10,z), "stripped_spruce_log[axis=y]")
    box((21,7,z), (25,10,z), "stripped_spruce_log[axis=y]")
box((15,2,19), (21,5,19), "stripped_spruce_log[axis=y]")
box((21,2,20), (21,5,24), "$wall")
box((21,7,11), (21,10,20), "$wall")
box((15,7,20), (20,10,20), "stripped_spruce_log[axis=y]")
box((22,7,16), (25,10,16), "$wall")

# Main house roof.
box((13, 11, 9), (13, 11, 26), "dark_oak_stairs[facing=east]", tag="roof")
box((27, 11, 9), (27, 11, 26), "dark_oak_stairs[facing=west]", tag="roof")
box((14, 11, 10), (26, 11, 10), "spruce_planks", tag="roof")
box((14, 11, 25), (26, 11, 25), "spruce_planks", tag="roof")
box((14, 12, 9), (14, 12, 26), "dark_oak_stairs[facing=east]", tag="roof")
box((26, 12, 9), (26, 12, 26), "dark_oak_stairs[facing=west]", tag="roof")
box((15, 12, 10), (25, 12, 10), "spruce_planks", tag="roof")
box((15, 12, 25), (25, 12, 25), "spruce_planks", tag="roof")
box((15, 13, 9), (15, 13, 26), "dark_oak_stairs[facing=east]", tag="roof")
box((25, 13, 9), (25, 13, 26), "dark_oak_stairs[facing=west]", tag="roof")
box((16, 13, 10), (24, 13, 10), "spruce_planks", tag="roof")
box((16, 13, 25), (24, 13, 25), "spruce_planks", tag="roof")
box((16, 14, 9), (16, 14, 26), "dark_oak_stairs[facing=east]", tag="roof")
box((24, 14, 9), (24, 14, 26), "dark_oak_stairs[facing=west]", tag="roof")
box((17, 14, 10), (23, 14, 10), "spruce_planks", tag="roof")
box((17, 14, 25), (23, 14, 25), "spruce_planks", tag="roof")
box((17, 15, 9), (17, 15, 26), "dark_oak_stairs[facing=east]", tag="roof")
box((23, 15, 9), (23, 15, 26), "dark_oak_stairs[facing=west]", tag="roof")
box((18, 15, 10), (22, 15, 10), "spruce_planks", tag="roof")
box((18, 15, 25), (22, 15, 25), "spruce_planks", tag="roof")
box((18, 16, 9), (18, 16, 26), "dark_oak_stairs[facing=east]", tag="roof")
box((22, 16, 9), (22, 16, 26), "dark_oak_stairs[facing=west]", tag="roof")
box((19, 16, 10), (21, 16, 10), "spruce_planks", tag="roof")
box((19, 16, 25), (21, 16, 25), "spruce_planks", tag="roof")
box((19, 17, 9), (19, 17, 26), "dark_oak_stairs[facing=east]", tag="roof")
box((21, 17, 9), (21, 17, 26), "dark_oak_stairs[facing=west]", tag="roof")
box((20, 17, 10), (20, 17, 10), "spruce_planks", tag="roof")
box((20, 17, 25), (20, 17, 25), "spruce_planks", tag="roof")
box((20, 18, 9), (20, 18, 26), "dark_oak_slab[type=bottom]", tag="roof")

# West wing roof.
box((4, 6, 13), (15, 6, 13), "dark_oak_stairs[facing=south]", tag="roof")
box((5, 6, 14), (5, 6, 24), "spruce_planks", tag="roof")
box((14, 6, 14), (14, 6, 24), "spruce_planks", tag="roof")
box((4, 6, 25), (15, 6, 25), "dark_oak_stairs[facing=north]", tag="roof")
box((4, 7, 14), (15, 7, 14), "dark_oak_stairs[facing=south]", tag="roof")
box((5, 7, 15), (5, 7, 23), "spruce_planks", tag="roof")
box((14, 7, 15), (14, 7, 23), "spruce_planks", tag="roof")
box((4, 7, 24), (15, 7, 24), "dark_oak_stairs[facing=north]", tag="roof")
box((4, 8, 15), (15, 8, 15), "dark_oak_stairs[facing=south]", tag="roof")
box((5, 8, 16), (5, 8, 22), "spruce_planks", tag="roof")
box((14, 8, 16), (14, 8, 22), "spruce_planks", tag="roof")
box((4, 8, 23), (15, 8, 23), "dark_oak_stairs[facing=north]", tag="roof")
box((4, 9, 16), (15, 9, 16), "dark_oak_stairs[facing=south]", tag="roof")
box((5, 9, 17), (5, 9, 21), "spruce_planks", tag="roof")
box((14, 9, 17), (14, 9, 21), "spruce_planks", tag="roof")
box((4, 9, 22), (15, 9, 22), "dark_oak_stairs[facing=north]", tag="roof")
box((4, 10, 17), (15, 10, 17), "dark_oak_stairs[facing=south]", tag="roof")
box((5, 10, 18), (5, 10, 20), "spruce_planks", tag="roof")
box((14, 10, 18), (14, 10, 20), "spruce_planks", tag="roof")
box((4, 10, 21), (15, 10, 21), "dark_oak_stairs[facing=north]", tag="roof")
box((4, 11, 18), (15, 11, 18), "dark_oak_stairs[facing=south]", tag="roof")
box((5, 11, 19), (5, 11, 19), "spruce_planks", tag="roof")
box((14, 11, 19), (14, 11, 19), "spruce_planks", tag="roof")
box((4, 11, 20), (15, 11, 20), "dark_oak_stairs[facing=north]", tag="roof")
box((4, 12, 19), (15, 12, 19), "dark_oak_slab[type=bottom]", tag="roof")

# East wing roof.
box((25, 6, 15), (25, 6, 27), "spruce_stairs[facing=east]", tag="roof")
box((35, 6, 15), (35, 6, 27), "spruce_stairs[facing=west]", tag="roof")
box((26, 6, 16), (34, 6, 16), "spruce_planks", tag="roof")
box((26, 6, 26), (34, 6, 26), "spruce_planks", tag="roof")
box((26, 7, 15), (26, 7, 27), "spruce_stairs[facing=east]", tag="roof")
box((34, 7, 15), (34, 7, 27), "spruce_stairs[facing=west]", tag="roof")
box((27, 7, 16), (33, 7, 16), "spruce_planks", tag="roof")
box((27, 7, 26), (33, 7, 26), "spruce_planks", tag="roof")
box((27, 8, 15), (27, 8, 27), "spruce_stairs[facing=east]", tag="roof")
box((33, 8, 15), (33, 8, 27), "spruce_stairs[facing=west]", tag="roof")
box((28, 8, 16), (32, 8, 16), "spruce_planks", tag="roof")
box((28, 8, 26), (32, 8, 26), "spruce_planks", tag="roof")
box((28, 9, 15), (28, 9, 27), "spruce_stairs[facing=east]", tag="roof")
box((32, 9, 15), (32, 9, 27), "spruce_stairs[facing=west]", tag="roof")
box((29, 9, 16), (31, 9, 16), "spruce_planks", tag="roof")
box((29, 9, 26), (31, 9, 26), "spruce_planks", tag="roof")
box((29, 10, 15), (29, 10, 27), "spruce_stairs[facing=east]", tag="roof")
box((31, 10, 15), (31, 10, 27), "spruce_stairs[facing=west]", tag="roof")
box((30, 10, 16), (30, 10, 16), "spruce_planks", tag="roof")
box((30, 10, 26), (30, 10, 26), "spruce_planks", tag="roof")
box((30, 11, 15), (30, 11, 27), "spruce_slab[type=bottom]", tag="roof")

# Habitable west-facing dormer, with a roof opening instead of a false window.
box((14,12,15), (18,16,19), "air")
box((14,12,15), (14,15,19), "stripped_spruce_log[axis=y]")
box((15,12,15), (18,14,15), "$wall")
box((15,12,19), (18,14,19), "$wall")

# Dormer roof.
box((13, 15, 14), (19, 15, 14), "spruce_stairs[facing=south]", tag="roof")
box((14, 15, 15), (14, 15, 19), "stripped_spruce_log", tag="roof")
box((18, 15, 15), (18, 15, 19), "stripped_spruce_log", tag="roof")
box((13, 15, 20), (19, 15, 20), "spruce_stairs[facing=north]", tag="roof")
box((13, 16, 15), (19, 16, 15), "spruce_stairs[facing=south]", tag="roof")
box((14, 16, 16), (14, 16, 18), "stripped_spruce_log", tag="roof")
box((18, 16, 16), (18, 16, 18), "stripped_spruce_log", tag="roof")
box((13, 16, 19), (19, 16, 19), "spruce_stairs[facing=north]", tag="roof")
box((13, 17, 16), (19, 17, 16), "spruce_stairs[facing=south]", tag="roof")
box((14, 17, 17), (14, 17, 17), "stripped_spruce_log", tag="roof")
box((18, 17, 17), (18, 17, 17), "stripped_spruce_log", tag="roof")
box((13, 17, 18), (19, 17, 18), "spruce_stairs[facing=north]", tag="roof")
box((13, 18, 17), (19, 18, 17), "spruce_slab[type=bottom]", tag="roof")
window((14,13,16), (14,14,18))

room("great_room", "入口、壁炉会客与餐区", (15,2,11), (25,5,18))
room("kitchen", "独立厨房与食物储存", (15,2,20), (20,5,24))
room("stair_hall", "通往工坊、附魔翼与二楼的交通厅", (22,2,19), (25,5,24))
room("workshop", "三路漏斗熔炼、工作台与仓储工坊", (6,2,15), (13,5,23))
room("arcane_wing", "15书架附魔及酿造室", (27,2,17), (33,5,25))
room("bedroom", "双人主卧与窗边休息区", (15,7,11), (20,10,19))
room("study", "制图与阅读书房", (22,7,11), (25,10,15))
room("upper_landing", "二楼休息厅和楼梯平台", (15,7,21), (25,10,24))
room("upper_passage", "书房通道", (22,7,17), (23,10,20))
room("loft", "观景与备用储物阁楼", (17,12,11), (23,14,24))
room("dormer_nook", "老虎窗观景凹室", (15,12,16), (16,14,18))

door((20,2,10), "north", True)
door((17,2,19), "north", block="oak_door")
door((21,2,22), "east", block="oak_door")
hole((14,2,17), (14,4,18))
hole((26,2,23), (26,4,24))
door((20,2,25), "south")
door((30,2,26), "south")
door((17,7,20), "south", block="oak_door")
door((22,7,16), "south", True, block="oak_door")
door((20,7,10), "north")
door((20,7,25), "south")
for a,b in [((16,3,10),(18,4,10)), ((23,3,10),(24,4,10)),
            ((14,3,11),(14,4,12)), ((26,3,12),(26,4,14)),
            ((16,3,25),(18,4,25)), ((23,3,25),(24,4,25)),
            ((16,8,10),(18,9,10)), ((22,8,10),(24,9,10)),
            ((14,8,12),(14,9,14)), ((26,8,12),(26,9,14)),
            ((16,8,25),(18,9,25)), ((22,8,25),(24,9,25)),
            ((19,13,10),(21,15,10)), ((19,13,25),(21,15,25)),
            ((7,3,14),(10,4,14)), ((5,3,15),(5,4,16)),
            ((34,3,18),(34,4,20)), ((28,3,16),(32,4,16)),
            ((28,3,26),(28,4,26)), ((32,3,26),(32,4,26))]:
    window(a,b)

# Roof edges, gable tie beams, brackets and a copper ridge accent.
for k in range(7):
    for z in (9,26):
        put((13+k,11+k,z), "spruce_stairs[facing=east]", tag="roof")
        put((27-k,11+k,z), "spruce_stairs[facing=west]", tag="roof")
put((20,18,9), "waxed_oxidized_cut_copper_slab[type=bottom]", (20,18,26), "roof")
for z in (10,25):
    put((16,12,z), "spruce_log[axis=x]", (24,12,z), "roof")
    put((20,16,z), "spruce_log[axis=y]", (20,17,z), "roof")
    for x in (17,23):
        put((x,13,z), "spruce_log[axis=y]", (x,14,z), "roof")
for k in range(6):
    put((4,6+k,13+k), "spruce_stairs[facing=south]", tag="roof")
    put((4,6+k,25-k), "spruce_stairs[facing=north]", tag="roof")
put((4,12,19), "spruce_slab[type=bottom]", tag="roof")
window((5,7,18),(5,9,20))

# Front porch and covered balcony: heavy timber posts and carved brackets.
box((14,0,6),(26,1,9),"cobblestone")
box((14,1,6),(26,1,9),"spruce_planks")
box((14,6,6),(26,6,9),"spruce_planks")
room("front_porch", "双层木构前廊", (15,2,7),(25,5,9))
room("front_balcony", "主卧观景阳台", (15,7,7),(25,9,9))
for x in (14,18,22,26):
    box((x,2,6),(x,5,6),"spruce_log[axis=y]")
    put((x,7,6),"spruce_fence")
    for dx,face in ((-1,"west"),(1,"east")):
        if 14 <= x+dx <= 26:
            put((x+dx,5,6),f"spruce_stairs[facing={face},half=top]")
put((14,7,7),"spruce_fence",(14,7,9))
put((26,7,7),"spruce_fence",(26,7,9))
put((15,7,6),"spruce_fence",(25,7,6))
put((14,6,5),"dark_oak_stairs[facing=south,half=top]",(26,6,5))
put((19,1,5),"stone_brick_stairs[facing=south]",(21,1,5))
put((14,2,7),"spruce_fence",(14,2,9))
put((26,2,7),"spruce_fence",(26,2,9))
put((15,2,6),"spruce_fence",(17,2,6))
put((23,2,6),"spruce_fence",(25,2,6))
put((15,2,9),"spruce_stairs[facing=south]",(17,2,9))
put((24,2,9),"barrel[facing=up]")
put((24,3,9),"potted_fern")
pendant(18,4,8,6)
pendant(22,4,8,6)
put((15,7,8),"oak_stairs[facing=west]",(15,7,9))
put((23,7,9),"barrel[facing=up]")
put((23,8,9),"potted_azalea_bush")
put((18,8,6),"lantern")
put((22,8,6),"lantern")

# Rear terrace and a smaller private balcony.
box((15,0,26),(25,1,29),"cobblestone")
box((15,1,26),(25,1,29),"spruce_planks")
box((17,6,26),(23,6,28),"spruce_planks")
room("rear_deck", "厨房外的休闲露台",(16,2,26),(24,4,28))
room("rear_balcony", "二楼后阳台",(18,7,26),(22,9,27))
for x in (17,23):
    box((x,2,28),(x,5,28),"spruce_log[axis=y]")
    put((x,7,26),"spruce_fence",(x,7,28))
put((18,7,28),"spruce_fence",(22,7,28))
put((15,2,29),"spruce_fence",(18,2,29))
put((22,2,29),"spruce_fence",(25,2,29))
put((19,1,30),"stone_brick_stairs[facing=north]",(21,1,30))
for x in (16,24):
    put((x,2,27),"spruce_stairs[facing=south]")
pendant(20,4,27,6)
put((17,8,28),"lantern")
put((23,8,28),"lantern")

# Two-wide supported stairs; the upper floor opening preserves head clearance.
hole((24,6,17),(25,6,21))
for k in range(5):
    z,y = 17+k,2+k
    if y > 2:
        put((24,2,z),"spruce_planks",(25,y-1,z))
    put((24,y,z),"spruce_stairs[facing=south]",(25,y,z))
put((23,7,17),"spruce_fence",(23,7,21))
put((24,7,16),"spruce_fence",(25,7,16))
# Attic access is over the rear landing, separate from stair circulation.
hole((19,11,24),(19,11,24))
put((19,7,24),"ladder[facing=north]",(19,11,24))
put((18,12,24),"spruce_fence")
put((20,12,24),"spruce_fence")

# Living room: hearth, upholstered bench, dining table and entrance storage.
put((15,2,11),"barrel[facing=east]",(15,3,11))
put((15,4,11),"potted_fern")
put((16,2,16),"green_wool",(18,2,16))
put((16,3,16),"spruce_trapdoor[facing=south,open=true]",(18,3,16))
put((15,2,16),"spruce_trapdoor[facing=west,open=true]")
put((19,2,16),"spruce_trapdoor[facing=east,open=true]")
put((16,2,14),"spruce_slab[type=top]",(18,2,14))
put((16,2,13),"moss_carpet",(18,2,13))
put((20,2,12),"green_carpet",(21,2,18))
put((22,2,14),"spruce_fence",(23,2,14))
put((22,3,14),"spruce_pressure_plate",(23,3,14))
put((22,2,13),"spruce_stairs[facing=north]",(23,2,13))
put((22,2,15),"spruce_stairs[facing=south]",(23,2,15))
pendant(18,4,14,6)
pendant(23,4,14,6)
put((15,2,18),"bookshelf",(16,3,18))
put((15,4,18),"lantern")
# The hearth is recessed behind a guard, on a complete stone surround.
put((14,2,12),"stone_bricks",(14,11,14))
put((15,1,12),"stone_bricks",(16,1,14))
for z in (12,14):
    put((15,2,z),"stone_bricks",(15,4,z))
put((15,4,13),"stone_bricks")
put((15,2,13),"campfire[lit=true]")
put((16,2,13),"iron_bars")

# Kitchen masonry range and contained campfire hearth in a stone chimney.
put((14,2,21),"stone_bricks",(14,11,24))
put((15,1,22),"stone_bricks",(16,1,24))
put((15,2,22),"smoker[facing=east]")
put((15,2,23),"furnace[facing=east]")
put((15,2,24),"smoker[facing=east]")
put((15,4,22),"stone_brick_stairs[facing=west,half=top]",(15,4,24))
put((16,2,24),"barrel[facing=north]",(19,2,24))
put((17,3,24),"water_cauldron[level=3]")
put((19,3,24),"potted_red_mushroom")
put((20,2,20),"crafting_table")
pendant(18,4,22,6)
put((13,0,12),"cobblestone",(13,15,13))
put((13,16,12),"campfire[lit=true]")
put((13,16,13),"cobblestone_wall")
put((13,17,12),"iron_bars",(13,17,13))
put((13,18,12),"stone_brick_slab[type=bottom]",(13,18,13))
for y in (3,7,11):
    put((13,y,12),"mossy_cobblestone")

# Workshop: top feed, side fuel and bottom collection for three processors.
for z,processor in ((17,"furnace"),(19,"blast_furnace"),(21,"smoker")):
    put((6,1,z),"chest[facing=east]")
    put((6,2,z),"hopper[facing=down]")
    put((6,3,z),f"{processor}[facing=east]")
    put((6,4,z),"hopper[facing=down]")
    put((6,5,z),"chest[facing=east]")
    put((7,3,z),"hopper[facing=west]")
    put((8,3,z),"chest[facing=east]")
    put((7,1,z),"stone_bricks",(8,2,z))
for x in (6,7,8,11,12,13):
    put((x,2,23),"barrel[facing=north]",(x,4,23))
chest_pair(12,2,21)
put((9,4,23),"spruce_slab[type=bottom]",(10,4,23))
put((7,2,15),"crafting_table")
put((8,2,15),"stonecutter[facing=south]")
put((10,2,15),"smithing_table")
put((11,2,15),"anvil[facing=east]")
put((12,2,15),"grindstone[face=floor,facing=south]")
put((11,2,19),"fletching_table")
put((11,2,20),"loom[facing=east]")
put((7,6,19),"spruce_log[axis=x]",(13,6,19))
pendant(10,4,18,6)
put((10,6,18),"spruce_log[axis=z]",(10,6,19))
pendant(12,4,22,6)
put((12,6,19),"spruce_log[axis=z]",(12,6,22))

# Exactly 15 bookshelves in the outer ring; the entire inner ring is air.
for x in range(28,33):
    for z in range(17,22):
        if (x in (28,32) or z in (17,21)) and (x,z)!=(30,21):
            put((x,2,z),"bookshelf")
put((30,2,19),"enchanting_table")
put((30,1,19),"chiseled_stone_bricks")
put((29,2,24),"barrel[facing=north]")
put((29,3,24),"brewing_stand")
put((31,2,24),"barrel[facing=north]")
put((31,3,24),"brewing_stand")
put((33,2,24),"water_cauldron[level=3]")
put((33,2,22),"ender_chest[facing=west]")
put((27,1,24),"soul_sand",(27,1,25))
put((27,2,24),"nether_wart[age=3]",(27,2,25))
put((27,6,22),"spruce_log[axis=x]",(33,6,22))
pendant(28,4,22,6)
pendant(32,4,22,6)
put((30,5,18),"lantern[hanging=true]")
put((30,6,17),"spruce_log[axis=z]",(30,6,22))

# Upstairs bedroom, dressing area, study and rear sitting room.
for x in (16,17):
    put((x,7,15),"green_bed[facing=south,part=foot]")
put((16,7,17),"spruce_trapdoor[facing=south,open=true]",(17,7,17))
put((15,7,16),"barrel[facing=north]")
put((15,8,16),"lantern")
put((19,7,18),"barrel[facing=west]",(19,9,18))
put((19,7,19),"barrel[facing=west]",(19,9,19))
put((16,7,12),"spruce_stairs[facing=north]",(17,7,12))
put((16,7,14),"white_carpet",(17,7,14))
put((19,7,12),"green_carpet",(19,7,16))
pendant(18,9,15,11)
put((23,7,12),"cartography_table",(24,7,12))
put((23,7,13),"spruce_stairs[facing=south]")
put((22,7,14),"bookshelf",(22,9,15))
put((25,7,15),"lectern[facing=west]")
put((25,7,11),"barrel[facing=west]")
put((25,8,11),"lantern")
put((15,7,22),"spruce_stairs[facing=west]",(15,7,23))
put((16,7,21),"bookshelf")
put((16,8,21),"potted_fern")
put((22,7,23),"white_carpet",(24,7,24))
pendant(20,9,22,11)
put((25,9,21),"wall_torch[facing=west]")

# Loft and real dormer seat; the east side stores overflow supplies.
put((15,12,17),"spruce_stairs[facing=west]")
put((16,12,18),"barrel[facing=up]")
put((16,13,18),"potted_fern")
put((20,12,12),"cartography_table")
put((20,12,13),"spruce_stairs[facing=south]")
for z in (16,18,20,22):
    put((22,12,z),"barrel[facing=west]")
put((18,12,20),"lantern")
put((18,12,14),"lantern")

# Copper-framed greenhouse; clear glass bays alternate with structural ribs.
body(6,25,13,32,4)
box((7,2,25),(12,4,25),"glass")
for x in (6,13):
    box((x,2,26),(x,4,31),"glass")
box((7,2,32),(12,4,32),"glass")
for x in (6,13):
    for z in (25,28,32):
        box((x,2,z),(x,4,z),"waxed_oxidized_cut_copper")
for x in range(5,15):
    h=5+min(x-5,14-x)
    for z in range(24,34):
        put((x,h,z),"waxed_oxidized_cut_copper" if z in (24,28,33) else "glass",tag="roof")
for z in (25,32):
    for x in range(6,14):
        h=5+min(x-5,14-x)
        if h>5:
            put((x,5,z),"glass",(x,h-1,z),"roof")
door((9,2,24),"south")
door((9,2,25),"north")
door((9,2,32),"south")
put((9,1,25),"oak_planks",(9,1,32))
room("greenhouse","铜框玻璃温室与育苗",(7,2,26),(12,4,31))
for z in range(26,32):
    for x in (7,8,11,12):
        put((x,1,z),"farmland[moisture=7]")
        put((x,2,z),"carrots[age=7]" if x<9 else "potatoes[age=7]")
    put((10,1,z),"water[level=0]")
    put((10,2,z),"spruce_trapdoor[half=bottom,open=false]")
put((9,4,28),"lantern[hanging=true]")
put((9,5,28),"iron_chain[axis=y]",(9,8,28))

# Front vegetable garden with two accessible beds and contained irrigation.
for x0,x1 in ((5,8),(10,13)):
    for x in range(x0,x1+1):
        for z in range(5,11):
            put((x,0,z),"farmland[moisture=7]")
            put((x,1,z),"wheat[age=7]" if x0==5 else "beetroots[age=3]")
for z in range(5,11):
    put((9,0,z),"water[level=0]")
    put((9,-1,z),"dirt")
    put((9,1,z),"spruce_trapdoor[half=bottom,open=false]")
for x in (4,14):
    put((x,0,4),"spruce_log[axis=z]",(x,0,11))
for z in (4,11):
    put((5,0,z),"spruce_log[axis=x]",(13,0,z))
put((4,1,10),"composter[level=0]")
put((13,1,4),"barrel[facing=up]")

# A winding approach and loop around the productive parts of the garden.
for z in range(1,6):
    for x in range(19,22):
        put((x,0,z),RNG.choice(["gravel","gravel","andesite","cobblestone"]))
for x in range(3,19):
    for z in (2,3):
        put((x,0,z),RNG.choice(["coarse_dirt","gravel","mossy_cobblestone"]))
for z in range(4,35):
    for x in (2,3):
        put((x,0,z),RNG.choice(["gravel","coarse_dirt"]))
for x in range(4,30):
    for z in (34,35):
        put((x,0,z),RNG.choice(["gravel","coarse_dirt","cobblestone"]))
put((8,1,33),"cobblestone_stairs[facing=north]",(10,1,33))
for z in (31,32,33):
    put((19,0,z),"gravel",(21,0,z))
put((29,1,27),"cobblestone_stairs[facing=north]",(31,1,27))
for z in (28,29):
    put((29,0,z),"gravel",(31,0,z))

# Shallow natural pond with a bridge, reeds, lily pads and mossy boulders.
pond=set()
for x in range(28,38):
    for z in range(29,36):
        if ((x-32.5)/4.7)**2+((z-32)/3.3)**2 <= 1:
            pond.add((x,z))
for x,z in sorted(pond):
    put((x,-1,z),"clay" if (x+z)%3 else "gravel")
    put((x,0,z),"water[level=0]")
    if (x,z) in ((29,32),(34,34),(35,31)):
        put((x,1,z),"lily_pad")
for x in range(27,34):
    put((x,1,30),"spruce_planks",(x,1,31))
put((26,1,30),"spruce_stairs[facing=east]",(26,1,31))
for x in (28,32):
    put((x,0,30),"spruce_log[axis=y]")
    put((x,2,30),"spruce_fence")
    put((x,3,30),"lantern")
for x,z in ((37,32),(36,35),(28,34)):
    put((x,0,z),"sand")
    if any((x+dx,z+dz) in pond for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))):
        put((x,1,z),"sugar_cane",(x,2,z))
for x,z in ((27,32),(36,29),(37,34)):
    put((x,0,z),"mossy_cobblestone")
    put((x,1,z),"mossy_cobblestone_slab[type=bottom]")

# Rustic firewood shelter, open to the path on its north face.
box((28,0,9),(33,0,12),"coarse_dirt")
for x in (28,33):
    box((x,1,12),(x,3,12),"spruce_log[axis=y]")
    box((x,1,9),(x,3,9),"spruce_fence")
for z in range(8,14):
    put((27,4,z),"spruce_slab[type=bottom]",(34,4,z),"roof")
put((29,1,11),"spruce_log[axis=z]",(32,2,12))
put((30,3,11),"spruce_log[axis=z]",(31,3,12))
pendant(28,2,10,4)
room("woodshed","庭院柴棚",(29,1,9),(32,3,12))

# Window shutters and planter boxes use supported soil and persistent foliage.
for x in (16,18,22,24):
    put((x,7,9),"grass_block")
    put((x,8,9),"poppy" if x<20 else "azure_bluet")
    put((x,7,8),"spruce_trapdoor[facing=north,open=true]")
for z in (12,14):
    put((27,7,z),"spruce_trapdoor[facing=east,open=true]")
for x in (7,8,9,10):
    put((x,2,13),"grass_block")
    put((x,1,13),"cobblestone")
    put((x,3,13),"fern" if x%2 else "azure_bluet")
    put((x,2,12),"spruce_trapdoor[facing=north,open=true]")
for x,z in ((17,3),(23,3),(3,12),(3,24),(15,32),(25,32),(35,15)):
    lamp(x,z)

def spruce_tree(cx,cz,height):
    put((cx,0,cz),"podzol")
    put((cx,1,cz),"spruce_log[axis=y]",(cx,height,cz))
    for y,radius in ((4,3),(5,2),(6,3),(7,2),(8,2),(9,1),(10,1),(11,0)):
        yy=y+height-10
        for dx in range(-radius,radius+1):
            for dz in range(-radius,radius+1):
                if (dx or dz) and abs(dx)+abs(dz)<=radius+1:
                    put((cx+dx,yy,cz+dz),"spruce_leaves[persistent=true]")
        if radius==0:
            put((cx,yy,cz),"spruce_leaves[persistent=true]")

spruce_tree(35,5,10)
spruce_tree(3,30,9)
for x,z in ((6,1),(12,1),(16,4),(24,4),(27,5),(37,13),(36,22),(15,35),(23,35),(5,27)):
    put((x,1,z),"azalea_leaves[persistent=true]")
    if (x+z)%2:
        put((x+1,1,z),"flowering_azalea_leaves[persistent=true]")
for x,z in ((2,6),(1,17),(4,26),(5,34),(14,35),(24,34),(38,24),(36,17),(29,4),(30,6)):
    put((x,1,z),"fern" if x%2 else "azure_bluet")

target=ROOT/"specs"/"cabin_gpt_deluxe.json"
target.write_text(json.dumps(S,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Wrote {target}: {len(S['rooms'])} rooms; {len(S['blocks'])} detail entries")
