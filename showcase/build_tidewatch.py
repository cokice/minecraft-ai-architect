"""Generate the original Tidewatch manor. Coordinates are east, up, south."""
from pathlib import Path
from math import sqrt, sin, cos
import json
import random

ROOT = Path(__file__).resolve().parents[1]
rng = random.Random(17316)
pick = rng.choice
vox = {}
rooms = []
tag = "shell"
N, E, S, W = "north", "east", "south", "west"
deltas = {N:(0,-1), S:(0,1), E:(1,0), W:(-1,0)}
log = "dark_oak_log"
beam = "stripped_spruce_log"
cream = "calcite"
floor = "spruce_planks"
dark = "dark_oak_planks"
stone = "tuff_bricks"
trim = "deepslate_tiles"
tile = "deepslate_tile"
teal = "waxed_oxidized_cut_copper"
jade = "waxed_weathered_cut_copper"
gold = "gold_block"
lamp = "ochre_froglight"
sky = "sea_lantern"
window = "light_gray_stained_glass_pane"
leaf = "oak_leaves[persistent=true]"
bloom = "flowering_azalea_leaves[persistent=true]"
pink = "cherry_leaves[persistent=true]"
ch = "iron_chain"
lan = "lantern"
hl = "lantern[hanging=true]"
rail = "dark_oak_fence"
gr = "grass_block"
path = ["andesite"]*4 + ["stone_bricks"]*5+["tuff","cobblestone","gravel","mossy_stone_bricks"]
masonry = [stone]*7+["polished_tuff","tuff","mossy_stone_bricks","stone_bricks"]
flowers = ["cornflower","allium","pink_tulip","oxeye_daisy","azure_bluet","fern","white_tulip","lily_of_the_valley"]

def seq(a,b):
    return range(a,b+1)

def put(x,y,z,s):
    if s is None:
        vox.pop((x,y,z),None)
    else:
        vox[x,y,z] = (s,tag)

def get(x,y,z):
    return vox.get((x,y,z),(None,None))[0]

def fill(x,y,z,X,Y,Z,s):
    for u in seq(x,X):
        for v in seq(y,Y):
            for w in seq(z,Z):
                put(u,v,w,pick(s) if isinstance(s,list) else s)

def col(x,y,z,Y,s):
    fill(x,y,z,x,Y,z,s)

def room(i,p,x,y,z,X,Y,Z):
    rooms.append({"id":i,"purpose":p,"from":[x,y,z],"to":[X,Y,Z]})

def face(s,d):
    return f"{s}[facing={d}]"

def st(s,d,top=False):
    return f"{s}_stairs[facing={d},half={'top' if top else 'bottom'}]"

def slab(s,top=False):
    return s+"_slab"+("[type=top]" if top else "")

def axis(s,a):
    return f"{s}[axis={a}]"

def xbeam(x,X,y,z,s=log):
    fill(x,y,z,X,y,z,axis(s,"x"))

def zbeam(x,y,z,Z,s=log):
    fill(x,y,z,x,y,Z,axis(s,"z"))

def hang(x,y,z,top,light=hl):
    col(x,y+1,z,top-1,ch)
    put(x,y,z,light)

def doors(x,y,z,d,wood="spruce",double=True):
    dx,dz=deltas[d]
    for k in range(1+int(double)):
        put(x-k*dz,y+1,z+k*dx,None)
        put(x-k*dz,y,z+k*dx,f"{wood}_door[facing={d},hinge={'right' if k else 'left'}]")

def rug(x,y,z,X,Z,a="cyan",b="white"):
    for i in seq(x,X):
        for j in seq(z,Z):
            r=min(i-x,X-i,j-z,Z-j)
            c=("light_gray" if i in (x,X) and j in (z,Z) else a) if r==0 else b
            if r>0 and (abs(2*i-x-X)+abs(2*j-z-Z))<=2:
                c="yellow"
            put(i,y,j,c+"_carpet")

def barrel(x,y,z,d):
    put(x,y,z,face("barrel",d))

def hedge(x,y,z):
    put(x,y,z,pick([leaf,leaf,leaf,bloom,"azalea_leaves[persistent=true]"]))

def pot(x,y,z):
    put(x,y,z,"potted_"+pick(["azalea_bush","blue_orchid","oxeye_daisy","fern","red_tulip","flowering_azalea_bush"]))

def gardenlight(x,y,z):
    put(x,y,z,"chiseled_tuff_bricks")
    put(x,y+1,z,lan)

# A walkable ring road, low garden wall and two gatehouses.
fill(0,0,0,46,0,46,gr)
for rect in [(2,8,44,9),(3,9,4,36),(42,9,44,43),(4,30,29,31),(27,31,29,44),
             (3,43,44,44),(19,27,24,46),(19,0,23,10),(7,5,10,8),(28,5,29,8)]:
    x,z,X,Z=rect
    fill(x,0,z,X,0,Z,path)
for i in seq(0,46):
    for x,z in [(i,0),(i,46),(0,i),(46,i)]:
        if z in (0,46) and 20<=x<=23:
            continue
        put(x,0,z,stone)
        if i%6==0 or i==46 or (z in (0,46) and i in (19,24)):
            col(x,1,z,2,"polished_tuff")
            put(x,3,z,lan)
        else:
            put(x,1,z,rail)
            if 1<i<45 and not (z in (0,46) and 17<=i<=26):
                hedge(max(1,min(45,x)),1,max(1,min(45,z)))
for z in (0,46):
    for x in [19,24]:
        col(x,2,z,4,log)
        put(x,5,z,"chiseled_tuff_bricks")
        put(x,6,z,slab(tile))
        put(x,4,z+(1 if z==0 else -1),axis(beam,"z"))
        put(x,3,z+(1 if z==0 else -1),hl)
    for x in seq(20,23):
        put(x,1,z,face("spruce_fence_gate",S))
    for x in (20,23):
        put(x,5,z,st(tile,E if x==20 else W))
    xbeam(20,23,4,z)
    fill(21,5,z,22,5,z,teal)
    for x in (21,22):
        put(x,6,z,slab(teal))

