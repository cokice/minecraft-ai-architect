"""潮汐小筑 · demo 暖海沙洲。以玩家脚下的草方块为 (0, 0, 0)。"""
import json
from pathlib import Path
from terrain import Site
ROOT=Path(__file__).resolve().parents[1]
site=Site.load(ROOT/'out/lagoon_scan/site.npz')
origin=(-520,63,329)
grid={}
rooms=[]
def put(x,y,z,block,tag='block'):
    grid[x,y,z]=block,tag
def fill(x,y,z,X,Y,Z,b,tag='block'):
    assert x<=X and y<=Y and z<=Z
    for i in range(x,X+1):
        for j in range(y,Y+1):
            for k in range(z,Z+1):
                put(i,j,k,b,tag)
def room(name,use,lo,hi):
    rooms.append(dict(id=name,purpose=use,**{'from':lo,'to':hi}))
def ground(x,z):
    return site.ground_y(x+origin[0],z+origin[2])-origin[1]
def pile(x,z,end,b='jungle_log'):
    h=ground(x,z)
    if h<end: fill(x,h+1,z,x,end,z,b,'footing')
def stair(m,f,flip=False):
    return f"{m}_stairs[facing={f},half={'top' if flip else 'bottom'}]"
def screen(m,f):
    return m+'_trapdoor[open=true,facing='+f+']'
def slab(m,up=False):
    return m+'_slab[type='+('top' if up else 'bottom')+']'
def lamp(x,y,z,link=0):
    put(x,y,z,'lantern[hanging=true]')
    for i in range(link): put(x,y+1+i,z,'iron_chain')
def door(x,y,z,f,h='left',m='bamboo'):
    put(x,y,z,m+'_door[facing='+f+',hinge='+h+']')
    grid.pop((x,y+1,z),None)
beam='stripped_spruce_log'
bx,bz=beam+'[axis=x]',beam+'[axis=z]'
pole='stripped_jungle_log'
glass='glass_pane'
chalk='smooth_sandstone'
milk='white_concrete'
copper='waxed_oxidized_cut_copper'
surf='waxed_weathered_cut_copper'
fern='jungle_leaves[persistent=true]'
pink='flowering_azalea_leaves[persistent=true]'
room('great_room','挑空起居室与楼梯',[-5,3,-19],[3,6,-11])
room('galley','西翼海景厨房',[-12,3,-17],[-7,6,-11])
room('lanai','南侧门廊',[-6,3,-9],[4,6,-7])
room('loft','双人卧室与阅读角',[-4,8,-19],[2,10,-11])
room('balcony','卧室外露台',[-3,8,-9],[1,10,-7])
room('sunset','西侧观海廊',[-16,3,-17],[-14,5,-11])
room('jetty','海钓平台',[-24,1,-17],[-20,3,-12])

# 抬高两格的框架，分主屋、西厨、门廊、观海廊四段铺设。
for a,b,c,d in [(-6,-20,4,-7),(-13,-18,-7,-10),(-16,-18,-14,-10),(-9,-9,-7,-7)]:
    fill(a,2,b,c,2,d,'jungle_planks')
    for x in [a,c]: fill(x,2,b,x,2,d,bz)
    for z in [b,d]: fill(a,2,z,c,2,z,bx)
for x,zs in [(-16,[-18,-16,-12,-10]),(-13,[-18,-14,-10]),(-9,[-18,-10,-7]),
             (-6,[-20,-17,-14,-10,-7]),(-3,[-20,-10,-7]),(1,[-20,-10,-7]),(4,[-20,-15,-10,-7])]:
    for z in zs:
        pile(x,z,2)
for z in [-20,-10,-7]: fill(-6,1,z,4,1,z,bx)
for x in [-6,4]: fill(x,1,-20,x,1,-7,bz)
for z in [-18,-10]: fill(-16,1,z,-7,1,z,bx)
for x in [-16,-13]: fill(x,1,-18,x,1,-10,bz)
for x in (-6,4):
    for z in (-20,-15,-10,-7):fill(x,2,z,x,6,z,beam)
    fill(x,6,-20,x,6,-7,bz)
