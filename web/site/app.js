import {icon} from './icons.js';
import {initGallery, inView, stepView, changeView, showScene} from './gallery.js';
import {base, movie, cuesFor, cueAt} from './lyrics.js';

const $=id=>document.getElementById(id);
const films=['你的名字。','天气之子','铃芽户缔'];
const scenes=['黄昏之时','云间放晴','常世之门'];
const durations=[96,108,102];
const ambient=['dusk','rain','tide'].map((file,i)=>({
  name:scenes[i],subtitle:'原创环境声',url:'./air/'+file+'.mp3',film:i,
  cues:[],length:durations[i],ambient:true
}));
const slots=ambient.slice(), originals=new Map(), subtitles=new Map();
const accepted=/\.(mp3|wav|flac|m4a|aac|ogg|opus)$/i;
const subtitle=/\.(lrc|srt)$/i;
const modes=['loop','one','stop'], modeNames=['列表循环','单曲循环','顺序播放'];
const lyricLabels=['关闭歌词','日文与中文','日文','中文','日文、罗马音与中文'];
let current=0, player, tail=null, attenuation=1, fadeFrame=0, mode=0, language=1;
let seeking=false, cue=null, toastTimer, progressTimer, userSelected=false;
const volume=()=>Number($('gain').value);
let muted=false;
function notice(msg){
  $('notice').textContent=msg;$('notice').hidden=false;
  clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('notice').hidden=true,3200);
}
function range(el){el.style.setProperty('--fill',100*(el.valueAsNumber-Number(el.min))/(Number(el.max)-Number(el.min))+'%')}
function duration(){return Number.isFinite(player.duration)?player.duration:(slots[current].length||0)}
function time(s){return Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0')}
function showPlaying(value){
  document.body.classList.toggle('playing',value);
  icon($('play'),value?'pause':'play',value?'暂停':'播放');
  scheduleProgress();
}
function scheduleProgress(){
  clearInterval(progressTimer);
  if(!document.hidden && document.body.classList.contains('playing'))progressTimer=setInterval(sync,90);
}
function adjust(){
  const value=muted?0:volume();
  player.volume=value*attenuation;
  if(tail)tail.volume=value*(1-attenuation);
  icon($('mute'),value?'volume':'mute',value?'静音':'取消静音');
  range($('gain'));
}
function endFade(){
  cancelAnimationFrame(fadeFrame);attenuation=1;
  if(tail){tail.pause();tail.removeAttribute('src');tail.load();tail=null}
  player.volume=muted?0:volume();
}
function fade(from,to){
  const t=performance.now();
  function update(now){
    if(player!==to||tail!==from)return;
    const ratio=Math.min(1,Math.max(0,(now-t)/1450));
    attenuation=ratio*ratio*(3-2*ratio);
    const v=muted?0:volume();
    from.volume=v*(1-attenuation);to.volume=v*attenuation;
    if(ratio>=1)endFade();else fadeFrame=requestAnimationFrame(update);
  }
  fadeFrame=requestAnimationFrame(update);
}
async function resume(){
  const target=player;
  try{
    await target.play();
    if(target!==player)return;
    if(tail)fade(tail,target);
    showPlaying(true);
  }catch(e){
    if(target!==player||e.name==='AbortError')return;
    endFade();showPlaying(false);
    notice(e.name==='NotAllowedError'?'点击播放继续听。':'无法播放当前音频，请换一个文件。');
  }
}
function togglePlay(){
  userSelected=true;
  if(player.paused)resume();
  else {endFade();player.pause();showPlaying(false)}
}
function captionLayout(){
  const has=language!==0&&slots[current].cues.length>0;
  $('verse').hidden=!has;
  const landscape=innerHeight<601&&innerWidth>innerHeight;
  const css=landscape?[0,40,24,24,53]:innerWidth<=700?[0,92,54,54,124]:[0,63,42,42,80];
  document.documentElement.style.setProperty('--verse',(has?css[language]:0)+'px');
  $('lyrics').classList.toggle('on',has);
  cue=undefined;syncText();
}
function syncText(){
  const found=cueAt(slots[current].cues,player.currentTime-$('offset').valueAsNumber);
  if(cue===found)return;
  cue=found;
  $('original').textContent=language!==3&&found?found.ja:'';
  $('romaji').textContent=language===4&&found?found.romaji:'';
  $('translation').textContent=language!==2&&found?found.zh|| (language===3?found.ja:''):'';
}
function sync(){
  const t=player.currentTime||0, total=duration();
  if(!seeking){
    $('seek').max=String(total||1);$('seek').value=t;range($('seek'));
    $('clock').textContent=time(t);
    $('seek').setAttribute('aria-valuetext',time(t)+' / '+time(total));
  }
  $('length').textContent=time(total);
  syncText();
}
function updateInfo(){
  const item=slots[current];
  showScene(item.film);
  $('track').textContent=item.name;
  $('artist').textContent=films[item.film]+' · '+item.subtitle;
  $('library').title=item.name+' · 播放列表';
  captionLayout();sync();
}
function select(index,play=true){
  const prev=player;
  if(prev)endFade();
  current=(index+3)%3;
  const item=slots[current];
  if(prev && prev.src===new URL(item.url,location.href).href){
    if(play&&prev.paused)resume();
    updateInfo();return;
  }
  const a=new Audio();
  a.preload='metadata';a.src=item.url;player=a;seeking=false;
  if(prev&&!prev.paused&&play&&!prev.ended){tail=prev;attenuation=0}
  else if(prev){prev.pause();prev.removeAttribute('src');prev.load()}
  adjust();
  a.addEventListener('loadedmetadata',()=>{if(a===player){item.length=a.duration;sync()}});
  a.addEventListener('timeupdate',()=>{if(a===player)sync()});
  a.addEventListener('pause',()=>{if(a===player&&!a.ended)showPlaying(false)});
  a.addEventListener('play',()=>{if(a===player)showPlaying(true)});
  a.addEventListener('ended',()=>{
    if(a!==player)return;
    endFade();
    if(mode===1){a.currentTime=0;resume()}
    else if(mode===2&&current===2){showPlaying(false);sync()}
    else select(current+1,true);
  });
  updateInfo();
  if(play)resume();else showPlaying(false);
}
function chooseFilm(i){
  userSelected=true;
  if(slots[current].film===i){
    if(player.paused)resume();
    return;
  }
  const alt=slots.findIndex(s=>s.film===i);
  if(alt!==-1)select(alt);
}
function songRow(item,i){
  const row=document.createElement('div');row.className='song';
  const choose=document.createElement('button'),description=document.createElement('span');
  const small=document.createElement('small');
  const num=document.createElement('span');num.textContent='0'+(i+1);
  description.textContent=item.name;small.textContent=films[item.film]+' · '+item.subtitle;
  description.append(small);choose.append(num,description);choose.title=item.name;
  choose.setAttribute('aria-current',String(i===current));
  choose.onclick=()=>{userSelected=true;select(i);$('panel').close()};
  row.append(choose);
  if(!item.ambient){
    const el=document.createElement('select');el.setAttribute('aria-label','关联电影');
    films.forEach((name,f)=>el.add(new Option(name,String(f),false,f===item.film)));
    el.onchange=()=>{
      const j=Number(el.value), playing=slots[current];
      [slots[i],slots[j]]=[slots[j],slots[i]];
      for(const k of [i,j]){
        if(slots[k].ambient)slots[k]=ambient[k];
        slots[k].film=k;
      }
      const next=slots.indexOf(playing);
      if(next===-1)select(current,!player.paused);else{current=next;updateInfo()}
      renderList();
    };
    row.append(el);
  }
  return row;
}
function renderList(){
  $('tracks').replaceChildren(...slots.map(songRow));
  $('defaults').hidden=slots.every(s=>s.ambient);
}
function renderCaptions(){
  $('lyricModes').replaceChildren(...lyricLabels.map((label,k)=>{
    const btn=document.createElement('button');
    btn.textContent=label;btn.setAttribute('aria-pressed',String(language===k));
    btn.onclick=()=>{language=k;captionLayout();$('panel').close()};
    return btn;
  }));
  $('lyricHint').textContent=slots[current].cues.length?'正值让字幕晚一点出现，负值让它提前。':'当前曲目没有歌词。选择带有同名 LRC 或 SRT 的音乐即可同步显示。';
  range($('offset'));
}
function panel(id,title){
  $('heading').textContent=title;
  document.querySelectorAll('#panel section').forEach(section=>section.hidden=section.id!==id);
  if(id==='songs')renderList();
  if(id==='captions')renderCaptions();
  if(!$('panel').open)$('panel').showModal();
}
const openImport=()=>panel('files','导入本地音乐');
function openList(){panel('songs','播放列表')}
function musicEntry(f,film,cues){
  const stem=f.name.replace(accepted,'');
  const [name,...artist]=stem.split(' - ');
  const title=movie(stem)===1&&stem.includes('TSAR')?'グランドエスケープ（TSAR remix）':name;
  return {film,name:title,subtitle:artist.join(' - ')||'本地音乐',key:base(f.name),url:f.url||URL.createObjectURL(f),cues};
}
async function ingest(files,local=false){
  const songs=files.filter(f=>accepted.test(f.name));
  const words=files.filter(f=>subtitle.test(f.name)&&(!f.size||f.size<2000000));
  if(!songs.length&&!words.length){if(!local)notice('请选择音频或 LRC、SRT 歌词文件。');return}
  if(local&&userSelected)return;
  const addSub=f=>{
    const key=base(f.name);
    if(!subtitles.has(key))subtitles.set(key,new Map());
    subtitles.get(key).set(f.name,f);
  };
  words.forEach(addSub);
  let imported=0, earliest=3, bound=0;
  const ordered=[...songs.filter(f=>movie(f.name)>=0),...songs.filter(f=>movie(f.name)<0)];
  const taken=new Set();
  for(const f of ordered){
    let i=movie(f.name);
    if(i<0||taken.has(i))i=slots.findIndex((s,k)=>s.ambient&&!taken.has(k));
    if(i<0)i=slots.findIndex((s,k)=>!taken.has(k));
    if(i<0)break;
    taken.add(i);
    const lyrics=Array.from(subtitles.get(base(f.name))?.values()||[]);
    const cues=await cuesFor(lyrics);
    if(local&&userSelected)return;
    const song=musicEntry(f,i,cues);
    const previous=originals.get(i);
    if(previous?.startsWith('blob:') && !slots.some(x=>x.url===previous))URL.revokeObjectURL(previous);
    originals.set(i,song.url);slots[i]=song;
    earliest=Math.min(earliest,i);imported++;if(cues.length)bound++;
  }
  for(const [i,item] of slots.entries()){
    if(item.ambient||taken.has(i))continue;
    if(words.some(f=>base(f.name)===item.key)){
      item.cues=await cuesFor(Array.from(subtitles.get(item.key).values()));
      if(item.cues.length)bound++;
    }
  }
  if(imported){
    select(earliest,!local && !player.paused);
    if(local)return;
    notice('已配对 '+imported+' 首音乐，'+bound+' 份歌词'+(songs.length>3?'。每次最多三首。':''));
  }else{
    captionLayout();
    notice(bound?'已更新 '+bound+' 份歌词':'未匹配到同名音乐。请一起选择音乐和歌词。');
  }
}
async function fromDevice(list){
  userSelected=true;
  try{await ingest(Array.from(list))}catch{notice('读取失败，请检查文件格式后重试。')}
}
async function loopback(){
  if(!['localhost','127.0.0.1','[::1]'].includes(location.hostname))return;
  try{
    const res=await fetch('./_local/files',{cache:'no-store'});
    if(!res.ok)return;
    const files=await res.json();
    await ingest(files.map(({name,id})=>{
      const url='./_local/'+Number(id);
      return {name,url,text:async()=>(await fetch(url)).text()};
    }),true);
  }catch{notice('本地曲目不可用，仍可手动选择文件。')}
}
$('play').onclick=togglePlay;
$('prev').onclick=()=>{userSelected=true;select(current-1)};
$('next').onclick=()=>{userSelected=true;select(current+1)};
$('mode').onclick=()=>{
  mode=(mode+1)%3;
  $('mode').dataset.mode=modes[mode];icon($('mode'),modes[mode],modeNames[mode]+'，点击切换播放模式');
  notice(modeNames[mode]);
};
$('seek').oninput=e=>{seeking=true;player.currentTime=e.target.valueAsNumber;$('clock').textContent=time(player.currentTime);range(e.target);syncText()};
$('seek').onchange=()=>{seeking=false;sync()};
$('seek').onblur=()=>{seeking=false};
$('gain').oninput=()=>{muted=false;adjust()};
$('mute').onclick=()=>{if(!volume()){$('gain').value='.65';muted=false}else muted=!muted;adjust()};
$('offset').oninput=e=>{$('delay').textContent=e.target.valueAsNumber.toFixed(1)+' s';range(e.target);syncText()};
$('info').onclick=()=>panel('about','光与风的记忆');
$('lyrics').onclick=()=>panel('captions','歌词显示');
$('list').onclick=$('library').onclick=openList;
$('import').onclick=$('openImport').onclick=$('openLyrics').onclick=openImport;
$('dismiss').onclick=()=>$('panel').close();
$('panel').onclick=e=>{
  const b=$('panel').getBoundingClientRect();
  if(e.target===$('panel')&&(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom))$('panel').close();
};
$('defaults').onclick=()=>{
  const wasPlaying=!player.paused;
  slots.splice(0,slots.length,...ambient);select(current,wasPlaying);$('panel').close();
  for(const src of originals.values())if(src.startsWith('blob:'))URL.revokeObjectURL(src);
  originals.clear();subtitles.clear();
};
for(const [click,input] of [['selectFiles','fileInput'],['selectFolder','folderInput']]){
  $(click).onclick=()=>$(input).click();
  $(input).onchange=e=>{$('panel').close();fromDevice(e.target.files);e.target.value=''};
}
if(!('webkitdirectory' in $('folderInput')))$('selectFolder').hidden=true;
let dragging=0;
window.addEventListener('dragenter',e=>{if(e.dataTransfer.types.includes('Files')){e.preventDefault();dragging++;$('drop').hidden=false}});
window.addEventListener('dragleave',()=>{if(--dragging<=0){dragging=0;$('drop').hidden=true}});
window.addEventListener('dragover',e=>e.preventDefault());
window.addEventListener('drop',e=>{
  e.preventDefault();dragging=0;$('drop').hidden=true;$('panel').close();
  fromDevice(e.dataTransfer.files);
});
if(!document.fullscreenEnabled)$('expand').hidden=true;
$('expand').onclick=async()=>{
  try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}
  catch{notice('浏览器暂不支持全屏。')}
};
document.addEventListener('fullscreenchange',()=>{
  const active=document.fullscreenElement;
  icon($('expand'),active?'shrink':'expand',active?'退出全屏':'全屏');
});
document.addEventListener('keydown',e=>{
  if($('panel').open||e.altKey||e.ctrlKey||e.metaKey||e.target.matches('input,select'))return;
  if(e.key==='Escape'&&inView())changeView(-1);
  if(e.code==='Space'&&(!e.target.closest('button')||e.target.closest('.tile'))){e.preventDefault();togglePlay()}
  if(['ArrowLeft','ArrowRight'].includes(e.key)){
    e.preventDefault();
    const dir=e.key==='ArrowLeft'?-1:1;
    if(inView())stepView(dir);else select(current+dir);
  }
  if(/^[1-9]$/.test(e.key))changeView(Number(e.key)-1);
});
window.addEventListener('resize',captionLayout);
document.addEventListener('visibilitychange',scheduleProgress);
initGallery(chooseFilm,notice);select(0,false);loopback();
