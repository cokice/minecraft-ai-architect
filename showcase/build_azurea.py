"""汐光庄园。保留既有住宅，精确对齐 demo 的沙洲、旧门廊和东岸断崖。"""
import json
from pathlib import Path
from showcase import build_lagoon as cottage
from showcase.build_lagoon import (grid,rooms,room,put,fill,stair,screen,slab,lamp,door,beam,bx,bz,
                          pole,glass,chalk,milk,fern,pink,copper,deep,mid,trim,origin,palm)
from terrain import Site
ROOT=Path(__file__).resolve().parents[1]
island=Site.load(ROOT/'out/azurea_scan/site.npz')
for pos,(state,tag) in list(grid.items()):
    if '_door[' in state and island.block(*(v+t for v,t in zip(pos,origin))).get('open')=='true':
        grid[pos]=state[:-1]+',open=true]',tag
def g(x,z):
    return island.ground_y(x-520,z+329)-63
def pier(x,z,h=1,b='dark_oak_log'):
    y=g(x,z)+1
    if y<=h:fill(x,y,z,x,h,z,b,'footing')
def edge(a,y,b,c,d,wood):
    for z in (b,d):fill(a,y,z,c,y,z,wood)
    for x in (a,c):fill(x,y,b,x,y,d,wood)
def box(x,y,z,X,Y,Z,b):fill(x,y,z,X,Y,Z,b,'roof')
def cap(x,y,z,b):put(x,y,z,b,'roof')
def rail(x,y,z,X,Z):fill(x,y,z,X,y,Z,'spruce_fence')
def rug(x,y,z,X,Z):
    fill(x,y,z,X,y,Z,'cyan_carpet')
    if X-x>1 and Z-z>1:fill(x+1,y,z+1,X-1,y,Z-1,'white_carpet')
def lit(x,y,z):
    put(x,y,z,'sea_lantern')
def post(x,y,z):
    put(x,y,z,beam)
    put(x,y+1,z,'lantern')
def gate(x,y,z,f):put(x,y,z,'spruce_fence_gate[facing='+f+']')
oak='oak_planks'
teak='jungle_planks'
plaster='calcite'
blue='warped_planks'
paving='smooth_sandstone'
tile='prismarine_brick'
quartz='smooth_quartz'
pearl='pearlescent_froglight'
amber='ochre_froglight'
cinnabar='stripped_mangrove_log'
dark='dark_oak_planks'
ocean='light_blue_stained_glass'
brass='waxed_cut_copper'
# 日常活动集中在同一层，常用工作站沿进门后的两侧布置。
room('bridge','迎风廊桥',[5,3,-10],[13,4,-8])
room('foyer','水纹门厅与工艺间',[15,3,-13],[22,7,-8])
room('vault','三排双箱材料库',[15,3,-24],[21,7,-20])
room('forge','矿物与食物加工间',[22,3,-24],[29,7,-18])
room('atrium','信标中庭',[23,3,-16],[29,7,-8])
room('stair','双宽折返楼梯',[15,3,-19],[21,7,-14])
room('library','海景附魔书房',[15,9,-14],[21,13,-8])
room('apothecary','药圃与调配台',[15,9,-24],[29,13,-21])
room('gallery','二层回廊与塔梯',[18,9,-20],[25,13,-15])
room('suite','观潮套房',[26,9,-20],[29,13,-14])
room('salon','灯塔会客厅',[23,9,-12],[29,13,-8])
room('belvedere','环塔观海台',[24,15,-13],[30,18,-7])
room('light','灯室与望远台',[24,20,-13],[30,23,-7])
# 套接旧廊，原有柱、花盆、椰叶保留。
put(3,3,-9,'air')
cap(-9,6,-21,stair(trim,'east'))
fill(5,2,-10,13,2,-7,teak)
for z in (-10,-7):
    fill(5,2,z,13,2,z,bx)
    rail(5,3,z,13,z)
    for x in (6,9,13):
        pier(x,z)
        fill(x,2,z,x,5,z,beam)
    fill(8,6,z,13,6,z,bx)
    for x in (8,11,13):lamp(x,5 if x!=13 else 4,z)
for x in range(8,14):
    for z,material in [(-11,slab(trim,True)),(-10,stair(deep,'south')),(-9,slab(copper)),(-8,slab(copper)),(-7,stair(deep,'north')),(-6,slab(trim,True))]:
        cap(x,5 if z in (-11,-6) else 6 if z in (-10,-7) else 7,z,material)
    if x%2:box(x,6,-9,x,6,-8,bz)