# Lower walls of the house, with a connecting porch and an open east hall.
def wing(x,z,X,Z):
    fill(x,0,z,X,0,Z,stone)
    fill(x,1,z,X,1,Z,floor)
    fill(x,7,z,X,7,Z,"oak_planks")
    fill(x,12,z,X,12,Z,floor)
    for a,b,c,d in [(x,z,X,z),(x,Z,X,Z),(x,z,x,Z),(X,z,X,Z)]:
        fill(a,1,b,c,2,d,masonry)
        fill(a,3,b,c,5,d,cream)
        fill(a,6,b,c,7,d,axis(log,"x" if b==d else "z"))
        fill(a,8,b,c,10,d,cream)
        fill(a,11,b,c,12,d,axis(log,"x" if b==d else "z"))
    for i in (x,X):
        for j in (z,Z):
            col(i,1,j,12,log)


wing(7,11,28,24)
wing(17,23,26,26)
wing(28,10,40,29)
for y in (2,8):
    fill(18,y,23,25,y+3,24,None)
    for x in [17,26]:
        fill(x,y,23,x,y+3,23,None)
    fill(28,y,14,28,y+3,17,None)
    if y==2:
        fill(28,y,21,28,y+3,23,None)
    for z in (11,14,18):
        col(16,y,z,y+4,log)
    zbeam(16,y+4,12,18)
    for x in (17,26):
        col(x,y,24,y+4,log)
    for z in (13,18,20,24):
        col(28,y,z,y+4,log)
    for z in (14,17):
        put(28,y+3,z,st("spruce",N if z==14 else S,True))
for x in (11,16,19,22,26):
    col(x,2,11,11,log)
for z in (14,18):
    col(7,2,z,11,log)
for x in (8,12,17,23):
    for y in (3,8):
        fill(x,y,11,x+2,y+2,11,window)
fill(20,8,11,21,10,11,window)
for y in (3,8):
    fill(7,y,15,7,y+2,17,window)
    fill(7,y,12,7,y+2,13,window)
    for x in [18,23]:
        fill(x,y,26,x+2,y+2,26,window)
    for x in [29,33,37]:
        fill(x,y,10,x+2,y+2,10,window)
    for z,Z in [(11,13),(16,18),(20,22),(26,28)]:
        fill(40,y,z,40,y+2,Z,window)
for z in (14,15,19,23,25):
    col(40,2,z,11,log)
for x in (32,36):
    col(x,2,10,11,log)
for x in (20,23):
    col(x,2,26,12,log)
    put(x,4,26,"chiseled_bookshelf[facing=south]")
    put(x,9,26,"chiseled_tuff_bricks")
for y in (2,8):
    doors(21,y,26,N,"dark_oak")
    fill(21,y+2,26,22,y+2,26,"yellow_stained_glass")
    xbeam(21,22,y+3,26,beam)
doors(21,2,11,S)
doors(40,2,15,W)
fill(18,1,10,23,1,10,st("tuff_brick",S))
fill(41,1,13,41,1,16,st("tuff_brick",W))
for x in (19,22):
    col(x,2,10,5,log)
    put(x,4,9,hl)
xbeam(19,22,5,9)
fill(18,6,9,23,6,9,st(tile,S))
fill(18,6,10,23,6,10,teal)
for z in (13,16):
    put(41,5,z,axis(beam,"x"))
    put(41,4,z,hl)

# South entrance loggia, open balcony over it.
fill(17,0,27,26,0,29,stone)
fill(17,1,27,26,1,29,floor)
fill(18,1,30,25,1,30,st("tuff_brick",N))
fill(17,7,27,26,7,29,floor)
for x in (17,26):
    zbeam(x,7,27,29)
    fill(x,8,27,x,8,29,rail)
    for z in (27,29):
        col(x,1,z,2,"polished_tuff")
        col(x,3,z,6,log)
        put(x,8,z,beam)
        put(x,9,z,lan)
    put(x,6,28,st("spruce",S,True))
    gardenlight(x,1,30)
xbeam(17,26,7,29)
fill(18,8,29,25,8,29,rail)
for x in [18,19,24,25]:
    put(x,6,29,st("dark_oak",W if x<20 else E,True))
    put(x,7,30,gr)
    put(x,8,30,pick(flowers))
    put(x,7,31,"spruce_trapdoor[open=true,facing=south]")
for x in (19,24):
    hang(x,4,28,7)
    put(x,8,28,st("spruce",W if x<20 else E))
for x in (20,23):
    put(x,8,29,log)
    put(x,9,29,lan)
for x in range(18,26):
    put(x,6,29,get(x,6,29) or slab("dark_oak",True))

# Tall east bay with tracery, broad sills, shutters and buttresses.
fill(29,7,21,39,7,28,None)
fill(29,12,21,39,12,28,None)
for x in (28,31,34,37,40):
    col(x,2,29,12,log)
for x in (29,30,32,33,35,36,38,39):
    mid=31<x<37
    col(x,3,29,5,"glass_pane")
    col(x,8,29,11 if mid else 10,"glass_pane")
    put(x,5,29,"orange_stained_glass_pane" if mid else window)
    put(x,11 if mid else 10,29,"yellow_stained_glass_pane")
    put(x,7,30,st("spruce",N,True))
    put(x,2,30,gr)
    put(x,3,30,pick(flowers+[bloom]))
    put(x,2,31,"spruce_trapdoor[facing=south,open=true]")
for x in (28,31,34,37,40):
    col(x,1,30,3,masonry)
    col(x,4,30,10,log)
    for y in (4,7,11):
        put(x,y,30,"chiseled_tuff_bricks" if y==4 else axis(beam,"z"))
    put(x,12,30,st("dark_oak",N,True))
    if x in (31,37):
        put(x,7,31,axis(log,"z"))
        hang(x,5,31,7)
        put(x,8,31,lan)
for x in (28,40):
    for z in (10,19,29):
        for y in (2,7,11):
            put(x+(-1 if x==28 else 1),y,z,axis(beam,"x"))
        if x==40:
            for a in (1,2,3):
                put(41,a,z,stone)
            col(41,4,z,10,log)
for z in (11,12,17,18,20,21,22,26,27,28):
    put(41,7,z,gr)
    put(41,8,z,pick(flowers+[bloom,leaf]))
    put(42,7,z,face("spruce_trapdoor",E)[:-1]+",open=true]")
