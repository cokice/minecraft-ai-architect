"""Local single-player camera positions in a disposable copy of demo."""
from pathlib import Path
import nbtlib as n, os,shutil,json,sys,math,time,hashlib
if not __debug__:
 raise RuntimeError('Photo session requires Python assertions')
mc=Path(os.environ['MC_GAME_DIR'])
root=Path(__file__).resolve().parents[1]
src=mc/'saves/demo'
temp=mc/'saves/azurea_photo_visit'
work=root/'tmp/azurea_photo_visit'
opts=mc/'options.txt'
images=mc/'screenshots'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checksum(d):
 return {str(p.relative_to(d)):sha(p) for p in d.rglob('*') if p.is_file()}
def camera(cam,look):
 x,y,z=cam
 dx,dy,dz=[b-a for a,b in zip(cam,look)]
 yaw=math.degrees(math.atan2(-dx,dz))
 pitch=-math.degrees(math.atan2(dy,math.hypot(dx,dz)))
 return [x-520,y+63-1.62,z+329,yaw,pitch]
angles=[
 ((-27,27,43),(5,7,-4)),
 ((44,14,28),(17,9,-9)),
 ((-14,7,22),(7,8,-9)),
 ((-103,14,17),(-59,8,-7)),
 ((-77,37,82),(-48,7,-7)),
 ((32,22,38),(4,6,-2)),
 ((-46,8,15),(-3,7,-8)),
 ((13,7,10),(23,8,-8)),
 ((-20,17,35),(5,7,-7)),
 ((43,10,22),(17,9,-10)),
 ((-3,5.2,3),(1,6.7,-12)),
 ((-94,11,-6.5),(-38,9,-7)),
 ((-111,21,31),(-63,6,-7)),
 ((33,16,22),(2,6,-3)),
 ((-18,12,-35),(2,7,-9)),
 ((23,10,6),(22,8,-10)),
 ((-32,19,38),(3,7,-5)),
 ((43,13,34),(14,10,-8)),
 ((9,8,22),(1,5,-3)),
 ((-110,14,25),(-60,8,-7)),
 ((-76,29,87),(-47,5,-7)),
 ((33,10,30),(3,8,-5)),
 ((-36,6,5),(-3,6,-9)),
 ((9,13,-6),(24,11,-13)),
 ((-29,34,40),(5,5,-3)),
 ((-2.6,4.7,-11.1),(-1.8,4.5,-17)),
 ((15.65,4.65,-9),(24,4.3,-12)),
 ((22.8,10.62,-11.1),(17.1,10.1,-11)),
 ((25.6,10.7,-14.5),(27,10,-19)),
 ((13.8,4.7,-4.7),(21,3,2.7)),
 ((-9.3,5.6,19.5),(-1,4.2,11)),
 ((15,11,1),(26,13,-11)),
]
hours=[3400,2200,9800,9250,3500,23500,11050,4200,
       11650,11750,10600,11900,11100,12150,12100,12700,
       13200,13800,13400,13000,13300,15000,14100,13500,
       8200,11000,5000,8200,2300,11700,10300,2700]