for x in (7,12):
    for z in (-10,-7):put(x,3,z,pink)
# 海床深度不一，每根桩都坐落在实际海床。
for x in (14,19,24,30):
    for z in (-25,-19,-13,-7):pier(x,z,-2)
for x in [14,19,24,30]:
    fill(x,-1,-25,x,1,-7,'stripped_dark_oak_log[axis=z]')
for z in [-25,-19,-13,-7]:
    fill(14,0,z,30,1,z,bx)
for x in (23,31):
    for z in (-14,-6):pier(x,z,-2,'prismarine_bricks')
# 9×9、7×7、5×5、3×3 整层铁基。信标在地面可直接操作。
fill(14,2,-25,30,2,-7,'birch_planks')
edge(14,2,-25,30,-7,beam)
edge(15,2,-24,29,-8,teak)
for r in (4,3,2,1):fill(27-r,3-r,-10-r,27+r,3-r,-10+r,'iron_block')
fill(14,8,-25,30,8,-7,teak)
edge(14,8,-25,30,-7,beam)
fill(14,14,-25,30,14,-7,oak)
edge(14,14,-25,30,-7,beam)
for y in (3,9):
    for z in (-25,-7):
        fill(14,y,z,30,y+4,z,plaster)
        fill(14,y+5,z,30,y+5,z,bx)
        for x in (15,19,23,27):
            fill(x,y+1,z,x+2,y+3,z,glass)
            fill(x,y,z,x+2,y,z,'stripped_oak_log[axis=x]')
        for x in (14,18,22,26,30):
            fill(x,y,z,x,y+4,z,beam)
            put(x,y,z,cinnabar)
    for x in (14,30):
        fill(x,y,-24,x,y+4,-8,plaster)
        fill(x,y+5,-25,x,y+5,-7,bz)
        for z in (-24,-20,-16,-12):
            fill(x,y+1,z,x,y+3,z+2,glass)
            fill(x,y,z,x,y,z+2,'stripped_oak_log[axis=z]')
        for z in (-25,-21,-17,-13,-9,-7):
            fill(x,y,z,x,y+4,z,beam)
            put(x,y,z,cinnabar)
# 门厅两扇门通泳池。西门正对住宅。
for x,h in ((19,'left'),(20,'right')):
    door(x,3,-7,'north',h,'jungle')
    put(x,5,-7,amber)
door(14,3,-9,'east',m='bamboo')
put(14,5,-9,amber)
for x in (14,18,22,26,30):
    for y in [7,13]:
        fill(x,y,-25,x,y,-7,bz)
for x in (16,20,24,28):
    for y in [7,13]:
        for z in (-22,-16,-10):put(x,y+1,z,amber)
for y in (7,13):
    for z in (-21,-15,-9):
        fill(15,y,z,29,y,z,bx)
# 三层双箱，箱盖正上方保持为空或另一口箱。
def chest_wall(x,z,n,face):
    for i in range(n):
        for y in (3,4,5):
            left=(i%2==0)==(face=='north')
            put(x+i,y,z,'chest[facing='+face+',type='+('left' if left else 'right')+']')
chest_wall(15,-24,6,'south')
chest_wall(18,-21,4,'north')
chest_wall(18,-20,4,'south')
for x in (15,17,19):put(x,7,-24,'sea_lantern')
for z in (-21,-20):fill(18,7,z,21,7,z,slab('spruce',True))
for x in (18,21):
    for z in (-21,-20):put(x,7,z,amber)
# 四路可独立投料。左边木桶加燃料，右上加原料，右下收成品。
for x in (22,26):grid.pop((x,7,-22))
for x,unit in zip((23,25,27,29),('furnace','furnace','blast_furnace','smoker')):
    put(x,3,-23,'barrel[facing=south]')
    put(x,4,-23,'hopper[facing=down]')
    put(x,5,-23,unit+'[facing=south]')
    put(x,6,-23,'hopper[facing=down]')
    put(x,7,-23,'barrel[facing=south]')
    put(x-1,5,-23,'hopper[facing=east]')
    put(x-1,6,-23,'barrel[facing=south]')
    put(x-1,4,-23,brass)
    put(x-1,3,-23,'polished_tuff')
    put(x-1,7,-23,amber)
for x,b in enumerate(['crafting_table','smithing_table','anvil[facing=south]','grindstone[face=floor,facing=south]',
                      'stonecutter[facing=south]','blast_furnace[facing=south]','barrel[facing=south]'],23):
    put(x,3,-18,b)