for x in (18,25):
    for y in (2,8):
        put(x,y,27,"decorated_pot")
        put(x,y+1,27,bloom)
for z in [12,16,20,24,28]:
    xbeam(29,39,11,z,beam)
    for x in [29,39]:
        put(x,10,z,st("spruce",E if x>34 else W,True))
for x in (10,16,23,27):
    zbeam(x,11,12,18)
for x in (7,11,16,26,28,32,36,40):
    z=10 if x>=28 else 11
    for y in (3,7,10):
        put(x,y,z-1,axis(beam,"z"))
    put(x,6,z-1,hl)
    put(x,9,z-1,hl)

# Compound roof. Each cross section follows its own pitch. Keep the upper
# envelope at valleys and close the joint below each riser.
tag="roof"
roof={}
def pitch(u,v,axis_x,low,high,profiles,v0,v1):
    k=min(u-low,high-u)
    h=profiles[k]
    x,z=(v,u) if axis_x else (u,v)
    n=1 if u<(low+high)/2 else -1
    d=(S if n==1 else N) if axis_x else (E if n==1 else W)
    edge=min(v-v0,v1-v)
    crest=k==len(profiles)-1
    if edge==0 or k==0:
        material=tile
    elif k==1 or edge==1:
        material="polished_blackstone_brick" if k==1 else "dark_oak"
    elif k<=3:
        material=jade if (v+k)%4 else teal
    else:
        material=teal if (v+2*k)%9 else jade
    full={tile:trim,"polished_blackstone_brick":"polished_blackstone_bricks","dark_oak":dark}.get(material,material)
    if crest:
        material,full=tile,trim
    hprev=profiles[max(0,k-1)]
    if (x,z) in roof and roof[x,z][0]>h:
        return
    roof[x,z]=(h, hprev, material, full, d, crest,edge,k)

def make_roof(low,high,v0,v1,profiles,axis_x=False):
    for u in seq(low,high):
        for v in seq(v0,v1):
            pitch(u,v,axis_x,low,high,profiles,v0,v1)
make_roof(9,26,5,33,[11,12,12,13,14,15,16,17,18],True)
make_roof(15,28,18,28,[11,12,13,14,15,16,18])
make_roof(26,42,8,31,[11,12,12,13,14,15,17,19,21])

for (x,z),(h,prev,mat,full,d,crest,e,k) in roof.items():
    if k and h>prev:
        col(x,prev,z,h-1,dark if e==1 else full)
    if crest:
        put(x,h,z,trim)
        put(x,h+1,z,slab(tile))
        if e<2:
            put(x,h+1,z,trim)
        if e==0:
            put(x,h+2,z,slab(tile))
    else:
        put(x,h,z,st(mat,d))
        if k==0:
            put(x,h-1,z,st("dark_oak",d,True) if e%4==1 else slab("dark_oak",True))
    if e==0 and k and not crest:
        put(x,h-1,z,st(tile,d,True))
    if e==1 and k==1:
        put(x,h-1,z,axis(beam,"z" if d in [E,W] else "x"))

# Close end walls below each rafter. Face boards give the gables depth.
for z,sign in ((29,1),(10,-1)):
    for x in seq(28,40):
        dist=abs(34-x)
        h=roof[x,z][0]
        col(x,12,z,h-1,cream)
        if dist==0 or dist==3:
            col(x,12,z,h-1,log)
        if 0<dist<3:
            col(x,13,z,16 if dist==1 else 14,"glass_pane")
            put(x,17 if dist==1 else 15,z,"yellow_stained_glass")
        if dist>=4:
            put(x,12,z,log)
        put(x,12,z+sign,axis(log,"x"))
        if dist<4:
            put(x,16-dist,z+sign,axis(beam,"z"))
        if dist<=2:
            put(x,17-dist,z+sign,st("dark_oak",E if x<34 else W))
    col(34,12,z+sign,20,log)
    put(34,15,z+sign,lamp)
    put(34,16,z+sign,"waxed_chiseled_copper")
    for x in (31,37):
        col(x,12,z+sign,14,log)
        hang(x,10,z+sign,12)
    put(34,21,z+2*sign,"waxed_chiseled_copper")
    put(34,23,z+2*sign,"dark_oak_fence")
    put(34,24,z+2*sign,"waxed_lightning_rod")
    hang(34,18,z+2*sign,20)

for x in seq(17,26):
    h=roof[x,26][0]
    col(x,12,26,h-1,cream)
    if x in (20,23):
        col(x,12,26,h-1,log)
    elif x in (21,22):
        col(x,12,26,15,"glass_pane")
        put(x,16,26,"yellow_stained_glass")
    put(x,11,27,axis(log,"x"))
    if x in (20,23):
        col(x,11,27,15,log)
        put(x,13,27,"waxed_chiseled_copper")
        put(x,10,27,hl)
for x in (21,22):
    put(x,15,27,axis(log,"x"))
    put(x,16,27,st("spruce",E if x==21 else W))
    put(x,18,28,"waxed_chiseled_copper")
    hang(x,14,28,17)
for z in seq(11,24):
    h=roof[7,z][0]
    col(7,12,z,h-1,log if z in (14,17,18,21) else cream)
    if z in (15,16,19,20):
        col(7,13,z,14,window)
    put(6,12,z,axis(log,"z"))
# Solid lining over the closed wing and vaulted rafters of the hall.
for x in seq(8,39):
    for z in seq(11,28):
        if (x,z) not in roof:
            continue
        h=roof[x,z][0]
        if x<28 and (z>24 and not (17<=x<=26) or z>26):
            continue
        if h>13:
            if x>=29 and z>=21:
                put(x,h-2,z,axis(beam,"z") if z%4 else log)
            else:
                put(x,12,z,floor)
                if (x+z)%7==0 and h>=15:
                    put(x,12,z,lamp)


# Octagonal west tower. Its drum penetrates the roof, with a clock on the
# south and west faces and an observation room behind the dials.
def octagon(dx,dz,r):
    return max(abs(dx),abs(dz))<=r and abs(dx)+abs(dz)<=r+r//2

