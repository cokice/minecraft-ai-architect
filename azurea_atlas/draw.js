const rooms=D.rooms, G=new Map(), T=new Map(), C={ink:'#143b42',blue:'#196d75',accent:'#d4512f',paper:'#fffcf1',pale:'#f8efd9',grid:'#86afa8',sand:'#dfc098',line:'#826346',dark:'#3c4846'};
for(let [x,y,z,i,roof] of D.cells){
 let [name,kind,f,part,type,half,wet]=D.states[i],c={name,kind,f,part,type,half,wet,x,y,z,roof};
 G.set([x,y,z]+'',c);
 let k=[x,z]+'';if(!T.has(k)||T.get(k).y<y)T.set(k,c)
}
const A={name:'air',kind:'none'}, cell=(x,y,z)=>G.get([x,y,z]+'')||A,
 rect=(x,y,w,h,f,r=0,s='none',sw=.04)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+f+'" stroke="'+s+'" stroke-width="'+sw+'"/>',
 group=(x,y,sc,body,extra='')=>'<g transform="translate('+x+' '+y+') scale('+sc+')" '+extra+'>'+body+'</g>',
 circ=(x,y,r,f,s='none',sw=1)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+f+'" stroke="'+s+'" stroke-width="'+sw+'"/>',
 line=(d,s=C.ink,w=.05,f='none',a='')=>'<path d="'+d+'" fill="'+f+'" stroke="'+s+'" stroke-width="'+w+'" '+a+'/>',
 txt=(x,y,t,sz=20,fill=C.ink,weight=700,anchor='middle',extra='')=>'<text x="'+x+'" y="'+y+'" font-size="'+sz+'" fill="'+fill+'" font-weight="'+weight+'" text-anchor="'+anchor+'" '+extra+'>'+t+'</text>',
 turn=(d,s)=>'<g transform="rotate('+({east:90,south:180,west:-90}[d]||0)+' .5 .5)">'+s+'</g>',
 chain=(pts,s,w,f,a)=>line('M'+pts.map(p=>p.join(',')).join('L'),s,w,f,a),
 inside=(x,z,x0,z0,x1,z1)=>x>=x0&&x<=x1&&z>=z0&&z<=z1,
 btn=(s,attr,label)=>'<g role="button" tabindex="0" aria-label="'+label+'" class="hot" '+attr+'>'+s+'</g>';
