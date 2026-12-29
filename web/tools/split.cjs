// Convert an existing V3 PSD to browser planes. Index 0 is the opaque GFX base.
// Run from the repository with node web/tools/split.cjs path/to/psd [01 02 ...].
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const ag = require('ag-psd');
const sharp = require('sharp');
const {createCanvas,ImageData} = require('@napi-rs/canvas');
ag.initializeCanvas(createCanvas, (w,h) => new ImageData(w,h));
sharp.cache(false);
const source = path.resolve(process.argv[2] || 'v3/assets/psd');
const folder = path.resolve(__dirname, '../site/art');
const plans = {
  '01': {sky:6, comet:11, cord:13, actor:27, title:30, thread:32, glints:35},
  '02': {sky:8, comet:17, actor:27, title:29, glints:32},
  '03': {sky:6, comet:11, cord:13, actor:25, title:28, thread:30, glints:33},
  '04': {sky:10, breeze:12, actor:25, title:28, leaves:30, glints:33},
  '05': {sky:6, town:11, actor:18, title:20, leaves:22, glints:25},
  '06': {sky:6, town:12, breeze:14, actor:31, title:34, flowers:37, leaves:39, glints:42},
  '07': {sky:10, breeze:13, actor:26, title:29, leaves:31, glints:33},
  '08': {sky:8, door:18, actor:26, reflection:31, title:33, breeze:34, leaves:35, glints:37},
  '09': {sky:10, breeze:13, actor:29, title:32, leaves:34, glints:36}
};
const modes = {
  normal: (b,s) => s,
  multiply: (b,s) => b*s/255,
  screen: (b,s) => 255-(255-s)*(255-b)/255,
  'linear dodge': (b,s) => Math.min(255,b+s),
  overlay: (b,s) => b<128 ? 2*s*b/255 : 255-2*(255-b)*(255-s)/255
};
const side=2160, pixels=side*side;
function layer(dst, coverage, c) {
  if(c.hidden) return;
  const mode=modes[c.blendMode], {left,top,right,bottom}=c;
  assert(mode && !c.effects && !c.clipping && left>=0 && top>=0 && right<=side && bottom<=side);
  const im=ag.getLayerImageData(c);
  const mask=c.mask ? ag.getLayerMaskImageData(c) : null;
  if(mask) assert(mask.width===im.width && mask.height===im.height && c.mask.left===left && c.mask.top===top);
  const src=im.data;
  for(let y=top; y<bottom; ++y) for(let x=left; x<right; ++x) {
    const i=4*((y-top)*im.width+x-left), k=side*y+x;
    const a=src[i+3]*Math.round(c.opacity*255)*(mask ? mask.data[i]/255 : 1)/65025;
    if(!a) continue;
    coverage[k]+=a*(1-coverage[k]);
    for(let z=0; z<3; z++){
      const b=dst[k*4+z];
      dst[k*4+z]=b+a*(mode(b,src[i+z])-b);
    }
  }
}
// Keep both the original mask coverage and the result of non-normal blend modes.
// Subtract the previous composite in premultiplied space, then unpremultiply.
function isolate(base, result, coverage) {
  const plane=Buffer.alloc(pixels*4);
  for(let k=0, i=0; k<pixels; ++k,i+=4) {
    let alpha=coverage[k];
    if(alpha<.002) continue;
    for(let j=i;j<i+3;j++){
      const b=base[j], d=result[j]-b;
      if(d) alpha=Math.max(alpha, d>0 ? d/(255-b) : -d/b);
    }
    plane[i+3]=Math.min(255,Math.ceil(alpha*255));
    for(let j=i;j<i+3;j++) plane[j]=Math.max(0,Math.min(255,Math.round(base[j]+(result[j]-base[j])*255/plane[i+3])));
  }
  return plane;
}
async function write(plane,dir,name) {
  const raw={width:side,height:side,channels:4};
  for(const width of [720,1620]){
    const suffix=width===720?'':'@2x';
    await sharp(plane,{raw}).resize(width).webp({
      quality: name==='actor'?95:90, alphaQuality:100, effort:4, lossless:name==='title', smartSubsample:true
    }).toFile(path.join(dir,name+suffix+'.webp'));
  }
}
async function extract(id){
  const files=fs.readdirSync(source).filter(n=>n.startsWith(id+' ') && n.endsWith('.psd'));
  assert(files.length===1 && plans[id],id);
  const ps=ag.readPsd(fs.readFileSync(path.join(source,files[0])),{useImageData:true,useRawData:true,skipThumbnail:true});
  const layers=ps.children.flatMap(x=>x.children||[x]);
  assert(ps.width===side && ps.height===side && ps.children.length===8);
  const dir=path.join(folder,id);
  fs.mkdirSync(dir,{recursive:true});
  const canvas=new Uint8ClampedArray(pixels*4).fill(255);
  const matte=new Float32Array(pixels);
  let cursor=0;
  for(const [name,through] of Object.entries(plans[id])){
    const prev=canvas.slice();
    matte.fill(0);
    while(cursor<=through) layer(canvas,matte,layers[cursor++]);
    await write(isolate(prev,canvas,matte),dir,name);
  }
  assert(cursor===layers.length-1 && layers[cursor].blendMode==='overlay');
  // Keep the fine grain off the moving layers. Confirm the original PSD is read correctly.
  layer(canvas,matte,layers[cursor]);
  const original=ag.getCompositeImageData(ps).data;
  assert(Buffer.from(canvas.buffer).equals(Buffer.from(original.buffer,original.byteOffset,original.byteLength)));
  console.log(id, 'checked', files[0],cursor);
}
async function run(){
  let ids=process.argv.slice(3);
  if(!ids.length) ids=Object.keys(plans);
  for(const id of ids) await extract(id);
  const file=path.join(folder,'planes.js');
  fs.writeFileSync(file,'export const planes = '+JSON.stringify(Object.values(plans).map(Object.keys),null,2)+';\n');
}
run().catch(e=>{console.error(e);process.exitCode=1});
