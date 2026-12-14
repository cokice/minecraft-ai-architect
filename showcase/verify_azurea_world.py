"""只读比对 demo 原档、蓝图及施工后的区域文件；不启动游戏。"""
from pathlib import Path
import sys,os,hashlib,json
import nbtlib,numpy as np
from terrain.site import scan,chunk,unpack,Site
from terrain.plan import read_patch,routes,add
before=Path("backups/demo_before_azurea_20261213/demo")
stage=Path("out/azurea_work/demo")
dest=Path(os.environ['MC_DEMO_WORLD']) if '--live' in sys.argv else stage
rg=Path("dimensions/minecraft/overworld/region")
layout=json.loads(Path('terrain/azurea.layout.json').read_text(encoding='utf8'))
orig=(-545,41,302)
patch=read_patch('out/azurea_site/build.nbt',orig)
undo=read_patch('out/azurea_site/restore.nbt',orig)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
diff={p.relative_to(before) for p in before.rglob('*') if p.is_file() and digest(p)!=digest(dest/p.relative_to(before))}
assert diff=={rg/'r.-1.0.mca',rg/'r.-2.0.mca'},diff
assert set(patch)==set(undo) and len(patch)==7072
expected=Site.load('out/azurea_scan/site.npz')
observed=scan(dest,center=(-520,329),radius=48)
assert expected.digest()==scan(before,center=(-520,329),radius=48).digest()
merged=expected.overlay(patch)
states={b:i for i,b in enumerate(merged.palette)}
assert np.array_equal(np.array([states[b] for b in observed.palette])[observed.ids],merged.ids)
assert np.array_equal(observed.biomes,expected.biomes) and expected.names==observed.names
assert all(merged.block(*p)==s and expected.block(*p)==undo[p] for p,s in patch.items())
assert expected.protected<=observed.protected
wantBE={p for p,s in patch.items() if s.short in ('barrel','chest','hopper','ender_chest','brewing_stand','blast_furnace','furnace','conduit','jukebox','smoker','beacon','lectern','dragon_head','enchanting_table')}
assert observed.protected-expected.protected==wantBE and len(wantBE)==113
reach=routes(observed,add(layout['start'],layout['origin']))
for name,target in layout['goals'].items():assert add(target,layout['origin']) in reach,name
for x in (-531,-530):
 for z in (340,341):
    for y in (67,68,69):assert observed.block(x,y,z).is_air
changes={(x//16,z//16) for x,y,z in patch}
assert len(changes)==15
def raw(f,slot):
    f.seek(slot*4)
    entry=f.read(4)
    if not entry[-1]:return b''
    f.seek(int.from_bytes(entry[:3],'big')*4096)
    return f.read(int.from_bytes(f.read(4),'big'))
def indices(chunk):
    return {int(s['Y']):s['block_states'] for s in chunk['sections'] if 'block_states'in s}
def codes(chunk,pal):
    out=[]
    for y,v in sorted(indices(chunk).items()):
        lut=np.array([pal.setdefault((str(e['Name']),tuple(sorted(e.get('Properties',{}).items()))),len(pal)) for e in v['palette']])
        out.append(lut[unpack(v.get('data'),4096,len(lut),4)].reshape(16,16,16))
    return np.vstack(out)
observed_changes=set()
retained=0
for r in [-1,-2]:
    name=rg/f'r.{r}.0.mca'
    assert digest(stage/name)==digest(dest/name)
    with open(before/name,'rb') as a,open(dest/name,'rb') as b:
        for i in range(1024):
            cx,cz=32*r+i%32,i//32
            if (cx,cz) not in changes:
                data=raw(a,i)
                assert raw(b,i)==data,(cx,cz)
                retained+=bool(data)
                continue
            s,t=chunk(a,cx,cz),chunk(b,cx,cz)
            for key in s:
                if key not in ('Heightmaps','block_entities','sections','isLightOn'):assert s[key]==t[key],key
            assert not t.get('isLightOn') and all(len(v)==37 for v in t['Heightmaps'].values())
            bypos=lambda data:{tuple(int(obj[k]) for k in 'xyz'):obj for obj in data['block_entities']}
            oldBE,newBE=bypos(s),bypos(t)
            assert all(obj==newBE[p] for p,obj in oldBE.items())
            pal={}
            ys,zs,xs=np.nonzero(codes(s,pal)!=codes(t,pal))
            observed_changes.update(zip(xs+16*cx,ys-64,zs+16*cz))
            for obj in t['block_entities']:
                p=tuple(int(obj[k]) for k in 'xyz')
                if p in patch:assert obj['id']==('minecraft:skull' if patch[p].short=='dragon_head' else patch[p].name)
assert observed_changes==set(patch)
for path in before.glob("players/data/*.dat"):
    p=nbtlib.load(dest/path.relative_to(before))
    print("player",tuple(map(float,p['Pos'])),tuple(map(float,p['Rotation'])))
print(dest, "MATCH",len(patch),"edits",len(changes),"chunks",retained,"other chunk payloads identical",len(wantBE),"block entities",len(layout["goals"]),"routes")