tag="shell"
for dx in range(-4,5):
    for dz in range(-4,5):
        if not octagon(dx,dz,4):
            continue
        x,z=10+dx,23+dz
        edge=max(abs(dx),abs(dz))==4 or abs(dx)+abs(dz)==6
        post=abs(dx)+abs(dz)==6
        col(x,1,z,21,None)
        put(x,0,z,stone)
        for y in (1,7,13,19):
            put(x,y,z,stone if edge else floor)
        if not edge:
            continue
        for y in seq(1,19):
            material=pick(masonry) if y<=6 else cream
            if y in (6,7,12,13,19):
                material=log if y%2 else dark
            if post:
                material=log if y>3 else "polished_tuff"
                if y in (7,13,19):
                    material="waxed_chiseled_copper"
            put(x,y,z,material)
        if not post:
            if dx==-4 or dz==4 or (dx==4 and dz>=0):
                col(x,9,z,11,window)
                put(x,11,z,"yellow_stained_glass_pane")
            if dz==-4 or dx==4:
                col(x,15,z,17,window)
for y in (2,8):
    fill(9,y,19,11,y+3,19,None)
    fill(14,y,21,14,y+3,23,None)
    for x in (9,11):
        put(x,y+3,19,st("spruce",W if x==9 else E,True))
    for z in (21,23):
        put(14,y+3,z,st("spruce",N if z==21 else S,True))
for x in (8,12):
    for y in (3,9,14):
        put(x,y,28,"polished_tuff" if y==3 else log)
        if y!=14:
            put(x,y+1,28,"dark_oak_fence")
            put(x,y+2,28,lan)
for i in range(-1,2):
    col(10+i,4,27,5,"yellow_stained_glass_pane")
    col(6,4,23+i,5,window)
    for x,z in ((10+i,28),(5,23+i)):
        put(x,8,z,gr)
        put(x,9,z,pick(flowers))
        put(x,7,z,st("spruce",N if z==28 else E,True))
for bottom in (7,13):
    for dx in range(-5,6):
        for dz in range(-5,6):
            x,z=10+dx,23+dz
            if not octagon(dx,dz,5) or octagon(dx,dz,4):
                continue
            if dz<0 and dx>0 or (dz<0 and dx>=-3) or (dx>0 and dz<2):
                continue
            put(x,bottom,z,slab("dark_oak",True))
            if abs(dx)+abs(dz)==7 and min(abs(dx),abs(dz))==3:
                put(x,bottom-1,z,log)
                put(x,bottom-2,z,hl)

for side in (S,W):
    for u in range(-3,4):
        for v in range(-3,4):
            x,z=(10+u,27) if side==S else (6,23+u)
            dx,dz=deltas[side]
            rad=max(abs(u),abs(v))
            if rad==3 and min(abs(u),abs(v))>1:
                continue
            if rad==3 or abs(u)==abs(v)==2:
                s="waxed_cut_copper" if u*v==0 else "polished_blackstone_bricks"
            elif (u,v) in [(-1,1),(1,0),(2,0)]:
                s="black_concrete"
            elif u==v==0:
                s=gold
            else:
                s=lamp if (u,v) in [(0,2),(-2,0),(0,-2)] else "smooth_sandstone"
            put(x+dx,16+v,z+dz,s)
            if rad<3:
                put(x,16+v,z,log)
    for sidepost in (-3,3):
        x,z=(10+sidepost,27) if side==S else (6,23+sidepost)
        col(x,14,z,18,log)
        put(x,13,z,"chiseled_tuff_bricks")
        put(x,12,z,hl)
        put(x,11,z,None)
tag="roof"
for y,r in enumerate([6,5,4,4,3,3,3,2,2,1,1],19):
    for dx in range(-r,r+1):
        for dz in range(-r,r+1):
            if not octagon(dx,dz,r):
                continue
            x,z=10+dx,23+dz
            edge=not octagon(dx,dz,r-1)
            if not edge:
                put(x,y,z,dark)
                continue
            direction=(E if dx<0 else W) if abs(dx)>abs(dz) else (S if dz<0 else N)
            mat=tile if y in (19,25,29) else jade if y in (20,23,27) else teal
            block=trim if mat==tile else mat
            if y in (19,20,22,25,27,29) and abs(dx)!=abs(dz):
                block=st(mat,direction)
            if abs(dx)==abs(dz) and y in (23,28):
                block="waxed_cut_copper"
            put(x,y,z,block)
            if y==19 and get(x,y-1,z) is None and (dx==0 or dz==0 or abs(dx)==abs(dz)):
                put(x,y-1,z,st("dark_oak",direction,True))
col(10,29,23,31,"polished_blackstone_wall")
put(10,30,23,gold)
put(10,32,23,"waxed_lightning_rod")
for r,y in [(3,23),(2,26),(1,28)]:
    for dx in (-r,r):
        for dz in (-r,r):
            if get(10+dx,y,23+dz) is None:
                put(10+dx,y,23+dz,lan if r>1 else "waxed_copper_lantern")
for x,z in ((32,17),(32,18),(21,19),(22,19)):
    put(x,20,z,lan)

# Gabled dormers above the rear wing and the eastern kitchen.
def dormer(cx,cz,east=False):
    def point(i,j):
        return (cx-j,cz+i) if east else (cx+i,cz+j)
    for i in range(-2,3):
        high=16-abs(i)
        for j in range(-1,5):
            x,z=point(i,j)
            if roof[x,z][0]>=high and j>0:
                continue
            if j>=0:
                col(x,13,z,high-1,log if abs(i)>0 else cream)
            if i==0:
                put(x,high,z,trim)
                put(x,high+1,z,slab(tile))
            else:
                d=(S if i<0 else N) if east else (E if i<0 else W)
                put(x,high,z,st(tile if j<0 or abs(i)==2 else teal,d))
                put(x,high-1,z,st("dark_oak",d,True) if j<0 else log)
        x,z=point(i,-1)
        if abs(i)<=1:
            put(x,12,z,axis(beam,"z" if east else "x"))
        if i==0:
            put(x,15,z,"waxed_chiseled_copper")
            put(x,14,z,hl)
            col(cx,13,cz,14,"glass_pane")
            u,v=point(0,1)
            col(u,13,v,14,lamp)
        elif abs(i)==1:
            put(x,13,z,rail)
for center in (16,24):
    dormer(center,11)
