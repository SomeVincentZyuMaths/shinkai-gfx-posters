// Build a static Pages directory from an explicit allowlist. Never copy local media.
const path = require('node:path');
const fs = require('node:fs');
const {createHash} = require('node:crypto');
const assert = require('node:assert/strict');
const source = path.resolve(__dirname,'../site');
if(!process.argv[2]) throw Error('Give a new staging directory');
const dest = path.resolve(process.argv[2]);
assert(!fs.existsSync(dest),'Use an empty, new path');
const sounds={
  dusk:'15c584be7ca7010b83ab04c3c7788200487ba01fa3eb522ce2f8fad6c2340438',
  rain:'5faf10cb53c12babfe172b718dc7aa1f92fcce5068f659e0a6b9ce86fbb76fab',
  tide:'31cbe2543d8b31fa88ab398e8c48e5b67522fe09beae81433d603f6df311b06b'
};
const entries=['index.html','style.css','app.js','gallery.js','tilt.js','icons.js','lyrics.js',
  'favicon.png','touch-icon.png','art/planes.js'];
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
for(const [name,hash] of Object.entries(sounds)){
  const file='air/'+name+'.mp3';
  const bytes=fs.readFileSync(path.join(source,file));
  assert.equal(createHash('sha256').update(bytes).digest('hex'),hash,'Unexpected audio '+name);
  entries.push(file);
}
for(const file of entries){
  const src=path.join(source,file),dst=path.join(dest,file);
  assert(fs.lstatSync(src).isFile() && fs.realpathSync(src)===src);
  fs.mkdirSync(path.dirname(dst),{recursive:true});
  fs.copyFileSync(src,dst,fs.constants.COPYFILE_EXCL);
}
console.log('Pages files:',entries.length,'/ verified original audio:',Object.keys(sounds).length);