for z in [-10,-20]:
    fill(-6,3,z,4,6,z,chalk)
    fill(-6,6,z,4,6,z,bx)
    for x in [-6,-3,1,4]:fill(x,2,z,x,6,z,beam)
    for a,b in [(-5,-4),(2,3),(-2,0)]:
        fill(a,4,z,b,5,z,glass)
        fill(a,3,z,b,3,z,'stripped_oak_log[axis=x]')
for x in (-2,0):
    fill(x,3,-10,x,5,-10,'warped_planks')
    put(x,5,-10,'ochre_froglight')
    put(x,5,-9,screen('bamboo','south'))
    put(x,3,-9,'potted_bamboo')
door(-1,3,-10,'north')
put(-1,5,-10,'glass')
for z in (-19,-14):
    fill(4,3,z,4,5,z+3,chalk)
    fill(4,4,z,4,5,z+3,glass)
    for k in [z,z+3]:fill(5,4,k,5,5,k,screen('warped','east'))
    fill(5,3,z,5,3,z+3,slab('jungle',True))
    fill(5,6,z,5,6,z+3,stair('spruce','west',True))
    for k in (z+1,z+2):put(5,4,k,'potted_red_tulip' if k==z+1 else 'potted_fern')
fill(-6,3,-19,-6,5,-11,chalk)
fill(-6,6,-19,-6,6,-11,bz)
for z in [-18,-16,-12,-10]:fill(-6,3,z,-6,6,z,beam)
for z in [-17,-11]:fill(-6,3,z,-6,5,z,'bookshelf')
fill(-6,3,-15,-6,5,-13,'air')
for z,f in [(-15,'north'),(-13,'south')]:put(-6,5,z,stair('spruce',f,True))
# 门廊和伸出的二楼小阳台
fill(-9,3,-7,-4,3,-7,'jungle_fence')
fill(2,3,-7,4,3,-7,'jungle_fence')
fill(-9,3,-9,-9,3,-7,'jungle_fence')
for x in (-9,-6,-3,1,4):
    end=6 if x!=-9 else 3
    fill(x,2,-7,x,end,-7,beam)
    if x!=-9:
        put(x,3,-7,'stripped_mangrove_log')
        put(x,6,-6,bz)
    else: put(x,4,-7,'lantern')
for x in (-6,-3,1,4):lamp(x,5,-6)
fill(-6,6,-7,4,6,-7,bx)
fill(-3,7,-9,1,7,-7,'jungle_planks')
fill(-3,7,-7,1,7,-7,bx)
for x in (-3,1):
    fill(x,8,-9,x,8,-7,'jungle_fence')
    fill(x,8,-7,x,10,-7,beam)
    put(x,11,-7,stair('spruce','west' if x>0 else 'east',True))
    put(x,9,-6,screen('warped','south'))
fill(-2,8,-7,0,8,-7,'jungle_fence')
for x in [-2,-1,0]:
    put(x,7,-6,slab('jungle',True))
    put(x,8,-6,'moss_block')
    put(x,9,-6,['red_tulip','oxeye_daisy','orange_tulip'][x+2])
    put(x,8,-5,screen('spruce','south'))
    put(x,2,-6,stair('jungle','north'))
    put(x,1,-6,'spruce_planks')
    put(x,1,-5,stair('jungle','north'))
for x in (-3,1):
    for z,h in [(-6,2),(-5,1)]:
        pile(x,z,h)
        put(x,h+1,z,'jungle_fence')
    put(x,2,-5,'stripped_mangrove_log')
    put(x,3,-5,'lantern')
for x in (-5,3):
    put(x,3,-9,stair('bamboo','north'))
    put(x,3,-8,'scaffolding[distance=0]')
    put(x,4,-8,'potted_blue_orchid')
# 西翼和向落日的玻璃门
for z in [-18,-10]:
    fill(-13,3,z,-7,5,z,chalk)
    fill(-13,6,z,-6,6,z,bx)
    fill(-12,4,z,-8,5,z,glass)
    for x in [-13,-10,-7]:fill(x,2,z,x,6,z,beam)
    for x in [-12,-11,-9,-8]:put(x,3,z,'stripped_oak_log[axis=x]')
    for x in [-12,-8]:put(x,5,z+(-1 if z==-18 else 1),screen('warped','north' if z==-18 else 'south'))