put(29,4,-18,'lantern')
for z in (-18,-17,-16):
    put(15,3,z,'barrel[facing=east]')
    put(15,4,z,'barrel[facing=east]')
for x,b in enumerate(['loom[facing=south]','cartography_table','crafting_table','ender_chest[facing=south]'],18):put(x,3,-14,b)
rug(17,3,-12,21,-9)
put(19,3,-10,'orange_carpet')
for z in (-12,-11):put(15,3,z,'bookshelf')
put(15,4,-11,'potted_bamboo')
put(15,4,-12,'lantern')
for x in (23,29):
    for z in (-15,-8):
        put(x,3,z,blue)
        put(x,4,z,'potted_azalea_bush')
for x,z in ((16,-23),(24,-21),(28,-21),(20,-16),(16,-9),(24,-9),(28,-15)):
    lamp(x,6,z,1 if (x,7,z) not in grid else 0)
# 一层到二层。顶端在北，留两格宽回转通道。
def stairs(xs,first,dy,steps,dir,top,material):
    for j in range(steps):
        z=first+j*dir
        for x in xs:
            h=dy+j
            for y in range(h+1, max(h+4,top+1)):
                grid.pop((x,y,z),None)
            put(x,h,z,stair(material,'north' if dir<0 else 'south'))
            if j:put(x,h-1,z,stair(material,'south' if dir<0 else 'north',True))
stairs([16,17],-14,3,6,-1,8,'spruce')
rail(15,9,-19,15,-14)
rail(18,9,-19,18,-14)
for x in [16,17]:put(x,9,-14,'spruce_fence')

# 二层用通透的书架和立柱分区。附魔桌一格间隔内不铺地毯。
for x in range(16,21):
    for z in range(-13,-8):
        if max(abs(x-18),abs(z+11))!=2 or (x,z)==(20,-11):continue
        put(x,9,z,'bookshelf')
        if z==-13 or x==16:put(x,10,z,'bookshelf')
put(18,9,-11,'enchanting_table')
put(16,11,-13,'lantern')
put(20,10,-9,'lantern')
put(15,9,-9,'ender_chest[facing=east]')
put(15,9,-11,'lectern[facing=east]')
for x in [16,20]:
    put(x,11 if x==16 else 10,-10,'potted_fern')
for x in range(15,24):
    put(x,9,-24,'barrel[facing=south]' if x%2 else 'smooth_quartz')
for x in (16,18,20,22):put(x,10,-24,'brewing_stand')
for x in (15,23):put(x,10,-24,'lantern')
for x in (17,19,21):put(x,10,-24,'water_cauldron[level=3]')
for x in range(25,30):
    for z in (-24,-23):
        put(x,8,z,'soul_sand')
        put(x,9,z,'nether_wart[age=3]')
for x in (24,29):
    put(x,9,-22,'barrel[facing=south]')
    put(x,10,-22,'potted_crimson_fungus' if x==24 else 'potted_warped_fungus')
fill(26,9,-20,29,11,-20,'bookshelf')
fill(26,12,-20,29,12,-20,bx)
for x in (27,28):
    put(x,9,-18,'cyan_bed[facing=north]')
    put(x,9,-17,'white_carpet')
for x in (26,29):
    put(x,9,-19,'barrel[facing=up]')
    put(x,10,-19,'lantern' if x==26 else 'potted_blue_orchid')
    fill(x,9,-14,x,12,-14,beam)
fill(26,12,-14,29,12,-14,bx)
for x in (26,27,28,29):put(x,9,-16,'light_blue_carpet')
for x in (23,24,25):put(x,9,-8,stair('warped','south'))
for z in (-11,-10,-9):put(29,9,z,stair('warped','east'))
put(24,9,-10,slab('jungle'))
put(25,9,-10,slab('jungle'))
for x,z in [(16,-21),(21,-23),(27,-21),(28,-15),(22,-9),(18,-11),(22,-16)]:
    lamp(x,12,z,0 if (x,13,z) in grid else 1)
stairs([24,25],-18,9,6,1,14,'jungle')
fill(24,14,-18,25,14,-18,oak)
rail(24,15,-18,25,-18)
rail(23,15,-17,23,-13)
rail(26,15,-17,26,-13)

# 外墙挑窗和灯架，海湾侧二层连廊
for x in (14,18,22,26,30):
    for z in (-26,-6):
        for y in [7,13]:
            put(x,y,z,bz)
            lamp(x,y-1,z)
for x in (15,19,23,27):
    for z in (-26,-6):
        fill(x,9,z,x+2,9,z,slab('spruce',True))
        for j in range(3):put(x+j,10,z,pink if j==1 else fern)
