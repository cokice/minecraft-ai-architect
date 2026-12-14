"""Kaede • 枫隐御殿. Output is plain cuboids with explicit states for Java 26.2."""
from random import Random
from math import sin, cos
from itertools import product

rng = Random(238517)
choice = rng.choice
blocks = {}
rooms = []
part = "shell"
N,E,S,W = "north","east","south","west"
directions = {N:(0,-1),E:(1,0),S:(0,1),W:(-1,0)}
dark="dark_oak_planks"
timber="stripped_dark_oak_log"
black="dark_oak_log"
red="stripped_mangrove_log"
scarlet="mangrove_planks"
plaster="smooth_sandstone"
ivory="smooth_quartz"
mat="bamboo_mosaic"
wood="spruce_planks"
bronze="waxed_chiseled_copper"
au="gold_block"
torch="lantern"
pendant="lantern[hanging=true]"
light="ochre_froglight"
chain="iron_chain"
tile="deepslate_tile"
slate="deepslate_tiles"
edge="polished_blackstone_brick"
rim="polished_blackstone_bricks"
bricks="tuff_bricks"
mist="white_stained_glass_pane"
pane="glass_pane"
fence="mangrove_fence"
sprig="azalea_leaves[persistent=true]"
bloom="flowering_azalea_leaves[persistent=true]"
leaves="spruce_leaves[persistent=true]"
rock=[bricks]*7+["polished_tuff"]*3+["stone_bricks","tuff","mossy_stone_bricks","andesite"]
paving=["stone_bricks"]*6+["polished_andesite","andesite","stone","tuff_bricks","cracked_stone_bricks"]
turf="grass_block"
def rr(a,b):
    return range(a,b+1)

def p(x,y,z,b,t=None):
    if b is None:
        blocks.pop((x,y,z),None)
    else:
        blocks[x,y,z]=(b,t or part)

def at(x,y,z):
    return blocks.get((x,y,z),(None,None))[0]

def box(x,y,z,X,Y,Z,b,t=None):
    for i,h,j in product(rr(x,X),rr(y,Y),rr(z,Z)):
        p(i,h,j,choice(b) if isinstance(b,list) else b,t)

def up(x,z,y,Y,b):
    box(x,y,z,x,Y,z,b)

def face(s,d):
    return f"{s}[facing={d}]"

def axis(s,a):
    return f"{s}[axis={a}]"

def xb(x,X,y,z,s=black):
    box(x,y,z,X,y,z,axis(s,"x"))

def zb(x,y,z,Z,s=black):
    box(x,y,z,x,y,Z,axis(s,"z"))

def stair(s,d,invert=False,shape="straight"):
    return f"{s}_stairs[facing={d},half={'top' if invert else 'bottom'},shape={shape}]"

def half(s,upper=False):
    return s+"_slab"+("[type=top]" if upper else "")

def room(label,use,x,y,z,X,Y,Z):
    rooms.append({"id":label,"purpose":use,"from":[x,y,z],"to":[X,Y,Z]})

def double(x,y,z,d,kind="mangrove"):
    dx,dz=directions[d]
    for u,hinge in enumerate(("left","right")):
        a,c=x-dz*u,z+dx*u
        p(a,y+1,c,None)
        p(a,y,c,f"{kind}_door[facing={d},hinge={hinge}]")

def suspended(x,z,base_y,beam_y,block=pendant):
    up(x,z,base_y+1,beam_y-1,chain)
    p(x,base_y,z,block)

def pot(x,y,z,kind="bamboo"):
    p(x,y,z,"potted_"+kind)

def cask(x,y,z,d="up"):
    p(x,y,z,face("barrel",d))

def runner(x,z,X,Z,y,main="red",alt="orange"):
    for u,v in product(rr(x,X),rr(z,Z)):
        r=min(u-x,X-u,v-z,Z-v)
        col=main if r==0 else alt
        if u in (x,X) and v in (z,Z): col="yellow"
        p(u,y,v,col+"_carpet")

def panel(x,z,X,Z,y):
    # Border strips and alternating straw-coloured tatami.
    for i,j in product(rr(x,X),rr(z,Z)):
        g=timber if i in (x,X) or j in (z,Z) else "bamboo_planks" if (i-x)//2%2 else mat
        p(i,y,j,g)

def lantern_post(x,z,small=False):
    p(x,1,z,"chiseled_tuff_bricks")
    if small:
        p(x,2,z,torch)
    else:
        p(x,2,z,"polished_tuff_wall")
        p(x,3,z,light)
        p(x,4,z,half(tile))

# Ground and the six-block-high stone kura. Both ground entrances are clear
# of the ceremonial stair so supplies go directly from the garden to storage.
box(0,0,0,46,0,46,turf)
for a,c,b,d in [(3,8,44,9),(4,5,6,35),(40,5,42,35),(4,30,42,32),
                (17,0,29,8),(11,33,35,34),(19,35,27,46)]:
    box(a,0,c,b,0,d,paving)
box(7,0,9,39,0,29,"polished_andesite")
for x in [8,16,23,30,38]:
    box(x,0,10,x,0,28,bricks)
for z in [10,15,23,28]:
    box(8,0,z,38,0,z,bricks)
for x,z,X,Z in [(7,9,39,9),(7,29,39,29),(7,10,7,28),(39,10,39,28)]:
    box(x,1,z,X,4,Z,rock)
    box(x,5,z,X,5,Z,rim)
for x in (7,11,16,20,26,30,35,39):
    for z in (9,29):
        up(x,z,1,4,"polished_tuff")
        p(x,4,z,"chiseled_tuff_bricks")
for z in (9,13,17,21,25,29):
    for x in (7,39):
        up(x,z,1,4,"polished_tuff")
        p(x,4,z,"chiseled_tuff_bricks")
for x in (8,9,17,18,28,29,37,38):
    box(x,2,29,x,3,29,"iron_bars")
for z in (11,15,23,27):
    for x in (7,39):
        box(x,3,z,x,4,z,"iron_bars")
for x in (13,32):
    double(x,1,29,N,"dark_oak")
    for a in (x-1,x+2):
        up(a,29,1,4,black)
        p(a,4,30,axis(black,"z"))
        p(a,3,30,pendant)
    xb(x,x+1,3,29,red)
    xb(x-1,x+2,4,30,red)
    box(x-2,5,30,x+3,5,30,stair(tile,N))
    box(x,4,29,x+1,4,29,pane)
for x in (18,29):
    double(x,1,9,S,"dark_oak")
    xb(x-1,x,3,9,red)
    for a in (x-2,x+1):
        up(a,9,1,5,black)
        p(a,4,8,axis(red,"z"))
        p(a,3,8,pendant)
for x in (7,39):
    double(x,1,18 if x==7 else 19,E if x==7 else W,"spruce")
    zb(x,3,18,19,red)
    for z in (17,20):
        up(x,z,1,5,black)
        a=x+(-1 if x==7 else 1)
        p(a,4,z,axis(red,"x"))
        p(a,3,z,pendant)