fill(-13,3,-17,-13,5,-11,chalk)
fill(-13,6,-17,-13,6,-11,bz)
for z in (-17,-12):fill(-13,4,z,-13,5,z+1,glass)
for z in (-15,-13):fill(-13,3,z,-13,5,z,pole)
door(-13,3,-14,'east',m='jungle')
put(-13,5,-14,'ochre_froglight')
for z in (-18,-10):
    fill(-16,3,z,-14,3,z,'jungle_fence')
    fill(-16,3,z,-16,5,z,beam)
    lamp(-15,5,z)
for z in (-18,-12):
    fill(-16,3,z,-16,3,z+2,'jungle_fence')
for z in (-16,-12):
    put(-16,3,z,'stripped_jungle_log')
    put(-16,4,z,'lantern')
put(-15,3,-17,stair('bamboo','north'))
put(-15,3,-11,stair('bamboo','south'))

# 楼板留出双宽楼梯，东西两侧为矮柜和开架书橱。
fill(-5,7,-19,3,7,-10,'birch_planks')
fill(-5,7,-10,3,7,-10,bx)
fill(1,7,-16,2,7,-13,'air')
for i in range(5):
    z=-12-i
    fill(1,3+i,z,2,3+i,z,stair('spruce','north'))
    if i:fill(1,2+i,z,2,2+i,z,stair('jungle','south',True))
fill(0,8,-16,0,8,-13,'jungle_fence')
fill(1,8,-12,2,8,-12,'jungle_fence')
# 软装、收纳
for x in range(-4,1):
    for z in range(-17,-12):
        put(x,3,z,('cyan_carpet' if (x in (-4,0) or z in (-17,-13)) else 'white_carpet'))
put(-2,3,-15,'orange_carpet')
for x in (-4,-3,-2):
    put(x,3,-18,stair('warped','north'))
    put(x,3,-16,slab('bamboo_mosaic'))
for x in (-5,-1):
    put(x,3,-18,'bookshelf')
    put(x,4,-18,'potted_azalea_bush' if x==-5 else 'lantern')
for z,k in zip([-19,-18,-17,-16,-15],['barrel','chest','crafting_table','smithing_table','barrel']):
    put(3,3,z,k+('[facing=west]' if k in ['barrel','chest'] else ''))
fill(-5,3,-11,-4,3,-11,'bookshelf')
put(-5,4,-11,'potted_cactus')
put(-4,4,-11,'lantern')
put(3,3,-11,'jukebox')
put(3,4,-11,'potted_orange_tulip')
fill(-3,6,-19,-3,6,-11,bz)
fill(0,6,-19,0,6,-11,bz)
for x,z in [(-3,-16),(0,-18),(0,-12)]:lamp(x,5,z)
# 厨房台面和临窗双人桌
for x,b in enumerate(['barrel[facing=south]','smoker[facing=south]','furnace[facing=south]',
                     'water_cauldron[level=3]','crafting_table','barrel[facing=south]'],-12):
    put(x,3,-17,b)
for x in [-12,-7]:
    put(x,4,-17,'potted_fern' if x==-12 else 'sea_pickle[pickles=3,waterlogged=false]')
    put(x,5,-17,'barrel[facing=south]')
fill(-11,5,-17,-10,5,-17,stair('polished_andesite','north',True))
fill(-11,3,-12,-10,3,-12,slab('jungle',True))
put(-12,3,-12,stair('warped','west'))
put(-9,3,-12,stair('warped','east'))
put(-10,4,-12,'candle[candles=3,lit=true]')
fill(-13,7,-17,-7,7,-11,'bamboo_mosaic')
fill(-13,6,-14,-7,6,-14,bx)
for x in (-12,-8):lamp(x,5,-14)
# 阁楼山墙
for z in [-20,-10]:
    for dx,h in enumerate([12,12,11,10,9]):
        for x in set((-1-dx,-1+dx)):
            fill(x,8,z,x,h,z,milk if dx not in (2,5) else pole)
    for x in (-2,-1,0):fill(x,8,z,x,11,z,glass)
    for x in (-4,2):
        fill(x,8,z,x,9,z,'warped_planks')
        put(x,10,z,'ochre_froglight')
    fill(-3,11,z,1,11,z,bx)
    put(-1,12,z,'ochre_froglight')
    put(-1,12,z+(-1 if z==-20 else 1),screen('bamboo','north' if z==-20 else 'south'))