def create():
 assert not work.exists() and not temp.exists()
 work.mkdir(parents=True)
 (work/'snapshot.json').write_text(json.dumps(dict(world=checksum(src),screens=sorted(p.name for p in images.glob('*.png')),shader=sha(mc/'shaderpacks/ComplementaryReimagined_r5.8.1.zip'))),encoding='utf8')
 shutil.copyfile(opts,work/'options.before')
 shutil.copytree(src,temp)
 assert checksum(temp)==checksum(src)
 d=n.load(temp/'level.dat')
 dd=d['Data']
 dd['LevelName']=n.String('AZUREA  |  PHOTO TOUR')
 dd['LastPlayed']=n.Long(max(time.time_ns()//1000000,int(dd['LastPlayed'])+600000))
 dd['DataPacks']['Enabled'].append(n.String('file/azurea_cameras'))
 d.save()
 d=n.load(temp/'data/minecraft/game_rules.dat')
 for k in ['advance_time','advance_weather','send_command_feedback','spawn_mobs']:
  if 'minecraft:'+k in d['data']:d['data']['minecraft:'+k]=n.Byte(0)
 d.save()
 d=n.load(temp/'data/minecraft/world_clocks.dat')
 d['data']['minecraft:overworld']['total_ticks']=n.Long(hours[0])
 d.save()
 p,=list((temp/'players/data').glob('*.dat'))
 d=n.load(p)
 pose=camera(*angles[0])
 d['Pos']=n.List[n.Double](pose[:3])
 d['Rotation']=n.List[n.Float](pose[3:])
 d['Motion']=n.List[n.Double]([0.,0.,0.])
 d['abilities']['flying']=n.Byte(1)
 d['SelectedItemSlot']=n.Int(0)
 d['OnGround']=n.Byte(0)
 d.save()
 pack=temp/'datapacks/azurea_cameras'
 tags=pack/'data/minecraft/tags/function'
 funcs=pack/'data/azurea/function'
 tags.mkdir(parents=True)
 funcs.mkdir(parents=True)
 (pack/'pack.mcmeta').write_text(json.dumps({'pack':{'description':'Azurea | local photography only','min_format':[107,0],'max_format':[107,1]}}),encoding='utf8')
 (tags/'tick.json').write_text('{"values":["azurea:camera"]}',encoding='utf8')
 rows=['execute as @a[tag=!azurea_ready] run function azurea:start',
       'execute as @a[nbt={SelectedItemSlot:8},tag=!azurea_next] run function azurea:next',
       'tag @a[nbt=!{SelectedItemSlot:8}] remove azurea_next']
 (funcs/'start.mcfunction').write_text('tag @s add azurea_ready\ntag @s add azurea_bank0\n',encoding='utf8')
 turns=['tag @s add azurea_next']
 for i in range(4):
  turns.append(f'execute if entity @s[tag=azurea_bank{i}] run tag @s add change{i}')
  turns.append(f'tag @s remove azurea_bank{i}')
 for i in range(4):
  turns.append(f'execute if entity @s[tag=change{i}] run tag @s add azurea_bank{(i+1)%4}')
  turns.append(f'tag @s remove change{i}')
 (funcs/'next.mcfunction').write_text('\n'.join(turns)+'\n',encoding='utf8')
 for i,(cam,look) in enumerate(angles):
  pos=' '.join(f'{v:.3f}' for v in camera(cam,look))
  bank,slot=divmod(i,8)
  rows.append('execute as @a[tag=azurea_bank%d,nbt={SelectedItemSlot:%d},tag=!photo%d] at @s run function azurea:view%d'%(bank,slot,i,i))
  rows.append('tag @a[nbt=!{SelectedItemSlot:%d},tag=photo%d] remove photo%d'%(slot,i,i))
  commands=[f'tag @s add photo{i}',f'time set {hours[i]}',f'tp @s {pos}']
  (funcs/f'view{i}.mcfunction').write_text('\n'.join(commands)+'\n',encoding='utf8')
 (funcs/'camera.mcfunction').write_text('\n'.join(rows)+'\n',encoding='utf8')
 v=opts.read_bytes()
 assert v.count(b'\nfov:0.375\n')+v.count(b'\nfov:0.375\r\n')==1
 opts.write_bytes(v.replace(b'\nfov:0.375',b'\nfov:-0.3'))
 print('Studio ready',temp.name,len(angles),'views')
def finish():
 snap=json.loads((work/'snapshot.json').read_text('utf8'))
 assert temp.resolve().parent==(mc/'saves').resolve() and temp.name=='azurea_photo_visit'
 assert n.load(temp/'level.dat')['Data']['LevelName']=='AZUREA  |  PHOTO TOUR'
 v=opts.read_bytes()
 before=(work/'options.before').read_bytes()
 if b'\nfov:-0.3' in v:
  opts.write_bytes(v.replace(b'\nfov:-0.3\n',b'\nfov:0.375\n').replace(b'\nfov:-0.3\r\n',b'\nfov:0.375\r\n'))
 print('Options differences',set(line.split(b':',1)[0]for line in set(opts.read_bytes().splitlines())^set(before.splitlines())))
 print('Original demo unchanged',checksum(src)==snap['world'],'shader unchanged',sha(mc/'shaderpacks/ComplementaryReimagined_r5.8.1.zip')==snap['shader'])
 assert not (work/'visit').exists()
 temp.rename(work/'visit')
if __name__=='__main__':
 if '--start' in sys.argv:create()
 if '--finish' in sys.argv:finish()
