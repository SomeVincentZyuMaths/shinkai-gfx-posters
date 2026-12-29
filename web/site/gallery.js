import {planes} from './art/planes.js';
import {createTilt} from './tilt.js';
const $=id=>document.getElementById(id);
const movies=['你的名字。','天气之子','铃芽户缔'];
const names=['立花泷','黄昏之时','宫水三叶','天野阳菜','云间放晴','森岛帆高','岩户铃芽','常世之门','宗像草太'];
const id=n=>String(n+1).padStart(2,'0');
const file=(n,p,large=false)=>'./art/'+id(n)+'/'+p+(large?'@2x':'')+'.webp';
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const wall=$('wall');
const body=document.body;
const tiles=[];
const pi=Math.PI, sin=Math.sin;
let quiet=reduce.matches, view=-1, activeClock=0, prevTime=null, coverId=-1;
let tilt, timer=0, strength=quiet?0:1;
let chooseMovie=()=>{}, swiped=false;
const stars=$('stars');

// Exact two-stage damping for a fixed sample. A display's refresh rate only
// determines how often we see the curve, not the speed of the response.
function axis(){
  let mid=0, value=0;
  return (target,dt,rate=15)=>{
    const k=dt*rate, decay=Math.exp(-k);
    value=target+(value-target+k*(mid-target))*decay;
    mid=target+(mid-target)*decay;
    return value;
  };
}
const leanX=axis(),leanY=axis();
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
  tiles.forEach((o,k)=>o.button.classList.toggle('current',Math.floor(k/3)===i));
  if(coverId!==i){
    coverId=i;
    const n=i*3+1;
    document.querySelector('.cover').replaceChildren(...planes[n].map(p=>image(n,p)));
    $('atmosphere').dataset.scene=i;
  }
}
function mount(n){
  const button=document.createElement('button');
  button.className='tile';
  button.setAttribute('aria-label','放大 '+movies[Math.floor(n/3)]+' · '+names[n]);
  button.type='button';
  const art=document.createElement('div');
  art.className='art';
  const o={button,n,layers:{},x:axis(),y:axis(),zoom:axis(),dx:0,dy:0,hover:false,hi:false};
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
    if(p==='title')el.style.transformOrigin=['28% 80%','50% 25%','23% 76%','28% 80%','50% 13%','25% 80%','78% 80%','50% 18%','24% 83%'][n];
    group.append(el);o.layers[p]=el;
    if(p==='reflection'){
      const canvas=document.createElement('canvas');
      canvas.className='wave';canvas.setAttribute('aria-hidden','true');
      group.append(canvas);o.water=canvas.getContext('2d');
    }
    loads.push(el.decode());
  }
  const glass=document.createElement('span');glass.className='glass';
  button.append(art,glass);wall.append(button);
  Promise.allSettled(loads).then(()=>button.classList.add('ready'));
  button.onclick=()=>{if(swiped){swiped=false;return}if(view===n)changeView(-1);else changeView(n)};
  button.onpointerenter=button.onpointermove=e=>{
    if(quiet || e.pointerType==='touch')return;
    o.hover=true;
    const rect=button.getBoundingClientRect();
    o.dx=(e.clientX-rect.left)/rect.width*2-1;
    o.dy=(e.clientY-rect.top)/rect.height*2-1;
  };
  button.onpointercancel=button.onpointerleave=()=>{o.dx=o.dy=0;o.hover=false};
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
    o.dx=o.dy=0;o.hover=false;
    o.button.inert=n>=0&&i!==n;
    o.button.setAttribute('aria-label',(i===n?'收起 ':'放大 ')+movies[Math.floor(i/3)]+' · '+names[i]);
    resolution(o,i===n);
  });
  if(n>=0){
    $('position').textContent=id(n)+' / 09';
    chooseMovie(Math.floor(n/3));
    tiles[n].button.focus({preventScroll:true});
  }else if(old>=0)tiles[old].button.focus({preventScroll:true});
  frame(0);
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
  const k=strength;
  el.style.transform='translate3d('+(k*x).toFixed(5)+'%,'+(k*y).toFixed(5)+'%,0) scale('+(1+k*(z-1)).toFixed(6)+')';
  if(alpha<1 || el.style.opacity)el.style.opacity=(1+k*(alpha-1)).toFixed(3);
}

// Only displace the water below the threshold. Reuse the softened reflection in
// the artwork and leave the first few rows fixed at the foot of the door.
function water(o,t){
  const src=o.layers.reflection;
  if(!src.complete||!src.naturalWidth)return;
  const c=o.water,w=o.hi?1200:400,h=Math.round(w*.18),sw=src.naturalWidth;
  if(c.canvas.width!==w){c.canvas.width=w;c.canvas.height=h}
  c.clearRect(0,0,w,h);
  const dh=sw*.18/h;
  for(let j=0;j<h;j+=2){
    const f=j/h, u=Math.max(0,(f-.16)/.84), k=strength*u*u*(3-2*u);
    const dx=w*.006*k*(sin(25*f+t*1.26)+.42*sin(47*f-.92*t));
    const dy=dh*.7*k*sin(24*f-t);
    c.drawImage(src,0,sw*.82+dh*j+dy,sw,dh*2,dx,j,w,2);
  }
  c.canvas.style.opacity=String(1-strength*(.05+.045*sin(t*.8)));
  src.style.visibility='hidden';
}