# Fan-shaped corner buttresses & footing strips.
for x,sx in ((7,-1),(39,1)):
    for z,sz in ((9,-1),(29,1)):
        up(x+sx,z+sz,1,2,bricks)
        p(x+sx,3,z+sz,half("tuff_brick"))
        for k in range(4):
            for a,c in [(x-sx*k,z+sz),(x+sx,z-sz*k)]:
                up(a,c,1,3-k//2,"polished_tuff")
                p(a,4-k//2,c,half("tuff_brick"))
        p(x,5,z,bronze)
for x in [9,16,30,37]:
    p(x,4,30,axis(black,"z"))
    p(x,3,30,pendant)

# Three habitable storeys above the storehouse. The central beam of light
# passes through the floor medallions and a glazed ridge tile.
for y,x,z,X,Z in [(6,6,8,40,30),(16,12,13,34,25),(25,16,15,30,23)]:
    box(x,y,z,X,y,Z,wood)
    for border in (z,Z):
        xb(x,X,y,border)
        box(x,y+1,border,X,y+1,border,fence)
    for border in (x,X):
        zb(border,y,z,Z)
        box(border,y+1,z,border,y+1,Z,fence)
    for a,c in [(x,z),(x,Z),(X,z),(X,Z)]:
        p(a,y+1,c,red)
        p(a,y+2,c,torch)
    for a in range(x+4,X-1,4):
        for c in (z,Z):
            p(a,y+1,c,red)
            p(a,y+2,c,half("dark_oak"))
    for c in range(z+4,Z-1,4):
        for a in (x,X):
            p(a,y+1,c,red)
            p(a,y+2,c,half("dark_oak"))

def timber_bay(y,x,z,X,Z,studs,bays):
    for a,b,c,d in [(x,z,X,z),(x,Z,X,Z),(x,z,x,Z),(X,z,X,Z)]:
        box(a,y,b,c,y+4,d,plaster)
        box(a,y,b,c,y,d,scarlet)
        box(a,y+3,b,c,y+3,d,axis(timber,"x" if a!=c else "z"))
        box(a,y+4,b,c,y+4,d,axis(red,"x" if a!=c else "z"))
    for b,side in ((z,-1),(Z,1)):
        for index,(a,c) in enumerate(zip(studs,studs[1:])):
            box(a+1,y+1,b,c-1,y+2,b,pane)
            if c-a>=4:
                up((a+c)//2,b,y+1,y+2,red)
            if c-a>=3:
                p(a+1,y+2,b,mist)
                p(c-1,y+2,b,mist)
        for a in studs:
            up(a,b,y,y+4,red)
            p(a,y,b,black)
            p(a,y+3,b,bronze)
            p(a,y+3,b+side,axis(black,"z"))
            p(a,y+4,b+side,axis(red,"x"))
            if a not in (x,X):
                for u,di in [(-1,E),(1,W)]:
                    p(a+u,y+3,b+side,stair("mangrove",di,True))
    for a,side in ((x,-1),(X,1)):
        for b,c in zip(bays,bays[1:]):
            box(a,y+1,b+1,a,y+2,c-1,pane)
            if c-b>=4:
                up(a,(b+c)//2,y+1,y+2,red)
        for b in bays:
            up(a,b,y,y+4,red)
            p(a,y,b,black)
            p(a,y+3,b,bronze)
            p(a+side,y+3,b,axis(black,"x"))
            p(a+side,y+4,b,axis(red,"z"))
            if b not in (z,Z):
                for v,di in [(-1,S),(1,N)]:
                    p(a+side,y+3,b+v,stair("mangrove",di,True))
    for a,side in ((x,-1),(X,1)):
        for b,v in ((z,-1),(Z,1)):
            p(a+side,y+3,b+v,axis(black,"z"))
            p(a+side,y+2,b+v,pendant)
    box(x+1,y+4,z+1,X-1,y+4,Z-1,wood)

timber_bay(7,9,11,37,27,[9,13,17,20,26,29,33,37],[11,15,19,23,27])
timber_bay(17,14,14,32,24,[14,17,20,26,29,32],[14,17,21,24])
timber_bay(26,17,16,29,22,[17,20,26,29],[16,19,22])
# Remove the decorative stud at each entry, then place pairs of sliding-style doors.
for y,z,d in [(7,27,N),(7,11,S),(17,24,N),(26,22,N)]:
    box(21,y,z,25,y+2,z,ivory)
    for a in (21,24):
        up(a,z,y,y+2,black)
    double(22 if d==N else 23,y,z,d,"mangrove")
    box(22,y+2,z,23,y+2,z,"yellow_stained_glass")
    xb(21,24,y+3,z,black)
    for a in (20,26):
        p(a,y+2,z+(1 if d==N else -1),pendant)
for x,z,d in [(9,16,E),(37,22,W)]:
    double(x,7,z,d,"mangrove")
for y,wall,out,stations in [(7,11,10,[13,17,29,33]),(7,27,28,[13,17,29,33]),
                             (17,24,25,[17,29]),(17,14,13,[17,29]),(26,16,15,[20,26])]:
    for a in stations:
        p(a,y+2,out,pendant)
for a in (8,38):
    for z in (15,19,23):
        p(a,9,z,pendant)
# Foundation and veranda soffits. Short stone drums carry the outer red columns.
for a in (8,12,16,19,27,30,34,38):
    for b in (9,29):
        b0=10 if b==9 else 28
        if a in (19,27) and b==29:
            continue
        up(a,b0,7,10,red)
        p(a,7,b0,bricks)
        p(a,10,b0,bronze)
        zb(a,11,min(b,b0),max(b,b0),red)
        p(a,10,b,axis(black,"z"))
        for s,d in [(-1,E),(1,W)]:
            p(a+s,10,b,stair("mangrove",d,True))
        if a in (8,16,30,38):
            p(a,9,b,pendant)
for a in (7,39):
    for b in (13,17,21,25):
        up(a,b,7,10,red)
        p(a,7,b,bricks)
        p(a,10,b,bronze)
        p(a,9,b+1,pendant)
        p(a,10,b+1,axis(black,"z"))
for b in (9,29):
    xb(6,40,11,b,red)
for a in (6,40):
    zb(a,11,8,30,red)
# Main approach and matching low stone balustrades.
box(19,7,30,27,8,30,None)
for k in range(6):
    z=36-k
    box(20,0,z,26,k,z,bricks)
    box(20,k+1,z,26,k+1,z,stair("polished_andesite",N))
    for x in (19,27):
        up(x,z,0,k+1,bricks)
        p(x,k+1,z,ivory)
        p(x,k+2,z,fence)
        if k in (0,3,5):
            p(x,k+2,z,red)
            p(x,k+3,z,torch)
box(19,1,30,27,5,30,rock)
for a in (19,27):
    up(a,30,7,10,red)
    p(a,7,30,"chiseled_tuff_bricks")
    p(a,10,30,bronze)
    p(a,11,30,axis(red,"z"))
    p(a,10,31,axis(black,"z"))
    p(a,9,31,pendant)
xb(19,27,11,30,red)


# Slate, white fascia and red eaves. Each run below specifies its actual
# endpoints, height and section. No geometry is inferred from the rooms.
part="roof"
def frame(x,z,X,Z,y,b):
    box(x,y,z,X,y,z,b)
    box(x,y,Z,X,y,Z,b)
    box(x,y,z+1,x,y,Z-1,b)
    box(X,y,z+1,X,y,Z-1,b)

def courses(x,z,X,Z,y,s):
    box(x+1,y,z,X-1,y,z,stair(s,S))
    box(x+1,y,Z,X-1,y,Z,stair(s,N))
    box(x,y,z+1,x,y,Z-1,stair(s,E))
    box(X,y,z+1,X,y,Z-1,stair(s,W))
    for a,b,d,shape in [(x,z,S,"outer_left"),(X,z,S,"outer_right"),
                        (x,Z,N,"outer_right"),(X,Z,N,"outer_left")]:
        p(a,y,b,stair(s,d,False,shape))

# Broad hip wrapping the main hall, from the low tips to the second gallery.
frame(3,5,43,33,11,half(edge,True))
frame(4,6,42,32,11,ivory)
frame(4,6,42,32,12,half(tile))
frame(5,7,41,31,11,scarlet)
frame(5,7,41,31,12,slate)
frame(6,8,40,30,12,slate)
courses(6,8,40,30,13,tile)
frame(7,9,39,29,12,dark)
frame(7,9,39,29,13,slate)
frame(7,9,39,29,14,half(tile))
frame(8,10,38,28,13,dark)
frame(8,10,38,28,14,slate)
frame(9,11,37,27,14,slate)
courses(9,11,37,27,15,tile)
frame(10,12,36,26,15,slate)
frame(10,12,36,26,16,half(tile))
frame(11,13,35,25,15,black)
box(11,16,13,11,16,25,rim)
box(35,16,13,35,16,25,rim)
# Middle roof is more sharply pitched. Inner brick bands close the underside.
frame(9,10,37,28,20,half(edge,True))
frame(10,11,36,27,20,ivory)
frame(10,11,36,27,21,half(tile))
frame(11,12,35,26,20,scarlet)
frame(11,12,35,26,21,slate)
frame(12,13,34,25,21,slate)
courses(12,13,34,25,22,tile)
frame(13,14,33,24,22,slate)
courses(13,14,33,24,23,tile)
frame(14,15,32,23,23,slate)
courses(14,15,32,23,24,tile)
box(15,24,15,15,24,23,slate)
box(31,24,15,31,24,23,slate)
for a in (15,31):
    box(a,25,15,a,25,23,half(tile))
# Layered irimoya at the summit. Change from hips to two gable walls
# at y=33. Their glazed triangles overlook the two gardens.
frame(12,12,34,26,29,half(edge,True))
frame(13,13,33,25,29,ivory)
frame(13,13,33,25,30,half(tile))
frame(14,14,32,24,29,scarlet)
frame(14,14,32,24,30,slate)
frame(15,15,31,23,30,slate)
courses(15,15,31,23,31,tile)
frame(16,16,30,22,31,slate)
courses(16,16,30,22,32,tile)
for z,h,d in [(17,33,S),(18,34,S),(20,34,N),(21,33,N)]:
    box(14,h-1,z,32,h-1,z,slate)
    box(14,h,z,32,h,z,stair(tile,d))
    for a in (14,32):
        p(a,h-1,z,stair(edge,d,True))
        p(a,h,z,stair(edge,d))
for a in (16,30):
    box(a,32,17,a,33,21,plaster)
    box(a,33,18,a,34,20,ivory)
    up(a,19,32,34,light)
    zb(a,32,17,21,red)
    x=15 if a==16 else 31
    for z in (17,18,20,21):
        p(x,33 if z in (18,20) else 32,z,red)
    p(x,34,19,au)
    p(x,33,19,black)
    p(x,31,19,rim)
    p(x,32,19,torch)
box(14,34,19,32,35,19,rim)
box(14,36,19,32,36,19,half(edge))
for x,s in [(14,-1),(32,1)]:
    p(x,35,19,bronze)
    p(x,36,19,au)
    p(x+s,36,19,stair("waxed_cut_copper",W if s==-1 else E,True))
    p(x+s,37,19,au)
    p(x+s,38,19,"waxed_lightning_rod")
    p(x,37,19,torch)
    p(x-s,36,19,stair(edge,W if s==-1 else E))
    p(x+2*s,37,19,stair("waxed_cut_copper",E if s==-1 else W))
# Inner attic floors are lined in wood. Keep the high volume above the
# gallery; light wells are embedded under the ridge.
box(9,12,11,37,13,27,wood)
box(10,14,12,36,14,26,dark)
box(12,15,13,34,15,25,wood)
box(13,21,14,33,21,24,wood)
box(14,22,15,32,22,23,dark)
box(15,23,15,31,23,23,dark)
box(16,24,15,30,24,23,wood)
box(16,30,16,30,30,22,wood)
for x in (18,23,28):
    for z in (18,20):
        p(x,30,z,light)
for x in (17,20,26,29):
    zb(x,31,16,22,timber)
    zb(x,32,17,21,red)
    zb(x,33,18,20,timber)

# Corner tiles: raised diagonal hips, scrolled eaves and hanging copper bells.
# The shape turns back up over five tiles at either end of each eave.
for xa,xb0,za,zb0,h in [(3,43,5,33,11),(9,37,10,28,20),(12,34,12,26,29)]:
    for x,sx in ((xa,1),(xb0,-1)):
        for z,sz in ((za,1),(zb0,-1)):
            def tip(i,j,dy,b):
                p(x+sx*i,h+dy,z+sz*j,b)
            for i in (0,1):
                for j in (0,1):
                    tip(i,j,0,None)
            for i,j,dy in [(0,0,2),(0,1,1),(1,0,1),(1,1,1),(2,0,1),(0,2,1)]:
                tip(i,j,dy,rim if i*j==0 else ivory)
            for i in (2,3,4):
                tip(0,i,0,half(edge,True))
                tip(i,0,0,half(edge,True))
            for i in (3,4):
                tip(i,0,1,half(edge))
                tip(0,i,1,half(edge))
            for i,j in [(1,1),(1,2),(2,1),(2,2),(2,3),(3,2)]:
                tip(i,j,1,slate)
                tip(i,j,2,half(tile))
            tip(0,0,1,half(edge,True))
            tip(0,0,3,bronze)
            tip(-1,0,3,stair(edge,E if sx==1 else W,True))
            tip(0,-1,3,stair(edge,S if sz==1 else N,True))
            tip(-1,-1,3,rim)
            tip(-1,-1,4,half("waxed_cut_copper"))
            tip(0,0,4,torch)
            for i,k in [(1,3),(2,3),(3,3),(4,4)]:
                tip(i,i,k-1,rim)
                tip(i,i,k,half(edge))
            for i,j in [(0,1),(1,0)]:
                tip(i,j,2,half(edge))
            tip(5,5,4,half(edge) if h==11 else rim)
            if h==11:
                tip(6,6,5,half(edge))
                tip(7,7,5,half(edge))
            tip(1,1,0,red)
            tip(1,1,-1,chain)
            tip(1,1,-2,pendant)
            for i,j in ((1,3),(3,1)):
                tip(i,j,-1,half("mangrove",True))
# Ridge battens and a rhythm of vermilion rafter tails under every skirt.
for lo,hi,front,back,y in [(3,43,5,33,11),(9,37,10,28,20),(12,34,12,26,29)]:
    for x in range(lo+4,hi-2,2):
        for z,v in ((front,1),(back,-1)):
            p(x,y-1,z+v,half("mangrove",True))
            p(x,y-1,z+2*v,axis(red,"z"))
    for z in range(front+4,back-2,2):
        for x,s in ((lo,1),(hi,-1)):
            p(x+s,y-1,z,half("mangrove",True))
            p(x+2*s,y-1,z,axis(red,"x"))
# Swept curved entrance gable, alternating full and half rises.
for u,high in [(0,17),(1,17),(2,16),(3,15),(4,14),(5,14),(6,13),(7,13),(8,14)]:
    for x in {23-u,23+u}:
        side=E if x<23 else W
        for z in rr(27,33):
            if z<=30 and (at(x,high,z) or at(x,high+1,z)):
                continue
            start={33:12,32:12,31:13,30:14,29:14,28:15,27:16}[z]
            up(x,z,start,high-1,dark)
            p(x,high,z,slate if u in (0,1,4,6,8) else stair(tile,side))
        up(x,33,12,high-1,plaster)
        if u in (0,3,7):
            up(x,33,12,high-1,red)
        p(x,high-1,34,ivory)
        p(x,high,34,rim if u in (0,1,4,6,8) else stair(edge,side))
        p(x,high-2,34,stair("mangrove",side,True))
        p(x,12,33,axis(red,"x"))
        if u<=2:
            p(x,high+1,34,half(edge))
for x in (21,25):
    up(x,33,13,14,light)
    p(x,13,34,"dark_oak_fence")
    p(x,14,34,"dark_oak_fence")
for x in (20,26):
    p(x,12,34,bronze)
    p(x,11,34,chain)
    p(x,10,34,pendant)
p(23,14,34,au)
p(23,13,34,bronze)
p(23,15,34,light)
xb(16,30,11,33,black)
xb(20,26,12,34,red)
# A small triangular gable and its north twin, under the upper gallery.
for z,sgn in ((28,1),(10,-1)):
    for i,h in [(0,26),(1,25),(2,24),(3,23),(4,22),(5,22)]:
        for x in {23-i,23+i}:
            d=E if x<23 else W
            for dist in (0,1,2):
                v=z-sgn*dist
                up(x,v,21+dist,h-1,plaster if not dist else wood)
                if h>=21+dist:
                    p(x,h,v,stair(tile,d) if i else rim)
            p(x,h-1,z+sgn,stair(edge,d,True) if i else rim)
            p(x,h,z+sgn,stair(edge,d) if i else rim)
            p(x,21,z,axis(red,"x"))
            if i==1:
                up(x,z,22,23,light)
                up(x,z+sgn,22,23,fence)
            if i==0:
                up(x,z,22,25,red)
                p(x,23,z+sgn,au)
                p(x,27,z+sgn,half("waxed_cut_copper"))
    xb(19,27,20,z,black)
    for a in (20,26):
        p(a,19,z,pendant)
# Paired offset gables on the back of the broad roof.
for mid in (13,33):
    for k,h in [(0,17),(1,16),(2,15),(3,14),(4,13)]:
        for x in {mid-k,mid+k}:
            d=E if x<mid else W
            for z in (6,7,8,9,10,11):
                if h>{6:11,7:12,8:13,9:13,10:14,11:15}[z]:
                    up(x,z,12+(z-6)//2,h-1,ivory if z==6 else dark)
                    p(x,h,z,stair(tile,d) if k else rim)
            p(x,h-1,5,stair(edge,d,True) if k else rim)
            p(x,h,5,stair(edge,d) if k else rim)
            if k==1:
                up(x,6,13,14,light)
                p(x,13,5,fence)
    up(mid,6,12,16,red)
    xb(mid-3,mid+3,12,6,red)
    p(mid,15,5,au)
    p(mid,18,5,half("waxed_cut_copper"))


# Cap the side gables and tuck the projecting floor border behind two tile lips.
for a in (16,30):
    for z,d in [(17,S),(21,N)]:
        p(a,33,z,stair(edge,d))
    for z,d in [(18,S),(20,N)]:
        p(a,34,z,stair(edge,d))
for z,d in [(14,S),(24,N)]:
    box(15,23,z,31,23,z,slate)
    box(15,24,z,31,24,z,stair(tile,d))
for z in (15,23):
    box(16,24,z,30,24,z,rim)
for x in (18,28):
    for z,h in [(17,33),(18,34),(20,34),(21,33)]:
        p(x,h,z,stair(tile,S if z<19 else N))
# Central crest over the highest balcony.
for i,h in [(0,35),(1,34),(2,33),(3,32),(4,31)]:
    for x in {23-i,23+i}:
        d=E if x<23 else W
        for z,k in [(25,31),(24,31),(23,32),(22,33)]:
            if k<=h:
                up(x,z,k,h-1,ivory if z==25 else dark)
                p(x,h,z,stair(tile,d) if i else rim)
        p(x,h-1,26,stair(edge,d,True) if i else rim)
        p(x,h,26,stair(edge,d) if i else rim)
xb(19,27,30,25,red)
up(23,25,31,34,red)
p(23,32,26,au)
p(23,36,26,half("waxed_cut_copper"))
for x in (22,24):
    p(x,31,25,light)
    p(x,32,25,bronze)
for x in (17,29):
    p(x,31,17,torch)
# Floors and supporting beams.
part="shell"
for a in (10,16,20,26,30,36):
    zb(a,5,10,28,timber)
for z in (14,22,26):
    xb(8,38,5,z,timber)
for x in (32,37):
    p(x,5,14,None)
for x in (16,30):
    for z in (10,14,17,21,25,28):
        up(x,z,1,4,timber)
        p(x,1,z,"polished_tuff")
        p(x,4,z,red)
for x in (11,17,21,25,31,35):
    zb(x,11,12,26,timber)
for z in (15,20,24):
    xb(10,36,11,z,timber)
for z in (16,22):
    xb(15,31,21,z,timber)
for x in (20,26):
    zb(x,30,17,21,timber)
for x,z,X,Z,h in [(10,12,16,17,6),(10,19,16,26,6),(19,12,26,15,6),
                  (19,21,26,26,6),(31,12,36,18,6),(31,19,36,26,6),
                  (21,15,25,23,16),(26,16,31,23,16),(18,17,28,21,25)]:
    panel(x,z,X,Z,h)
# Three independent flights. The return runs have their own landings and
# continuous walls up through the attic between each pair of roof levels.
box(17,1,17,18,9,22,None)
for k in range(6):
    z=22-k
    box(17,1,z,18,k,z,wood)
    box(17,k+1,z,18,k+1,z,stair("spruce",N))
    for a in (16,19):
        up(a,z,1,k+1,timber)
        p(a,k+2,z,"dark_oak_fence")
box(17,6,21,18,6,22,wood)
for a in (16,19):
    box(a,7,17,a,7,21,fence)
    for b in (17,21):
        p(a,7,b,red)
        p(a,8,b,torch)
box(17,7,21,18,7,21,fence)
box(17,6,16,18,6,16,wood)
p(19,4,20,"chiseled_tuff_bricks")
box(25,11,15,31,16,23,dark)
box(26,7,16,30,16,22,None)
box(26,11,16,30,11,17,wood)
for x in (26,27):
    box(x,16,20,x,16,22,wood)
    p(x,11,22,wood)
for a in [26,27,29,30]:
    for k in range(5):
        rising=a<=27
        z=22-k if rising else 18+k
        y=(7 if rising else 12)+k
        up(a,z,7,y-1,timber if k in (0,4) else wood)
        p(a,y,z,stair("spruce",N if rising else S))
box(28,7,18,28,16,22,red)
box(28,7,16,28,10,17,timber)
for x in [26,30]:
    up(x,16,7,10,black)
    p(x,11,16,bronze)
for x in [26,27,28]:
    box(x,17,16,x,17,19,fence)
box(26,16,16,28,16,19,wood)
box(29,16,16,30,16,17,wood)
box(29,17,17,30,17,17,fence)
box(26,17,20,28,17,20,fence)
box(28,17,21,28,17,22,fence)
# Narrow attic stair screens and a pair of lantern niches.
for x in (25,31):
    for z in (16,18,20,22):
        up(x,z,11,15,red)
        p(x,13,z,light)
        p(x,10,z,black)
        up(x,z,7,9,red)
for x in range(26,31):
    up(x,15,11,15,red if x%2==0 else plaster)
    p(x,13,15,light if x%2 else red)
for x in (26,28,30):
    p(x,17,16,red)
    p(x,18,16,torch)
p(28,17,22,red)
p(28,18,22,torch)
# Guard the opening next to the outside wall, leaving the southern landing free.
box(31,17,16,31,17,22,fence)
box(25,17,16,25,17,20,fence)
# West stairs from the library to the summit.
box(15,21,15,21,24,22,dark)
box(16,17,16,20,24,21,None)
box(16,21,16,20,21,16,wood)
box(16,21,21,17,21,21,wood)
for k in range(5):
    box(16,17,21-k,17,16+k,21-k,wood)
    box(16,17+k,21-k,17,17+k,21-k,stair("spruce",N))
for k in range(4):
    box(19,17,17+k,20,21+k,17+k,wood)
    box(19,22+k,17+k,20,22+k,17+k,stair("spruce",S))
box(18,17,17,18,24,21,red)
box(16,17,16,20,20,16,black)
# Route passes underneath the north wall of the lookout.
box(16,22,16,20,24,16,None)
for a in (16,18,20):
    up(a,15,21,24,red)
    p(a,23,15,light)
for a in (15,21):
    for b in (17,19,21):
        up(a,b,17,24,red)
        p(a,20,b,light)
        p(a,23,b,light)
for a in (18,21):
    box(a,26,17,a,26,20,fence)
    p(a,26,20,red)
    p(a,27,20,torch)
# The beacon is embedded in a four-tier metal foundation. All upper
# floor penetrations remain closed with transparent glass.
for r in (4,3,2,1):
    box(23-r,2-r,19-r,23+r,2-r,19+r,"iron_block")
for a,b in [(1,0),(-1,0),(0,1),(0,-1)]:
    p(23+2*a,1,19+2*b,stair("polished_tuff",{(1,0):W,(-1,0):E,(0,1):N,(0,-1):S}[a,b]))
for x,z in ((21,17),(25,17),(21,21),(25,21)):
    up(x,z,1,4,red)
    p(x,1,z,bricks)
    p(x,4,z,bronze)
    p(x,3,z,light)
for y in (6,11,16,21,25,30):
    for x,z in [(22,19),(24,19),(23,18),(23,20)]:
        p(x,y,z,bronze,"roof" if y in (11,21,30) else "shell")
for y in range(3,37):
    p(23,y,19,"yellow_stained_glass" if y in (3,6,16,25,35) else "glass","roof" if y>=30 else "shell")
p(23,2,19,"beacon")
p(23,36,19,"yellow_stained_glass","roof")
# The shrine room and the two store rooms below it.
part="block"
room("kura","西仓与周转台",8,1,10,15,5,21)
room("unload","西门卸货间",8,1,22,15,5,28)
room("passage","下界门厅",16,1,10,30,5,15)
room("beacon","金光柱信标殿",20,1,16,29,5,22)
room("up","通往大殿的内阶",16,1,16,19,5,22)
room("crossing","南侧通廊",16,1,23,30,5,28)
room("kilns","东侧熔炼工坊",31,1,10,38,5,21)
room("forge","东门锻造间",31,1,22,38,5,28)
def large(a,h,c,d):
    dx,dz=directions[d]
    p(a,h,c,f"chest[facing={d},type=left]")
    p(a-dz,h,c+dx,f"chest[facing={d},type=right]")

for h in (1,2,3):
    for z in (10,12,14,16,20):
        large(8,h,z,E)
        large(15,h,z+1,W)
    for x,d in [(11,S),(12,S),(13,S)]:
        cask(x,h,10,d)
    for z in (11,13,15):
        cask(16,h,z,E)
for z in (12,16,20):
    for x in (10,13):
        suspended(x,z,4,6)
for x in (9,10,11,12,13,14):
    cask(x,1,24,N)
    p(x,2,24,{9:"crafting_table",10:"stonecutter[facing=south]",11:torch,12:"smithing_table",13:"crafting_table",14:face("ender_chest",S)}[x])
for x in (8,15):
    for z in (26,27,28):
        cask(x,1,z,E if x==8 else W)
        cask(x,2,z,E if x==8 else W)
    p(x,3,27,torch)
runner(10,26,13,28,1,"green","lime")
for x in (11,14):
    suspended(x,27,4,6)
# Two banks of three furnaces. Hopper outputs point down, fuel goes in
# from the south, high input barrels take the raw materials.
for x,d in [(38,W),(31,E)]:
    for z,unit in [(10,"furnace"),(12,"blast_furnace"),(14,"smoker")]:
        cask(x,1,z,d)
        p(x,2,z,face("hopper","down"))
        p(x,3,z,face(unit,d))
        p(x,4,z,face("hopper","down"))
        cask(x,5,z,d)
        up(x,z+1,1,2,bricks)
        p(x,3,z+1,face("hopper",N))
        cask(x,4,z+1,d)
        p(x,5,z+1,bronze)
    for z in (16,17,20,21):
        cask(x,1,z,d)
        cask(x,2,z,d)
        p(x,3,z,face("spruce_shelf",d))
for x in (33,36):
    for z in (11,15,20):
        suspended(x,z,4,6)
for z,item in enumerate(["smithing_table","anvil","grindstone[facing=west]","stonecutter[facing=west]","crafting_table","loom"],22):
    p(38,1,z,item)
    p(38,3,z,face("dark_oak_shelf",W))
box(34,0,23,35,0,24,"sea_lantern")
box(34,1,23,35,1,24,"water_cauldron[level=3]")
for x in (31,36):
    for z in (23,27):
        suspended(x,z,4,6)
p(31,1,25,face("ender_chest",E))
p(31,1,26,"crafting_table")
runner(32,26,35,28,1,"red","brown")
# Portal arch uses only obsidian on the inner rim. Leave it unlit.
for a in rr(20,26):
    for y in rr(0,5):
        p(a,y,10,"obsidian" if a in (20,26) or y in (0,5) else None)
for a in (19,27):
    up(a,10,1,5,rim)
    p(a,3,10,"gilded_blackstone")
    up(a,11,1,2,"crying_obsidian")
    p(a,3,11,"soul_lantern")
for a in (20,26):
    p(a,4,11,stair(edge,W if a==20 else E,True))
    p(a,5,11,bronze)
xb(21,25,5,11,black)
runner(21,11,25,13,1,"purple","magenta")
for a in (18,22,24,28):
    suspended(a,14,4,6)
for x in (20,23,26):
    for z in (24,28):
        suspended(x,z,4,6)
for x,z in [(17,25),(29,17),(29,21),(29,25),(19,15),(20,22)]:
    suspended(x,z,4,5 if at(x,5,z) else 6)
for x in (20,21,22,24,25,26):
    cask(x,1,28,N)
    p(x,2,28,black if x in (20,26) else face("mangrove_shelf",N))
    if x in (20,26):p(x,3,28,torch)
p(23,1,28,"crafting_table")
p(23,2,28,face("ender_chest",N))
for x in (21,25):
    p(x,0,25,light)
runner(20,24,26,26,1,"black","red")


# Final cut through the top landing. Both upper galleries have space
# between the shoji wall and the railing, all the way around the house.
part="shell"
box(19,25,17,20,25,19,None)
for y,x,z,X,Z in [(16,12,12,34,26),(25,15,14,31,24)]:
    for a,c in product(rr(x,X),rr(z,Z)):
        if x<a<X and z<c<Z:
            if c in (z+1,Z-1) or (y==25 and a in (16,30)):
                box(a,y+1,c,a,y+2,c,None)
        else:
            p(a,y,c,axis(black,"x" if c in (z,Z) else "z"))
            p(a,y+1,c,fence)
    for a in (x,X):
        for c in (z,Z):
            p(a,y+1,c,red)
            p(a,y+2,c,torch)
    for c in (z,Z):
        for a in (19,27):
            p(a,y+1,c,red)
            p(a,y+2,c,torch)
part="block"
room("front","大殿玄关与光井",19,7,16,24,10,26)
room("kitchen","西厨与取水池",10,7,12,15,10,17)
room("irori","围炉茶间",10,7,19,15,10,26)
room("guest","北侧客卧",16,7,12,28,10,15)
room("stair_a","大殿西内阶",16,7,16,18,10,26)
room("stair_b","通往药阁的折返梯",25,7,16,30,15,23)
room("library","东翼书斋与附魔室",31,7,12,36,10,18)
room("bath","东翼汤屋",31,7,20,36,10,26)
room("engawa","一层外廊",7,7,28,39,10,29)
room("lab","酿造药阁",22,17,15,25,20,21)
room("atelier","制图回廊",15,17,22,31,20,23)
room("gallery","望庭栏廊",13,17,25,33,19,25)
room("upper_stair","天守内阶",16,17,16,18,24,22)
room("sleep","天守主卧",22,26,17,28,29,21)
room("view","顶层回廊",16,26,23,30,28,23)

# The genkan has backlit paper screens and copper inlay.
runner(21,21,24,26,7,"red","white")
for x,z in [(21,22),(24,22),(21,25),(24,25),(22,16),(24,16)]:
    p(x,6,z,light)
for x in (19,26):
    cask(x,7,26,N)
    p(x,8,26,face("ender_chest",N) if x==19 else "crafting_table")
for x,z in [(20,23),(25,24),(20,17),(24,17),(28,25)]:
    suspended(x,z,9,11)
for x in (21,25):
    for z in (18,20):
        p(x,7,z,"chiseled_tuff_bricks")
        p(x,8,z,torch)
for x in (22,24):
    p(x,7,19,half("mangrove"))
    p(x,10,19,half("mangrove",True))
for x in (19,26):
    for z in (23,26):
        p(x,10,z,axis(black,"x"))
for x in (10,13,16,19,26,30,33,36):
    for z in (12,26):
        if at(x,10,z) is None:
            p(x,10,z,axis(timber,"z"))

# Screened twin guest alcoves, leaving the north passage on the main axis.
for x in (16,20,25,29):
    up(x,15,7,10,red)
for x in (17,18,26,27):
    p(x,7,13,face("white_bed" if x<=18 else "red_bed",N))
for x in (16,19,25,28):
    cask(x,7,12,S)
    p(x,8,12,torch)
for x in (17,18,26,27):
    up(x,15,7,8,"bookshelf")
    p(x,9,15,face("dark_oak_shelf",S))
for x in (21,24):
    p(x,7,12,"decorated_pot")
    p(x,8,12,bloom)
for x in (17,23,27):
    suspended(x,14,10,11)

# West kitchen, water well, dining hearth and low tea table.
for a,b in enumerate(["smoker","smoker","furnace","crafting_table","barrel","barrel"],10):
    p(a,7,12,b if b=="crafting_table" else face(b,S))
    if a<13:
        p(a,9,12,stair("polished_tuff",N,True))
        p(a,10,12,bricks)
    else:
        cask(a,10,12,S)
pot(14,8,12,"fern")
box(10,5,14,11,5,15,"sea_lantern")
box(10,6,14,11,6,15,"water")
for x in (12,13,14):
    cask(x,7,17,N)
p(12,8,17,"cake")
p(14,8,17,torch)
p(12,7,14,"water_cauldron[level=3]")
for x,z in [(13,14),(11,17),(15,19),(14,25),(11,23)]:
    suspended(x,z,9,11)
for x in (10,15):
    up(x,18,7,10,black)
    p(x,9,18,bronze)
xb(10,15,10,18,red)
for x in (11,14):
    up(x,18,7,8,"bookshelf")
    pot(x,9,18,"azalea_bush")
for x in rr(11,14):
    for z in rr(20,23):
        if x in (11,14) or z in (20,23):
            p(x,7,z,half("dark_oak"))
        else:
            p(x,6,z,"polished_blackstone")
            p(x,7,z,"campfire[lit=true]" if z==21 else "polished_andesite_slab")
for x in (12,13):
    p(x,10,21,bricks)
    p(x,9,21,chain)
    p(x,8,21,"iron_bars")
    p(x,7,24,"red_carpet")
    p(x,7,19,"red_carpet")
for x in (10,11,12,13,14):
    p(x,7,26,half("spruce",True))
pot(10,8,26,"bamboo")
p(12,8,26,"flower_pot")
p(14,8,26,"red_candle[candles=3,lit=true]")

# East library: 15 normal bookshelves, with the gap at the south.
for a,c in product(rr(32,36),rr(13,17)):
    if max(abs(a-34),abs(c-15))!=2 or (a,c)==(34,17): continue
    p(a,7,c,"bookshelf")
    if c==13 or (a in (32,36) and c<=15):
        p(a,8,c,"bookshelf")
p(34,7,15,"enchanting_table")
p(34,6,15,"crying_obsidian")
for x in (32,36):
    p(x,8,17,"soul_lantern")
    p(x,9,13,torch)
p(31,7,13,"anvil")
p(31,7,14,face("grindstone",W))
p(36,7,18,face("ender_chest",W))
for x,z in [(33,12),(34,18),(30,13),(30,18)]:
    if at(x,10,z) is None and at(x,9,z) is None:
        suspended(x,z,9,11)
for a in (31,33,36):
    up(a,19,7,10,black)
    p(a,9,19,bronze)
for a in (34,35):
    up(a,19,7,9,plaster)
    p(a,8,19,mist)
xb(31,36,10,19,red)
# Onsen tub has a solid floor and a full-block rim at water level.
box(32,5,21,35,5,24,"prismarine_bricks")
box(32,6,21,35,6,24,"water")
for a in (32,35):
    for b in (21,24):
        p(a,5,b,light)
for z in (23,24):
    p(36,7,z,stair("spruce",E))
for z in (18,20,22):
    up(31,z,7,9,None)
suspended(31,23,9,11)
p(36,7,25,"decorated_pot")
p(36,8,25,sprig)
suspended(36,23,9,11)
for x in (32,33,34,35):
    cask(x,7,26,N)
p(32,8,26,torch)
pot(35,8,26)
suspended(29,26,9,11)

# Upper apothecary and gallery. The fly stair turns over a lit shelf wall.
for a in rr(22,25):
    cask(a,17,15,S)
    p(a,18,15,"brewing_stand" if a!=24 else "water_cauldron[level=3]")
for z in (17,18,20):
    cask(22,17,z,E)
    p(22,18,z,"water_cauldron[level=3]" if z==18 else face("spruce_shelf",E))
p(25,17,16,None)
for a in (22,24):
    p(a,20,19,pendant)
    suspended(a,16,19,21)
for x in (26,27,28):
    p(x,16,15,"soul_sand")
    p(x,17,15,"nether_wart[age=3]")
for x,z in [(16,23),(20,23),(23,22),(27,23),(30,23),(16,16),(30,16)]:
    if not at(x,20,z) and not at(x,19,z):
        suspended(x,z,20,21)
for a,b in [(19,"cartography_table"),(20,"fletching_table"),(21,"loom")]:
    p(a,17,22,b)
p(19,18,22,torch)
p(21,18,22,"potted_bamboo")
for x in (26,27):
    cask(x,17,21,S)
    p(x,18,21,face("mangrove_shelf",S))
p(24,17,22,"red_carpet")
for z in (19,21):
    p(31,19,z,light)
    up(31,z,20,20,red)
    up(31,z,17,18,red)
# Double bed faces the rising sun, with a cabinet and a reading window.
for z in (18,19):
    p(27,26,z,face("red_bed",E))
    xb(26,28,29,z,red)
for z in (17,20):
    p(28,26,z,"bookshelf" if z==17 else face("barrel",W))
    p(28,27,z,torch)
    up(26,z,26,28,"dark_oak_fence")
    xb(26,28,29,z,timber)
for x,z,s in [(22,17,"jukebox"),(23,17,"bookshelf"),(24,17,"crafting_table"),
             (25,17,face("ender_chest",S)),(28,21,"bookshelf")]:
    p(x,26,z,s)
pot(22,27,17,"blue_orchid")
p(23,27,17,torch)
p(28,27,21,face("lectern",W))
runner(24,18,25,20,26,"red","orange")
for x in (22,25):
    suspended(x,21,28,30)
for x,z in [(18,18),(20,16),(26,16),(30,19),(16,19)]:
    if at(x,29,z) and not at(x,28,z):
        p(x,28,z,pendant)


# Courtyard and precinct wall. Ground-level service paths skirt both sides.
room("fields","北庭水田",2,1,1,16,4,7)
room("yard","后门与农具廊",17,1,1,29,4,8)
room("stable","东北双栏马厩",30,1,2,43,5,7)
room("garden","松影枯山水",2,1,33,17,6,44)
room("pond","枫溪池畔",29,1,33,44,6,44)
room("gate","鸟居参道",18,1,37,28,8,46)
room("main_stair","御殿石阶",19,1,30,27,8,37)
part="shell"
for i in rr(0,46):
    for a,b,ax in [(i,0,"x"),(i,46,"x"),(0,i,"z"),(46,i,"z")]:
        if b in (0,46) and 21<=a<=25:
            continue
        p(a,0,b,bricks)
        p(a,1,b,rock[0] if ax=="x" else "polished_tuff")
        p(a,2,b,plaster)
        p(a,3,b,half(tile))
        if i%6==0 or i==46 or b in (0,46) and i in (20,26):
            up(a,b,1,2,red)
            p(a,3,b,rim)
            p(a,4,b,torch)
for x in rr(21,25):
    for z in (0,46):
        p(x,1,z,face("dark_oak_fence_gate",S))
for x in (20,26):
    up(x,0,1,4,red)
    p(x,4,0,bronze)
xb(19,27,5,0)
box(18,6,0,28,6,0,half(tile))
# Torii: two-tier lintel, floating ends, centre tablet and shimenawa lights.
for x in (18,28):
    up(x,43,0,1,bricks)
    up(x,43,2,7,red)
    p(x,2,43,black)
    p(x,6,43,bronze)
    for z,d in ((42,S),(44,N)):
        p(x,1,z,stair("polished_tuff",d))
        p(x,4,z,axis(red,"z"))
        p(x,3,z,pendant)
    for dx in (-1,1):
        p(x+dx,1,43,stair("polished_tuff",E if dx==-1 else W))
xb(16,30,5,43,red)
xb(15,31,7,43,red)
up(23,43,5,7,black)
p(23,6,44,au)
p(23,5,44,bronze)
p(23,6,42,light)
for x in (19,20,21,22,24,25,26,27):
    p(x,4,43,half("dark_oak",True))
for x in (20,22,24,26):
    p(x,4,43,"dark_oak_fence")
    p(x,3,43,"waxed_copper_lantern[hanging=true]")
part="roof"
for x in rr(14,32):
    u=abs(x-23)
    p(x,8,43,rim if u<8 else stair(edge,E if x>23 else W))
    for z,d in ((42,S),(44,N)):
        p(x,8,z,half(edge) if u<7 else stair(edge,d))
    if u>=8:
        p(x,7,43,scarlet)
        p(x,9,43,half(edge) if u==8 else bronze)
for x in (13,33):
    p(x,9,43,stair(edge,E if x<23 else W,True))
# A simple, layered lean-to for the paddocks, deliberately low under the eaves.
for z,y,s in [(0,6,half(tile)),(1,6,slate),(2,6,stair(tile,N)),(3,5,slate),(4,5,stair(tile,N)),(5,4,half(edge,True))]:
    box(29,y,z,44,y,z,s)
box(29,5,1,44,5,2,dark)
box(29,4,3,44,4,4,wood)
part="block"
for b in [1,7]:
    box(30,1,b,43,1,b,"spruce_fence")
for a in [30,36,43]:
    box(a,1,1,a,1,7,"spruce_fence")
    for b in (1,4):
        up(a,b,1,4,timber)
        p(a,1,b,bricks)
    p(a,1,7,black)
    p(a,2,7,torch)
for x in (32,33,41,42):
    p(x,1,7,face("spruce_fence_gate",S))
for x in (32,39):
    box(x,0,2,x+2,0,5,["coarse_dirt","podzol",turf])
    p(x,1,3,"hay_block")
    p(x+2,1,3,"water_cauldron[level=3]")
    p(x+1,3,4,pendant)
for a in (27,28):
    cask(a,1,2,S)
    p(a,2,2,torch)
# Four plots with waterlogged paths. Each row can be harvested from a walk.
for a,c in product(rr(2,16),rr(1,7)):
    if a in (2,9,16) or c==4:
        p(a,0,c,"spruce_slab[type=top,waterlogged=true]" if c==4 else wood)
    else:
        s=("wheat" if a<9 else "beetroots") if c<4 else ("carrots" if a<9 else "potatoes")
        p(a,0,c,"farmland[moisture=7]")
        p(a,1,c,s+("[age=3]" if s=="beetroots" else "[age=7]"))
for a in (2,9,16):
    for z in (1,7):
        p(a,1,z,black)
        p(a,2,z,torch)
for a in (5,12):
    for z in (1,7):
        p(a,1,z,light)
        p(a,2,z,half("spruce"))
        p(a,0,z,wood)
for x in (5,12):
    p(x,0,4,"sea_lantern")
    p(x,1,4,"yellow_carpet")
for z in (1,2,3):
    cask(18,1,z,E)
    p(19,1,z,"composter")
p(18,2,3,torch)
# White gravel raked in ripples around three rock islands.
for a,c in product(rr(2,17),rr(34,44)):
    if ((a-9)/8.3)**2+((c-39)/5.6)**2<1:
        dist=round(((a-8)**2+1.8*(c-39)**2)**.5)
        p(a,-1,c,"stone")
        p(a,0,c,"smooth_sandstone" if dist%3 else "calcite")
for a,c,h in ((5,40,2),(6,40,3),(7,40,1),(13,36,2),(14,36,1),(13,37,1),(12,42,1),(13,42,2),(13,41,1)):
    up(a,c,1,h,["andesite","tuff","mossy_cobblestone","stone"])
    p(a,h+1,c,choice(["moss_carpet",half("andesite"),half("tuff")]))
for x,z in [(4,40),(5,41),(6,41),(8,40),(12,36),(14,37),(11,42),(14,42)]:
    p(x,0,z,"moss_block")
    p(x,1,z,choice([sprig,"fern","azalea"]))
# Water-lily pond, stone shelf, stepping stones and low zigzag deck.
pool=set()
for a,c in product(rr(29,44),rr(33,44)):
    k=((a-36)/7.6)**2+((c-39)/5.0)**2
    if k+.14*sin(a*1.8)+.16*cos(c*.85)<1 and not (a>=39 and c<=37):
        pool.add((a,c))
for a,c in sorted(pool):
    p(a,-1,c,choice(["clay","sand","prismarine","clay","gravel"]))
    if (3*a+2*c)%13==0:p(a,-1,c,"sea_lantern")
    p(a,0,c,"water")
    if rng.random()<.14:p(a,1,c,"lily_pad")
for a,c in sorted(pool):
    for dx,dz in directions.values():
        x,z=a+dx,c+dz
        if (x,z) not in pool and x>28 and z>33 and z<45:
            p(x,0,z,choice(["moss_block","andesite","stone"]))
            p(x,1,z,choice([sprig,bloom,None,half("andesite"),"moss_carpet"]))
for a,c in ((30,37),(31,37),(32,38),(33,38),(34,38),(35,39),(36,39),(37,39),(38,40),(39,40),(40,40),(41,40),(42,40),(43,40),(44,40)):
    p(a,0,c,"polished_andesite")
    p(a,1,c,None)
for a,c,h in [(42,37,2),(43,37,3),(41,37,1),(37,34,2),(38,34,1),(39,34,3),(41,42,1)]:
    up(a,c,0,h,rock)
    p(a,h+1,c,half("polished_tuff"))
for x,z in sorted(pool):
    if at(x,0,z)!="water" and at(x,1,z)=="lily_pad":p(x,1,z,None)
# Trunks are individual stepped limbs. Separate foliage pads keep the
# roof silhouette readable between the crowns.
def limb(s,path):
    for (a,h,c),(x,y,z) in zip(path,path[1:]):
        box(min(a,x),h,c,max(a,x),h,c,axis(s,"x"))
        box(x,h,min(c,z),x,h,max(c,z),axis(s,"z"))
        up(x,z,min(h,y),max(h,y),s)

def pad(x,y,z,w,d,material):
    for i,j in product(rr(-w,w),rr(-d,d)):
        r=(i/w)**2+(j/d)**2
        if r>1+rng.uniform(-.17,.19):continue
        for level in ([0,1] if r<.54 else [0]):
            if not at(x+i,y+level,z+j):
                p(x+i,y+level,z+j,choice(material))
        if r<.8 and rng.random()<.26 and not at(x+i,y-1,z+j):
            p(x+i,y-1,z+j,choice(material))
# A spreading, pruned black pine over the gravel garden.
for path in [
        [(7,1,37),(7,3,37),(8,5,37),(9,6,36),(8,9,36),(10,11,36)],
        [(8,4,37),(10,5,37),(11,5,38),(13,6,38)],
        [(8,5,37),(6,6,37),(4,7,37)],
        [(9,6,36),(11,7,35),(12,8,35)],
        [(8,7,36),(7,8,38),(6,9,39)],
        [(8,7,36),(7,8,35),(5,9,35)]]:
    limb("spruce_wood",path)
for a,h,c,w,d in [(4,7,37,3,2),(5,9,35,3,2),(6,9,39,4,2),(13,6,38,4,2),
                  (12,8,35,3,2),(10,11,36,4,3)]:
    pad(a,h,c,w,d,[leaves,leaves,leaves,"dark_oak_leaves[persistent=true]"])
for a,c in [(6,37),(7,36),(7,38),(8,37)]:
    p(a,1,c,"spruce_wood")
    p(a,0,c,"moss_block")
# Maple foliage uses warm fall colours and a few hidden shroomlights.
rust=["nether_wart_block"]*5+["red_wool"]*3+["red_terracotta","orange_terracotta"]
amber=["orange_wool"]*3+["orange_terracotta"]*3+["resin_block","red_wool","red_terracotta"]
for path in [
        [(40,1,36),(40,4,36),(39,6,36),(38,7,37),(39,10,37),(37,12,37)],
        [(40,4,36),(42,5,37),(42,7,38)],
        [(39,6,36),(37,7,36),(34,8,36)],
        [(38,7,37),(37,8,39),(35,9,40)],
        [(39,9,37),(41,10,36),(42,11,36)],
        [(38,7,37),(40,8,38),(40,9,40)],
        [(39,6,36),(37,7,35),(36,9,34)]]:
    limb("dark_oak_wood",path)
for a,h,c,w,d,colors in [(42,7,38,3,2,rust),(34,8,36,4,3,amber),(35,9,40,4,2,rust),
                         (40,9,40,3,2,amber),(42,11,36,3,3,rust),(36,10,34,4,2,rust),
                         (37,12,37,4,3,amber),(39,12,38,3,2,rust)]:
    pad(a,h,c,w,d,colors)
for a,h,c in [(35,8,36),(41,7,38),(39,9,40),(37,11,37),(42,11,35),(36,9,40)]:
    p(a,h,c,"shroomlight")
for a,c in [(39,36),(40,35),(41,36),(40,37)]:
    up(a,c,0,1,"dark_oak_wood")
for a,c in [(7,39),(13,39),(35,37),(42,39),(38,40)]:
    top=next((h for h in rr(5,12) if at(a,h,c)),None)
    if top:
        suspended(a,c,top-2,top)
# Side galleries of bamboo, a low hedge and stone lanterns.
for x in (2,3,43,44):
    for z in rr(10,32):
        if z in (17,18,19,20) or rng.random()>.50:continue
        p(x,0,z,"podzol")
        h=rng.randint(4,8)
        for y in rr(1,h):
            size="large" if y==h else "small" if y>=h-2 else "none"
            p(x,y,z,f"bamboo[age=1,leaves={size},stage={int(y==h)}]")
for x in (1,45):
    for z in rr(8,44):
        if not at(x,1,z):p(x,1,z,choice([sprig,sprig,bloom,leaves]))
for x in rr(2,44):
    if 18<=x<=28:continue
    p(x,1,45,choice([sprig,sprig,bloom,leaves]))
for x,z in [(4,9),(5,15),(5,22),(5,27),(3,33),(15,33),(17,39),(29,39),(30,33),
            (43,33),(41,27),(41,23),(41,15),(44,9),(20,4),(26,4),(6,44),(39,44)]:
    lantern_post(x,z,x in (5,41,42))
for x in (20,26):
    for z in (38,41,45):
        lantern_post(x,z,True)
for x in rr(1,45):
    for z in rr(1,45):
        if at(x,0,z)!=turf or at(x,1,z) or at(x,2,z) or z<8:continue
        if rng.random()<.55:
            p(x,1,z,choice(["fern","azure_bluet","white_tulip","poppy","oxeye_daisy",
                            "firefly_bush","short_grass","short_grass","lily_of_the_valley",
                            "leaf_litter[segment_amount=4]","orange_tulip"]))
# Set small round stones in the formal path.
for z in rr(37,46):
    for x in (21,25):
        p(x,0,z,"polished_tuff")
    for x in (22,23,24):
        p(x,0,z,"smooth_stone" if z%3 else "polished_andesite")


# Set out the ceramic end caps above the two lower doorways. Four extra
# pairs of lanterns articulate the wide lower eaves at night.
part="roof"
for x in (10,15,31,36):
    for z,v in [(6,1),(32,-1)]:
        p(x,10,z,axis(red,"z"))
        p(x,10,z+v,axis(red,"z"))
        p(x,9,z,chain)
        p(x,8,z,pendant)
for x in (5,41):
    for z in (13,19,25):
        p(x,10,z,axis(red,"x"))
        p(x,9,z,chain)
        p(x,8,z,pendant)
# Bronze ridge buttons and two small ridge vents.
for x in (17,29):
    p(x,36,19,bronze)
    p(x,37,19,half(edge))
for x in (13,33):
    for z in (8,11):
        p(x,17,z,half(edge))
        p(x,16,z,rim)
# Edge stitching on the corner spines, in the same family as the ridge caps.
for x,s in [(3,1),(43,-1)]:
    for z,t in [(5,1),(33,-1)]:
        p(x+3*s,14,z+3*t,half(edge))
        p(x+4*s,14,z+4*t,rim)
        p(x+5*s,15,z+5*t,rim)
        p(x+6*s,16,z+6*t,half(edge))
        p(x+7*s,16,z+7*t,rim)
# A short plinth just below the stained ridge insert.
for x in (22,24):
    p(x,36,19,stair(edge,E if x==22 else W))