for z in (-24,-20,-16):
    for x in (13,31):
        for y in (3,9):
            fill(x,y,z,x,y,z+2,slab('jungle',True))
            for k in (z,z+2):
                put(x,y+1,k,screen('warped','west' if x==13 else 'east'))
                put(x,y+2,k,screen('warped','west' if x==13 else 'east'))
            put(x,y+1,z+1,'potted_orange_tulip')
for z in (-25,-21,-17,-13):
    for x in (13,31):
        for y in [7,13]:
            put(x,y,z,bx)
            lamp(x,y-1,z)
# 腰檐，西面三跨海景阳台
for x in (13,31):
    fill(x,8,-26,x,8,-6,bz)
    fill(x+(-1 if x==13 else 1),8,-26,x+(-1 if x==13 else 1),8,-6,slab(deep))
for z in (-26,-6):
    fill(13,8,z,31,8,z,bx)
    fill(12,8,z+(-1 if z==-26 else 1),32,8,z+(-1 if z==-26 else 1),slab(deep))
fill(10,8,-24,13,8,-14,teak)
for z in (-22,):
    door(14,9,z,'east',m='jungle')
    grid.pop((13,10,z),None)
    grid.pop((13,9,z),None)
    put(13,9,z,'air')
    put(14,11,z,glass)
for z in (-24,-14):
    rail(10,9,z,13,z)
    fill(10,8,z,13,8,z,bx)
rail(10,9,-24,10,-14)
for z in (-24,-19,-14):
    pier(10,z,7)
    fill(10,8,z,10,13,z,beam)
    put(10,9,z,cinnabar)
    put(10,13,z,bx)
    fill(11,13,z,13,13,z,bx)
    lamp(11,12,z)
    put(11,9,z,'potted_bamboo')
for z in (-21,-16):
    put(11,9,z,stair('bamboo','west'))
    put(11,9,z-1,'scaffolding[distance=0]')
    put(11,10,z-1,'potted_fern')
for x,h,m in [(9,13,trim),(10,14,deep),(11,14,mid),(12,15,copper),(13,15,copper)]:
    box(x,h,-25,x,h,-13,slab(m,x in (9,11,13)))
# 大屋顶为折坡四角攒尖，东南嵌入方塔。有意留出塔梯口。
for t,y,m in [(0,13,trim),(1,14,deep),(2,15,mid),(3,16,mid),(4,17,copper),(5,18,copper),
              (6,19,tile),(7,20,tile),(8,21,deep)]:
    west,east,north,south=12+t,32-t,-27+t,-5-t
    for x in range(west,east+1):
        for z in range(north,south+1):
            if x not in (west,east) and z not in (north,south):continue
            if x>=23 and z>=-15:continue
            if x in (24,25) and z>=-18:continue
            f='east' if x==west else 'west' if x==east else 'south' if z==north else 'north'
            corner=x in (west,east) and z in (north,south)
            state=stair(m,f)
            if corner:
                shape='outer_left' if (x==west)==(z==north) else 'outer_right'
                state=stair(deep if t else trim,f)[:-1]+',shape='+shape+']'
            if t==0:state=slab(trim,True)
            if t==1:state=slab(deep)
            if t==2 and not corner:state=stair(deep,f)
            cap(x,y,z,state)
            if t>=2 and (x,y-1,z) not in grid:cap(x,y-1,z,blue)
box(21,21,-18,23,21,-14,deep)
box(21,22,-18,23,22,-14,slab(deep))
for z in range(-19,-14):
    for x in (24,25):
        cap(x,19,z,deep)
        cap(x,20,z,slab(deep))
# 西窗山花。木封檐下嵌琥珀色灯窗，两侧带木格。
for x in range(11,19):
    for d,h in [(4,15),(3,16),(2,17),(1,18)]:
        for sign,f in [(-1,'south'),(1,'north')]:
            if x>19-d:continue
            z=-19+sign*d
            cap(x,h,z,stair('spruce' if x==11 else copper if d<3 else deep,f))
            if x==11:cap(x,h-1,z,stair('oak','north' if sign<0 else 'south',True))
    cap(x,19,-19,slab(deep))
    cap(x,18,-19,bx)
for z in range(-22,-15):
    for y in range(15,19-abs(z+19)):
        cap(12,y,z,amber if abs(z+19)<=1 and y in (15,16) else beam)
    if abs(z+19)<=1:cap(11,15,z,screen('warped','west'))
