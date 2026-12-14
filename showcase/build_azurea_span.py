"""栖潮桥。里程 t 从小岛向西，w 正向为南。"""
import json
from pathlib import Path
from terrain import Site
from terrain.plan import Plan,compile_file,add,routes
snap=Site.load('out/azurea_span_scan/site.npz')
O=(-520,63,329)
grid={}
def p(t,y,w,b,tag='block'):
    grid[-t,y,w-7]=b,tag
def level(t):
    return sum(t>=i for i in (28,29,30,31,38,39,40,100,101,102))
def stair(b,f,up=False):return b+'_stairs[facing='+f+',half='+('top' if up else 'bottom')+']'
def pile(t,w,top):
    low=snap.ground_y(-520-t,322+w)-62
    for y in range(low,top+1):
        p(t,y,w,'stone_bricks' if y<0 else 'dark_oak_log','footing')
post='stripped_spruce_log'
ivory='smooth_sandstone'
copper='waxed_cut_copper'
jade='dark_prismarine'
lit='ochre_froglight'
for w in range(-1,2):p(22,1,w,'air')
for t in range(23,116):
    y=level(t)
    rise=level(t)>level(t-1)
    for w in [-1,0,1]:
        wood='jungle' if w else 'bamboo'
        p(t,y,w,stair(wood,'west') if rise else ('oak_planks' if w==0 else wood+'_planks'))
        if rise:p(t,y-1,w,'spruce_planks')
    for s in (-1,1):
        w=s*2
        if t==115 and s<0:continue
        p(t,y,w,'stripped_spruce_log[axis=x]')
        if rise:p(t,y-1,w,post)
        if 66<=t<=74:
            for b in [2,3,4]:
                p(t,y,s*b,post if b==4 or t in [66,74] else 'jungle_planks')
                if b==4 or (t in [66,74] and b!=2):p(t,y+1,s*b,'spruce_fence')
            if t in [66,70,74]:
                p(t,y+1,4*s,post)
                p(t,y+2,4*s,'lantern')
            if t in (67,68,72,73):p(t,y+1,3*s,stair('warped','north' if s<0 else 'south'))
            if t in (67,69,71,73):p(t,y-1,3*s,stair('spruce','south' if s<0 else 'north',True))
        elif t in (23,26,33,37,42,46,54,58,62,65,75,78,82,86,94,98,104,109,114):
            p(t,y+1,w,post)
            p(t,y+2,w,'lantern')
        elif rise or level(t+1)>y:
            p(t,y+1,w,post)
            p(t,y+2,w,'spruce_fence')
        else:p(t,y+1,w,'spruce_fence')
        if t%5==0 and not rise and t<109:p(t,y-1,w,'dark_prismarine_slab[type=top]')
for t in (26,35,50,90,105,110):
    y=level(t)
    for s in (-1,1):
        w=s*2
        pile(t,w,y-1)
        if t in (50,90):
            for q in (t-1,t+1):
                pile(q,w,2)
                for j in range(3,7):p(q,j,w,'stone_bricks' if j<5 else post)
            for j in range(2,7):p(t,j,w,ivory if j!=4 else copper)
            for d in (-1,1):
                for i in (2,3,4):
                    p(t+d*i,i+2,w,stair('spruce','east' if d==1 else 'west',True))
                    for j in range(i+3,7):p(t+d*i,j,w,'spruce_planks')
        if t in (35,105):
            for d in (-1,1):p(t+d,y-1,w,stair('spruce','east' if d==1 else 'west',True))
    if y>1:
        for w in (-1,0,1):p(t,y-1,w,'stripped_spruce_log[axis=z]')
# 双塔的斜拉轮廓按两侧不同的桥面标高手工排出。
for t in range(35,106):
    d=abs(t-70)
    if d<=20:y=[12,12,12,12,12,12,13,13,13,13,14,14,14,15,15,16,16,17,18,19,20][d]
    elif t<50:y=[19,18,17,16,15,14,13,12,11,10,9,8,7,6,6][d-21]
    else:y=[19,18,17,16,16,15,15,14,14,13,13,12,12,12,12][d-21]
    for w in (-2,2):
        p(t,y,w,jade)
        if t%4==0 or t in (35,105):
            for k in range(level(t)+2,y):p(t,k,w,'iron_chain')
            if y-level(t)>=4:p(t,y,w,copper)
        if t in (55,63,70,77,85):p(t,y-1,w,'lantern[hanging=true]')
for t in [50,90]:
    for s in (-1,1):
        w=s*2
        for y in range(7,22):p(t,y,w,ivory if y not in (8,13,18,21) else copper)
        for y in range(7,17):p(t,y,3*s,'stripped_warped_stem' if y not in (9,14) else lit)
        p(t,17,3*s,'prismarine_bricks')
        for d in (-1,1):
            for y in range(7,13):p(t+d,y,w,ivory if y>8 else 'prismarine_bricks')
            p(t+d,13,w,stair('dark_prismarine','east' if d==1 else 'west'))
            p(t+d,19,w,lit)
        p(t,22,w,jade)
        p(t,23,w,'lantern')
        p(t,15,s,stair('smooth_sandstone','north' if s>0 else 'south',True))
        p(t,16,s,ivory)
        p(t,18,s,stair('dark_prismarine','south' if s>0 else 'north'))
    for w in (-1,0,1):p(t,17,w,'prismarine_bricks')
    p(t,16,0,lit)
    p(t,18,0,copper)
    p(t,15,0,'iron_chain')
    p(t,14,0,'lantern[hanging=true]')
# A small open meeting point in the middle of the crossing.
rooms=[{'id':'span','purpose':'栖潮桥 · 双塔之间的观海座席','from':[-74,8,-9],'to':[-66,10,-5]}]
spec=dict(name='azurea_span',mc_version='26.2',description='栖潮桥 · 汐光庄园西岸至林地的双塔步行桥',ground_y=0,rooms=rooms,blocks=[dict(pos=k,state=b,tag=t) for k,(b,t) in grid.items()])
file=Path('specs/azurea_span.json')
file.write_text(json.dumps(spec,ensure_ascii=False,separators=(',',':')).replace('{"pos":','\n{"pos":'),encoding='utf8')
def plan():
    res=compile_file(file)
    pl=Plan(snap,res,O,(0,1,0),{'bridge':(-70,8,-7),'forest':(-117,11,-7)})
    print(pl.summary())
    print('intersections',[(p,b.short) for p,b in pl.before.items() if b.short not in ('air','water','seagrass','kelp','kelp_plant','tall_seagrass')][:30])
    for x in range(22,116):
        for w in [-1,0,1]:
            for i in (1,2,3):assert pl.merged.block(-520-x,63+level(x)+i,322+w).is_air,(x,w,i)
    assert add((0,1,0),O) in routes(pl.merged,(-637,74,322))
    return pl
if __name__=='__main__':
    import sys
    pl=plan()
    if '--export' in sys.argv:
        info=pl.export('out/azurea_span_site')
        Path('out/azurea_span_site/patch.json').write_text(json.dumps(info),encoding='utf8')
        print(info)
