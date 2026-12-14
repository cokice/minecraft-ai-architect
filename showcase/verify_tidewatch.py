"""Static checks against the final compiler grid, not a live gameplay test."""
import json
from pathlib import Path
from collections import Counter, deque
from mcgen.blockdata import registry, AIR
from mcgen.compiler import compile_spec
from mcgen.shapes import category, light_emission
from mcgen.multiblock import companions
from mcgen.transform import DIR_VEC

root=Path(__file__).resolve().parents[1]
spec=json.loads((root/"specs/tidewatch.json").read_text("utf-8"))
reg=registry()
result=compile_spec(spec,reg,{})
grid={p:c.state for p,c in result.solid_cells().items()}
dirs=[(1,0),(-1,0),(0,1),(0,-1)]
def cell(x,y,z):
    return grid.get((x,y,z),AIR)
def kind(x,y,z):
    return category(cell(x,y,z))
def name(x,y,z):
    return cell(x,y,z).short
def nbs(p):
    x,y,z=p
    for a,b in dirs:
        yield (x+a,y,z+b)
    yield x,y+1,z
    yield x,y-1,z

def lighting():
    levels={p:light_emission(b) for p,b in grid.items() if light_emission(b)}
    q=deque(levels)
    while q:
        p=q.popleft()
        value=levels[p]-1
        if value<=0:
            continue
        for k in nbs(p):
            x,y,z=k
            if value<=levels.get(k,0) or not (0<=x<=46 and 0<=z<=46 and 0<=y<=33):
                continue
            if kind(*k) in ("full","slab_bottom","slab_top","stairs"):
                continue
            levels[k]=value
            q.append(k)
    return levels

walk={"none","carpet","ladder","door","fence_gate","cross","wall_attached","torch"}
support={"full","stairs","slab_top","glass"}
def fits(p):
    x,y,z=p
    return (kind(x,y,z) in walk and kind(x,y+1,z) in walk
            and (kind(x,y,z)=="ladder" or kind(x,y-1,z) in support and name(x,y-1,z)!="water"))
def route(start,doors=True):
    prev={start:None}
    q=deque([start])
    while q:
        x,y,z=p=q.popleft()
        for dx,dz in dirs+[(0,0)]:
            for dy in (0,1,-1):
                dest=(x+dx,y+dy,z+dz)
                if dest in prev or not fits(dest) or not doors and kind(*dest)=="door":
                    continue
                if dx==dz==0 and kind(*p)!="ladder" and kind(*dest)!="ladder":
                    continue
                if dy and (dx or dz):
                    low=(x,y,z) if dy==1 else dest
                    high=dest if dy==1 else (x,y,z)
                    if kind(low[0],low[1]+2,low[2]) not in walk:
                        continue
                    block=cell(high[0],high[1]-1,high[2])
                    if category(block)!="stairs" or DIR_VEC[block.get("facing")]!=(high[0]-low[0],0,high[2]-low[2]):
                        continue
                prev[dest]=p
                q.append(dest)
    return prev