dormer(40,16,True)
# Two real smoking chimneys, no exposed fireplace near wood.
for x,z,h in [(10,13,20),(40,24,18)]:
    for dx,dz in [(0,0),(0,-1),(0,1),(1,0)]:
        col(x+dx,12,z+dz,h-1,["bricks","bricks","granite","bricks","mud_bricks"])
        put(x+dx,h-2,z+dz,stone)
        put(x+dx,h,z+dz,slab("tuff_brick"))
    put(x,h,z,"campfire[lit=true]")
    for dx,dz in deltas.values():
        put(x+dx,h,z+dz,"polished_blackstone_wall")
    put(x,h+1,z,slab(tile))

# Living quarters and circulation.
tag="block"
room("foyer","门厅与补给",17,2,20,27,6,25)
room("stair","中央楼梯厅",17,2,12,27,6,19)
room("foundry","漏斗熔炼工坊",8,2,12,15,6,18)
room("vault","钟塔仓库",7,2,20,13,6,26)
room("kitchen","厨房与备餐",29,2,11,39,6,18)
room("hearth","壁炉宴会厅",29,2,19,39,6,28)
room("porch","南门廊",18,2,27,25,6,29)
room("suite","塔楼主卧",7,8,20,13,12,26)
room("apothecary","药草与酿造",8,8,12,15,11,18)
room("landing","二楼回廊",17,8,12,27,11,19)
room("maproom","制图与客房",18,8,20,25,11,25)
room("terrace","观景露台",18,8,27,25,11,28)
room("library","附魔书廊",29,8,11,39,11,20)
room("clock","钟楼瞭望室",7,14,20,13,18,26)
for x in (24,25):
    for i in range(6):
        z=19-i
        col(x,2,z,1+i,dark)
        put(x,2+i,z,st("spruce",N))
        if i>=2:
            put(x,7,z,None if i<5 else st("spruce",N))
    put(x,7,18,axis(log,"x"))
for x in (23,26):
    for i in range(6):
        z=19-i
        col(x,2,z,i+2,log if i in (0,5) else dark)
        put(x,i+3,z,rail)
        if i in (0,5):
            put(x,i+3,z,beam)
            put(x,i+4,z,lan)
    fill(x,8,15,x,8,18,rail)
fill(24,8,18,25,8,18,rail)
for x in (23,26):
    put(x,8,18,log)
    put(x,9,18,lan)
for y in (2,8):
    for x in (16,27):
        for z in (12,19,24):
            if get(x,y+4,z):
                continue
            put(x,y+4,z,axis(log,"z"))
            put(x,y+3,z,hl)
    rug(18,y,14,21,18,"blue" if y==8 else "red","orange")
    for x,z in ((19,14),(20,18),(21,22),(22,25)):
        put(x,y-1,z,lamp)
rug(20,2,20,23,25,"cyan","light_gray")
for x in (18,25):
    for z in [24,25]:
        barrel(x,2,z,N if z==24 else E if x==18 else W)
    put(x,3,24,"crafting_table" if x==18 else face("ender_chest",W))
    pot(x,3,25)
for x,z in [(18,21),(25,21),(19,16),(22,13),(21,24)]:
    hang(x,5,z,7)
for x,z in [(19,16),(22,13),(21,24)]:
    hang(x,10,z,12)
# Under-stair storage faces outwards.
for x,d in [(23,W),(26,E)]:
    for z in seq(14,17):
        for y in (2,3):
            barrel(x,y,z,d)
# Smelting battery. Primary feed above, fuel feed to the right, output below.
for x,machine in zip([8,10,12,14],["furnace","furnace","blast_furnace","smoker"]):
    barrel(x,2,12,S)
    put(x,3,12,face("hopper","down"))
    put(x,4,12,face(machine,S))
    put(x,5,12,face("hopper","down"))
    barrel(x,6,12,S)
    col(x+1,2,12,3,stone)
    put(x+1,4,12,face("hopper",W))
    barrel(x+1,5,12,S)
    put(x+1,6,12,"waxed_chiseled_copper")
for z,item in zip(range(14,19),["smithing_table","anvil","grindstone[facing=east]","stonecutter[facing=east]","crafting_table"]):
    put(8,2,z,item)
for x in (10,14):
    hang(x,5,15,7)
for x in (13,14,15):
    barrel(x,2,18,N)
    put(x,3,18,face("spruce_shelf",N))
    put(x,5,18,face("spruce_shelf",N))
put(11,1,16,lamp)
rug(10,2,15,12,17,"brown","light_gray")

# Double chest rows. The left half connects clockwise relative to its facing.
def chestpair(x,y,z,d):
    dx,dz=deltas[d]
    put(x,y,z,f"chest[facing={d},type=left]")
    put(x-dz,y,z+dx,f"chest[facing={d},type=right]")

for y in (2,3,4):
    for z in (21,23):
        chestpair(7,y,z,E)
    for x in (8,10):
        chestpair(x,y,26,N)
    chestpair(13,y,25,W)
    for x in (8,12):
        barrel(x,y,20,S)
put(12,2,26,face("ender_chest",N))
put(10,2,23,"crafting_table")
put(10,3,23,lan)
hang(10,5,23,7)
for x in (8,12):
    hang(x,5,24,7)
for x,z in [(9,21),(11,25)]:
    put(x,1,z,lamp)
    put(x,2,z,"orange_carpet")


# Kitchen, infinite well, pantry and serving hatch.
for x,s in enumerate(["barrel[facing=south]","smoker[facing=south]","smoker[facing=south]",
                      "crafting_table","waxed_cut_copper","water_cauldron[level=3]",
                      "waxed_cut_copper","furnace[facing=south]","barrel[facing=south]"],30):
    put(x,2,11,s)
    if x not in [31,32,37]:
        barrel(x,5,11,S)
    else:
        put(x,4,11,st("polished_tuff",N,True))
        col(x,5,11,6,"tuff_bricks")
for x in (30,36):
    pot(x,3,11)
put(35,4,10,"waxed_chiseled_copper")
put(35,4,11,"tripwire_hook[facing=south]")
fill(30,1,14,31,1,15,"water")
fill(30,0,14,31,0,15,sky)
for z in (12,13,16,17):
    barrel(29,2,z,E)
    barrel(29,3,z,E)
    put(29,4,z,face("oak_shelf",E))