door(-1,8,-10,'north',m='jungle')
for x in (-5,3):fill(x,8,-19,x,9,-11,bz)
for x in (-3,-2):
    put(x,8,-18,'white_bed[facing=north]')
    put(x,8,-17,'light_blue_carpet')
for x in (-4,-1):
    put(x,8,-19,'barrel[facing=up]')
    put(x,9,-19,'lantern' if x==-4 else 'potted_oxeye_daisy')
for z in (-15,-14,-13):put(-4,8,z,'bookshelf')
put(-4,9,-14,'potted_bamboo')
put(-4,9,-15,'lantern')
put(-4,8,-11,'chest[facing=east]')
for z in range(-16,-11):
    put(-2,8,z,'cyan_carpet')
    put(-1,8,z,'white_carpet')
fill(-1,12,-19,-1,12,-11,bz)
for z in (-16,-12):lamp(-1,10,z,1)

# 主坡。山墙向前错出两层，主脊止于阳台上方，檐下留一道浅木色的收边。
def cap(x,y,z,b):
    put(x,y,z,b,'roof')
deep='dark_prismarine'
mid='warped'
tile='prismarine_brick'
wood='spruce'
trim='dark_oak'
for sign,f,out in [(-1,'east','west'),(1,'west','east')]:
    for d,h,n,s in [(8,5,-21,-6),(7,6,-21,-6),(6,6,-21,-6),(5,7,-21,-6),
                    (4,9,-21,-6),(3,10,-22,-6),(2,11,-22,-5),(1,12,-22,-5)]:
        x=-1+sign*d
        for z in range(n,s+1):
            if sign<0 and -20<=z<=-8 and d>=5:continue
            if sign<0 and d>=6 and z==-7:continue
            end=z in (n,s)
            surface={8:trim,7:deep,6:deep,5:mid,4:mid,3:copper,2:copper,1:tile}[d]
            if d in (4,5,6) and z in (-18+d%2,-10-d%3,-14):surface=deep
            if d==3 and z in (-20,-19,-12,-9):surface=mid
            if d==2 and z in (-11,-14,-18):surface=tile
            m=trim if end else surface
            state=slab(m,True) if d==8 else slab(m) if d==7 else stair(m,f)
            cap(x,h,z,state)
            if d==4:
                cap(x,8,z,wood+'_planks' if end else mid+'_planks')
            if d<=5 and (d!=3 or end) and (x,h-1,z) not in grid:
                cap(x,h-1,z,stair(wood if end else 'spruce',out,True))
            if d in (2,3,4,5) and end:
                cap(x,h-1,z,stair('oak',out,True) if d!=4 else 'spruce_planks')
# 低屋脊与半挑端头，去掉高耸的直杆
for z in range(-22,-4):
    cap(-1,13,z,slab(deep))
    if z not in (-20,-10):cap(-1,12,z,bz)
for z,f in [(-22,'north'),(-5,'south')]:
    cap(-1,13,z,stair(trim,f))
    cap(-1,12,z,'dark_oak_log[axis=z]')
    cap(-1,11,z,'lantern[hanging=true]')
for z in (-21,-6):
    for x in (-2,0):
        cap(x,11,z,stair('oak','east' if x<0 else 'west',True))
    cap(-1,11,z,'warped_planks')
for x in [-3,1]:
    cap(x,10,-8,bz)
    lamp(x,9,-8)
    cap(x,6,-6,bz)
for x in (-6,4):
    cap(x,6,-6,'dark_oak_log[axis=z]')
