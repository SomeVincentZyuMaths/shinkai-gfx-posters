// Original stereo ambiences for the gallery. No samples, external recordings or song data.
// node web/tools/ambience.cjs     (requires FFmpeg with libmp3lame)
const path = require('node:path');
const fs = require('node:fs');
const {spawnSync} = require('node:child_process');
const out = path.resolve(__dirname,'../site/air');
fs.mkdirSync(out,{recursive:true});
const rate=32000, TAU=2*Math.PI;
let seed=618049;
function rnd(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const specs=[
  {file:'dusk',duration:96,tones:[130.81,196,261.63,293.66,392,493.88],air:.16},
  {file:'rain',duration:108,tones:[110,164.81,220,246.94,329.63,440],air:.29},
  {file:'tide',duration:102,tones:[98,146.83,196,246.94,293.66,440],air:.19}
];
function render({file,duration,tones,air}) {
  const length=rate*duration, mix=new Float32Array(length*2);
  function add(start,span,pan,sample) {
    const begin=Math.floor(start*rate), end=Math.min(length,begin+Math.floor(span*rate));
    const l=Math.sqrt(.5-.47*pan),r=Math.sqrt(.5+.47*pan);
    for(let n=begin;n<end;n++){
      const v=sample((n-begin)/rate);
      mix[n*2]+=v*l;mix[n*2+1]+=v*r;
    }
  }
  for(const pan of [-1,-.15,1]) {
    let low=0,mid=0,hi=0;
    add(0,duration,pan,t=>{
      const w=rnd()*2-1;
      low+=.012*(w-low);mid+=.074*(w-mid);hi+=.37*(w-hi);
      const swell=(.5+.5*Math.cos(t*.815+.39*Math.sin(t*.301)+pan*.56))**2;
      const level=file==='tide'? .31+1.5*swell:.87+.2*Math.sin(t*.53+pan);
      return (low*.78+mid*.27+hi*(file==='rain'?.098:.028))*level*air;
    });
  }
  // Independent, slowly beating partials. No sampled melodies.
  tones.forEach((f,j)=>{
    for(const detune of [-1,1]){
      const drift=detune*(.036+rnd()*.09), phase=rnd()*TAU, cycle=14+24*rnd();
      add(0,duration,detune*(.22+.29*rnd()),t=>{
        const a=TAU*t*(f+drift)+phase+.17*Math.sin(t*.53+phase);
        const sw=.50+.33*Math.sin(t*TAU/cycle+phase)+.13*Math.sin(t*.32+phase*.4);
        return .042*sw*(Math.sin(a)+.105*Math.sin(a*2.002)+.032*Math.sin(a*3.01))/(1+j*.27);
      });
    }
  });
  for(let t=2;t<duration-3;t+=4+rnd()*7){
    const f=tones[2+Math.floor(rnd()*4)]*2,pan=rnd()*1.7-.85;
    for(let echo=0;echo<7;echo++){
      const amp=.035*Math.pow(.58,echo);
      add(t+echo*.427,9,pan*(echo%2?-1:1),u=>{
        const p=TAU*f*u;
        return amp*(1-Math.exp(-u*9))*Math.exp(-u*.68)*
          (Math.sin(p)+.55*Math.sin(p*1.0011)+.13*Math.sin(p*2.007)*Math.exp(-u*2));
      });
    }
  }
  if(file==='rain')for(let t=0;t<duration;t+=.01+rnd()*.09){
    const f=400+1650*rnd(),v=rnd()**3*.038;
    add(t,.18,2*rnd()-1,u=>v*Math.sin(TAU*f*u*(1+u*1.75))*Math.exp(-u*44)*(1-Math.exp(-u*410)));
  }
  for(let i=0;i<length;i++){
    const edge=Math.min(1,i/(rate*2.8),(length-i)/(rate*4));
    for(let ch=0;ch<2;ch++)mix[2*i+ch]=Math.tanh(mix[2*i+ch]*2.6)*edge*edge*(3-2*edge);
  }
  const result=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','f32le','-ar',String(rate),
    '-ac','2','-i','pipe:0','-c:a','libmp3lame','-b:a','128k','-map_metadata','-1','-metadata',
    'title=Light and Wind / '+file,'-metadata','comment=Original synthesized ambient soundscape',path.join(out,file+'.mp3')],
    {input:Buffer.from(mix.buffer)});
  if(result.status!==0) throw result.error||Error(result.stderr.toString());
  console.log('Rendered',file,duration);
}
specs.forEach(render);