for x in seq(33,37):
    put(x,2,16,"smooth_quartz" if x%2==0 else face("barrel",S))
    put(x,2,15,st("dark_oak",S,True))
put(33,3,16,"cake")
put(37,3,16,"waxed_copper_lantern")
put(35,3,16,"flower_pot")
for x in (31,35,38):
    hang(x,5,13,7)
    hang(x,5,18,7)
for x in (29,31,37,39):
    col(x,2,19,6,log)
    put(x,4,19,"chiseled_tuff_bricks")
    put(x,4,20,face("wall_torch",S))
xbeam(29,39,6,19)
for x in (30,38):
    col(x,2,19,3,"bookshelf")
    put(x,4,19,lan)
for x in (32,36):
    put(x,5,19,st("spruce",W if x==32 else E,True))

# Grand hall. Lit campfires in a stone surround behind iron bars.
fill(39,1,22,40,6,26,masonry)
fill(39,2,23,39,4,25,None)
for z in seq(23,25):
    put(39,2,z,"campfire[facing=west,lit=true]")
    put(38,2,z,"iron_bars")
    put(38,3,z,"iron_bars")
    put(38,4,z,st("polished_tuff",E,True))
    put(40,3,z,"bricks")
    col(40,7,z,11,["bricks","bricks","granite"])
    put(39,5,z,axis(log,"z"))
for z in (22,26):
    col(38,1,z,4,"polished_tuff")
    put(38,5,z,lan)
for z in (21,27):
    put(37,2,z,st("spruce",N if z==21 else S))
    put(38,2,z,"bookshelf")
    pot(38,3,z)
rug(30,2,21,35,27,"red","orange")
for x in (31,32,33,34):
    put(x,2,24,dark if x in (31,34) else slab("dark_oak",True))
    for z in (22,26):
        put(x,2,z,st("spruce",N if z==22 else S))
put(31,3,24,"white_candle[candles=3,lit=true]")
put(34,3,24,"white_candle[candles=3,lit=true]")
put(32,3,24,"cake")
for z in (21,27):
    for x in (30,35):
        put(x,1,z,lamp)
for z in (25,26,27):
    col(29,2,z,4,"bookshelf")
    put(29,5,z,face("dark_oak_shelf",E))
for x in (31,36):
    hang(x,7,27,11 if get(x,11,27) else 12)
    put(x,11,27,axis(log,"z"))
col(34,8,24,10,ch)
put(34,7,24,"waxed_chiseled_copper")
for dx,dz in deltas.values():
    for t in [1,2]:
        put(34+t*dx,7,24+t*dz,rail)
    put(34+2*dx,6,24+2*dz,hl)
    put(34+2*dx,8,24+2*dz,"white_candle[candles=3,lit=true]")
put(34,6,24,hl)

# Library above the kitchen. Fifteen unobstructed bookshelves at radius two.
fill(29,8,20,39,8,20,rail)
for x in (29,34,39):
    put(x,8,20,log)
    put(x,9,20,lan)
for x in range(32,37):
    for z in range(12,17):
        if max(abs(x-34),abs(z-14))!=2 or (x,z)==(34,16):
            continue
        put(x,8,z,"bookshelf")
        if z==12 or x in (32,36) and z in (13,14):
            put(x,9,z,"bookshelf")
put(34,8,14,"enchanting_table")
put(34,7,14,"crying_obsidian")
for x in (32,36):
    put(x,9,16,"soul_lantern")
    put(x,10,12,lan)
for x in [30,38]:
    hang(x,10,15,12)
    for z in [11,12,18]:
        col(x,8,z,9,"bookshelf")
    put(x,10,18,lan)
put(31,8,17,"anvil")
put(37,8,17,face("grindstone",W))
put(33,8,19,face("lectern",N))
put(35,8,19,face("ender_chest",N))
rug(33,8,17,35,18,"purple","magenta")
# Upper floor study, guest alcoves and main bedroom.
for z in (21,22):
    put(18,8,z,face("blue_bed",W))
    put(25,8,z,face("blue_bed",E))
for x,d in [(18,E),(25,W)]:
    barrel(x,8,23,d)
    put(x,9,23,lan)
for x in [18,19,24,25]:
    put(x,8,25, {18:"cartography_table",19:"loom",24:"fletching_table",25:"crafting_table"}[x])
rug(20,8,20,23,24,"blue","light_blue")
for x in (18,25):
    col(x,8,19,9,"bookshelf")
    put(x,10,19,lan)
for x in (18,19,20,21):
    put(x,8,12,slab("spruce",True) if x%2 else "bookshelf")
put(20,9,12,lan)
pot(18,9,12)
put(19,8,13,st("dark_oak",S))
for x in [9,10]:
    put(x,8,25,face("cyan_bed",S))
    put(x,11,26,axis(beam,"x"))
    put(x,11,24,axis(beam,"x"))
    put(x,11,25,"cyan_wool")
for x in (8,11):
    barrel(x,8,26,N)
    put(x,9,26,lan)
    col(x,10 if x==8 else 8,24,10,rail)
    zbeam(x,11,24,26)
for z in (21,22,23):
    barrel(7,8,z,E)
    put(7,9,z,"bookshelf" if z!=22 else face("oak_shelf",E))
put(7,10,21,lan)
put(13,8,25,face("ender_chest",W))
put(13,8,24,"jukebox")
pot(13,9,24)
rug(9,8,21,11,23,"cyan","white")
hang(10,11,22,13)
# Ladder running up the north-east facet, backed at every rung.
col(12,8,19,17,log)
col(12,8,20,14,face("ladder",S))
put(12,15,20,None)
put(12,16,20,None)
for x,z in [(8,20),(7,24),(12,26),(13,22)]:
    barrel(x,14,z,"up")
    put(x,15,z,lan)
rug(9,14,22,11,24,"yellow","brown")
hang(10,17,23,19,"bell[attachment=ceiling,facing=south]")
put(10,18,23,axis(log,"x"))
put(9,14,25,face("lectern",N))
put(11,14,25,"cartography_table")
# A compact brewing lab with a basin and soul sand garden.
for x in seq(8,15):
    barrel(x,8,12,S)
    if x in (9,11,13):
        put(x,9,12,"brewing_stand")
    elif x in (8,14):
        put(x,9,12,lan)
    else:
        put(x,9,12,"water_cauldron[level=3]")