# 主檐转入门廊两肩。脊线从上层花箱下方断开。
for x in [*range(-9,-3),2,3,4,5]:
    for z,h,b in [(-9,7,stair(mid,'north')),(-8,7,slab(deep)),(-7,6,slab(deep,True)),(-6,6,slab(trim))]:
        if (x,h,z) not in grid:cap(x,h,z,b)
# 西侧小四坡。用斜脊收住朝海的山墙，逐排缩进到主坡。
# (距侧脊，标高，西侧转角，最东一块，材质)
for d,h,turn,end,mat in [(6,6,-18,-7,trim),(5,6,-17,-6,deep),(4,7,-16,-6,mid),
                        (3,8,-15,-5,mid),(2,9,-15,-5,copper),(1,10,-15,-4,copper)]:
    for sign,f,shape in [(-1,'south','outer_left'),(1,'north','outer_right')]:
        z=-14+sign*d
        for x in range(turn,end+1):
            b=stair(mat,f)
            if x==turn:b=stair(deep if d>=3 and d!=6 else trim,f)[:-1]+',shape='+shape+']'
            if x==turn and d<3:b=stair(wood,f)
            if d==5:b=slab(deep,True)
            if d==6:b=slab(trim) if x==turn else stair(trim,f)
            if x in (-12,-9,-6) and d==3:b=stair(copper,f)
            if x==-10 and d==2:b=stair(mid,f)
            cap(x,h,z,b)
            if (x,h-1,z) not in grid and d in (2,3,4):cap(x,h-1,z,stair(wood,'south' if sign>0 else 'north',True))
    if d<3:continue
    for z in range(-14-d+1,-14+d):
        cap(turn,h,z,slab(deep,True) if d==5 else stair(mat,'east'))
        if (turn,h-1,z) not in grid and d in (3,4):cap(turn,h-1,z,stair(wood,'west',True))
for x in range(-15,-3):
    cap(x,10,-14,bx)
    cap(x,11,-14,slab(deep))
for z in (-15,-14,-13):
    cap(-15,9,z,'warped_planks' if z!=-14 else 'ochre_froglight')
    if z==-14:cap(-16,9,z,screen('bamboo','west'))
for z in (-20,-19,-9,-8):cap(-6,7,z,stair(mid,'east'))
for z in [-18,-10]:
    cap(-16,6,z,bx)
    cap(-15,6,z,bx)
# 西面屋檐下的横梁，鱼骨窗格与吊灯。
for z in range(-17,-10):
    cap(-16,6,z,bz)
for z in (-17,-11):
    cap(-16,5,z,stair('spruce','north' if z==-17 else 'south',True))
for z in (-16,-12):lamp(-16,5,z)
for z in range(-16,-11):
    for y in range(7,10-abs(z+14)):
        cap(-13,y,z,'stripped_oak_log' if z!=-14 else 'ochre_froglight')
# 东面楼梯上方的老虎窗。窗台下缘与主坡齐平。
for z in range(-17,-12):
    for x in (2,3):
        for y in (9,10):
            if abs(z+15)==2:
                if x==3 or y>=10:cap(x,y,z,pole)
            elif x==3:cap(x,y,z,glass)
            else:grid.pop((x,y,z),None)
    if abs(z+15)<2:
        cap(3,8,z,bz)
        cap(3,11,z,beam if z!=-15 else 'ochre_froglight')
for x in range(1,5):
    for sign,f in [(-1,'south'),(1,'north')]:
        for d,h in [(3,9),(2,10),(1,11)]:
            if x==1 and d>=2:continue
            if x==2 and d==3:continue
            cap(x,h,-15+d*sign,stair('spruce' if x==4 else copper,f))
    cap(x,12,-15,'dark_prismarine' if x==4 else slab('dark_prismarine'))
    cap(x,11,-15,'dark_prismarine' if x!=3 else 'ochre_froglight')
for z in (-17,-13):
    cap(4,9,z,screen('warped','east'))
for z in (-16,-15,-14):
    cap(4,8,z,slab('spruce',True))
    cap(4,9,z,pink if z==-15 else fern)