cap(11,17,-19,'lantern[hanging=true]')
# 南边朝泳池的小三角窗
for z in range(-12,-4):
    for d in (1,2,3):
        for dx,f in ((-d,'east'),(d,'west')):
            cap(18+dx,18-d,z,stair('spruce' if z==-5 else deep if d==3 else copper,f))
    cap(18,17,z,bz)
    cap(18,18,z,slab(deep))
for x in range(16,21):
    for y in range(15,18-abs(x-18)):cap(x,y,-6,amber if x==18 else beam)
cap(18,15,-5,screen('bamboo','south'))
cap(18,16,-5,'lantern[hanging=true]')


# 灯塔：四角切边的环廊、内部回转梯、琥珀玻璃灯室与橙铜折顶。
for y in (14,19):
    for x in range(22,33):
        for z in range(-15,-4):
            dx,dz=abs(x-27),abs(z+10)
            if dx+dz>8 or (y==14 and x in (24,25) and z<=-13):continue
            brink=max(dx,dz)==5 or dx+dz==8
            put(x,y,z,beam if brink else 'birch_planks')
            if brink and not (x<=26 and z<=-12):
                put(x,y+1,z,'warped_fence')
                if y==19:put(x,y-1,z,slab('dark_prismarine',True))
for x,z in [(24,-13),(30,-13),(24,-7),(30,-7),(23,-12),(31,-12),(23,-8),(31,-8)]:
    for y in range(15,24):
        if x==24 and z==-13 and y<=18:continue
        put(x,y,z,cinnabar if y in (16,17,22) else quartz)
for x in (24,30):
    for z in (-13,-7):
        put(x,19,z,beam)
        put(x,23,z,brass)
for x,z in [(25,-14),(29,-14),(25,-6),(29,-6),(23,-10),(31,-10)]:
    if (x,z)!=(25,-14):
        put(x,18,z,beam)
        lamp(x,17,z)
    put(x,23,z,beam)
    lamp(x,22,z)
stairs([29],-8,15,5,-1,19,'spruce')
put(29,19,-8,teak)
rail(28,20,-12,28,-9)
rail(30,20,-12,30,-9)
put(29,20,-8,'warped_fence')
# 束光轴只用空气和玻璃。楼板上各留一扇可透光的玻璃窗。
for y in range(3,32):grid.pop((27,y,-10),None)
put(27,3,-10,'beacon')
for y in (8,14,19):
    edge(26,y,-11,28,-9,brass)
    put(27,y,-10,ocean)
for y in (7,13,18):
    for x,z in [(26,-10),(28,-10),(27,-11),(27,-9)]:lit(x,y,z)
for y in range(20,24):
    edge(26,y,-11,28,-9,amber if y in (21,22) else brass)
for x,z in [(25,-10),(27,-8),(27,-12)]:
    fill(x,20,z,x,22,z,'yellow_stained_glass')
for r,y,limit,m in [(5,24,8,trim),(4,25,7,'waxed_exposed_cut_copper'),(3,26,5,brass),
                    (2,27,3,brass),(1,28,2,'waxed_exposed_cut_copper')]:
    for i in range(-r,r+1):
        for j in range(-r,r+1):
            if abs(i)+abs(j)>limit:continue
            f=('east' if i<0 else 'west') if abs(i)>abs(j) else ('south' if j<0 else 'north')
            rim=max(abs(i),abs(j))==r or abs(i)+abs(j)==limit
            if not rim and (abs(i)+abs(j)<limit-2 and max(abs(i),abs(j))<r-1):continue
            state=slab(m,True) if r==5 else stair(m,f) if rim else m
            cap(27+i,y,-10+j,state)
    cap(27,y,-10,'yellow_stained_glass')
for x,z in [(26,-10),(28,-10),(27,-11),(27,-9)]:cap(x,29,z,slab(deep))
cap(27,29,-10,'orange_stained_glass')
# 灯室的八根柱帽落在交叉梁上。中央玻璃井始终贯通。
for x in (24,30):
    box(x,24,-13,x,24,-7,bz)
    for z in (-13,-7):cap(x,23,z,brass)
for z in (-13,-7):box(24,24,z,30,24,z,bx)
for x in (23,31):box(x,24,-12,x,24,-8,bz)
for z in (-14,-6):box(25,24,z,29,24,z,bx)
for x,z in ((24,-13),(30,-13),(24,-7),(30,-7),(23,-12),(23,-8),(31,-12),(31,-8)):
    cap(x,24,z,'dark_oak_log')
for x in (25,29):
    for z in (-13,-7):
        if x==29 and z==-13:continue
        fill(x,21,z,x,22,z,'iron_bars')
