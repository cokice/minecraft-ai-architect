"""Stage the new crossing on a verified copy. Writes one region after all comparisons pass."""
from pathlib import Path
import sys,os,shutil,hashlib,msvcrt,subprocess,nbtlib,numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from terrain.site import scan,chunk,Site
from terrain.plan import read_patch,routes
if not __debug__:
    raise RuntimeError('Staging requires Python assertions')
game=Path(os.environ['MC_GAME_DIR'])
live=game/'saves/demo'
backup=root/'backups/demo_before_azurea_span_20261213/demo'
work=root/'out/azurea_span_work'
stage=work/'demo'
rg=Path('dimensions/minecraft/overworld/region/r.-2.0.mca')
patchDir=root/'out/azurea_span_site'
offset=(-635,45,318)
patch=read_patch(patchDir/'build.nbt',offset)
undo=read_patch(patchDir/'restore.nbt',offset)
assert len(patch)==1779 and set(patch)==set(undo)
assert all(p[0]//512==-2 and p[2]//512==0 and s.short in ('air','water','seagrass','spruce_fence') for p,s in undo.items())
def sha(p):return hashlib.sha256(p.read_bytes()).digest()
def sums(d):return {p.relative_to(d):sha(p) for p in d.rglob('*') if p.is_file() and p.name!='session.lock'}
def prepare():
    assert not work.exists()
    if not backup.exists():
        backup.parent.mkdir(parents=True)
        shutil.copytree(live,backup,ignore=shutil.ignore_patterns('session.lock'))
    assert sums(backup)==sums(live)
    if (backup/'session.lock').exists():assert (backup/'session.lock').stat().st_size==0
    (backup/'session.lock').write_bytes(lock_content)
    shutil.copytree(backup,stage)
    ref=root/'azurea_atlas/staging'
    src=(ref/'AzureaStage.java').read_text('utf8').replace('AzureaStage','SpanStage').replace('get(pos).is(Blocks.BAMBOO_STAIRS)','get(pos).is(Blocks.SPRUCE_FENCE) && pos.getX()==-542 && pos.getY()==64 && Math.abs(pos.getZ()-322)<=1')
    (work/'SpanStage.java').write_text(src,encoding='utf8')
    shutil.copyfile(os.environ['MC_CLASSPATH_FILE'],work/'classpath.txt')
    doc=nbtlib.load(patchDir/'build.nbt')
    for obj in doc['blocks']:
        for k,value in enumerate(offset):obj['pos'][k]=nbtlib.Int(obj['pos'][k]+value)
    doc.save(work/'delta.nbt')
    assert read_patch(work/'delta.nbt',(0,0,0))==patch
def run():
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@classpath.txt','SpanStage.java'],cwd=work,check=True)
    subprocess.run(['java','-Xmx2G','@classpath.txt','SpanStage'],cwd=work,check=True)
def check():
    snap=Site.load(root/'out/azurea_span_scan/site.npz')
    assert all(snap.block(*p)==b for p,b in undo.items())
    expected=snap.overlay(patch)
    current=scan(stage,center=(-520,329),radius=128)
    mapping=np.array([expected.palette.index(b) for b in current.palette])
    assert np.array_equal(mapping[current.ids],expected.ids)
    assert np.array_equal(current.biomes,snap.biomes) and current.protected==snap.protected
    assert all(current.block(*p)==b for p,b in patch.items())
    d=routes(current,(-520,64,329))
    assert d[(-637,74,322)]==134
    before=sums(backup)
    assert {p for p,v in sums(stage).items() if before[p]!=v}=={rg}
    changed={(x//16,z//16) for x,y,z in patch}
    def raw(f,i):
        f.seek(4*i)
        record=f.read(4)
        if not record[-1]:return b''
        f.seek(4096*int.from_bytes(record[:3],'big'))
        return f.read(int.from_bytes(f.read(4),'big'))
    with open(backup/rg,'rb') as a,open(stage/rg,'rb') as b:
        for i in range(1024):
            x,z=i%32-64,i//32
            if (x,z) not in changed:assert raw(a,i)==raw(b,i)
            else:
                u,v=chunk(a,x,z),chunk(b,x,z)
                for k in set(u)|set(v):
                    if k not in ('sections','Heightmaps','isLightOn'):assert u[k]==v[k],k
                assert all(len(h)==37 for h in v['Heightmaps'].values()) and not v.get('isLightOn')
    print('STAGED_OK',len(changed),'chunks',len(patch),'edits',len(d),'walkable stops')
def publish():
    assert sums(live)==sums(backup)
    tmp=(live/rg).with_suffix('.span_pending')
    assert not tmp.exists()
    shutil.copy2(stage/rg,tmp)
    assert sha(tmp)==sha(stage/rg) and sums(backup)[rg]==sha(live/rg)
    os.replace(tmp,live/rg)
    assert sums(live)==sums(stage)
    print('DEMO_OK',sha(live/rg).hex())
if '--stage' in sys.argv:
    lock_content=(live/'session.lock').read_bytes()
    with open(live/'session.lock','r+b') as f:
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        prepare()
if '--stage' in sys.argv or '--run' in sys.argv:run()
check()
if '--publish' in sys.argv:
    with open(live/'session.lock','r+b') as f:
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        publish()
