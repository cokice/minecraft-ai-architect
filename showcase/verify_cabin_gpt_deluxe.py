"""Check cabin-specific usability against the final compiled block grid."""
import json
from collections import deque
from pathlib import Path
import jsonschema
from mcgen.blockdata import registry
from mcgen.compiler import compile_spec
from mcgen.shapes import is_opaque

ROOT = Path(__file__).resolve().parents[1]
spec_path = ROOT / "specs/cabin_gpt_deluxe.json"
spec = json.loads(spec_path.read_text(encoding="utf-8"))
jsonschema.validate(spec, json.loads((ROOT / "docs/spec.schema.json").read_text(encoding="utf-8")))
result = compile_spec(spec, registry(), {})
assert not result.errors
checks = []

def state(p):
    cell = result.grid.get(p)
    return cell.state if cell else registry().parse("air")

def clear(p):
    s = state(p).short
    return s == "air" or s.endswith(("_door", "_carpet")) or s in ("ladder", "wall_torch", "torch")

def walk(x,y,z):
    return clear((x,y,z)) and clear((x,y+1,z)) and state((x,y-1,z)).short not in ("air","water")

def reach(y, start, targets):
    seen={start}
    q=deque([start])
    while q:
        x,z=q.popleft()
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            p=(x+dx,z+dz)
            if p not in seen and walk(p[0],y,p[1]):
                seen.add(p)
                q.append(p)
    for label,p in targets.items():
        assert p in seen, f"Unreachable at feet y={y}: {label} {p}"
        checks.append(f"Route OK: {label}")
    return seen

reach(2,(20,8),{
    "main entry":(20,11), "hearth approach":(17,12), "kitchen":(17,21),
    "kitchen rear exit":(20,24), "workshop":(9,16), "storage":(9,22),
    "greenhouse aisle":(9,30), "arcane wing":(27,23), "enchanting table approach":(30,20),
    "brewing counter":(30,23), "stair bottom":(24,16)})
reach(7,(24,22),{
    "study":(23,14), "bedroom":(18,18), "front balcony":(20,8),
    "rear balcony":(20,27), "attic ladder":(19,24)})
reach(12,(19,23),{
    "loft desk":(20,14), "dormer viewing nook":(16,17), "loft storage":(21,20)})

# A walking player has 1.8 blocks of height; ensure two full clear blocks
# above each stair's highest tread, a conservative headroom check.
for k in range(5):
    y,z=2+k,17+k
    for x in (24,25):
        assert state((x,y,z)).short=="spruce_stairs"
        assert state((x,y,z)).get("facing")=="south"
        assert clear((x,y+1,z)) and clear((x,y+2,z)), f"Stair headroom: {x,y,z}"
assert walk(24,7,22)
checks.append("Two-wide stair treads, headroom and upper landing: OK")
for y in range(7,12):
    assert state((19,y,24)).short=="ladder"
    assert is_opaque(state((19,y,25)))
assert clear((19,12,24)) and clear((19,13,24))
assert walk(19,12,23)
checks.append("Attic ladder backing, exit clearance and landing: OK")

books=[]
for x in range(28,33):
    for z in range(17,22):
        if state((x,2,z)).short=="bookshelf":
            books.append((x,2,z))
assert len(books)==15
for x in range(29,32):
    for z in range(18,21):
        if (x,z)!=(30,19):
            assert state((x,2,z)).is_air and state((x,3,z)).is_air
assert state((30,2,19)).short=="enchanting_table"
checks.append("15 bookshelves at distance two, unobstructed inner ring: OK")

for z,processor in ((17,"furnace"),(19,"blast_furnace"),(21,"smoker")):
    assert state((6,3,z)).short==processor
    for y in (2,4):
        assert state((6,y,z)).short=="hopper"
        assert state((6,y,z)).get("facing")=="down"
    assert state((7,3,z)).short=="hopper" and state((7,3,z)).get("facing")=="west"
    for p in ((6,1,z),(6,5,z),(8,3,z)):
        assert state(p).short=="chest"
checks.append("Three processors: top ingredient feed, side fuel, bottom output: OK")
for p,c in result.grid.items():
    if c.state.short in ("chest","ender_chest"):
        assert not is_opaque(state((p[0],p[1]+1,p[2]))), f"Blocked chest lid: {p}"
checks.append("All chest lids have non-opaque space above: OK")

farms=[p for p,c in result.grid.items() if c.state.short=="farmland"]
waters=[p for p,c in result.grid.items() if c.state.short=="water"]
for x,y,z in farms:
    assert any(abs(x-wx)<=4 and abs(z-wz)<=4 and wy in (y,y+1) for wx,wy,wz in waters), f"Dry farmland {x,y,z}"
checks.append(f"Irrigation geometry: all {len(farms)} farmland blocks within range: OK")
for name in ("showcase/build_cabin_gpt_deluxe.py","showcase/verify_cabin_gpt_deluxe.py","specs/cabin_gpt_deluxe.json"):
    raw=(ROOT/name).read_bytes()
    raw.decode("utf-8")
    assert not raw.startswith(b"\xef\xbb\xbf")
checks.append("Source files use UTF-8 without BOM: OK")
out=ROOT/"out/cabin_gpt_deluxe"
(out/"usability_checks.json").write_text(json.dumps({"passed":len(checks),"checks":checks,
    "scope":"Static grid checks; doors treated as openable. Not an in-game simulation."},indent=2)+"\n",encoding="utf-8")
print("\n".join(checks))
print(f"PASS: {len(checks)} cabin-specific usability checks")
