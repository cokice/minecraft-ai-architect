"""Offline preview of Kaede using local 26.2 client models. No game files are modified.
Requires numpy, Pillow, moderngl, scipy and the project requirements.
"""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import json, math, os, zipfile, sys
import numpy as np
from PIL import Image
import moderngl as gl
from scipy.ndimage import gaussian_filter
from showcase.verify_kaede import grid, category, lighting, root, reg, light_emission

client=Path(os.environ['MC_CLIENT_JAR'])
jar=zipfile.ZipFile(client)
out=root/"out/kaede/render"
out.mkdir(exist_ok=True,parents=True)
def resource(s):
    return s.removeprefix("minecraft:")
@lru_cache(None)
def read(s):
    return json.loads(jar.read("assets/minecraft/"+s+".json"))

@lru_cache(None)
def model(s):
    j=read("models/"+resource(s))
    el,tx=model(j["parent"]) if "parent" in j and "builtin" not in j["parent"] else ([],{})
    return j.get("elements",el),dict(tx,**j.get("textures",{}))

def matches(p,cond):
    for k,v in cond.items():
        if k=="OR":
            if not any(matches(p,c) for c in v): return False
        elif k=="AND":
            if not all(matches(p,c) for c in v): return False
        elif p.get(k) not in v.split("|"):
            return False
    return True

def variants(b):
    j=read("blockstates/"+b.short)
    for item in j.get("multipart",[]):
        if matches(b.p,item.get("when",{})):
            yield item["apply"]
    for k,v in j.get("variants",{}).items():
        if matches(b.p,dict(pair.split("=") for pair in k.split(",") if pair)):
            yield v
            break

# Vertex order is top left, bottom left, bottom right, top right as seen from outside.
corners={"up":[2,3,7,6],"down":[1,0,4,5],"south":[3,1,5,7],
         "north":[6,4,0,2],"east":[7,5,4,6],"west":[2,0,1,3]}
def rotate(axis,deg):
    a=math.radians(deg)
    c,s=math.cos(a),math.sin(a)
    m=np.eye(3)
    i=("xyz".index(axis)+1)%3
    j=(i+1)%3
    m[i,i]=m[j,j]=c
    m[i,j]=-s
    m[j,i]=s
    return m

atlas=[]
@lru_cache(None)
def texture(name,tint):
    name=resource(name)
    try:
        im=Image.open(BytesIO(jar.read("assets/minecraft/textures/"+name+".png"))).convert("RGBA")
    except KeyError:
        print("Texture fallback",name)
        im=Image.new("RGBA",(16,16),(135,107,72,255))
    pixels=np.array(im.crop((0,0,im.width,im.width)).resize((16,16),0),np.float32)
    if tint and not any(k in name for k in ["cherry_leaves","azalea","pink_petals"]):
        c=(.54,.77,.32)
        if "leaves" in name: c=(.40,.69,.27) if "spruce" not in name else (.35,.59,.50)
        if "water" in name: c=(.24,.66,.80)
        if "lily" in name: c=(.29,.63,.24)
        pixels[:,:,:3]*=c
    atlas.append(pixels.astype("u1"))
    return len(atlas)-1

def cube(tx,start=(0,0,0),end=(16,16,16)):
    return [{"from":start,"to":end,"faces":{k:{"texture":"block/"+tx} for k in corners}}]