function tag(x,y,t,c=C.ink,sz=20){
 const w=Array.from(t).reduce((a,ch)=>a+(/[ -~]/.test(ch)?.58:1)*sz,0)+22;
 return rect(x-w/2,y-sz*.83,w,sz*1.63,c,sz*.28,'#ffffef',1.6)+txt(x,y+sz*.34,t,sz,'white',650);
}
function compass(x,y){
 return group(x,y,1,circ(0,0,28,'#fcfaf0','#598983',1)+line('M0 -20L-8 10 0 5 8 10Z',C.ink,1.2,C.ink)+line('M0 -18V5L7 9Z','none',0,'#f18a50')+txt(0,-36,'N',18)+txt(0,51,'北',17));
}
function ruler(x,y,n,u){
 let s=txt(x,y-10,n+' 格',17,C.ink,600,'start');
 for(let i=0;i<n;i++)s+=rect(x+i*u,y,u,6,i%2?C.paper:C.ink,0,C.ink,1);
 return s
}
function ground(x,z){
 const h=D.terrain[z+34]?.[x+32]??-1;
 return ['#98ced3','#a7dad8','#bce5da','#bad795','#a0c781','#f5dfac'][h+1]
}
function roofColor(c,x,z){
 let n=c.name,y=c.y;
 if(n.includes('leaves'))return n.includes('flowering')?'#67925a':['#568b4a','#74a557','#417849'][(x*x+z*z+y)%3];
 if(n.includes('wool'))return n.startsWith('orange')?'#f18747':'#fff5de';
 if(n.includes('water')||n.includes('quartz_stairs'))return '#3fb9c4';
 if(n.includes('quartz'))return '#fff8df';
 if(n.includes('beacon')||n.includes('glass'))return '#87cbd1';
 if(n.includes('copper')&&!n.includes('oxidized')||n.includes('brick_wall'))return ['#d77141','#e88f56','#c85b37'][y%3];
 if(n.includes('dark_prismarine'))return y>10?'#1b6566':'#205957';
 if(n.includes('prismarine_brick'))return '#85cebd';
 if(n.includes('oxidized'))return '#55b3a0';
 if(n.includes('warped'))return '#398d84';
 if(n.includes('dark_oak'))return '#684a36';
 if(n.includes('spruce'))return '#997045';
 if(n.includes('lantern')||n.includes('light'))return '#ffe69b';
 if(n.includes('sandstone'))return '#fff0ba';
 if(n.includes('jungle'))return '#cb9561';
 if(n.includes('cane'))return '#789c3c';
 if(n.includes('wheat'))return '#d99f38';
 if(/carrots|potatoes|beetroots/.test(n))return '#76a649';
 if(c.kind=='cross')return '#7ba552';
 return '#deb783'
}
function island(){
 let groups={},det='',a='',fill=(color,x,z)=>groups[color]=(groups[color]||'')+'M'+x+' '+z+'h1.02v1.02h-1.02Z';
 for(let z=-34;z<30;z++)for(let x=-32;x<40;x++){
    let c=T.get([x,z]+''),h=D.terrain[z+34][x+32],col=ground(x,z);
    if(c&&c.y>=0){
       col=roofColor(c,x,z);
       let top=T.get([x,z-1]+''),west=T.get([x-1,z]+'');
       if(c.y>(top?.y??-1))det+=line('M'+x+' '+(z+.05)+'h1','#ffffff70',.1)
       if(c.y>(west?.y??-1))det+=line('M'+(x+.055)+' '+z+'v1','#123a4760',.12)
       if(c.name.includes('lantern'))det+=circ(x+.5,z+.5,.42,'#ffdc77','#986229',.09)
       if(c.kind=='leaves')det+=rect(x+.2,z+.1,.48,.25,'#ffffff35')
       if(c.f&&c.kind=='stairs')det+=line('M'+x+' '+(z+.98)+'h1','#163e4618',.065)
    }else if(h<=1&&Math.abs(37*x+29*z+3*x*z)%28===0)det+=line('M'+x+' '+z+'l.45 .18 .45 -.18 .45 .18 .45 -.18','#fff9',.105)
    fill(col,x,z)
 }
 for(let [k,d]of Object.entries(groups))a+=line(d,'none',0,k)
 return a+det
}
const steps=[
 [1,2,-16,-12,'north',3,8],[16,17,-19,-14,'north',3,9],[24,25,-18,-13,'south',9,15],[29,29,-12,-8,'north',15,20],
 [-2,0,-6,-5,'north',1,3],[-18,-17,-15,-13,'east',1,3],[11,12,4,6,'east',1,3],[-3,0,9,9,'south',1,2]
];
function stairs(x,X,z,Z,f,y){
 let w=X-x+1,h=Z-z+1,hor=f==='east',dir=f==='north'?-1:1;
 let body=rect(x,z,w,h,'#f4c476',.04,'#a66635',.07);
 for(let i=.5;i<(hor?w:h);i+=.5)body+=line('M'+(x+(hor?i:0))+' '+(z+(hor?0:i))+(hor?'v'+h:'h'+w),'#c38349',.048)
 let m=x+w/2,n=z+h/2,rad=(hor?w:h)/2-.15;
 body+=group(m,n,1,'<g transform="rotate('+(f==='north'?0:f==='east'?90:180)+')">'+line('M0 '+rad+'V'+(-rad)+'m-.22 .31 .22 -.31 .22 .31',C.ink,.107,'none','stroke-linejoin="round"')+'</g>')
 return body
}
function chest(ender){
 return rect(.065,.085,.87,.83,ender?'#275457':'#d78d38',.07,'#664328',.06)+rect(.14,.16,.72,.66,'none',.04,ender?'#659f9f':'#ffcd75',.037)+rect(.4,.72,.2,.21,ender?'#8cedb3':'#fff5bb',.02,C.ink,.036)
}
function pot(flower=false){
 return circ(.5,.5,.4,'#629664','#306758',.042)+line('M.22 .27L.77 .74M.21 .64L.71 .29','#9dcb77',.115)+circ(.48,.49,.145,flower?'#f9a588':'#b5d884')
}
function furniture(c,u,x,y,z){
 const n=c.name,k=c.kind,B=C.ink;
 if(k==='door')return turn(c.f,line('M.04 .99V.06M.04 .06A.9 .9 0 0 1 .94 .96','#b95836',.049)+rect(0,.05,.115,.94,'#b95836')+rect(.92,.88,.08,.12,'#b95836'))
 if(k==='pane'||u.kind==='pane')return (u.kind==='pane'?u:c).name?((cell(x-1,y+1,z).kind==='pane'||cell(x+1,y+1,z).kind==='pane'||z===-25||z===-7)?rect(0,.29,1,.42,'#a8dadd',0,B,.057)+line('M0 .5H1','#fff',.09):rect(.29,0,.42,1,'#a8dadd',0,B,.057)+line('M.5 0V1','#fff',.09)):''
 if(n==='air')return ''
 if(k==='fence'||k==='fence_gate'||k==='wall')return rect(.27,.27,.46,.46,'#88654c',.035,'#624a38')+[[0,-1],[1,0],[0,1],[-1,0]].map(([i,j])=>['fence','wall','full','fence_gate'].includes(cell(x+i,y,z+j).kind)?line('M.5 .5l'+(i*.5)+' '+(j*.5),'#755641',.16):'').join('')
 if(n.includes('chest'))return turn(c.f,chest(n.startsWith('ender')))
 if(k==='bed')return turn(c.f,rect(.01,.01,.98,.98,'#4d979c',.02,'#225763')+(c.part==='head'?rect(.1,.09,.8,.43,'#fffdf4',.08):rect(.12,.7,.76,.11,'#e1e9ce')))
 if(u.name==='brewing_stand')return rect(.04,.04,.92,.92,'#a0baa1',.04,B)+line('M.24 .72L.5 .21 .76 .72Z',B,.08)+circ(.24,.69,.132,'#b13743')+circ(.76,.69,.132,'#b13743')+circ(.5,.31,.11,'#f7dc85')
 if(n==='barrel'||n==='composter')return rect(.06,.05,.88,.9,n==='barrel'?'#ae7743':'#8a7541',.095,'#58432d')+circ(.5,.5,.32,'#d5aa72','#60452c',.048)+line('M.22 .4H.78M.25 .6H.75','#775835',.05)
 if(k==='stairs')return turn(c.f,rect(.04,.05,.92,.91,'#7cb0a3',.12,'#365f58')+rect(.05,.05,.9,.23,'#46837b',.065))
 if(n==='enchanting_table')return rect(.01,.01,.98,.98,'#542c4b',.12,'#272f40')+rect(.06,.08,.88,.56,'#f2d08a',.04)+line('M.5 .1V.63','#ae6649',.06)+rect(.08,.76,.84,.1,'#af5060')
 if(n==='beacon'||n.includes('froglight')||n==='conduit')return rect(.03,.03,.94,.94,n==='beacon'?'#40bfd1':'#edb445',.09,B)+rect(.18,.18,.64,.64,'none',.05,'white',.053)+circ(.5,.5,.2,'#fffbd6')
 if(n==='bookshelf')return rect(0,.01,1,.98,'#77533c',.02)+['#df9954','#f4d0a2','#854132','#408a88','#e2b16d'].map((color,i)=>rect(.08+.17*i,.22,.13,.57,color)).join('')
 if(n==='obsidian'||n.includes('blackstone')||n.includes('deepslate'))return rect(.01,.01,.98,.98,'#51455e',.035,'#342b39')
 if(n==='water'||c.wet==='true')return rect(0,0,1,1,'#67c6ce')+line('M.02 .5 Q.27 .33 .5 .5 T.98 .5','#fff9',.06)
 if(n.includes('carpet'))return rect(0,0,1,1,n==='cyan_carpet'?'#8fc3bf':n==='orange_carpet'?'#e69655':'#fff7e5')
 if(n.includes('leaves')||k==='pot'||k==='cross'||n.includes('cane'))return pot(n.includes('flower')||n.includes('potted'))
 if(k==='lantern'||k==='candle')return circ(.5,.5,.3,'#ffcd65','#815529',.06)
 if(n==='air'||k==='torch')return ''
 if(k.startsWith('slab')||n==='scaffolding')return rect(.045,.055,.91,.89,'#d7a16c',.04,'#866040')+(u.kind==='pot'?pot(true):'')
 if(/smoker|furnace|hopper|cauldron|polished_tuff/.test(n))return rect(.035,.035,.93,.93,'#65797b',.06,B)+rect(.19,.21,.62,.58,n.includes('cauldron')?'#8ddddf':'#344345',.06)+rect(.3,.61,.4,.1,'#fa9e3c')
 if(/crafting|smithing|cartography|loom|jukebox|grindstone|anvil|stonecutter|lectern/.test(n))return rect(.035,.035,.93,.93,'#bd7146',.06,'#6d4e38')+line('M.12 .34H.88M.12 .66H.88M.34 .12V.88M.66 .12V.88','#ffddb4',.068)
 if(k==='glass')return rect(.02,.02,.96,.96,'#8bc4c6',0,'#387580')
 if(k==='trapdoor'||k==='chain'||k==='ladder')return ''
 if(u.kind==='pot'||u.name==='lantern')return rect(.03,.03,.94,.94,'#926647',.025)+(u.kind==='pot'?pot(true):circ(.5,.5,.28,'#ffd381'))
 return rect(-.005,-.005,1.01,1.01,c.roof?'#607873':'#294b4d',.018)+(n.includes('log')?rect(.15,.15,.7,.7,'none',.015,'#fff3'):'')
}

