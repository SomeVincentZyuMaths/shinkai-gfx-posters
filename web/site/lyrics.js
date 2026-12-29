// All matching is local. Text nodes in the player are populated with textContent.
const timecode = v=>v.replace(',','.').split(':').reduce((s,t)=>s*60+Number(t),0);
const row=(s,t,parts)=>({s,t,ja:parts[0]||'',romaji:parts.length>=3?parts[1]:'',zh:parts.length>1?parts.at(-1):''});
const clean=s=>s.replace(/<[^>]*>/g,'').trim();
export function srt(txt){
  const cues=[];
  const blocks=txt.replace(/\r/g,'').trim().split(/\n\s*\n/);
  for(const block of blocks){
    const lines=block.split('\n');
    const k=lines.findIndex(x=>x.includes('-->'));
    if(k<0)continue;
    const [s,t]=lines[k].split(/\s*-->\s*/).map(v=>timecode(v.trim().split(/\s/)[0]));
    const content=lines.slice(k+1).map(clean);
    if(Number.isFinite(s)&&Number.isFinite(t)&&t>s&&content.length)cues.push(row(s,t,content));
  }
  return cues.sort((a,b)=>a.s-b.s);
}
export function lrc(txt){
  const offset=Number(txt.match(/\[offset:([+-]?\d+)\]/i)?.[1]||0)/1000;
  const groups=new Map();
  for(const line of txt.split(/\r?\n/)){
    const times=[...line.matchAll(/\[(\d+):(\d{1,2})(?:[.:](\d+))?\]/g)];
    if(!times.length)continue;
    const last=times.at(-1), value=clean(line.slice(last.index+last[0].length));
    for(const [,m,s,f] of times){
      const t=Math.max(0,Math.round((Number(m)*60+Number(s)+Number('0.'+(f||0))+offset)*1000));
      if(!groups.has(t)) groups.set(t,[]);
      if(value)groups.get(t).push(value);
    }
  }
  const keys=[...groups.keys()].sort((a,b)=>a-b);
  return keys.map((k,i)=>row(k/1000,(keys[i+1]??k+11000)/1000,groups.get(k))).filter(c=>c.ja);
}
export const base=name=>name.normalize('NFKC').replace(/\.(?:(?:bilingual|trilingual|zh|romaji|ja)\.)?(?:srt|lrc|mp3|ogg|wav|m4a|aac|flac|opus)$/i,'').trim().toLowerCase();
export function movie(name){
  name=name.normalize('NFKC');
  if(/夢灯籠|梦灯笼|dream lantern|your name|君の名は|你的名字/i.test(name))return 0;
  if(/グランドエスケープ|grand escape|天気の子|天气之子/i.test(name))return 1;
  if(/すずめ|suzume|铃芽|鈴芽/i.test(name))return 2;
  return -1;
}
export async function cuesFor(files){
  const sorted=[...files].sort((a,b)=>rank(b.name)-rank(a.name));
  function rank(name){
    if(/\.srt$/i.test(name))return /\.bilingual\.srt$/i.test(name)?4:5;
    if(/\.trilingual\.lrc$/i.test(name))return 3;
    if(/\.(zh|romaji)\.lrc$/i.test(name))return 1;
    return 2;
  }
  const sources=await Promise.all(sorted.map(async f=>{
    const text=await f.text();
    return {name:f.name,lines:/\.srt$/i.test(f.name)?srt(text):lrc(text)};
  }));
  const main=sources.find(x=>x.lines.length);
  if(!main)return [];
  const lines=main.lines;
  for(const other of sources){
    if(other===main)continue;
    const slot=/\.zh\.lrc$/i.test(other.name)?'zh':/\.romaji\.lrc$/i.test(other.name)?'romaji':null;
    const times=new Map(other.lines.map(c=>[Math.round(c.s*100),c]));
    for(const cue of lines){
      const alt=times.get(Math.round(cue.s*100));
      if(!alt)continue;
      if(slot)cue[slot]=alt.ja;
      else{
        cue.zh ||= alt.zh;cue.romaji ||= alt.romaji;
        // A single-language LRC can include explicit empty markers for the interlude.
        if(/\.lrc$/i.test(other.name) && !/trilingual/i.test(other.name) && alt.t>cue.s+1.2)
          cue.t=Math.min(cue.t,alt.t);
      }
    }
  }
  return lines;
}
export function cueAt(lines,t){
  let a=0,b=lines.length;
  while(a<b){const i=(a+b)>>1;if(lines[i].s<=t)a=i+1;else b=i}
  const c=lines[a-1];
  return c&&t<c.t?c:null;
}