for x,z in [(24,-14),(26,-15),(24,-6),(27,-5),(30,-6),(32,-10)]:
    if (x,20,z) in grid and grid[x,20,z][0]=='warped_fence':
        put(x,20,z,beam)
        put(x,21,z,'lantern')
# 三层塔廊内侧的航海收藏室。西侧靠墙是陈列架，中央留出大地图桌。
room('chart','海图阁和收藏室',[17,15,-22],[22,17,-13])
door(22,15,-11,'west',m='warped')
put(22,17,-11,bx)
grid.pop((21,15,-11),None)
grid.pop((21,16,-11),None)
cap(21,17,-11,bx)
fill(17,15,-21,17,16,-14,'bookshelf')
fill(18,15,-22,26,15,-22,blue)
for x,state in [(18,'lantern'),(19,'amethyst_cluster'),(20,'conduit'),(21,'potted_cactus'),(22,'lantern'),
                (23,'potted_fern'),(24,'dragon_head[rotation=0]'),(25,'potted_blue_orchid'),(26,'lantern')]:
    put(x,16,-22,state)
for z in (-20,-18,-16,-14):put(17,16,z,'barrel[facing=east]')
for x in [19,20,21]:
    for z in [-18,-17]:put(x,15,z,'cartography_table' if x==20 and z==-17 else slab('spruce',True))
put(19,16,-17,'candle[candles=3,lit=true]')
put(21,16,-18,'potted_bamboo')
for x in [19,20,21]:put(x,15,-19,stair('warped','north'))
for z in [-21,-20,-19]:put(27,15,z,'barrel[facing=west]')
for x,z in [(18,-15),(22,-19),(26,-20),(21,-12),(28,-16)]:lit(x,14,z)
for x in [18,22]:
    put(x,17,-15,bz)
    put(x,18,-15,'iron_chain')
    if (x,19,-15) not in grid:put(x,19,-15,bz)
    if (x,20,-15) not in grid:put(x,20,-15,'iron_chain')
    lamp(x,16,-15)
put(19,15,-14,'jukebox')
put(20,15,-14,'ender_chest[facing=east]')
# 南侧的泳池甲板。以玻璃池壁看向外海，池底有发光水纹。
fill(13,2,-6,31,2,10,teak)
edge(13,2,-6,31,10,beam)
for x in (13,18,24,31):
    for z in (-5,1,9):
        if z==-5 and x==13:continue
        if z==-5 and x==24:continue
        pier(x,z,1)
    fill(x,1,-5,x,1,10,bz)
for z in (-5,1,9):fill(13,1,z,31,1,z,bx)
fill(15,0,1,25,1,8,'prismarine_bricks')
fill(15,2,1,25,2,8,quartz)
fill(16,1,2,24,2,7,'water')
for x in range(16,25):
    for z in range(2,8):
        put(x,0,z,'sea_lantern' if (x+z*2)%5==0 else 'prismarine')
for x in range(16,25):
    fill(x,1,8,x,2,8,'light_blue_stained_glass')
for z in range(2,8):fill(25,1,z,25,2,z,'light_blue_stained_glass')
for x in (19,20,21):
    put(x,2,2,'quartz_stairs[facing=north,waterlogged=true]')
    put(x,1,2,quartz)
    put(x,1,3,'quartz_stairs[facing=north,waterlogged=true]')
for z in (-2,0,3,7,10):
    for x in (13,31):
        post(x,3,z)
for x in (17,21,25,29):post(x,3,10)
rail(13,3,-5,13,3)
rail(13,3,7,13,10)
rail(31,3,-5,31,10)
rail(13,3,10,31,10)
for x in (13,17,21,25,29,31):post(x,3,10)
for x in (13,31):
    for z in (-5,0,3,7):post(x,3,z)
for z in (4,5,6):
    for x in (9,10):
        if g(x,z)<0:fill(x,g(x,z)+1,z,x,0,z,teak,'footing')
        else:put(x,0,z,'cut_sandstone')
    pier(11,z,0)
    pier(12,z,1)
    put(11,1,z,stair('jungle','east'))
    put(12,2,z,stair('jungle','east'))
for x in [17,19,22,24]:
    put(x,3,-3,stair('birch','north'))
    put(x,3,-2,slab('birch'))
    put(x,3,-1,slab('birch'))
for x in (18,23):
    put(x,3,-3,'scaffolding[distance=0]')
    put(x,4,-3,'potted_red_tulip')