for z in seq(14,17):
    put(8,7,z,"soul_sand")
    put(8,8,z,"nether_wart[age=3]")
fill(13,7,15,14,7,16,"water")
fill(13,6,15,14,6,16,sky)
for x in (10,14):
    hang(x,10,15,12)
for x in range(13,16):
    barrel(x,8,18,N)
    put(x,9,18,face("dark_oak_shelf",N))
put(12,8,18,"crafting_table")


# North court. The beacon core stops at -2 to clear superflat bedrock.
room("beacon","信标庭院",15,1,1,27,5,8)
room("portal","黑曜石门庭",4,1,2,13,6,7)
room("paddock","牧场和马厩",30,1,3,41,5,7)
room("fields","四作轮田",30,1,33,41,3,42)
room("water","樱花池和栈桥",5,1,32,26,6,41)
for r in (4,3,2,1):
    fill(21-r,2-r,5-r,21+r,2-r,5+r,"iron_block")
for dx in range(-3,4):
    for dz in range(-3,4):
        r=max(abs(dx),abs(dz))
        x,z=21+dx,5+dz
        if r==3:
            put(x,0,z,"polished_andesite")
            if abs(dx)==abs(dz):
                gardenlight(x,1,z)
        if r==2:
            put(x,1,z,"chiseled_tuff_bricks" if dx*dz==0 else "waxed_cut_copper" if abs(dx)==abs(dz) else stone)
        if r==1:
            put(x,2,z,slab("prismarine_brick"))
put(21,2,5,"beacon")
put(21,3,5,"light_blue_stained_glass")
# Clear walkways to either side of the beacon.
for x in [16,17,25,26]:
    fill(x,0,2,x,0,8,path)
for x in [17,25]:
    for z in (3,7):
        hedge(x,1,z)

# A manually ignited portal, four by five clear.
fill(4,0,2,13,0,6,"polished_blackstone_bricks")
for x in seq(6,11):
    for y in seq(0,6):
        if x in (6,11) or y in (0,6):
            put(x,y,4,"obsidian")
for x in (5,12):
    col(x,1,4,6,"polished_blackstone_bricks")
    for z in [3,5]:
        col(x,1,z,2,"chiseled_polished_blackstone")
        col(x,3,z,5,"polished_blackstone_wall")
        put(x,6,z,"crying_obsidian")
        put(x,7,z,"soul_lantern")
    put(x,7,4,st("polished_blackstone_brick",E if x==5 else W))
    gardenlight(x,1,6)
for x in (6,11):
    put(x,7,4,"crying_obsidian")
    put(x,8,4,slab("polished_blackstone_brick"))
    put(x,5,5,st("polished_blackstone_brick",W if x==6 else E,True))
fill(7,7,4,10,7,4,"gilded_blackstone")
for x in (8,9):
    put(x,8,4,st("polished_blackstone_brick",E if x==8 else W))
    put(x,6,5,"chiseled_polished_blackstone")
for x in (7,10):
    put(x,0,6,"pearlescent_froglight")
    put(x,1,6,"purple_carpet")

# Paddock. Fence line stays clear of hay stacks and jumping aids.
for z in [2,8]:
    fill(30,1,z,42,1,z,"spruce_fence")
for x in [30,42]:
    fill(x,1,2,x,1,8,"spruce_fence")
for x in [32,33,39,40]:
    put(x,1,8,face("spruce_fence_gate",S))
fill(36,1,3,36,1,7,"spruce_fence")
for x in (30,36,42):
    for z in (2,5):
        col(x,1,z,4,log)
    zbeam(x,5,2,5)
    gardenlight(x,1,8)
for x in seq(30,42):
    for z in seq(2,5):
        put(x,0,z,pick(["coarse_dirt","dirt","podzol",gr]))
for x in (32,38):
    put(x,1,4,"hay_block")
    put(x+2,1,4,"water_cauldron[level=3]")
    put(x+1,4,5,hl)
xbeam(30,42,5,5)
for z in seq(1,6):
    h=min(z-1,6-z)
    fill(29,5+h,z,43,5+h,z,st(tile if not h else teal,S if z<4 else N))
    if h:
        fill(29,4+h,z,43,4+h,z,dark)
for x in [33,39]:
    put(x,4,5,hl)

# Fields with waterlogged irrigation channels and a lit centre walk.
for x in seq(30,41):
    for z in seq(32,42):
        if x in [30,41] or z in [32,42]:
            put(x,0,z,beam)
            if (x not in [35,36] or z!=42) and (z!=37 or x!=30):
                put(x,1,z,slab("spruce"))
        elif z==37 or x in [35,36]:
            put(x,0,z, "spruce_slab[type=top,waterlogged=true]" if z==37 else floor)
        else:
            crop=("wheat" if x<35 else "carrots") if z<37 else ("potatoes" if x<35 else "beetroots")
            put(x,0,z,"farmland[moisture=7]")
            put(x,1,z,f"{crop}[age={3 if crop=='beetroots' else 7}]")
for x in [30,35,41]:
    for z in (32,42):
        if x==35 and z==42:
            continue
        col(x,1,z,2,"spruce_fence")
        put(x,3,z,lan)
for x,z in [(34,37),(37,37)]:
    put(x,0,z,sky)
    put(x,1,z,"yellow_carpet")
for x in [31,40]:
    put(x,1,42,"composter")
    barrel(x,1,43,S)

# Spring pond. One layer of source water, a stone lip and a cedar footbridge.
water=set()
for x in seq(3,27):
    for z in seq(32,42):
        p=((x-15)/11.4)**2+((z-37)/4.3)**2
        if p+0.12*sin(.7*x+z)+.07*cos(1.5*z)<1 and not (x<=8 and z<36):
            water.add((x,z))
for x,z in sorted(water):
    put(x,-1,z,pick(["clay","gravel","moss_block","prismarine","sand","clay"]))
    if (x*3+z)%13==0:
        put(x,-1,z,sky)
    put(x,0,z,"water")
    if (x<18 or x>25) and rng.random()<.115:
        put(x,1,z,"lily_pad")