@lru_cache(None)
def mesh(b):
    buf=[]
    for v in variants(b):
        v=v[0] if isinstance(v,list) else v
        els,tex=model(v["model"])
        iswater=b.short=="water"
        if iswater:
            els=cube("water_still",end=(16,14.3,16))
        elif b.short.endswith("_bed"):
            els=cube(b.short.split("_")[0]+"_wool",(0,2,0),(16,9,16))
        elif b.short in ["chest","ender_chest"]:
            els=cube("obsidian" if b.short=="ender_chest" else "barrel_side",(1,0,1),(15,14,15))
        elif not els:
            els=cube("bricks" if b.short=="decorated_pot" else "gold_block" if b.short=="bell" else "oak_planks")
        m=rotate("y",-v.get("y",0))@rotate("x",-v.get("x",0))
        for el in els:
            x,y,z=el["from"]
            X,Y,Z=el["to"]
            xyz=np.array([[a,h,c] for a in [x,X] for h in [y,Y] for c in [z,Z]],float)
            if "rotation" in el:
                rot=el["rotation"]
                origin=np.array(rot["origin"])
                xyz-=origin
                if rot.get("rescale"):
                    for k,ax in enumerate("xyz"):
                        if ax!=rot.get("axis"): xyz[:,k]/=math.cos(math.radians(rot.get("angle",0)))
                if "axis" in rot:
                    xyz=xyz@rotate(rot["axis"],rot["angle"]).T
                else:
                    for key in "xyz": xyz=xyz@rotate(key,rot.get(key,0)).T
                xyz+=origin
            xyz=((xyz-8)@m.T+8)/16
            default={"down":[x,16-Z,X,16-z],"up":[x,z,X,Z],"north":[16-X,16-Y,16-x,16-y],
                     "south":[x,16-Y,X,16-y],"east":[16-Z,16-Y,16-z,16-y],"west":[z,16-Y,Z,16-y]}
            for side,f in el["faces"].items():
                tx=f["texture"]
                for _ in range(8):
                    if isinstance(tx,dict): tx=tx.get("sprite",tx.get("texture","block/oak_planks"))
                    if not tx.startswith("#"): break
                    tx=tex[tx[1:]]
                points=xyz[corners[side]]
                norm=np.cross(points[1]-points[0],points[2]-points[0])
                length=np.linalg.norm(norm)
                if length<.0001: continue
                norm/=length
                a,d,c,h=f.get("uv",default[side])
                uv=np.roll([[a,d],[a,h],[c,h],[c,d]],f.get("rotation",0)//90,axis=0)/16
                index=texture(tx,"tintindex" in f or iswater)
                mode=1 if b.short.endswith("leaves") or category(b)=="cross" else 2 if iswater else 3 if "glass" in b.short else 0
                lum=light_emission(b)/15
                for i in (0,1,2,0,2,3):
                    buf.append([*points[i],*norm,*uv[i],index,mode,lum])
    return np.array(buf,"f4").reshape(-1,11)

def build():
    sky=np.zeros((64,64,64,3),dtype="f4")
    for (x,y,z),level in lighting().items():
        sky[z+8,y+8,x+8,0]=level/15
    scene=dict(grid)
    # A thin soil plinth stands in for the flat world under the pasted model.
    from mcgen.blockdata import BlockState
    dirt=BlockState.make("minecraft:dirt")
    for x in range(47):
        for z in range(47):
            if x in [0,46] or z in [0,46]:
                for y in [-1,-2]:
                    scene[x,y,z]=dirt
    allparts=[]
    for (x,y,z),b in scene.items():
        cat="full" if b.short in ("bamboo_planks","bamboo_mosaic") else category(b)
        sky[z+8,y+8,x+8,1]={"full":1,"stairs":.73,"slab_bottom":.5,"slab_top":.5,"leaves":.53,"door":.25,"fence":.21}.get(cat,.04)
        sky[z+8,y+8,x+8,2]=light_emission(b)/15
        tmp=mesh(b).copy()
        tmp[:,:3]+=[x,y,z]
        allparts.append(tmp)
    return np.concatenate(allparts),sky

def unit(v):
    return v/np.linalg.norm(v)
def view(pos,target):
    b=unit(np.subtract(pos,target))
    a=unit(np.cross([0,1,0],b))
    mat=np.eye(4)
    mat[:3,:3]=[a,np.cross(b,a),b]
    mat[:3,3]=-mat[:3,:3]@pos
    return mat
def persp(deg,aspect):
    f=1/math.tan(math.radians(deg)/2)
    n,a=.09,300
    return np.array([[f/aspect,0,0,0],[0,f,0,0],[0,0,-(a+n)/(a-n),-2*a*n/(a-n)],[0,0,-1,0]])
def write(program,k,m):
    program[k].write(m.T.astype("f4").tobytes())

vert="""#version 330
in vec3 position,normal,uvw;
in vec2 attr;
uniform mat4 mvp;
out vec3 pos,n,uv;
out vec2 info;
void main(){
    pos=position;
    n=normal;
    uv=uvw;
    info=attr;
    gl_Position=mvp*vec4(pos,1);
}
"""
depth="""#version 330
uniform sampler2DArray tiles;
in vec3 uv;
in vec2 info;
void main(){
    if(texture(tiles,uv).a<.45 || info.x>1.5) discard;
}
"""
frag="""#version 330
in vec3 pos,n,uv;
in vec2 info;
uniform sampler2DArray tiles;
uniform sampler3D field;
uniform sampler2DShadow shadows;
uniform mat4 lightmat;
uniform vec3 sun,eye;
uniform float day;
out vec4 color;
float shade(vec3 normal){
    vec3 c=(lightmat*vec4(pos+normal*.025,1.)).xyz*.5+.5;
    float total=0.;
    for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){
        total+=texture(shadows,c+vec3(vec2(i,j)*.00024,-.00024));
    }
    return total/25.;
}
vec3 volume(vec3 p){return texture(field,(p+vec3(8.))/64.).rgb;}
void main(){
    vec4 tex=texture(tiles,uv);
    float mode=info.x;
    bool plant=mode>.5&&mode<1.5;
    bool water=mode>1.5&&mode<2.5;
    bool glass=mode>2.5;
    if(tex.a<.02&&!water)discard;
    if(glass && tex.a<.62 && tex.a>.01 && max(tex.r,max(tex.b,tex.g))-min(tex.r,min(tex.b,tex.g))<.22)discard;
    vec3 normal=normalize(n);
    if(dot(normal,eye-pos)<0.) discard;
    vec3 v=normalize(eye-pos);
    float diffuse=max(0.,dot(normal,sun));
    if(plant) diffuse=.58+.32*diffuse;
    vec3 q=pos+normal*.57;
    vec3 f=volume(q);
    float ao=0.;
    for(int i=0;i<6;i++){
        vec3 d=vec3(0);
        d[i%3]=i<3?.66:-.66;
        ao+=volume(pos+normal*.46+d).g*(1.-abs(dot(d,normal))*.96);
    }
    ao=clamp(1.-ao*.277,.34,1.);
    float sunlit=shade(normal)*diffuse*day;
    float sky=.78+.22*normal.y;
    vec3 amb=mix(vec3(.081,.12,.235),vec3(.49,.58,.77),day)*sky*ao;
    float glow=pow(max(f.r,volume(pos).r),4.7);
    vec3 warm=vec3(1.,.43,.11)*glow*(2.75-day*1.8);
    vec3 direct=vec3(1.25,1.035,.77)*sunlit;
    vec3 base=pow(tex.rgb,vec3(2.0));
    if(plant)base*=1.17;
    vec3 radiance=base*(amb+warm+direct);
    if(info.y>.01){
        radiance+=base*vec3(1.7,1.05,.44)*info.y*info.y;
        if(tex.r>.82&&tex.g>.49) radiance+=vec3(1.,.66,.22)*info.y*.64;
    }
    if(water){
        float k=.72+.28*sin(uv.x*13.+uv.y*5.);
        radiance=mix(vec3(.023,.22,.27),vec3(.075,.45,.56),tex.r*3.5)*(.65+day*.40)*k;
        radiance+=pow(1.-abs(dot(v,normal)),4.)*vec3(.34,.41,.56);
    }
    if(glass && tex.a<.95){
        radiance=base*(.10+day*.33)+vec3(1.,.42,.10)*(.10+glow*1.4)*(1.18-day*.67);
    }
    radiance*=.96;
    color=vec4(radiance,1.);
}
"""
def render():
    data,field=build()
    ctx=gl.create_standalone_context()
    ctx.enable(gl.DEPTH_TEST)
    tex=ctx.texture_array((16,16,len(atlas)),4,np.stack(atlas).tobytes())
    tex.filter=(gl.NEAREST,gl.NEAREST)
    tex.use(0)
    volume=ctx.texture3d((64,64,64),3,field.tobytes(),dtype="f4")
    volume.use(1)
    prog=ctx.program(vertex_shader=vert,fragment_shader=frag)
    dp=ctx.program(vertex_shader=vert,fragment_shader=depth)
    vbo=ctx.buffer(data.tobytes())
    def vao(p):
        return ctx.vertex_array(p,[(vbo,"3f 3f 3f 2f","position","normal","uvw","attr")],skip_errors=True)
    scene=vao(prog)
    shadow=vao(dp)
    sm=ctx.depth_texture((4096,4096))
    sm.compare_func="<="
    sm.repeat_x=sm.repeat_y=False
    sh=ctx.framebuffer(depth_attachment=sm)
    prog["tiles"]=0
    prog["field"]=1
    prog["shadows"]=2
    focus=np.array([23.,9.,23.])
    def snapshot(title,cam,target,deg,day=1,light=(-.5,.86,.75),size=(1920,1320)):
        sun=unit(np.array(light))
        lm=np.diag([1/37,1/40,-1/70,1.])@view(focus+sun*70,focus)
        lm[2,3]-=1
        write(dp,"mvp",lm)
        sh.use()
        sh.clear(depth=1.)
        shadow.render()
        sm.use(2)
        w,h=size
        w*=2
        h*=2
        buf=ctx.texture((w,h),4,dtype="f2")
        zbuf=ctx.depth_renderbuffer((w,h))
        fb=ctx.framebuffer(buf,zbuf)
        fb.use()
        fb.clear(0.,0.,0.,0.)
        prog["sun"]=tuple(sun)
        prog["eye"]=tuple(cam)
        prog["day"]=day
        write(prog,"lightmat",lm)
        write(prog,"mvp",persp(deg,w/h)@view(cam,target))
        scene.render()
        frame=np.frombuffer(fb.read(components=4,dtype="f2"),np.float16).reshape(h, w,4)[::-1]
        img=frame.reshape(h//2,2,w//2,2,4).mean(axis=(1,3),dtype="f4")
        rgb,alpha=img[:,:,:3],img[:,:,3:]
        hl=np.maximum(rgb-.82,0)
        bloom=gaussian_filter(hl,(3,3,0))*.19+gaussian_filter(hl,(12,12,0))*.20
        rgb+=bloom
        rgb=np.clip(rgb*(2.51*rgb+.03)/(rgb*(2.43*rgb+.59)+.14),0,1)**.49
        Y,X=np.mgrid[0:h//2,0:w//2]
        a=(Y/h*2)**.9
        top=np.array([.57,.77,.87]) if day>.5 else np.array([.075,.13,.26])
        bottom=np.array([1.,.942,.815]) if day>.5 else np.array([.65,.43,.45])
        bg=top+(bottom-top)*a[:,:,None]
        bg*=1-.15*np.exp(-((X/w*2-.5)**2*13+(a-.81)**2*57))[:,:,None]
        rgb=rgb+(1.-alpha)*bg
        img=Image.fromarray(np.uint8(np.clip(rgb*255,0,255)))
        img.save(out/(title+".png"))
        print(title,flush=True)
        fb.release()
        buf.release()
        zbuf.release()

    snapshot("day",(59,36,110),(23,13,23),36,1,(-.63,.81,.86),size=(1850,1440))
    if "quick" in sys.argv:return
    snapshot("dusk",(29,17,100),(23,15,22),39,.13,size=(1850,1440))
    snapshot("north",(-19,47,-52),(23,13,20),37,.93,(-.62,.95,-.72),size=(1700,1300))
    snapshot("roof",(74,56,82),(23,17,21),33,.88,(.69,.62,.76),size=(1680,1320))
    snapshot("tea",(15.55,9.55,25.65),(12.2,8.35,21),76,.38,size=(1560,1040))
    snapshot("study",(33.7,9.8,18.85),(34.5,8.2,14.5),71,.36,size=(1560,1040))
    snapshot("kiln",(32.48,3.09,16.84),(37.7,3.1,13.04),75,.44,size=(1560,1040))
    snapshot("baths",(30.56,9.1,24.88),(34.42,7.95,22.04),77,.56,size=(1560,1040))
if __name__=="__main__":
    render()