const sheets=[
 ['全岛总览','汐光庄园','海岛导览','从庭院红点出发，面朝北方。左边去林地，右边进主楼，身后是农园。'],
 ['海岛小屋','小屋与阁楼','Y 66  /  71','从庭院向北上台阶。到门廊后直走回家，右转过桥去主楼。'],
 ['主楼一层','仓库与工坊','Y 66','过廊桥进西门。左转往北找箱子和炉子，往东直走到信标。'],
 ['主楼二层','书房与套房','Y 72','主楼梯向北上，塔梯向南上。两段楼梯的起点在不同方向。'],
 ['灯塔','海图阁与灯室','Y 78  /  83','到观景台后，向西进海图阁，向东绕到窄梯南端，面向北登顶。'],
 ['西岸','海钓与远行','Y 64','沿栈道向北去钓鱼，向南去下界门亭。从中间的岔口上桥，通往林地。'],
 ['南庭','泳池与农园','Y 64 – 66','从庭院往东上木阶到泳池，往南穿过花径到农园。'],
 ['跨海桥','栖潮桥','Y 64 – 74','从西岸栈道的两盏灯之间出发，沿着木桥一直向西，就能进入对岸的树林。'],
 ['设备图解','三件设备怎么用','操作指南','先认准方向和房间编号，再按图操作。']
];
const list=pg=>rooms.filter(r=>r.pg===pg);
const at=code=>rooms.find(r=>r.code===code);
const note=(x,y,s,size=19,c=C.blue,a='middle')=>txt(x,y,s,size,c,600,a);
function pin(r,x,y,active){
 const sel=r.code===active,rad=sel?25:22;
 return btn(circ(x,y+3,rad+1,'#123b4236')+circ(x,y,rad,sel?C.accent:C.ink,C.paper,3)+txt(x,y+7,r.code,21,'white',750),'data-room="'+r.code+'"',r.code+' '+r.title);
}
function star(x,y,n=1){
 return group(x,y,n,circ(0,0,15,'#fff',C.accent,3)+circ(0,0,9,C.accent)+circ(0,0,3,'#fff'));
}
function overview(dest){
 const x=a=>450+12.5*(a+.5),z=a=>425+12.5*(a+.5);
 let body=rect(0,0,1000,800,ground(-32,-34))+group(450,425,12.5,island())+compass(928,90)+ruler(70,748,10,12.5)
 if(!dest){
  for(let [a,b,l,p,dx,dz] of [[-3,-14,'海岛小屋',1,-14,-54],[20,-18,'主楼一层',2,0,18],[18,-24,'主楼二层',3,-14,-42],[27,-10,'灯塔',4,88,-14],[-22,-14,'海钓平台',5,4,-61],[-22,2,'下界门亭',5,-10,47],[20,4,'泳池餐亭',6,18,40],[0,15,'四季农园',6,0,8],[-28,-7,'← 栖潮桥',7,16,43],[9,-9,'廊桥',2,0,-41]]){
    let X=x(a),Z=z(b),l1=X+dx,l2=Z+dz;
    body+=btn((Math.abs(dx)+Math.abs(dz)>26?line('M'+X+' '+Z+' L'+l1+' '+l2,C.paper,3)+circ(X,Z,4,C.ink,C.paper,2):'')+tag(l1,l2,l,p===7?C.blue:C.ink,21),'data-page="'+p+'"',l)
  }
  body+=star(x(0),z(0))+tag(x(0),z(0)+40,'庭院起点',C.accent,19)
 }else{
  let path=dest.path.filter(p=>p[0]>=-32).map(([a,b,c])=>[x(a),z(c)]),[X,Z]=path.at(-1);
  body+=rect(0,0,1000,800,'#fff8e03d')+chain(path,'#fffcec',10,'none','stroke-linejoin="round"')+chain(path,C.accent,6,'none','stroke-linejoin="round"')+star(x(0),z(0))+star(X,Z)
  body+=tag(Math.max(135,Math.min(865,X)),Z-43,dest.code+'  '+dest.title+(dest.pg===7?'  继续向西':''),C.accent,23)+tag(x(0)+35,z(0)+45,'庭院',C.ink,18)
  body+=tag(728,749,'俯视投影  ·  楼层变化见路线说明',C.ink,19)
 }
 return body
}
function floorTile(b,x,z,y,c){
 let n=b.name,k=b.kind,ink='#66452918';
 let col=n==='air'?'none':n.includes('water')||b.wet==='true'?'#67c6ce':n.includes('glass')?'#9dd5d2':n.includes('farmland')?'#af8355':n.includes('obsidian')?'#676079':n.includes('grass')?'#a9ca80':n.includes('log')?'#c99862':/sandstone|quartz|diorite/.test(n)?'#fff5d9':n.includes('iron')?'#dcdfd7':n.includes('bamboo')?'#f7d99b':n.includes('warped')?'#94c5b8':n.includes('spruce')?'#d7ae7a':n.includes('jungle')?'#ecc194':n.includes('prismarine')?'#97ccbb':'#f2d4a3';
 let tile=col==='none'?'':rect(-.004,-.004,1.008,1.008,col,0,ink,.023);
 if(n.includes('plank'))tile+=line('M0 .5H1M'+((x+z)%2?.25:.75)+' .5v.5',ink,.02);
 if(n.includes('water')||b.wet==='true')tile+=line('M.02 .5 Q.27 .33 .5 .5 T.98 .5','#fff9',.06)
 if(n.includes('lantern')||n.includes('froglight'))tile+=circ(.5,.5,.29,'#fff8cb','#c59454',.04)
 return tile
}
function glyph(c,u,x,y,z){
 if(u.name==='dragon_head')return rect(.03,.12,.94,.78,'#423455',.1)+rect(.18,.52,.23,.15,'#d187f2')+rect(.6,.52,.23,.15,'#d187f2')
 if(u.name==='amethyst_cluster')return rect(.04,.04,.92,.92,'#678280')+line('M.18 .46L.49 .1 .82 .44 .51 .9Z','#563874',.055,'#ca9de7')
 if(u.name==='barrel'&&c.name==='bookshelf')return furniture(u,A,x,y,z)
 if(c.name==='yellow_stained_glass')return rect(.02,.02,.96,.96,'#ffdd76',0,'#a97643')
 if(c.name==='waxed_cut_copper'&&y===20)return rect(.035,.035,.93,.93,'#cf7b4c',.04,'#934a35')+circ(.5,.5,.25,'#ffcb66')
 if(c.name==='nether_wart')return circ(.5,.5,.33,'#a43d48')+circ(.37,.36,.12,'#de7b73')
 if(['wheat','potatoes','carrots','beetroots'].includes(c.name))return rect(.06,.05,.88,.9,{wheat:'#edbc4f',potatoes:'#aacf63',carrots:'#6da855',beetroots:'#649d57'}[c.name],.17)+line('M.2 .35L.5 .64 .8 .2','#fffecc89',.105)+circ(.43,.65,.17,{wheat:'#ef9732',potatoes:'#f4da9c',carrots:'#ff8029',beetroots:'#c54054'}[c.name])
 if(c.name==='dragon_head')return rect(.03,.12,.92,.76,'#433c48',.15)+rect(.18,.6,.64,.13,'#c488ed')
 if(c.name==='brewing_stand')return furniture({kind:'full',name:'table'},c,x,y,z);
 if(c.name==='air'&&u.name==='lantern')return circ(.5,.5,.23,'#ffd073','#a66123',.055)
 return furniture(c,u,x,y,z)
}
function panel(pg,active,x0,z0,x1,z1,y,X,Z,u,mask=()=>true){
 let floor='',items='',pins='',lines='',a=X-u*x0,b=Z-u*z0;
 for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
  if(!mask(x,z))continue;
  let base=cell(x,y-1,z),c=cell(x,y,z),top=cell(x,y+1,z);
  if(base===A&&c===A)continue;
  let tile=floorTile(base,x,z,y,c),thing=glyph(c,top,x,y,z);
  if(tile)floor+=group(x,z,1,tile)
  if(thing)items+=group(x,z,1,thing)
 }
 for(let [l,r,t,d,f,low,high] of steps)if((y===low||y===high)&&inside(l,t,x0,z0,x1,z1)&&mask(l,t))lines+=stairs(l,r,t,d,f,y);
 for(let r of list(pg)){
  if(r.goal[1]!==y||!inside(...r.label,x0,z0,x1,z1))continue
  let [xx,zz]=r.label;
  if(r.code===active){
    let [lx,,lz]=r.lo,[hx,,hz]=r.hi;
    pins+=rect(a+u*(lx+.07),b+u*(lz+.07),u*(hx-lx+.86),u*(hz-lz+.86),'#ff92520d',3,'#c8542e',2.6)
  }
  pins+=pin(r,a+u*(xx+.5),b+u*(zz+.5),active)
 }
 return group(a,b,u,floor+items+lines)+pins
}
function caption(x,y,t,v){
 return txt(x,y,t,26,C.ink,750,'start')+note(x,y+31,v,19,C.blue,'start')
}
function subbox(x,y,w,h,title,lines){
 let str=rect(x,y,w,h,'#fffdf4',10,'#b9d0bd',1.6)+txt(x+22,y+42,title,25,C.ink,750,'start')
 return str+lines.map((l,i)=>note(x+22,y+84+34*i,l,20,C.blue,'start')).join('')
}
function plan(pg,active){
 let s='',P=(...a)=>panel(pg,active,...a),B=(x,z,...a)=>inside(x,z,...a);
 if(pg===1){
  s+=caption(44,91,'01 – 04   小屋一层','脚下 Y 66')+caption(700,91,'05 – 06   阁楼','脚下 Y 71')
  s+=P(-16,-20,4,-7,3,39,177,29,(x,z)=>x>=-6||z>=-18&&z<=-10)
  s+=P(-5,-20,3,-7,8,697,177,29,(x,z)=>z<=-10||x>=-3&&x<=1)
  s+=note(470,627,'↑  庭院正门',21,C.accent)+note(596,627,'过桥 →',19)+note(142,555,'← 下到钓台',19)
  s+=note(820,629,'向南看农园')+line('M672 68V660','#8fb5a6',1.5,'none','stroke-dasharray="5 6"')
  s+=note(502,744,'两层共用一段楼梯，向北上楼，向南下楼。',21)
 }else if(pg===2){
  s+=P(5,-25,30,-7,3,57,85,34,(x,z)=>x>=14||z>=-10&&z<=-7)
  s+=caption(54,113,'西门进，南门出','从门廊过桥，穿过竹门。')
  s+=subbox(50,198,275,217,'北墙 · 从西向东',['双箱区　材料储存','熔炉 × 2　普通熔炼','高炉 × 1　处理矿物','烟熏炉 × 1　烹饪食物'])
  s+=note(173,564,'小屋方向  ←',22,C.accent)+note(568,769,'↓  泳池甲板',21,C.accent)
  s+=note(494,60,'三层双箱')+note(777,60,'四路独立熔炼')
 }else if(pg===3){
  s+=P(10,-25,30,-7,9,132,79,35,(x,z)=>x>=14||z>=-24&&z<=-14)
  s+=note(432,56,'酿造台 × 4')+note(767,56,'地狱疣 × 10')
  s+=note(172,558,'主楼梯 ↑',20)+note(172,593,'塔梯 ↓',20)+note(172,643,'箭头指向',18)+note(172,671,'上楼方向',18)
  s+=note(530,779,'书房东侧有一格开口，朝西走进书架中间。',20)
 }else if(pg===4){
  let oct=(x,z)=>Math.abs(x-27)+Math.abs(z+10)<=8;
  s+=caption(42,93,'19 – 20   观景层','脚下 Y 78')+caption(652,93,'21   灯室','脚下 Y 83')
  s+=P(16,-23,32,-5,15,37,162,30,(x,z)=>B(x,z,16,-23,28,-12)||B(x,z,22,-15,32,-5)&&oct(x,z))
  s+=P(22,-15,32,-5,20,630,254,30,oct)
  s+=note(791,642,'窄梯向北上行 ↑',21,C.accent)+note(791,677,'灯芯在塔正中',19)
  s+=note(131,592,'海图阁西门 →')+line('M588 62V720','#8fb5a6',1.5,'none','stroke-dasharray="5 6"')
 }else if(pg===5){
  s+=P(-27,-18,-16,6,1,149,57,27,(x,z)=>B(x,z,-25,-18,-20,-11)||B(x,z,-19,-15,-17,-13)||B(x,z,-22,-10,-18,-2)||B(x,z,-25,-2,-16,6)||B(x,z,-27,-9,-23,-5))
  s+=note(505,178,'厨房 →',20,C.accent)+note(86,375,'← 栖潮桥',20,C.accent)+note(511,699,'庭院 →',20,C.accent)
  s+=caption(600,110,'门亭 · 东面立面','在东侧面向西，看向门框。')
  s+=rect(617,216,254,287,'#e5eee2',10)
  for(let i=0;i<5;i++)for(let j=0;j<6;j++)if(!i||i===4||!j||j===5)s+=rect(644+i*40,238+j*40,39,39,'#51455e',1,'#362d41',1)
  s+=note(744,353,'3 × 4',24)+note(744,386,'未点燃',19,C.accent)
  s+=note(744,550,'黑曜石外框 5 × 6 格',21)+note(744,598,'北去钓台  ·  东回庭院',19)
 }else if(pg===6){
  const X=55,Z=82,u=21
  s+=P(-10,-6,12,9,1,X,Z,u,(x,z)=>z>=4&&z<=7||x>=-4&&x<=1)
  s+=P(13,-6,31,10,3,X+23*u,Z,u)
  s+=P(-10,10,11,22,2,X,Z+16*u,u)
  s+=group(X+10*u,Z+6*u,u,stairs(-2,0,-6,-5,'north',1))
  s+=note(675,62,'↑  主楼南门',20,C.accent)+note(257,62,'↑  小屋',20,C.accent)
  s+=note(117,249,'← 西岸',20)+note(137,392,'南下农园 ↓',19,C.accent)
  s+=subbox(593,494,322,176,'四块田 · 每块 20 格',['小麦　　　　胡萝卜','马铃薯　　　甜菜','甘蔗在农园东侧水边'])
 }
 return s+(pg===2?compass(291,104):pg===6?compass(433,130):compass(931,85))+ruler(42,764,5,[0,29,34,35,30,27,21][pg])
}
function draw(pg,active='',route=false){
 let svg=pg===0||route?overview(route?at(active):null):plan(pg,active);
 return '<svg xmlns="http://www.w3.org/2000/svg" role="group" aria-label="'+sheets[pg][1]+' 平面示意图" viewBox="0 0 1000 800" class="chart">'+svg+'</svg>'
}
