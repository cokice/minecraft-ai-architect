"""从原址快照和本机客户端模型渲染预览，不导出材质文件。"""
from pathlib import Path
import json,os,zipfile,io,math,functools
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
import moderngl as gl
from terrain import Site
from terrain.plan import compile_file
from mcgen.shapes import light_emission
from mcgen.blockdata import registry
ctx=gl.create_standalone_context()
snap=Site.load('out/azurea_scan/site.npz')
res=compile_file('specs/azurea.json')
jar=zipfile.ZipFile(Path(os.environ['MC_CLIENT_JAR']))
root='assets/minecraft/'
tex=[]
def read(name):return json.loads(jar.read(root+name+'.json'))
@functools.cache
def texture(key):
    name=key.split(':')[-1]
    image=Image.open(io.BytesIO(jar.read(root+'textures/'+name+'.png'))).convert('RGBA')
    tex.append(image.crop((0,0,16,16)).tobytes())
    return len(tex)-1
@functools.cache
def model(name):
    d=read('models/'+name.split(':')[-1])
    elements,tx=model(d['parent']) if 'parent' in d else ([],{})
    return d.get('elements',elements),{**tx,**d.get('textures',{})}
def matches(cond,props):
    for name,v in cond.items():
        if name=='OR':return any(matches(x,props) for x in v)
        if name=='AND':return all(matches(x,props) for x in v)
        if props.get(name) not in v.split('|'):return False
    return True
def parts(state):
    d=read('blockstates/'+state.short)
    for k,v in d.get('variants',{}).items():
        if matches(dict(s.split('=') for s in k.split(',') if s),state.p):yield v
    for v in d.get('multipart',[]):
        if matches(v.get('when',{}),state.p):yield v['apply']
def rot(axis,angle):return Rotation.from_euler(axis,angle,degrees=True).as_matrix().T
def corners(a,b,c,d,e,f):
    return dict(south=[(a,e,f),(d,e,f),(d,b,f),(a,b,f)],north=[(d,e,c),(a,e,c),(a,b,c),(d,b,c)],
           east=[(d,e,f),(d,e,c),(d,b,c),(d,b,f)],west=[(a,e,c),(a,e,f),(a,b,f),(a,b,c)],
           up=[(a,e,c),(d,e,c),(d,e,f),(a,e,f)],down=[(a,b,f),(d,b,f),(d,b,c),(a,b,c)])
