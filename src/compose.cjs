// Layered PNG + PSD export. Use the GFX Studio scripts without changing them.
const fs=require('node:fs'),path=require('node:path'),sharp=require('sharp');
const G=require(path.resolve(process.env.GFX_SCRIPTS,'studio.cjs'));
const args=process.argv.slice(2);
const out=process.env.ARTOUT||'proofs';
fs.mkdirSync(out,{recursive:true});
const draft=process.env.DRAFT==='1';
async function pix(filepath){
 const {data,info}=await sharp(filepath).ensureAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
 if(info.channels!==4)throw Error(filepath);
 return {width:info.width,height:info.height,data:new Uint8ClampedArray(data.buffer,data.byteOffset,data.byteLength)};
}
async function assemble(dir){
 const proj=JSON.parse(fs.readFileSync(path.join(dir,'layout.json'),'utf8'));
 const pool={linkedFiles:[]},layers=[];
 const n=proj.width;
 for(const meta of proj.layers){
   const {name,image,left,top,smart,group,mask,opacity,blendMode,hidden}=meta;
   const file=path.join(dir,image);
   let layer;
   if(smart&&!draft){
    layer=await G.smart(pool,name,fs.readFileSync(file),image,{cx:n/2,cy:n/2,width:n,hidden});
   }else layer=G.stamp(name,await pix(file),left,top);
   Object.assign(layer,{opacity,blendMode,hidden});
   if(mask)layer.mask={left,top,right:left+layer.imageData.width,bottom:top+layer.imageData.height,defaultColor:0,imageData:await pix(path.join(dir,mask))};
   if(layers.at(-1)?.name!==group)layers.push(G.group(group,[]));
   layers.at(-1).children.push(layer);
 }
 const doc=G.doc(n,n,layers,pool.linkedFiles);
 const prefix=path.join(out,proj.title);
 if(!draft)await G.exportSet(prefix,doc);
 else await sharp(doc.imageData.data,{raw:{width:n,height:n,channels:4}}).png().toFile(prefix+'.png');
 console.log(proj.title,proj.layers.length,layers.length,pool.linkedFiles.length);
}
(async()=>{for(const arg of args)await assemble(path.join(process.env.LAYERROOT||'layers',arg.toString().padStart(2,'0')));})().catch(e=>{console.error(e);process.exitCode=1});
