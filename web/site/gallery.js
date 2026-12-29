import {planes} from './art/planes.js';
const $=id=>document.getElementById(id);
const movies=['你的名字。','天气之子','铃芽户缔'];
const names=['立花泷','黄昏之时','宫水三叶','天野阳菜','云间放晴','森岛帆高','岩户铃芽','常世之门','宗像草太'];
const angles=[1,-1,-1,1,1,-1,1,-1,-1];
const id=n=>String(n+1).padStart(2,'0');
const file=(n,p,large=false)=>'./art/'+id(n)+'/'+p+(large?'@2x':'')+'.webp';
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const wall=$('wall');
const body=document.body;
const tiles=[];
const pi=Math.PI, sin=Math.sin;
let quiet=reduce.matches, view=-1, scene=0, activeClock=0, prevTime=0, coverId=-1;
let chooseMovie=()=>{}, swiped=false;
const stars=$('stars');
function starField(){
  const w=innerWidth,h=innerHeight,d=Math.min(devicePixelRatio,2);
  stars.width=w*d;stars.height=h*d;
  const c=stars.getContext('2d');
  c.scale(d,d);
  let seed=765;
  const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223)>>>0)/4294967296;
  for(let k=0;k<w*h/1900;k++){
    const x=w*rnd(),y=h*rnd(),r=.23+rnd()**4*.93;
    c.fillStyle=k%5?'#e8f1ff':'#afcaff';
    c.globalAlpha=.1+.63*rnd();c.beginPath();c.arc(x,y,r,0,2*pi);c.fill();
    if(r>1.08 && rnd()>.45){
      const a=c.createRadialGradient(x,y,0,x,y,9);
      a.addColorStop(0,'#f8fcff');a.addColorStop(.16,'#74aaffaa');a.addColorStop(1,'#83b6ff00');
      c.globalAlpha=.68;c.fillStyle=a;c.fillRect(x-9,y-9,18,18);
      c.fillStyle='#d8ecff';c.fillRect(x-3.5,y-.27,7,.54);c.fillRect(x-.27,y-4,.54,8);
    }
  }
}
addEventListener('resize',starField);
starField();
function image(n,p){
  const el=new Image();
  el.alt='';el.decoding='async';el.className='plane '+p;el.draggable=false;
  el.src=file(n,p);
  return el;
}
export function showScene(i){
  scene=i;
  tiles.forEach((o,k)=>o.button.classList.toggle('current',Math.floor(k/3)===i));
  if(coverId!==i){
    coverId=i;
    const n=i*3+1;
    document.querySelector('.cover').replaceChildren(...planes[n].map(p=>image(n,p)));
    const palettes=[['#202953','#0e1c3f','#0b132e'],['#11263f','#123450','#091727'],['#231a44','#1d2149','#0b172c']];
    $('atmosphere').style.background='linear-gradient(165deg,'+palettes[i].join(',')+')';
  }
}
function mount(n){
  const button=document.createElement('button');
  button.className='tile';
  button.setAttribute('aria-label','放大 '+movies[Math.floor(n/3)]+' · '+names[n]);
  button.type='button';
  const art=document.createElement('div');
  art.className='art';
  const o={button,art,n,layers:{},x:0,y:0,dx:0,dy:0,hi:false};
  const loads=[];
  for(const p of planes[n]){
    let group=art;
    if(n===7 && ['door','actor','reflection'].includes(p)){
      if(!o.layers.gate){
        const gate=document.createElement('div');
        gate.className='gate';
        art.append(gate);o.layers.gate=gate;
      }
      group=o.layers.gate;
    }
    const el=image(n,p);
    if(p==='actor'&&n===7)el.style.transformOrigin='58% 59%';
    if(p==='reflection')el.style.transformOrigin='50% 84%';
    if(p==='title')el.style.transformOrigin=['28% 80%','50% 25%','23% 76%','28% 80%','50% 13%','25% 80%','78% 80%','50% 18%','24% 83%'][n];
    group.append(el);o.layers[p]=el;
    if(p==='reflection'){
      const canvas=document.createElement('canvas');
      canvas.className='wave';canvas.setAttribute('aria-hidden','true');
      group.append(canvas);o.water=canvas.getContext('2d');o.paint=-1;
    }
    loads.push(el.decode());
  }
  const glass=document.createElement('span');glass.className='glass';
  button.append(art,glass);wall.append(button);
  Promise.allSettled(loads).then(()=>button.classList.add('ready'));
  button.onclick=()=>{if(swiped){swiped=false;return}if(view===n)changeView(-1);else changeView(n)};
  button.onpointermove=e=>{
    if(quiet || e.pointerType==='touch')return;
    const rect=button.getBoundingClientRect();
    o.dx=(e.clientX-rect.left)/rect.width*2-1;
    o.dy=(e.clientY-rect.top)/rect.height*2-1;
  };
  button.onpointerleave=()=>{o.dx=0;o.dy=0};
  tiles.push(o);
}
async function resolution(o,hd){
  if(o.hi===hd)return;
  o.hi=hd;
  for(const p of planes[o.n]){
    const url=file(o.n,p,hd);
    const img=new Image();img.src=url;
    img.decode().then(()=>{if(o.hi===hd)o.layers[p].src=url}).catch(()=>{});
  }
}
export function changeView(n){
  const old=view;
  view=n;
  body.classList.toggle('solo',view>=0);
  tiles.forEach((o,i)=>{
    o.dx=0;o.dy=0;
    o.button.inert=n>=0&&i!==n;
    o.button.setAttribute('aria-label',(i===n?'收起 ':'放大 ')+movies[Math.floor(i/3)]+' · '+names[i]);
    resolution(o,i===n);
  });
  if(n>=0){
    $('position').textContent=id(n)+' / 09';
    chooseMovie(Math.floor(n/3));
    tiles[n].button.focus({preventScroll:true});
  }else if(old>=0)tiles[old].button.focus({preventScroll:true});
  frame(activeClock);
}
export function inView(){return view>=0}
export function stepView(s){if(view>=0)changeView((view+s+9)%9)}
$('prevView').onclick=()=>stepView(-1);
$('nextView').onclick=()=>stepView(1);
$('closeView').onclick=()=>changeView(-1);
let start;
wall.addEventListener('touchstart',e=>{
  swiped=false;
  const f=e.touches[0];
  start=e.touches.length===1?[f.clientX,f.clientY]:null;
},{passive:true});
wall.addEventListener('touchend',e=>{
  if(!start||view<0)return;
  const f=e.changedTouches[0], dx=f.clientX-start[0];
  if(Math.abs(dx)>38 && Math.abs(dx)>1.4*Math.abs(f.clientY-start[1])){
    swiped=true;stepView(dx<0?1:-1);
    setTimeout(()=>swiped=false,350);
  }
  start=null;
},{passive:true});
function place(el,x,y,z,alpha=1){
  if(!el)return;
  el.style.transform='translate3d('+x.toFixed(4)+'%,'+y.toFixed(4)+'%,0) scale('+z.toFixed(5)+')';
  if(alpha<1 || el.style.opacity)el.style.opacity=alpha.toFixed(3);
}
// Sample just the lowest 18% of the transparent water layer. The top row stays
// locked to the threshold; displacement grows toward the foreground.
function water(o,t){
  const src=o.layers.reflection;
  if(!src.complete||!src.naturalWidth)return;
  if(t-o.paint<.049&&o.paint>=0)return;
  o.paint=t;
  const c=o.water,w=o.hi?1200:440,h=Math.round(w*.18),sw=src.naturalWidth;
  if(c.canvas.width!==w){c.canvas.width=w;c.canvas.height=h}
  c.clearRect(0,0,w,h);
  const dh=sw*.18/h;
  for(let j=0;j<h;j+=2){
    const f=j/h, k=f*(2-f);
    const dx=w*.006*k*(sin(29*f+t*1.5)+.52*sin(52*f-1.17*t));
    const dy=dh*k*sin(24*f-t*1.1)*.86;
    c.drawImage(src,0,sw*.82+dh*j+dy,sw,dh*2,dx,j,w,2);
  }
  c.canvas.style.opacity=String(.942+.055*sin(t*.85));
  src.style.visibility='hidden';
}
function frame(time){
  const live=body.classList.contains('playing');
  for(const o of tiles){
    const n=o.n;
    if(view>=0&&n!==view)continue;
    const l=o.layers;
    if(quiet){
      for(const el of Object.values(l)){el.style.transform='';el.style.opacity='';el.style.visibility=''}
      if(o.water)o.paint=-1;
      continue;
    }
    o.x+=(o.dx-o.x)*.09;o.y+=(o.dy-o.y)*.09;
    const x=o.x,y=o.y,dir=angles[n];
    const t=time+n*3.63;
    const wave=sin(t*.41),wind=sin(t*.29),breath=sin(t*(.6+n*.012)),slow=sin(t*.19);
    const focus=(live&&Math.floor(n/3)===scene)||view===n;
    const level=focus?1:.76;
    const sw=.26*dir*wind;
    place(l.sky,sw-.64*x,.3*slow-.55*y,1.028+.008*slow,.985+.015*slow);
    place(l.town,.22*wind-.42*x,.21*slow-.24*y,1.017+.005*wave);
    place(l.comet,-.56*wind-.4*x,.39*wind-.33*y,1+.009*slow,.93+.069*sin(.93*t));
    place(l.cord,sw+.23*x,.35*wave+.27*y,1.021);
    place(l.gate,.28*slow+.38*x,.16*wind+.22*y,1.012+.007*wave);
    if(n===7){
      // The hand stays on the knob. The water inherits all movement of the doorway.
      place(l.actor,0,0,1+.004*breath);
      water(o,t);
    }else if(n===1||n===4){
      place(l.actor,.11*wind+.19*x,.09*breath+.18*y,1.008+.003*breath);
    }else{
      place(l.actor,.19*wind*dir+.44*x,.22*breath*level+.34*y,1.022+.0058*level*breath);
    }
    place(l.title,-.3*wave*dir-.52*x,.5*sin(.46*t+.9)-.48*y,1+.009*sin(.49*t+.3));
    place(l.flowers,.34*wave+.62*x,-.39*wind+.36*y,1.033+.008*wind);
    place(l.thread,.47*wave+.55*x,.63*wind+.48*y,1.046+.005*wave);
    place(l.breeze,dir*wind*1.63+.62*x,.95*wave+.45*y,1.043+.013*slow);
    place(l.leaves,dir*wave*1.46+1.25*x,1.28*sin(.35*t)+y,1.067+.009*wind);
    place(l.glints,.36*wave+.65*x,.46*sin(.52*t)+.48*y,1.024,.83+.154*sin(.92*t));
  }
}
function raf(now){
  if(quiet || document.hidden){prevTime=0;return}
  if(!prevTime||now-prevTime>=31){
    activeClock+=prevTime?Math.min(90,now-prevTime)*.001:0;
    frame(activeClock);prevTime=now;
  }
  timer=requestAnimationFrame(raf);
}
let timer=0;
function setMotion(on){
  quiet=!on;
  body.classList.toggle('still',quiet);
  const m=$('motion');m.setAttribute('aria-pressed',String(on));
  m.title=on?'暂停动效':'开启动效';m.setAttribute('aria-label',m.title);
  cancelAnimationFrame(timer);
  prevTime=0;frame(activeClock);
  if(on)timer=requestAnimationFrame(raf);
}
$('motion').onclick=()=>setMotion(quiet);
reduce.addEventListener('change',e=>setMotion(!e.matches));
document.addEventListener('visibilitychange',()=>setMotion(!quiet));
export function initGallery(onScene){
  chooseMovie=onScene;
  planes.forEach((_,i)=>mount(i));showScene(0);setMotion(!quiet);
}