# 餐台上方的白帆与条纹遮阳篷
for x in (26,30):
    for z in (0,7):
        fill(x,3,z,x,6,z,beam)
        put(x,3,z,cinnabar)
        lamp(x,5,z-1 if z==7 else z+1,1)
for x in range(26,31):
    h=8 if x==28 else 7
    box(x,h,0,x,h,7,'orange_wool' if x in (26,30) else 'white_wool')
    for z in (0,7):cap(x,7,z,bx)
for z in range(2,6):
    put(28,3,z,slab('spruce',True))
    for x,f in ((27,'west'),(29,'east')):put(x,3,z,stair('birch',f))
put(28,4,2,'potted_fern')
put(28,4,5,'candle[candles=3,lit=true]')
for x,z in [(15,-4),(24,-4),(30,-2),(14,8),(26,9)]:
    put(x,3,z,'composter[level=6]')
    put(x,4,z,fern)
    put(x,5,z,pink)


room('pool','无边泳池与日光浴甲板',[14,3,-4],[25,6,9])
room('dining','海风餐亭',[26,3,0],[30,6,7])
room('loggia','西侧长阳台',[10,9,-23],[13,12,-15])
# 西岸黑石门亭，门户保持未点燃。连接钓台与庭园两端。
room('shrine','下界门与远行补给',[-24,1,0],[-17,5,5])
room('walk','西岸水上栈道',[-21,1,-10],[-19,3,-1])
fill(-25,0,-2,-16,0,6,'spruce_planks')
edge(-25,0,-2,-16,6,bz)
fill(-21,0,-10,-19,0,-1,teak)
for x in (-22,-18):
    fill(x,0,-10,x,0,-2,bz)
    rail(x,1,-10,x,-3)
    for z in (-9,-5,-2):
        pier(x,z,0)
        post(x,1,z)
for x in (-25,-16):
    for z in (-2,2,6):pier(x,z,0,'deepslate_tiles')
for x in (-25,-16):rail(x,1,-2,x,3)
for z in (-2,6):
    rail(-25,1,z,-23 if z==-2 else -16,z)
    if z==-2:rail(-17,1,z,-16,z)
for x,z in [(-25,-2),(-25,6),(-16,-2),(-16,6)]:post(x,1,z)
# 门框长边沿 Z，向东正对小岛，离西南古迹保留距离。
fill(-22,0,0,-22,0,4,'obsidian')
fill(-22,5,0,-22,5,4,'obsidian')
for z in (0,4):
    fill(-22,1,z,-22,4,z,'obsidian')
    fill(-21,1,z,-21,5,z,'polished_blackstone_bricks')
    put(-21,3,z,'crying_obsidian')
    for x in (-24,-19):
        fill(x,1,z,x,5,z,'polished_deepslate')
        put(x,1,z,cinnabar)
        put(x,4,z,'gilded_blackstone')
        put(x,5,z,beam)
        put(x+1,5,z,bx)
        put(x+1,4,z,'soul_lantern[hanging=true]')
    fill(-24,6,z,-19,6,z,bx)
for x in range(-25,-17):
    for d,h in [(4,5),(3,6),(2,6),(1,7)]:
        for sign,f in [(-1,'south'),(1,'north')]:
            m='dark_oak' if x in (-25,-18) else 'dark_prismarine' if d>=2 else 'warped'
            cap(x,h,2+sign*d,slab(m,True) if d==4 else slab(m) if d==3 else stair(m,f))
    cap(x,7,2,bx)
    cap(x,8,2,slab(copper))
for x in (-24,-19):
    for z in (1,2,3):cap(x,6,z,'ochre_froglight' if z==2 else dark)
put(-20,1,5,'ender_chest[facing=north]')
put(-23,1,5,'barrel[facing=up]')
put(-20,1,0,'crafting_table')
fill(-16,0,4,-10,0,6,teak)
for z in (4,6):
    for x in (-16,-13):
        if x!=-16:pier(x,z,0)
        post(x,1,z)
    rail(-15,1,z,-14,z)
for z in (4,5,6):put(-15,0,z,'jungle_planks')
# 花园总路与分岔
for x in range(-10,9):
    for z in (5,6):
        put(x,0,z,'cut_sandstone' if (x+z)%4 else 'smooth_sandstone')
for z in range(4,10):
    for x in (-3,-2):put(x,0,z,'smooth_sandstone' if (x+z)%3 else 'packed_mud')
for x,z in [(-9,4),(-8,4),(-7,7),(-5,7),(-4,4),(1,4),(3,6),(5,7),(6,4),(8,7)]:
    if g(x,z)==0 and z not in (5,6):put(x,1,z,pink if x%2 else 'azalea')