for x,z in sorted(water):
    for dx,dz in deltas.values():
        u,v=x+dx,z+dz
        if (u,v) in water or 18<=u<=25:
            continue
        if rng.random()<.19:
            put(u,0,v,"sand")
            col(u,1,v,rng.randint(1,3),"sugar_cane")
        else:
            put(u,0,v,pick(["moss_block",gr,gr,"mossy_cobblestone"]))
            put(u,1,v,pick(["fern",leaf,"firefly_bush",bloom] if get(u,0,v)!= "mossy_cobblestone" else [leaf,slab("andesite")]))
for x,z in sorted(water):
    for dx,dz in deltas.values():
        u,v=x+dx,z+dz
        if get(u,2,v)=="sugar_cane":
            put(u,0,v,"sand")
            put(u,1,v,"sugar_cane")
for x in seq(19,24):
    for z in seq(32,42):
        put(x,1,z,st("spruce",S if z==32 else N) if z in (32,42) else floor)
        if x in [19,24] and z not in (32,42):
            put(x,1,z,axis(log,"z"))
            put(x,2,z,rail)
            if z in [33,37,41]:
                col(x,-1,z,2,log)
                put(x,3,z,lan)
        if x in (20,23) and z in (35,39):
            put(x,1,z,lamp)
            put(x,2,z,"brown_carpet")

# Bespoke flowering cherry. Branches step out from the leaning central trunk.
def branch(points):
    for (x,y,z),(u,v,w) in zip(points,points[1:]):
        fill(min(x,u),y,z,max(x,u),y,z,axis("cherry_log","x"))
        fill(u,y,min(z,w),u,y,max(z,w),axis("cherry_log","z"))
        col(u,min(y,v),w,max(y,v),"cherry_log")
def crown(cx,cy,cz,rx,ry,rz):
    for x in seq(cx-rx,cx+rx):
        for y in seq(cy-ry,cy+ry):
            for z in seq(cz-rz,cz+rz):
                p=((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2
                if p<=1+rng.uniform(-.21,.16) and not get(x,y,z):
                    put(x,y,z,pink)
                    if y<cy and rng.random()<.16:
                        put(x,y-1,z,pink)
put(7,0,34,"rooted_dirt")
branch([(7,1,34),(7,4,34),(8,6,34),(8,9,33),(9,11,33)])
for dx,dz in deltas.values():
    col(7+dx,1,34+dz,1+int(dx<0 or dz<0),"cherry_log")
for pts in [[(7,4,34),(5,6,34),(4,7,35)],[(8,6,34),(10,7,35),(12,8,36)],
            [(8,7,33),(7,9,32),(5,9,32)],[(8,6,34),(8,7,36),(7,8,38)],
            [(9,9,33),(11,10,32),(12,11,32)]]:
    branch(pts)
for args in [(4,7,35,3,2,3),(5,9,32,3,2,3),(12,8,36,4,2,3),
             (7,8,38,4,2,3),(9,11,33,4,2,4),(12,10,32,3,2,2),(8,9,35,4,2,3)]:
    crown(*args)
for x,z in [(5,36),(9,38),(12,35),(4,32),(10,31)]:
    top=next((y for y in seq(4,12) if get(x,y,z)),None)
    if top:
        hang(x,top-2,z,top)
for x in seq(3,16):
    for z in seq(31,42):
        if not get(x,1,z) and get(x,0,z)==gr and rng.random()<.55:
            put(x,1,z,f"pink_petals[flower_amount={rng.randint(1,4)}]")

def pine(x,z,h):
    col(x,1,z,h,"spruce_log")
    for y in seq(3,h+1):
        r=0 if y>h else 1 if y>=h-2 else (2 if (h-y)%2 else 1)
        for i in seq(-r,r):
            for j in seq(-r,r):
                if abs(i)+abs(j)<=r+int(r==2) and not get(x+i,y,z+j):
                    put(x+i,y,z+j,"spruce_leaves[persistent=true]")
for x,z,h in [(3,14,10),(3,25,7),(15,5,8),(44,23,10),(44,39,8),(4,42,6),(14,43,5)]:
    pine(x,z,h)
for x,z in [(4,10),(5,20),(4,29),(15,29),(27,29),(27,38),(27,43),(17,43),(43,29),
            (43,17),(44,9),(27,10),(14,9),(2,6),(29,2)]:
    if get(x,1,z) is None:
        gardenlight(x,1,z)
for x in seq(1,45):
    for z in seq(1,45):
        if get(x,1,z) or get(x,0,z)!=gr or get(x,2,z):
            continue
        if 29<=x<=42 and z<9 or (15<=x<=26 and 1<=z<=10):
            continue
        if rng.random()<.54:
            put(x,1,z,pick(flowers+["short_grass"]*5+[bloom,leaf,"flowering_azalea"]))

# Compress adjacent runs of identical block states without losing their tags.
def write_spec():
    remaining=vox.copy()
    blocks=[]
    for x,y,z in sorted(vox,key=lambda p:(p[1],p[2],p[0])):
        if (x,y,z) not in remaining:
            continue
        val=remaining[x,y,z]
        X,Y,Z=x,y,z
        while remaining.get((X+1,y,z))==val:
            X+=1
        while all(remaining.get((a,y,Z+1))==val for a in seq(x,X)):
            Z+=1
        while all(remaining.get((a,Y+1,b))==val for a in seq(x,X) for b in seq(z,Z)):
            Y+=1
        for a in seq(x,X):
            for b in seq(z,Z):
                for c in seq(y,Y):
                    remaining.pop((a,c,b))
        obj={"pos":[x,y,z],"state":val[0]}
        if (x,y,z)!=(X,Y,Z):
            obj["to"]=[X,Y,Z]
        if val[1]!="block":
            obj["tag"]=val[1]
        blocks.append(obj)
    spec={"name":"tidewatch","description":"星汐庄园 · 青铜尖顶钟楼、樱桥与壁炉长厅的生存宅邸",
          "mc_version":"26.2","ground_y":0,"rooms":rooms}
    body=json.dumps(spec,ensure_ascii=False,indent=2)[:-2]+',\n  "blocks": [\n    '
    body+=',\n    '.join(json.dumps(obj,ensure_ascii=False) for obj in blocks)+'\n  ]\n}\n'
    (ROOT/"specs"/"tidewatch.json").write_text(body,encoding="utf-8")

if __name__=="__main__":
    write_spec()
