"""原址路线与设施回归测试。所有坐标为局部方块坐标。"""
import json
from collections import Counter
from pathlib import Path
from terrain.plan import Plan,compile_file,Site,routes,add
from mcgen.shapes import category
from mcgen.transform import DIR_VEC
layout=json.loads(Path('terrain/azurea.layout.json').read_text(encoding='utf8'))
site=Site.load('out/azurea_scan/site.npz')
res=compile_file('specs/azurea.json')
o=layout['origin']
plan=Plan(site,res,o,layout['start'],layout['goals'])
def rel(p):return tuple(x-v for x,v in zip(p,o))
reach={rel(q) for q in routes(plan.merged,add(layout['start'],o))}
def b(x,y,z):return plan.merged.block(*add((x,y,z),o))
def n(*p):return b(*p).short
def near(x,y,z):
    return any((x+i,h,z+k) in reach and all(category(b(x+i,j,z+k)) in ('none','carpet','door','cross') for j in range(h,y+1)) for i,k in [(0,1),(-1,0),(1,0),(0,-1)] for h in range(y-4,y+2))
def check():
    print('changed',len(plan.after),'before',plan.summary()['original_non_air'],'piles',len(plan.supports))
    print('issues:',len(plan.issues),[(msg,rel(p)) for msg,p in plan.issues[:35]])
    print('reach by y',Counter(y for x,y,z in reach))
    print('goals',plan.destinations)
    print('existing edits',[(rel(p),s.short,plan.after[p].short) for p,s in plan.before.items() if s.short not in ('air','water','seagrass','tall_seagrass','short_grass','grass_block','gravel')][:25])
    failures=[]
    def ok(cond,desc):
        if not cond:failures.append(desc)
    for (x,y,z),c in res.grid.items():
        st=c.state
        s=st.short
        if s in ('chest','ender_chest'):
            ok(n(x,y+1,z) in ('air','chest') or category(b(x,y+1,z)) in ('slab_top','stairs'),('lid',x,y,z,n(x,y+1,z)))
            if st.get('type') in ('left','right'):
                dx=(1 if st.get('facing')=='north' else -1)*(1 if st.get('type')=='left' else -1)
                mate=b(x+dx,y,z)
                ok(mate.short==s and mate.get('type')!=st.get('type') and st.get('facing')==mate.get('facing'),('pair',x,y,z))
        if s in ('anvil','brewing_stand','barrel','beacon','blast_furnace','cartography_table','crafting_table','chest','ender_chest','enchanting_table','furnace','grindstone','loom','stonecutter','smithing_table','smoker') or (s.endswith('_bed') and st.get('part')=='foot'):
            ok(near(x,y,z),('reach',s,x,y,z))
        if category(st)=='lantern':
            up=1 if st.get('hanging')=='true' else -1
            ok(n(x,y+up,z)!='air',('lamp',x,y,z))
        if s=='farmland':
            ok(any(b(i,1,j).get('waterlogged')=='true' for i in range(x-4,x+5) for j in range(z-4,z+5)),('dry',x,z))
        if s=='water' and y>0:
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                ok(n(x+dx,y,z+dz)!='air',('leak',x,y,z))
    for x,unit in zip((23,25,27,29),('furnace','furnace','blast_furnace','smoker')):
        ok([n(x,y,-23) for y in range(3,8)]==['barrel','hopper',unit,'hopper','barrel'],('unit',x))
        ok(b(x,4,-23).get('facing')==b(x,6,-23).get('facing')=='down' and b(x-1,5,-23).get('facing')=='east' and n(x-1,6,-23)=='barrel',('feed',x))
        ok(all((i,3,-22) in reach and all(n(i,h,-22)=='air' for h in range(3,8)) for i in (x-1,x)),('furnace access',x))
    ok(sum(n(18+x,9,-11+z)=='bookshelf' for x in range(-2,3) for z in range(-2,3) if max(abs(x),abs(z))==2)==15,'shelves')
    ok(all(n(18+x,y,-11+z)=='air' for x in range(-1,2) for z in range(-1,2) for y in [9,10] if x or z),'library gap')
    ok(all(n(27+x,3-r,-10+z)=='iron_block' for r in range(1,5) for x in range(-r,r+1) for z in range(-r,r+1)),'beacon base')
    ok(all(n(27,y,-10)=='air' or n(27,y,-10).endswith('glass') for y in range(4,257)),'beacon axis')
    ok(all(n(-22,y,z)==('obsidian' if z in (0,4) or y in (0,5) else 'air') for y in range(6) for z in range(5)),'portal frame')
    ok(all(b(x,y,z).is_air for x in (-11,-10) for z in (11,12) for y in (4,5,6)),'player')
    print('failures',len(failures),failures[:35])
    return not (failures or plan.issues)
if __name__=='__main__':raise SystemExit(0 if check() else 1)
