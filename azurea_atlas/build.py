"""Rebuild the illustrated handbook from the deployed block grid. Reads saves only."""
from pathlib import Path
import sys,os,json,base64,collections
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from terrain.plan import compile_file, routes, add, solid, passable
from terrain import Site,scan
from mcgen.shapes import category
from mcgen.transform import DIR_VEC,HORIZ
src=Path(__file__).parent
out=root/'out/azurea_atlas'
out.mkdir(exist_ok=True,parents=True)
cache=root/'tmp/pdfs/azurea'
cache.mkdir(exist_ok=True,parents=True)
O=(-520,63,329)
def loc(a): return tuple(v-d for v,d in zip(a,O))
def pack(j):return json.dumps(j,ensure_ascii=False,separators=(',',':'))
def data():
    res=compile_file(root/'specs/azurea.json')
    span=compile_file(root/'specs/azurea_span.json')
    res.grid.update(span.grid)
    v=scan(Path(os.environ['MC_DEMO_WORLD']),center=(-520,329),radius=128)
    def state(x,y,z):return v.block(*add((x,y,z),O))
    assert all(state(*p).name==cell.state.name for p,cell in res.grid.items())
    start=(0,1,0)
    dist={loc(q):i for q,i in routes(v,add(start,O)).items()}
    def trace(goal):
        p=tuple(goal)
        path=[p]
        while p!=start:
            choices=[]
            for d in HORIZ:
                dx,_,dz=DIR_VEC[d]
                for dy in (0,1,-1):
                    prev=add(p,(dx,dy,dz))
                    if dist.get(prev)!=dist[p]-1:continue
                    if dy:
                        lo,hi=(p,prev) if dy>0 else (prev,p)
                        step=state(*add(hi,(0,-1,0)))
                        if not passable(state(*add(lo,(0,2,0)))) or category(step)!='stairs':continue
                        if step.get('half')!='bottom' or DIR_VEC[step.get('facing')]!=(dx*dy,0,dz*dy):continue
                    choices.append(prev)
            assert choices,p
            q=path[-2] if len(path)>1 else p
            p=min(choices,key=lambda k:(k[0]-p[0]!=p[0]-q[0],abs(k[1]-p[1])))
            path.append(p)
        return path[::-1]
    meta=json.loads((src/'rooms.json').read_text('utf8'))
    index={r.id:r for r in [*res.rooms,*span.rooms]}
    rooms=[]
    assert set(index)=={r[0] for r in meta} and len(meta)==len(index)==28
    assert dist[-117,11,-7]==134
    for i,(rid,pg,title,pos,label,body,tip,way) in enumerate(meta,1):
        room=index[rid]
        assert room.contains(pos) and tuple(pos) in dist,(rid,pos)
        path=trace(pos)
        assert len(path)==dist[tuple(pos)]+1
        rooms.append(dict(code=f'{i:02}',id=rid,pg=pg,title=title,goal=pos,label=label,body=body,tip=tip,way=way,
                         world=add(pos,O),path=path,lo=room.lo,hi=room.hi))
    print('Rooms and routes:',len(rooms))
    # Each block type carries only the orientation and state needed by the drawings.
    states=[];lut={};cells=[]
    def code(s):
        k=(s.short,category(s),s.get('facing',''),s.get('part',''),s.get('type',''),s.get('half',''),s.get('waterlogged',''))
        if k not in lut:lut[k]=len(states);states.append(k)
        return lut[k]
    for p,c in res.grid.items():
        if p[1]>=-1 and not c.state.is_air:cells.append([*p,code(state(*p)),int(c.tag=='roof')])
    sand=Site.load(root/'out/azurea_scan/site.npz')
    terrain=[]
    for z in range(-34,30):
        row=[]
        for x in range(-32,40):
            h=sand.ground_y(x-520,z+329)-63
            mat=sand.block(x-520,h+63,z+329).short
            if h>2:
                h=next((y for y in (1,0,-1,-2,-3,-4) if sand.block(x-520,63+y,z+329).short in ('grass_block','sand','dirt','stone','gravel')),-5)
                mat=sand.block(x-520,h+63,z+329).short
            row.append(4 if mat in ('sand','cut_sandstone') and h>=-1 else 3 if h>=0 else 2 if h==-1 else 1 if h>=-3 else 0 if h>=-9 else -1)
        terrain.append(row)
    report=dict(origin=O,rooms=rooms,states=states,cells=cells,terrain=terrain,coast=trace((-117,11,-7)))
    (cache/'grid.json').write_text(pack(report),encoding='utf8')
    return report
def build(refresh=True):
    obj=data() if refresh else json.loads((cache/'grid.json').read_text('utf8'))
    doc=(src/'atlas.html').read_text(encoding='utf8')
    doc=doc.replace('/*ATLAS_DATA*/',pack(obj)).replace('/*DRAWING*/',(src/'draw.js').read_text('utf8')).replace('/*EQUIPMENT*/',(src/'equipment.js').read_text('utf8'))
    for name in ('isle','tower','garden','entry','coast','crossing'):
        if '@@'+name+'@@' not in doc:continue
        folder='azurea_span' if name!='entry' else 'azurea'
        img=base64.b64encode((root/f'out/{folder}/{name}.png').read_bytes()).decode()
        doc=doc.replace('@@'+name+'@@','data:image/png;base64,'+img)
    (out/'index.html').write_text(doc,encoding='utf8')
if __name__=='__main__':
    if '--data' in sys.argv:data()
    else:build('--cached' not in sys.argv)