@functools.cache
def mesh(state):
    rows=[]
    for v in parts(state):
        if isinstance(v,list): v=v[0]
        R=rot('x',-v.get('x',0))@rot('y',-v.get('y',0))
        els,tx=model(v['model'])
        for el in els:
            a,b,c=el['from'];d,e,f=el['to']
            C=corners(a,b,c,d,e,f)
            default=dict(up=(a,c,d,f),down=(a,16-f,d,16-c),south=(a,16-e,d,16-b),north=(16-d,16-e,16-a,16-b),east=(16-f,16-e,16-c,16-b),west=(c,16-e,f,16-b))
            for face,info in el['faces'].items():
                xyz=np.array(C[face],dtype=float)
                if 'rotation' in el:
                    r=el['rotation']; o=np.array(r['origin'])
                    xyz=(xyz-o)@rot(r['axis'],r['angle'])+o
                xyz=(xyz/16-.5)@R+.5
                N=np.cross(xyz[2]-xyz[0],xyz[1]-xyz[0])
                if np.linalg.norm(N)<1e-7:continue
                N=N/np.linalg.norm(N)
                u,vv,U,V=info.get('uv',default[face])
                uv=np.roll(np.array([[u,vv],[U,vv],[U,V],[u,V]])/16,-info.get('rotation',0)//90,axis=0)
                k=info['texture']
                while isinstance(k,str) and k.startswith('#'):k=tx[k[1:]]
                if isinstance(k,dict):k=k['sprite']
                idx=texture(k)
                tint=(.50,.77,.24) if 'tintindex' in info else (1,1,1)
                if 'leaves' in state.short and 'azalea' not in state.short:
                    tint=(.38,.72,.17) if 'jungle' in state.short else (.50,.78,.21)
                if 'overlay' in k:xyz+=N*.001
                glow=light_emission(state)/15
                rows.append(np.column_stack([xyz,uv,np.tile([idx,*N,*tint,glow],(4,1))])[[0,1,2,0,2,3]])
    if not rows:return np.empty((0,13),'f4')
    return np.vstack(rows).astype('f4')
cells={p:c.state for p,c in res.grid.items() if not c.state.is_air}
for z in range(-47,48):
    for x in range(-47,48):
        for y in range(-2,4):
            s=snap.block(x-520,y+63,z+329)
            if (x,y,z) not in res.grid and not s.is_air and s.short not in ['water','seagrass','tall_seagrass','kelp','kelp_plant']:
                cells.setdefault((x,y,z),s)
vertices=[]
for p,s in cells.items():
    if s.short=='water':
        if p[1]==2:
            x,y,z=p
            q=np.array([[x,y+.9,z],[x+1,y+.9,z],[x+1,y+.9,z+1],[x,y+.9,z+1]],'f4')
            vertices.append(np.column_stack([q,np.tile([0,0,-1,0,1,0,1,1,1,0],(4,1))])[[0,1,2,0,2,3]])
        continue
    try:arr=mesh(s).copy()
    except KeyError as ex:
        print('missing',s,ex);continue
    if not len(arr):continue
    arr[:,:3]+=p
    vertices.append(arr)
atlas=ctx.texture_array((16,16,len(tex)),4,b''.join(tex))
atlas.filter=gl.NEAREST,gl.NEAREST
atlas.use(0)
# 海面和天空
for y,i in [(-.104,-1),(39,-2)]:
    q=np.array([[-600,y,-600],[600,y,-600],[600,y,600],[-600,y,600]],'f4')
    vertices.append(np.column_stack([q,np.tile([0,0,i,0,1,0,1,1,1,0],(4,1))])[[0,1,2,0,2,3]])
buf=ctx.buffer(np.vstack(vertices).astype('f4').tobytes())
prog=ctx.program(vertex_shader="""#version 330
in vec3 pos,normal,tint;in vec2 uv;in float idx,glow;
uniform mat4 VP,Light;
out vec3 w,n,t,st,lp;out float lit;
void main(){
  gl_Position=VP*vec4(pos,1); w=pos; n=normal;t=tint;st=vec3(uv,idx);
  lp=(Light*vec4(pos,1)).xyz*.5+.5;lit=glow;
}""",fragment_shader="""#version 330
in vec3 w,n,t,st,lp;in float lit;
out vec4 color;
uniform sampler2DArray atlas;
uniform sampler2DShadow depth;
uniform sampler2D refl;
uniform int mode;
uniform vec3 eye,sun;
uniform vec2 size;
float hash(vec2 p){return fract(sin(dot(mod(p,1000.),vec2(31.712,87.59)))*42195.19);}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
vec3 sky(vec3 v){
 float a=clamp(v.y*1.8,0.,1.);
 vec3 c=mix(vec3(.93,.96,.94),vec3(.31,.69,.95),sqrt(a));
 vec2 p=v.xz/max(.01,v.y)*1.2;
 float cloud=noise(p)*.58+noise(p*2.)*.25+noise(p*4.)*.13+noise(p*8.)*.04;
 return mix(c,vec3(1.,.99,.96),smoothstep(.57,.76,cloud)*.87*smoothstep(.02,.16,v.y));
}
void main(){
 vec3 dir=normalize(w-eye);
 if(mode<2 && st.z<0.)discard;
 if(mode==1 && w.y<-.1)discard;
 if(st.z< -1.5){color=vec4(sky(dir),1);return;}
 vec4 base=texture(atlas,st);
 if(st.z>=0. && base.a<.35)discard;
 if(mode==0){color=vec4(1);return;}
 float light=0.;
 for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)
    light+=texture(depth,lp+vec3(float(x)*.00035,float(y)*.00035,-.00065))/9.;
 if(any(greaterThan(abs(lp-.5),vec3(.5))))light=1.;
 float d=length(w-eye);
 vec3 c;
 if(st.z<0.){
   vec2 p=w.xz*vec2(1.1,3.2);
   float wave=(noise(p)-.5)*.6+(noise(p*2.3)-.5)*.32+(noise(p*6.)-.5)*.16;
   vec2 coord=gl_FragCoord.xy/size;
   vec3 reflected=texture(refl,vec2(coord.x,1.-coord.y)+vec2(.014,.043)*wave).rgb;
   float deep=smoothstep(14.,28.,length((w.xz+vec2(4.,4.))*vec2(1.4,.67))+wave*2.);
   vec3 sea=mix(vec3(.12,.78,.75),vec3(.075,.47,.70),deep);
   c=sea*(.72+.28*light)+.105*wave;
   c=mix(c,reflected,.16+.48*pow(1.+dir.y,4.));
   c+=smoothstep(.28,.36,wave)*.44;
   c=mix(c,vec3(.93,.96,.94),smoothstep(75.,350.,d));
 }else{
   float ao=.93+.07*n.y-.055*n.x;
   float diff=max(0.,dot(n,sun));
   c=base.rgb*t*(ao*vec3(.72,.78,.87)+light*diff*vec3(.65,.55,.41));
   c+=base.rgb*lit*vec3(.65,.48,.22);
   c=mix(c,vec3(.85,.94,1.),min(.22,pow(d*.004,1.7)));
 }
 color=vec4(c,1);
}""")
vao=ctx.vertex_array(prog,[(buf,'3f 2f 1f 3f 3f 1f','pos','uv','idx','normal','tint','glow')])
def unit(v):return np.array(v)/np.linalg.norm(v)
def view(eye,target):
    z=unit(np.subtract(eye,target)); x=unit(np.cross([0,1,0],z)); y=np.cross(z,x)
    M=np.eye(4);M[:3,:3]=np.vstack([x,y,z]);M[:3,3]=-M[:3,:3]@eye
    return M
def matrix(key,M):prog[key].write(M.T.astype('f4').tobytes())
prog['atlas']=0;prog['depth']=1;prog['refl']=2
ctx.enable(gl.DEPTH_TEST)
sun=unit([-.54,.84,.62]); center=[3,7,-5]
light=np.diag([1/58,1/58,-1/90,1.])@view(center+sun*50,center)
light[2,3]-=50/90
matrix('Light',light);matrix('VP',light);prog['sun']=tuple(sun)
shadow=ctx.depth_texture((4096,4096));shadow.repeat_x=shadow.repeat_y=False
sf=ctx.framebuffer(depth_attachment=shadow);sf.use();sf.clear();prog['mode']=0
vao.render()
shadow.use(1)
W,H=3200,2000
fbo=ctx.simple_framebuffer((W,H))
refl=ctx.texture((W,H),3);refl.repeat_x=refl.repeat_y=False
mirror=ctx.framebuffer([refl],ctx.depth_renderbuffer((W,H)))
prog['size']=(W,H)
def render(eye,look,fovy,name):
    k=1/math.tan(fovy*math.pi/360)
    P=np.array([[k*H/W,0,0,0],[0,k,0,0],[0,0,-1.0002,-.2],[0,0,-1,0]])
    for mode,f in [(1,mirror),(2,fbo)]:
        f.use();f.clear(.93,.96,.94)
        flip=lambda v: [v[0],-.208-v[1],v[2]] if mode==1 else v
        prog['eye']=tuple(flip(eye));prog['mode']=mode
        matrix('VP',P@view(flip(eye),flip(look)))
        if mode==2:refl.use(2)
        vao.render()
    im=Image.frombytes('RGB',(W,H),fbo.read(components=3),'raw','RGB',0,-1)
    im.resize((W//2,H//2),Image.Resampling.LANCZOS).save('out/azurea/'+name+'.png')
render([-43,31,57],[4,6,-5],36,'isle')
render([44,22,42],[18,10,-10],41,'tower')
render([-17,14,31],[7,8,-8],46,'entry')
render([33,26,-59],[18,10,-15],50,'north')
render([-26,20,38],[-5,3,9],47,'garden')
