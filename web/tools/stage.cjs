// Build a static Pages directory from an explicit allowlist. Never copy local media.
const path = require('node:path');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const source = path.resolve(__dirname,'../site');
if(!process.argv[2]) throw Error('Give a new staging directory');
const dest = path.resolve(process.argv[2]);
assert(!fs.existsSync(dest),'Use an empty, new path');
const entries=['index.html','style.css','app.js','gallery.js','tilt.js','icons.js','lyrics.js','tracks.js',
  'favicon.png','touch-icon.png','art/planes.js'];
const rawTracks=fs.readFileSync(path.join(source,'tracks.js'),'utf8');
const trackJson=rawTracks.split(/\r?\n/).filter(line=>!line.startsWith('//')).join('\n')
  .trim().replace(/^export const tracks = /,'').replace(/;$/,'');
const tracks=JSON.parse(trackJson);
assert.equal(tracks.length,3);
for(const track of tracks){
  assert(track.url.startsWith('https://github.com/SomeVincentZyuMaths/shinkai-gfx-posters/releases/download/assets-v3/'));
  assert(track.name && track.subtitle && track.key && track.length>0);
  assert(track.cues.length>0 && track.cues.every(c=>c.ja && c.romaji && c.zh && c.t>c.s));
}
const raw=fs.readFileSync(path.join(source,'art/planes.js'),'utf8');
const planes=JSON.parse(raw.trim().replace(/^export const planes = /,'').replace(/;$/,''));
assert.equal(planes.length,9);
planes.forEach((names,i)=>{
  for(const layer of ['actor','title','sky'])assert(names.includes(layer));
  for(const name of names){
    assert(/^[a-z]+$/.test(name));
    for(const scale of ['','@2x'])entries.push('art/0'+(i+1)+'/'+name+scale+'.webp');
  }
});
for(const file of entries){
  const src=path.join(source,file),dst=path.join(dest,file);
  assert(fs.lstatSync(src).isFile() && fs.realpathSync(src)===src);
  fs.mkdirSync(path.dirname(dst),{recursive:true});
  fs.copyFileSync(src,dst,fs.constants.COPYFILE_EXCL);
}
console.log('Pages files:',entries.length,'/ bundled tracks:',tracks.length);
