const diagrams=[
 ['11','四路熔炼','面朝北看一组炉子','左桶加燃料，右上桶放原料，右下桶收成品。漏斗负责在桶和炉子之间转运。','面朝北，从左到右依次是熔炉、熔炉、高炉、烟熏炉。四路各有自己的燃料桶。'],
 ['16','满级附魔布局','俯视书架，北在上方','从东侧走进书架圈，打开中央附魔台，放入装备和青金石。','15 个书架和附魔台同高。中间一圈留空，火把、地毯和装饰物都放在圈外。'],
 ['12','四层信标','剖面示意，中央透光','到一层中庭打开信标，选择效果，放入支付材料并确认。塔顶灯室只用来观景。','基座四层共 164 个铁块。竖井从中庭穿过楼上玻璃地板，保持光束上方通透。']
]
function machine(i){
 const f=(n,kind='full')=>furniture({name:n,kind},A,0,0,0)
 let s=rect(0,0,400,355,'#e8efe4',8)
 if(i===0){
  let names=['ochre_froglight','barrel','barrel','hopper','hopper','furnace','waxed_cut_copper','hopper','polished_tuff','barrel'];
  for(let j=0;j<10;j++){
    const n=names[j],g=n==='hopper'?rect(.03,.03,.94,.94,'#bec9ba',.03)+line('M.08 .1H.92V.35L.65 .64V.86H.37V.64L.08 .35Z',C.ink,.025,'#516162'):j===6?rect(.02,.02,.96,.96,'#ce7650'):j===8?rect(.02,.02,.96,.96,'#7a8584'):f(n);
    s+=group(131+(j%2)*65,16+64*Math.floor(j/2),64,g)
  }
  for(let [x,y,t] of [[322,49,'原料'],[76,112,'燃料'],[322,177,'炉子'],[322,303,'成品']]){
    s+=tag(x,y,t,t==='成品'?C.blue:C.ink,19)+line('M'+(x>200?262:109)+' '+y+'h17',C.ink,2)
  }
  s+=line('M164 146V178H198m-8 -8 8 8-8 8M229 83v57m-8 -8 8 8 8-8M229 211v57m-8 -8 8 8 8-8','#ffc267',4)
 }else if(i===1){
  for(let x=0;x<5;x++)for(let z=0;z<5;z++){
    let name=cell(x+16,9,z-13).name;
    s+=group(48+55*x,27+55*z,55,rect(0,0,1,1,'#fff9e7',0,'#ccbc9d',.016)+(name==='bookshelf'||name==='enchanting_table'?f(name):''))
  }
  s+=line('M378 164H245l12 -10m-12 10 12 10',C.accent,4)+note(355,141,'东',18,C.accent)+note(185,334,'正中 1 台  ·  周围留空 8 格',18)
 }else{
  for(let j=0;j<4;j++){
    let n=3+2*j
    for(let k=0;k<n;k++)s+=rect(168+33*(k-n/2),159+33*j,32,32,'#fffdf4',1,'#729999',1.4)+line('M'+(172+33*(k-n/2))+' '+(186+33*j)+'h22','#bad1c7',3)
    s+=note(354,181+33*j,n+'×'+n,18)
  }
  s+=rect(159,13,18,105,'#87deda')+rect(166,13,5,105,'#fff')+group(147,115,42,f('beacon'))+tag(264,133,'信标',C.ink,19)+line('M193 133h35',C.ink,2)+note(170,331,'底层 81  +  49  +  25  +  9',18)
 }
 return '<svg aria-hidden="true" viewBox="0 0 400 355">'+s+'</svg>'
}
function equipment(){
 return '<div class="machines">'+diagrams.map(([code,t,view,body,tip],i)=>'<article><header><button data-room="'+code+'">'+code+'</button><h2>'+t+'</h2></header><small>'+view+'</small>'+machine(i)+'<p>'+body+'</p><p class="hint">'+tip+'</p><button class="return" data-room="'+code+'">回到'+at(code).title+' ↗</button></article>').join('')+'</div>'
}
function spanFig(){
 let s=rect(0,0,1000,312,'#ecf2e7')+rect(0,231,1000,81,'#9cd6d3');
 const X=t=>496+(69-t)*9.1,Y=y=>225-y*8.05;
 for(let t=23;t<=115;t++)for(let w of [-4,-3,2,1,0,-2]){
  for(let y=-5;y<=23;y++){
   let c=cell(-t,y,w-7);
   if(c===A||c.name==='air')continue
   let n=c.name,col=n.includes('chain')?'#30605e':n.includes('sandstone')?'#fff7d5':n==='lantern'||n.includes('froglight')?'#f7ad37':n.includes('log')?'#725538':n.includes('stone')?'#65797a':roofColor(c,t,y);
   s+=rect(X(t)+(n.includes('chain')?3:0),Y(y),n.includes('chain')?2.5:9.3,8.25,col)
  }
 }
 s+=rect(0,231,1000,81,'#93d4d4b0')+rect(0,Y(10),73,312-Y(10),'#809f5f')+rect(920,Y(0),80,90,'#c59b60')
 for(let [x,y,l]of [[112,108,'西岸林地  Y 74'],[487,105,'桥心  Y 71'],[869,173,'小岛  Y 64']])s+=tag(x,y,l,C.ink,21)
 s+=line('M705 268H264l11 -10m-11 10 11 10',C.ink,2.5)+tag(483,267,'向西走  ·  93 格新桥面',C.blue,20)
 return '<svg role="img" aria-label="栖潮桥侧立面，西高东低" viewBox="0 0 1000 312">'+s+'</svg>'
}
const stops=[['岛端入口','-542  64  322','23 号栈道的两盏灯之间。面朝西，X 会越来越小。'],['桥心观海座席','-590  71  322','两座桥塔中间是加宽的木平台。南北两边都有座位，正中留给通行。'],['林地出口','-637  74  322','下桥后往西走两格就是草地。回岛时朝东，沿桥直走到栈道。']];
function bridgePanel(){
 return '<div class="bridgepanel"><div class="eyebrow">28 &nbsp; WESTBOUND &nbsp; / &nbsp; Z 322</div><h2>从小岛到林地</h2><p>'+at('28').way+'</p>'+stops.map(([t,c,a],i)=>'<section><div class="row"><b class="number">'+('ABC'[i])+'</b><h3>'+t+'</h3><code>'+c+'</code></div><p>'+a+'</p></section>').join('')+'<div class="actions"><button data-room="23">查看西岸入口 ↗</button><button data-xyz="-542 64 322">复制桥头坐标</button><button data-xyz="-637 74 322">复制林地坐标</button></div><div id="feedback" role="status"></div></div>'
}