# 西厨的短烟囱，檐角用小木托和吊灯收口。
for y in range(8,13):
    cap(-10,y,-16,'bricks' if y in (8,11) else 'mud_bricks')
cap(-10,13,-16,'brick_wall')
cap(-10,14,-16,slab('polished_blackstone'))
for z in (-19,-9):
    cap(-17,6,z,'spruce_planks')
    lamp(-17,5,z)
for z in (-18,-10):
    cap(-17,5,z,stair('spruce','east',True))
# 屋脊末端的小风向旗
cap(-1,13,-14,deep)
for y in (14,15,16,17):
    cap(-1,y,-14,'dark_oak_fence')
for x,y,col in [(-2,17,'orange'),(-2,16,'white'),(-3,17,'orange'),(-3,16,'white'),(-4,16,'orange'),(-4,15,'white')]:
    cap(x,y,-14,col+'_wool')


# 下水栈桥。踏步与海面之间保留一格高差。
fill(-24,0,-18,-20,0,-11,'jungle_planks')
fill(-20,0,-15,-17,0,-13,'jungle_planks')
for z in (-18,-11):fill(-24,0,z,-20,0,z,bx)
for x in [-24,-20]:
    for z in [-18,-11]:
        pile(x,z,1)
        put(x,2,z,'lantern' if (x+z)%3 else slab('spruce'))
for z in (-16,-12):
    pile(-19,z,1)
    put(-19,2,z,slab('spruce'))
    pile(-17,z,1)
    put(-17,2,z,'jungle_fence')
for z in [-15,-14,-13]:
    put(-18,1,z,stair('jungle','east'))
    put(-17,1,z,'jungle_planks')
    put(-17,2,z,stair('jungle','east'))
put(-23,1,-11,'barrel[facing=up]')
put(-22,1,-11,'barrel[facing=up]')
put(-23,2,-11,'potted_cactus')
for z in [-13,-12]:
    put(-25,0,z,'ladder[facing=west]')
    put(-25,-1,z,'ladder[facing=west,waterlogged=true]')
    pile(-24,z,0)
# 珊瑚色与米白色条纹阳伞，伞下两把躺椅
fill(-22,1,-16,-22,4,-16,'bamboo_fence')
for x in range(-2,3):
    for z in range(-2,3):
        if abs(x)+abs(z)==4:continue
        h=5 if max(abs(x),abs(z))<=1 else 4
        color='orange' if (abs(x)>abs(z)) or (x==z==0) else 'white'
        put(-22+x,h,-16+z,color+'_wool')
put(-22,6,-16,slab('jungle'))
for x in [-23,-21]:
    put(x,1,-17,stair('birch','north'))
    put(x,1,-16,slab('birch'))
    put(x,1,-15,slab('birch'))
# 入口：保留玩家脚步附近草坡，沙色踏石向外渐疏。
for z,xs in [(-4,[-2,-1,0]),(-3,[-2,-1,0]),(-2,[-1,0,1]),(-1,[-1,0]),(0,[-1]),(1,[-2,-1]),(2,[-3,-2]),(3,[-3])]:
    for x in xs:
        if ground(x,z)==0:
            put(x,0,z,['smooth_sandstone','sandstone','packed_mud','cut_sandstone','smooth_sandstone'][(x+z*3)%5])
for x,z in [(-5,-5),(-6,-5),(-5,-4),(-5,-3),(-4,-3),(2,-4),(3,-5),(4,-5),(-8,-5),(-10,-4),(-11,-4),(-10,-5),(-11,-6),(-9,-6),
            (-11,-8),(-12,-9),(-13,-9),(-7,-22),(-6,-22),(3,-22),(4,-21)]:
    y=ground(x,z)+1
    put(x,y,z,pink if (x+z)%3==0 else fern)
    if (x*7+z)%4==0:put(x,y+1,z,pink)