const clamp=v=>Math.min(1,Math.max(-1,v));
function frame(dt){
  if(!strength)return;
  const t=activeClock;
  const tx=leanX(tilt.x,dt,17), ty=leanY(tilt.y,dt,17);
  const sx=strength*(.68*sin(t*.19)-1.55*tx);
  const sy=strength*(.55*sin(t*.23+.8)-1.35*ty);
  stars.style.transform='translate3d('+sx.toFixed(5)+'%,'+sy.toFixed(5)+'%,0) scale('+(1+.052*strength)+')';

  for(const o of tiles){
    const n=o.n;
    const x=clamp(tx+o.x(o.dx,dt)), y=clamp(ty+o.y(o.dy,dt));
    const hover=o.zoom(view<0&&o.hover?1:0,dt,7);
    if(view>=0&&n!==view)continue;
    const l=o.layers;

    // One slow camera move per film. Neighbours follow the same arc with
    // a small lag. The input shifts the viewpoint, never the image geometry.
    const phase=Math.floor(n/3)*1.94+(n%3-1)*.42;
    const pan=.79*sin(.32*t+phase)+.21*sin(.17*t+1.7*phase);
    const lift=.76*sin(.26*t+phase+.8)+.24*sin(.16*t-phase);
    const push=.5+.5*sin(.34*t+phase-.94);
    const wind=.68*sin(.43*t+phase)+.32*sin(.23*t+phase+.92);
    const gust=sin(.41*t+phase+.89);
    const zoom=.014*hover;
    const farX=-.74*pan-1.56*x, farY=-.49*lift-1.16*y;
    const nearX=.43*pan+.78*x, nearY=.27*lift+.61*y;

    // 02's sky contains both silhouettes; 05's rooftop contains their legs.
    // Move that plate with the portrait, keeping the original stacking order.
    const duoBase=n===1?l.sky:n===4?l.town:null;
    if(l.sky!==duoBase)place(l.sky,farX,farY,1.053+.017*push+zoom);
    if(l.town!==duoBase)place(l.town,.42*farX,.4*farY,1.026+.02*push+zoom);
    place(l.comet,.78*farX-.64*wind,.72*farY+.42*wind,1.057+.017*push+zoom,.92+.077*gust);
    place(l.cord,.43*wind+.24*x,.63*gust+.3*y,1.027+.017*push+zoom);
    if(n===7){
      // One rigid transform keeps the hand, knob, sill and water aligned.
      place(l.gate,nearX,nearY,1.024+.026*push+zoom);
      water(o,t);
    }else if(duoBase){
      for(const layer of [duoBase,l.actor]){
        place(layer,.56*nearX,.46*nearY,1.019+.021*push+zoom);
      }
    }else{
      place(l.actor,nearX,nearY,1.03+.024*push+zoom);
    }
    place(l.title,.14*pan+.32*x,.18*lift+.24*y,1+.005*push+zoom*.36);
    place(l.flowers,.86*wind+1.04*x,.62*gust+.74*y,1.046+.025*push+zoom);
    place(l.thread,.92*wind+1.12*x,.72*gust+.8*y,1.05+.025*push+zoom);
    place(l.breeze,1.76*wind+1.36*x,.96*gust+.91*y,1.071+.018*push+zoom);
    place(l.leaves,2.16*wind+2.01*x,1.54*gust+1.48*y,1.092+.025*push+zoom);
    place(l.glints,.67*wind+.94*x,.54*gust+.72*y,1.041+.021*push+zoom,.83+.15*sin(.81*t+phase));
  }
}

function raf(now){
  const dt=prevTime===null?0:Math.min(.05,Math.max(0,(now-prevTime)/1000));
  prevTime=now;
  activeClock+=dt;
  // If the page opened with reduced motion, ease in from the original print.
  const u=Math.min(1,activeClock/1.3);
  if(strength<1)strength=u*u*(3-2*u);
  frame(dt);
  timer=requestAnimationFrame(raf);
}
function syncPlayback(){
  cancelAnimationFrame(timer);
  prevTime=null;
  const running=!quiet&&!document.hidden;
  tilt.setRunning(running);
  if(running)timer=requestAnimationFrame(raf);
  else for(const o of tiles){o.dx=o.dy=0;o.hover=false}
}
function setMotion(on){
  quiet=!on;
  body.classList.toggle('still',quiet);
  const m=$('motion');m.setAttribute('aria-pressed',String(on));
  m.title=on?'暂停动效':'开启动效';m.setAttribute('aria-label',m.title);
  syncPlayback();
}
$('motion').onclick=()=>setMotion(quiet);
reduce.addEventListener('change',e=>setMotion(!e.matches));
document.addEventListener('visibilitychange',syncPlayback);
export function initGallery(onScene,notice){
  chooseMovie=onScene;
  tilt=createTilt($('tilt'),notice);
  planes.forEach((_,i)=>mount(i));showScene(0);setMotion(!quiet);
}
