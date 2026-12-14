"""Copy F2 originals byte-for-byte, publish a local contact sheet and verify originals."""
import os,sys,hashlib,json,shutil,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
base=Path(__file__).resolve().parents[1]
origin=Path(os.environ['MC_GAME_DIR'])/'screenshots'
work=base/'tmp/azurea_photo_visit'
out=base/'out/azurea_photos'
records=[
 ('1413',0,'汐光入暮','夕阳从西岸照过来，门廊、花架和主楼的铜色屋脊都染上了金色。'),
 ('1741',0,'绿瓦与浅滩','从西南方向俯瞰，沿着白色小径可以从四块菜田一路找到小屋正门。'),
 ('1217',0,'风从西岸来','从栖潮桥落脚的小平台往东看，左边是小屋，右边是泳池，灯塔最高。'),
 ('1241',0,'海上主楼','从东南侧看过去，玻璃池壁探出甲板，水下还能看到一根根桥桩。'),
 ('1332',0,'晨光初上','太阳从身后的海面升起，第一束光落在长桌旁的遮阳篷和远处的林岸。'),
 ('1518',0,'屋脊向海','从北面看最容易分清两道青色坡顶。炊烟、旗子和红铜塔尖在上方错开。'),
 ('1307',1,'回岛的方向','顺着低垂的桥索看过去，海岛小屋就在第二座桥塔后面。'),
 ('1318',1,'林海之间','从高处看整座桥。林地比岛上高十格，木阶把这段落差分成了三段。'),
 ('1458',1,'归帆时分','站到林地一端的海面上方，能看到双塔的倒影一直延伸到脚下。'),
 ('1444',1,'穿过桥塔','两座桥塔框住了正中的小岛。沿着两列灯笼直走就能回家。'),
 ('1341',1,'西岸栈道','海钓平台旁的小亭子藏着下界门，沿岸边木道往南就是庭院。'),
 ('1258',2,'花架后的家','从麦田回家，穿过小径，正对着小屋的花箱阳台。'),
 ('1726',2,'麦田边','麦穗、灌溉渠和长满花叶的廊架，站在田边就能看到正门。'),
 ('1434',2,'门廊灯火','竹门两边各有一盆花。抬头看，阳台的花箱就在门楣上。'),
 ('1642',2,'窗边小憩','小屋起居室的青木长沙发、竹制矮桌和窗边书架。'),
 ('1651',2,'工坊日常','靠墙是成排的箱子和四路熔炉，信标光柱从窗边的地板升起。'),
 ('1701',2,'海景书房','从东侧缺口看附魔台，书页背后是整排临海的窗户。'),
 ('1351',2,'池畔午后','白色水阶伸进泳池，四张躺椅背后是主楼的落地窗。'),
 ('1426',3,'日落餐亭','从海上看，橙白相间的餐亭正好迎着落日，远处是回林地的桥。'),
 ('1510',3,'日光穿林','太阳落到西岸树冠上，斜光穿过桥塔，一直照到池边。'),
 ('1540',3,'蓝调时刻','暮色还没完全退去，庭院的灯把小屋、泳池和菜田连在了一起。'),
 ('1552',3,'灯塔守夜','海面暗下来，塔顶的信标、主楼的窗和岸边的灯笼倒映在水里。'),
 ('1615',3,'两岸星灯','隔海回望，沿桥的灯火从森林边缘连到庄园。'),
 ('1624',3,'最后一盏灯','沿着木桥回岛，右边是下界门亭，越过屋脊还看得到灯塔的光柱。')]
def digest(path):return hashlib.sha256(path.read_bytes()).digest()
def original(t):return origin/('2026-12-13_21.'+t[:2]+'.'+t[2:]+'.png')
def copy():
 for name in ['4K','preview','thumb']:(out/name).mkdir(parents=True,exist_ok=True)
 previous=json.loads((work/'snapshot.json').read_text('utf8'))['screens']
 assert len(set(r[0] for r in records))==24
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  q=browser.new_page()
  for i,(stamp,group,title,note) in enumerate(records,1):
   src=original(stamp);dst=out/'4K'/f'{i:02d}.png'
   assert src.name not in previous and src.is_file()
   if not dst.exists():shutil.copyfile(src,dst)
   assert digest(src)==digest(dst)
   with Image.open(dst) as img:
    assert img.size==(3840,2160)
    img.verify()
   q.goto(dst.as_uri())
   for size,folder,quality in ((1440,'preview',94),(352,'thumb',87)):
    target=out/folder/f'{i:02d}.jpg'
    if target.exists():continue
    q.set_viewport_size({'width':size,'height':size*9//16})
    q.evaluate("""async()=>{const i=document.querySelector('img'); await i.decode(); i.removeAttribute('width'); i.removeAttribute('height');i.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;max-width:none;max-height:none;object-fit:contain';}""")
    q.screenshot(path=target,type='jpeg',quality=quality)
  browser.close()
 print('24 originals verified',sum(p.stat().st_size for p in (out/'4K').glob('*.png')))
def build():
 file=out/'index.html'
 file.write_text(Path(__file__).with_name('photos.html').read_text('utf8').replace('/*RECORDS*/',json.dumps(records,ensure_ascii=False)),encoding='utf8')
 return file
def bundle():
 file=out.parent/'汐光庄园_4K光影实拍.zip'
 with zipfile.ZipFile(file,'w',compression=zipfile.ZIP_STORED) as z:
  for p in sorted(out.rglob('*')):
   if p.is_file():z.write(p,'汐光庄园/'+p.relative_to(out).as_posix())
 with zipfile.ZipFile(file)as z:
  assert z.testzip() is None and len(z.namelist())==73
 print('archive',file.stat().st_size)
if __name__=='__main__':
 if '--copy' in sys.argv:copy()
 if '--html' in sys.argv:build()
 if '--zip' in sys.argv:bundle()
