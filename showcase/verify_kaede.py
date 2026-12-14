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
spec=json.loads((root/"specs/kaede.json").read_text("utf-8"))
reg=registry()
result=compile_spec(spec,reg,{})
grid={p:c.state for p,c in result.solid_cells().items()}
dirs=[(1,0),(-1,0),(0,1),(0,-1)]
def cell(x,y,z):
    return grid.get((x,y,z),AIR)
def kind(x,y,z):
    b=cell(x,y,z)
    if b.short in ("bamboo_planks","bamboo_mosaic","bamboo_block","stripped_bamboo_block"):
        return "full"
    return category(b)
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
            if value<=levels.get(k,0) or not (0<=x<=46 and 0<=z<=46 and 0<=y<=43):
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


def main():
    import jsonschema
    import nbtlib
    out=root/"out/kaede"
    jsonschema.validate(spec,json.loads((root/"docs/spec.schema.json").read_text("utf-8")))
    assert not result.issues, result.issues
    assert not spec.get("shell") and all("state" in b for b in spec["blocks"])
    visits=route((23,1,46))
    interior=route((13,1,28),False)
    light=lighting()
    messages=["Kaede - static model tests. Doors and gates are openable.",
              "Light, collision and reach are approximations. No game server started.",
              "Only explicit block states. Roof tag is for cutaways.",
              f"Roof-tagged blocks {sum(c.tag=='roof' for c in result.grid.values())}",
              f"Connected foot positions {len(visits)}, of which {len(interior)} reachable indoors with doors closed."]
    failures=[]
    def test(ok,note):
        if not ok: failures.append(note)
    for r in result.rooms:
        pts=[p for p in visits if r.contains(p) and p[1]==r.lo[1]]
        level=min([light.get(p,0) for p in pts],default=0)
        test(level>0,"unlit or unreachable "+r.id)
        messages.append(f"{r.id:16} {len(pts):3} reachable floor cells; min estimated light {level}")
    # A single connected component, including eaves, corner bells and trees.
    reached={(23,0,46)}
    q=deque(reached)
    while q:
        for p in nbs(q.popleft()):
            if p in grid and p not in reached:
                q.append(p)
                reached.add(p)
    test(reached==set(grid),"unconnected "+str(sorted(set(grid)-reached)[:15]))
    for p in [(13,1,28),(9,1,12),(37,1,14),(23,1,11),(23,1,22),(18,7,16),
              (34,7,16),(31,7,22),(14,7,14),(23,7,26),(24,17,16),(17,17,22),(24,26,20)]:
        test(p in interior,"indoor route "+str(p))
    for p in [(22,7,29),(23,1,37),(23,2,36),(23,7,31),(9,1,4),(33,1,6),(40,1,6),
              (23,1,0),(23,17,25),(23,26,23),(23,26,15),(6,1,19),(41,1,19)]:
        test(p in visits and p not in interior,"exterior route "+str(p))
    # Flood the air around the interior without treating doors as passable.
    q=deque([(13,1,28)])
    volume=set(q)
    while q:
        x,y,z=q.popleft()
        bounds={1:(7,9,39,29),7:(9,11,37,27),17:(14,14,32,24),26:(17,16,29,22)}
        level=next((v for v in bounds if v<=y<=v+(4 if v==1 else 3)),None)
        if level is not None:
            a,b,c,d=bounds[level]
            if not(a<=x<=c and b<=z<=d):
                failures.append("wall opening "+str((x,y,z)))
                break
        if y>36 or y<0 or not(0<=x<=46 and 0<=z<=46):
            failures.append("void open to sky "+str((x,y,z)))
            break
        for p in nbs((x,y,z)):
            if p not in volume and kind(*p) in ("none","cross","pot","carpet","fence","wall",
                                              "chain","lantern","bed","small","wall_attached","candle","torch"):
                volume.add(p)
                q.append(p)
    counts=Counter(b.short for b in grid.values())
    checkable=("chest","barrel","ender_chest","anvil","grindstone","brewing_stand","smoker","furnace",
               "blast_furnace","smithing_table","crafting_table","stonecutter","enchanting_table","loom",
               "cartography_table","jukebox","fletching_table","red_bed","white_bed","beacon")
    for p,b in grid.items():
        x,y,z=p
        s=b.short
        if kind(*p)=="full" and kind(x,y+1,z)==kind(x,y+2,z)=="none":
            test(light.get((x,y+1,z),0)>0,"dark surface "+str(p))
        if s in checkable and b.get("part")!="head":
            test(any((x+i,h,z+j) in visits for i,j in dirs for h in range(y-4,y+2)),f"use {p} {s}")
        for (a,c,d),other in companions(b):
            test(cell(x+a,y+c,z+d)==other,"multiblock "+str(p))
        if kind(*p)=="door" and b.get("half")=="lower":
            a,_,d=DIR_VEC[b.get("facing")]
            test(all((x+i*a,y,z+i*d) in visits for i in (-1,1)),"door sides "+str(p))
        if s=="chest":
            a,_,d=DIR_VEC[b.get("facing")]
            sign=1 if b.get("type")=="left" else -1
            mate=cell(x-sign*d,y,z+sign*a)
            test(mate.short==s and mate.get("type")!=b.get("type") and mate.get("facing")==b.get("facing"),"chest pair "+str(p))
        if s in ("chest","ender_chest"):
            test(name(x,y+1,z) in ("air","chest"),"chest lid "+str(p))
        if b.get("hanging")=="true" or s=="iron_chain":
            test(kind(x,y+1,z) in ("full","chain","fence","wall","slab_bottom","leaves"),"hanger "+str(p))
        if b.get("hanging")=="false" or kind(*p) in ("carpet","pot","candle") or s in ("brewing_stand","decorated_pot","cake"):
            test(kind(x,y-1,z) in ("full","slab_top","fence","wall"),"base "+str(p))
        if kind(*p)=="cross":
            test(name(x,y-1,z) in ("grass_block","dirt","bamboo","podzol","soul_sand","moss_block","farmland"),"plant "+str(p))
        if s=="lily_pad":test(name(x,y-1,z)=="water","lily "+str(p))
        if s=="water":
            test(kind(x,y-1,z)=="full" and all(kind(x+i,y,z+j) in ("glass","full") for i,j in dirs),"water leak "+str(p))
        if s=="farmland":
            test(light.get((x,y+1,z),0)>=9 and any(cell(u,0,4).get("waterlogged")=="true" for u in range(x-4,x+5)) and abs(z-4)<=4,"field "+str(p))
    for x,d,side in [(31,"east",32),(38,"west",37)]:
        for z,unit in [(10,"furnace"),(12,"blast_furnace"),(14,"smoker")]:
            for y,b,s,f in [(1,z,"barrel",d),(2,z,"hopper","down"),(3,z,unit,d),
                            (4,z,"hopper","down"),(5,z,"barrel",d),(3,z+1,"hopper","north"),(4,z+1,"barrel",d)]:
                test(name(x,y,b)==s and cell(x,y,b).get("facing")==f,f"feed {x,y,b}")
                test((side,1,b) in visits and all(name(side,k,b)=="air" for k in range(1,y+1)),f"reach {x,y,b}")
    for x in range(20,27):
        for y in range(6):
            test(name(x,y,10)==("obsidian" if y in (0,5) or x in (20,26) else "air"),f"portal {x,y}")
    for r in range(1,5):
        test(all(name(x,2-r,z)=="iron_block" for x in range(23-r,24+r) for z in range(19-r,20+r)),f"beacon layer {r}")
    test(name(23,2,19)=="beacon" and all(name(23,y,19) in ("glass","yellow_stained_glass","air") for y in range(3,39)),"beam")
    test(name(34,7,15)=="enchanting_table","enchanting")
    test(all(name(34+i,y,15+j)=="air" for i in (-1,0,1) for j in (-1,0,1) if i or j for y in (7,8)),"clearance")
    test(sum(name(34+i,7,15+j)=="bookshelf" for i in range(-2,3) for j in range(-2,3) if max(abs(i),abs(j))==2)==15,"library ring")
    test(counts["chest"]==60 and counts["farmland"]==68 and counts["brewing_stand"]==3,"inventory")
    messages.append(f"Double chests {counts['chest']//2}, barrels {counts['barrel']}, ender chests {counts['ender_chest']}.")
    messages.append("6 furnaces, 18 hoppers, 3 brewing stands, 15 shelves at the table level, 164-block beacon pyramid.")
    # Read both formats from disk and compare every non-air coordinate/state.
    sc=nbtlib.load(out/"kaede.schem")["Schematic"]
    assert tuple(sc["Offset"])==(0,-3,0)
    assert (sc["Width"],sc["Height"],sc["Length"])==(47,41,47)
    pal={int(i):k for k,i in sc["Blocks"]["Palette"].items()}
    value=shift=idx=0
    schem={}
    for byte in sc["Blocks"]["Data"].tobytes():
        value|=(byte&127)<<shift
        if byte&128:
            shift+=7
            continue
        if pal[value]!="minecraft:air":
            schem[idx%47,idx//(47*47)-2,(idx//47)%47]=pal[value]
        idx+=1
        value=shift=0
    test(idx==47*41*47 and schem=={p:b.full() for p,b in grid.items()},"schematic grid")
    v=nbtlib.load(out/"kaede.nbt")
    assert tuple(v["size"])==(47,41,47)
    nb={}
    for c in v["blocks"]:
        x,y,z=map(int,c["pos"])
        st=v["palette"][int(c["state"])]
        if str(st["Name"])!="minecraft:air":
            nb[x,y-2,z]=str(st["Name"]),dict(st.get("Properties",{}))
    test(nb=={p:(b.name,b.p) for p,b in grid.items()},"nbt grid")
    messages += failures or [f"PASS: {len(grid)} blocks matched in both files. All layout checks passed."]
    text="\n".join(messages)+"\n"
    print(text)
    (out/"checks.txt").write_text(text,encoding="utf-8")
    if failures: raise SystemExit(1)

if __name__=="__main__":
    main()