for x,z,b in [(-4,-4,'red_tulip'),(-3,-3,'orange_tulip'),(2,-3,'oxeye_daisy'),(3,-4,'torchflower'),
              (-6,-3,'fern'),(-4,-2,'wildflowers[flower_amount=4]'),(-7,-4,'poppy'),(-8,-3,'torchflower'),
              (-10,-2,'fern'),(-9,-4,'orange_tulip'),(-9,-5,'oxeye_daisy'),(-12,-5,'firefly_bush'),
              (-8,-1,'firefly_bush'),(5,-6,'fern'),(6,-5,'poppy'),(-5,-23,'dandelion'),
              (-5,-22,'orange_tulip'),(-4,-22,'fern'),(3,-23,'firefly_bush')]:
    y=ground(x,z)
    if site.block(x-520,y+63,z+329).short=='grass_block':put(x,y+1,z,b)
for x,z in [(-8,-4),(-12,-8),(4,-4),(-5,-2),(5,-5),(-7,-3),(-11,-5),(-12,-6),(-6,-23)]:
    put(x,ground(x,z)+1,z,slab('mossy_cobblestone' if x%2 else 'andesite'))
for x,z,b in [(4,0,fern),(4,1,pink),(5,0,pink),(5,1,fern),(3,0,'fern'),(3,1,'red_tulip'),
              (2,1,'wildflowers[flower_amount=4]'),(4,-1,'oxeye_daisy'),(5,-1,slab('andesite')),
              (6,1,'firefly_bush'),(3,2,'orange_tulip'),(4,2,slab('mossy_cobblestone')),
              (-6,1,pink),(-7,1,fern),(-5,1,'oxeye_daisy'),(-5,2,'orange_tulip'),
              (-4,2,'wildflowers[flower_amount=3]'),(-7,2,'fern'),(-7,0,slab('andesite')),
              (-8,1,'firefly_bush'),(-5,0,'poppy')]:
    put(x,ground(x,z)+1,z,b)
# 弯曲椰干，果实生在丛林木上。八束叶片的弧度与长度各不相同。
def palm(trunk,spin):
    for x,z,a,b in trunk:fill(x,a,z,x,b,z,'jungle_wood')
    x,z,h0,h=trunk[-1]
    for i,(dx,dz,face) in enumerate([(1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')]):
        if i!=spin:put(x+dx,h-1,z+dz,'cocoa[age=2,facing='+face+']')
    def leaf(i,y,j,shade=False):
        for _ in range(spin):i,j=-j,i
        if (x+i,h+y,z+j) not in grid:
            put(x+i,h+y,z+j,'acacia_leaves[persistent=true]' if shade else fern)
    leaf(0,1,0)
    leaf(0,2,0)
    for k in range(4):
        for a,b,c in [(1,0,0),(1,1,0),(2,1,0),(2,2,0),(3,1,0),(3,1,1),(4,0,0),(4,1,0),
                      (1,0,1),(2,1,1),(2,0,2),(3,0,2),(3,0,3),(3,-1,3)]:
            leaf(a,b,c,b<=0)
        if k%2:leaf(4,-1,0,True)
        else:leaf(5,0,0,True);leaf(5,-1,0,True)
        if k==2:leaf(1,2,0);leaf(1,3,0)
        spin=(spin+1)%4
palm([(6,-4,ground(6,-4)+1,3),(7,-4,3,5),(8,-4,5,7),(9,-4,7,10)],2)
palm([(-10,-3,ground(-10,-3)+1,2),(-11,-3,2,4),(-12,-3,4,5),(-13,-3,5,8)],0)
palm([(-3,-23,ground(-3,-23)+1,2),(-4,-23,2,4),(-4,-24,4,6),(-4,-25,6,9)],3)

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
    head=dict(name='lagoon',description='潮汐小筑 · 海绿色折坡顶、海景阁楼、西厨、三株椰树与落日钓台',mc_version='26.2',ground_y=0,rooms=rooms)
    spec=json.dumps(head,ensure_ascii=False,indent=2)[:-2]+',\n  "blocks": [\n    '
    spec+=',\n    '.join(json.dumps(v) for v in blocks)+'\n  ]\n}\n'
    (ROOT/'specs/lagoon.json').write_text(spec,encoding='utf-8')
if __name__=='__main__':write()