for x,z in [(-9,7),(-5,4),(0,7),(7,4)]:post(x,1,z)
# 四块从栈道可直接进出的灌溉田，共 80 株。水源封在相邻的含水半砖内。
room('farm','四季果蔬园与收获台',[-9,2,11],[8,4,21])
fill(-10,1,10,9,1,22,'oak_planks')
edge(-10,1,10,9,22,bx)
for x in (-10,-5,0,5,9):
    for z in (10,16,22):
        pier(x,z,0)
for x in (-3,-2,-1,0):put(x,1,9,stair('jungle','south'))
for x in (-10,9):rail(x,2,10,x,22)
rail(-10,2,22,9,22)
rail(-10,2,10,-4,10)
rail(1,2,10,9,10)
for x in (-10,9):
    for z in (10,16,22):post(x,2,z)
for x in (-4,1):post(x,2,10)
for x in (-2,2):post(x,2,22)
for x,z,k in [(-8,11,'wheat[age=7]'),(2,11,'carrots[age=7]'),(-8,17,'potatoes[age=7]'),(2,17,'beetroots[age=3]')]:
    fill(x,0,z,x+4,0,z+3,'dirt')
    fill(x,1,z,x+4,1,z+3,'farmland[moisture=7]')
    fill(x,2,z,x+4,2,z+3,k)
    fill(x,1,z+4,x+4,1,z+4,'jungle_slab[type=top,waterlogged=true]')
    for i in [x,x+4]:put(i,1,z+4,'sea_lantern')
for z in (13,19):
    for x in (-9,7):
        put(x,2,z,'composter[level=3]')
        put(x,2,z+1,'barrel[facing=up]')
for x in (-3,1):
    for z in (11,16,21):
        fill(x,2,z,x,5,z,beam)
        put(x,2,z,pole)
        lamp(x+1 if x<0 else x-1,4,z)
for z in (11,16,21):fill(-3,5,z,1,5,z,bx)
for x in (-3,1):
    fill(x,6,10,x,6,22,bz)
    for z in [10,12,14,16,18,20,22]:
        put(x,7,z,pink if z%4 else fern)
for z in range(10,23,2):fill(-2,6,z,0,6,z,slab('spruce',True))
for z in (11,16,21):put(-1,1,z,amber)
# 庭园东侧延长的芦苇池，不覆盖原生甘蔗
for z in range(12,21):
    put(10,1,z,'sand')
    put(10,0,z,'sandstone')
    put(11,1,z,'jungle_slab[type=top,waterlogged=true]')
    fill(10,2,z,10,3+(z%2),z,'sugar_cane')
for z in [12,16,20]:
    pier(11,z,0)
# 暗处补地灯
for x,y,z in [(12,2,-8),(6,2,-9),(-20,0,-7),(-17,0,3),(-24,0,2),(21,2,-17),
              (22,8,-20),(19,8,-18),(22,14,-8),(27,14,-7),(13,8,-16)]:
    lit(x,y,z)

def write():
    left=grid.copy()
    blocks=[]
    for x,y,z in sorted(grid,key=lambda p:(p[1],p[2],p[0])):
        if (x,y,z) not in left:continue
        pair=left[x,y,z]
        X,Y,Z=x,y,z
        while left.get((X+1,y,z))==pair:X+=1
        while all(left.get((i,y,Z+1))==pair for i in range(x,X+1)):Z+=1
        while all(left.get((i,Y+1,k))==pair for i in range(x,X+1) for k in range(z,Z+1)):Y+=1
        for i in range(x,X+1):
            for j in range(y,Y+1):
                for k in range(z,Z+1):left.pop((i,j,k))
        b=dict(pos=[x,y,z],state=pair[0])
        if (x,y,z)!=(X,Y,Z):b['to']=[X,Y,Z]
        if pair[1]!='block':b['tag']=pair[1]
        blocks.append(b)
    head=dict(name='azurea',description='汐光庄园 · 海上工坊、信标灯塔、附魔书房、空中泳池、西岸门亭和岛南农园',mc_version='26.2',ground_y=0,rooms=rooms)
    spec=json.dumps(head,ensure_ascii=False,indent=2)[:-2]+',\n  "blocks": [\n    '
    spec+=',\n    '.join(json.dumps(v) for v in blocks)+'\n  ]\n}\n'
    (ROOT/'specs/azurea.json').write_text(spec,encoding='utf-8')
if __name__=='__main__':write()
