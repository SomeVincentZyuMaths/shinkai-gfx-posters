// Small UI glyphs in a common 24-unit grid.
const symbols = {
  tilt({ctx,line,arc,dot}){
    ctx.save();ctx.translate(12,12);ctx.rotate(.27);
    line(-4,-8.5,4,-8.5,5,-7.5,5,7.5,4,8.5,-4,8.5,-5,7.5,-5,-7.5,-4,-8.5);dot(0,5.6,.95);
    ctx.restore();
    arc(12,12,10.3,.95,1.26);arc(12,12,10.3,-.05,.26);
  },
  wind({arc,line}){
    line(3,8,12,8);arc(12,5.5,2.5,.5,-.96,true);
    line(2,12,19,12);arc(19,9.5,2.5,.5,-.91,true);
    line(5,16,14,16);arc(14,18.5,2.5,-.5,.95);
  },
  info({arc,line,dot}){arc(12,12,9);dot(12,7.5,1.15);line(12,11,12,16.7)},
  expand({line}){line(4,9,4,4,9,4);line(15,4,20,4,20,9);line(20,15,20,20,15,20);line(9,20,4,20,4,15)},
  shrink({line}){line(9,4,9,9,4,9);line(15,4,15,9,20,9);line(20,15,15,15,15,20);line(4,15,9,15,9,20)},
  music({line,dot}){line(8,17,8,6,20,3,20,15);line(8,9,20,6);dot(5.5,18,3);dot(17.5,15.5,3)},
  back({line}){line(10,5,3,12,10,19);line(3,12,21,12)},
  left({line}){line(15,5,8,12,15,19)},
  right({line}){line(9,5,16,12,9,19)},
  close({line}){line(5,5,19,19);line(5,19,19,5)},
  folder({line}){line(3,18,3,5,9,5,11.5,7.5,20,7.5,20,10);line(3,19,6,10.5,22,10.5,19,19,3,19)},
  volume({line,arc}){line(3,9,7,9,12,5,12,19,7,15,3,15,3,9);arc(12,12,5,-.23,.23);arc(12,12,9,-.24,.24)},
  mute({line}){line(3,9,7,9,12,5,12,19,7,15,3,15,3,9);line(16,9,22,15);line(16,15,22,9)},
  queue({line,poly}){line(3,5,21,5);line(3,12,13,12);line(3,19,13,19);poly(16,12,22,16,16,20)},
  prev({poly,ctx}){ctx.fillRect(4,5,2.2,14);poly(19,5,8,12,19,19)},
  next({poly,ctx}){ctx.fillRect(18,5,2.2,14);poly(5,5,16,12,5,19)},
  pause({ctx}){ctx.fillRect(6.5,5,3.8,14);ctx.fillRect(14,5,3.8,14)},
  play({poly}){poly(7,4,20,12,7,20)},
  loop({line,ctx}){
    line(14.5,2.5,18,6,14.5,9.5);line(9.5,14.5,6,18,9.5,21.5);
    ctx.beginPath();ctx.moveTo(18,6);ctx.lineTo(7,6);ctx.quadraticCurveTo(3,6,3,10);ctx.lineTo(3,13);ctx.stroke();
    ctx.beginPath();ctx.moveTo(6,18);ctx.lineTo(17,18);ctx.quadraticCurveTo(21,18,21,14);ctx.lineTo(21,11);ctx.stroke();
  },
  one(t){symbols.loop(t);t.ctx.font='bold 9px sans-serif';t.ctx.fillText('1',10,15.2)},
  stop({line}){line(3,5,20,5);line(3,12,14,12);line(3,19,13,19);line(18,12,18,19);line(15,16,18,19,21,16)}
};
export function icon(el,key,label){
  if(label) el.setAttribute('aria-label',label);
  el.title=el.getAttribute('aria-label')||el.textContent;
  el.dataset.icon=key;
  let canvas=el.querySelector('canvas');
  if(!canvas){canvas=document.createElement('canvas');canvas.setAttribute('aria-hidden','true');el.prepend(canvas)}
  canvas.width=canvas.height=72;
  const ctx=canvas.getContext('2d');
  ctx.scale(3,3);ctx.fillStyle=ctx.strokeStyle=key==='play'||key==='pause'||el.classList.contains('primary')?'#10182d':'#f3f5ff';
  ctx.lineWidth=1.65;ctx.lineJoin=ctx.lineCap='round';
  const draw=(points,fill)=>{ctx.beginPath();for(let i=0;i<points.length;i+=2)ctx.lineTo(points[i],points[i+1]);if(fill)ctx.fill();else ctx.stroke()};
  symbols[key]({
    ctx,line:(...args)=>draw(args,false),poly:(...args)=>draw(args,true),
    arc:(x,y,r,a=0,b=2,reverse=false)=>{ctx.beginPath();ctx.arc(x,y,r,Math.PI*a,Math.PI*b,reverse);ctx.stroke()},
    dot:(x,y,r)=>{ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fill()}
  });
}
document.querySelectorAll('[data-icon]').forEach(el=>icon(el,el.dataset.icon));