def checks():
    failures=[]
    notes=[]
    def check(test,text):
        if not test:
            failures.append(text)
    check(not result.issues,"compiler errors or warnings")
    try:
        import jsonschema
        jsonschema.validate(spec,json.loads((root/"docs/spec.schema.json").read_text("utf-8")))
        notes.append("JSON schema OK")
    except ImportError:
        notes.append("jsonschema unavailable")
    counts=Counter(b.short for b in grid.values())
    levels=lighting()
    connected={(21,0,46)}
    pending=deque(connected)
    while pending:
        for p in nbs(pending.popleft()):
            if p in grid and p not in connected:
                pending.append(p)
                connected.add(p)
    check(connected==set(grid),"floating blocks "+str(sorted(set(grid)-connected)[:5]))
    dark=[(x,y,z) for x,y,z in grid if kind(x,y,z)=="full" and
          kind(x,y+1,z)==kind(x,y+2,z)=="none" and levels.get((x,y+1,z),0)==0]
    check(not dark,"dark full blocks "+str(dark[:5]))
    inside={(21,3,24)}
    pending=deque(inside)
    while pending:
        p=pending.popleft()
        x,y,z=p
        if not (5<=x<=41 and 9<=z<=30 and 1<=y<=26):
            failures.append("gap in shell "+str(p))
            break
        for u in nbs(p):
            if u not in inside and kind(*u) in ("none","carpet","ladder","torch","cross","lantern","chain","wall_attached","bed","small","fence","wall","pot"):
                inside.add(u)
                pending.append(u)
    reachable=route((21,1,46))
    indoor=route((21,2,25),False)
    required=[(21,2,35),(21,2,28),(21,2,24),(20,2,12),(39,2,14),(16,2,22),
              (10,2,22),(10,2,14),(34,2,13),(37,2,24),(24,8,13),(34,8,15),
              (10,8,14),(10,8,23),(12,14,21),(10,14,23),(21,8,28),(21,1,0),
              (8,1,4),(21,1,8),(33,1,6),(39,1,6),(35,1,37)]
    for p in required:
        check(p in reachable,"no route "+str(p))
    for r in result.rooms:
        places=[p for p in reachable if p[1]==r.lo[1] and r.contains(p)]
        check(len(places)>0,"room unreachable "+r.id)
        m=min((levels.get(p,0) for p in places),default=0)
        notes.append(f"{r.id:12} reachable cells {len(places):3}    minimum estimated block light {m:2}")
        check(m>0,"dark floor "+r.id+str([p for p in places if not levels.get(p)][:8]))
    for p in [(21,2,29),(18,1,10),(41,2,14),(15,1,27),(21,8,28)]:
        check(p not in indoor,"leaks through closed doors "+str(p))
    check(counts["chest"]==30,"chest count")
    check(counts["cyan_bed"]+counts["blue_bed"]==12,"beds")
    check(counts["iron_block"]==164 and name(21,2,5)=="beacon","beacon")
    for r in range(1,5):
        check(all(name(x,2-r,z)=="iron_block" for x in range(21-r,22+r) for z in range(5-r,6+r)),f"tier {r}")
    check(all(name(21,y,5) in ("air","light_blue_stained_glass") for y in range(3,34)),"beam obstructed")
    for x in range(6,12):
        for y in range(7):
            check(name(x,y,4)==("obsidian" if x in (6,11) or y in (0,6) else "air"),"portal "+str((x,y)))
    for x,unit in zip((8,10,12,14),("furnace","furnace","blast_furnace","smoker")):
        for a,y,s,d in [(x,2,"barrel","south"),(x,3,"hopper","down"),(x,4,unit,"south"),(x,5,"hopper","down"),
                        (x,6,"barrel","south"),(x+1,4,"hopper","west"),(x+1,5,"barrel","south")]:
            check(name(a,y,12)==s and cell(a,y,12).get("facing")==d,"smelter "+str((a,y,12)))
            check((a,2,13) in reachable and all(name(a,k,13)=="air" for k in range(2,y+1)),f"smelter front {a},{y}")
    check(name(34,8,14)=="enchanting_table","enchanting table")
    check(all(name(34+i,j,14+k)=="air" for i in (-1,0,1) for k in (-1,0,1) for j in (8,9) if i or k),"shelf gap")
    check(sum(name(34+i,8,14+k)=="bookshelf" for i in range(-2,3) for k in range(-2,3) if max(abs(i),abs(k))==2)==15,"bookshelves")
    for p,b in grid.items():
        x,y,z=p
        s=b.short
        for (a,h,c),other in companions(b):
            check(cell(x+a,y+h,z+c)==other,"multiblock "+str(p))
        if s=="chest":
            a,_,c=DIR_VEC[b.get("facing")]
            sign=1 if b.get("type")=="left" else -1
            mate=cell(x-c*sign,y,z+a*sign)
            check(mate.short=="chest" and mate.get("type")!=b.get("type") and mate.get("facing")==b.get("facing"),"chest pair "+str(p))
        if s in ("chest","ender_chest"):
            check(name(x,y+1,z) in ("chest","air"),"blocked chest "+str(p))
        if b.get("part")!="head" and s in ("chest","barrel","ender_chest","anvil","grindstone","brewing_stand","smoker","furnace",
                 "blast_furnace","smithing_table","crafting_table","stonecutter","enchanting_table","loom",
                 "cartography_table","jukebox","fletching_table","blue_bed","cyan_bed"):
            check(any((x+a,h,z+c) in reachable for a,c in dirs for h in range(y-4,y+2)),"use position "+str(p)+s)
        if category(b) in ("lantern","pot","candle","cross","chain","ladder","wall_attached") or s in ("bell","lily_pad"):
            dx,_,dz=DIR_VEC[b.get("facing")] if category(b) in ("ladder","wall_attached") else (0,0,0)
            hang=b.get("hanging")=="true" or s in ("bell","iron_chain")
            below=cell(x-dx,y+(0 if dx or dz else 1 if hang else -1),z-dz)
            check(not below.is_air and category(below)!="lantern","support "+str(p)+s)
            if category(b)=="cross":
                check(below.short in ("grass_block","soul_sand","farmland","dirt","sand","moss_block","sugar_cane","podzol"),"plant "+str(p))
            if s=="sugar_cane" and y==1:
                check(any(name(x+a,0,z+c)=="water" for a,c in dirs),"reed "+str(p))
        if s=="water":
            check(all(kind(x+a,y,z+c) in ("full","glass") for a,c in dirs) and kind(x,y-1,z)=="full","water leak "+str(p))
        if s=="farmland":
            check(any(abs(x-u)<=4 and abs(z-v)<=4 and cell(u,0,v).get("waterlogged")=="true" for u in range(31,41) for v in [37]),"irrigation "+str(p))
            check(levels.get((x,y+1,z),0)>=9,"crop light "+str(p))
    notes.append(f"Connected cells {len(reachable)}. Chests {counts['chest']//2} double. Barrels {counts['barrel']}. Crops {counts['farmland']}.")
    notes+=failures or ["PASS: static block layout, paths, supports, storage, furnace feeds, irrigation, portal frame, beacon and enchanting ring.","Doors and gates assumed openable. Light and movement use approximations. No game server used."]
    print("\n".join(notes))
    (root/"out/tidewatch/checks.txt").write_text("\n".join(notes)+"\n",encoding="utf-8")
    if failures:
        raise SystemExit(1)

if __name__=="__main__":
    checks()
