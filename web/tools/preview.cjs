// Local-only preview. No writable endpoints, directory listing, uploads, or network shares.
const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const {spawn}=require('node:child_process');
const root=path.resolve(__dirname,'../site');
const mediaDir=path.resolve(process.env.GALLERY_MEDIA||path.join(__dirname,'../../v3/assets'));
const plain=process.argv.includes('--public');
const local=[];
if(!plain)for(const dir of ['music','lyric']){
  const base=path.join(mediaDir,dir);
  if(!fs.existsSync(base))continue;
  for(const d of fs.readdirSync(base,{withFileTypes:true})){
    if(!d.isFile()||!/\.(mp3|wav|ogg|m4a|flac|lrc|srt)$/i.test(d.name))continue;
    local.push({name:d.name,id:local.length,file:path.join(base,d.name)});
  }
}
const port=Number(process.env.PORT||4717);
const host='127.0.0.1:'+port;
const types={html:'text/html; charset=utf-8',js:'text/javascript; charset=utf-8',css:'text/css; charset=utf-8',
  png:'image/png',webp:'image/webp',mp3:'audio/mpeg',ogg:'audio/ogg',flac:'audio/flac',wav:'audio/wav',m4a:'audio/mp4',lrc:'text/plain; charset=utf-8',srt:'text/plain; charset=utf-8'};
const server=http.createServer((req,res)=>{
  const error=code=>{res.writeHead(code);res.end()};
  if(!['HEAD','GET'].includes(req.method)||req.headers.host!==host)return error(403);
  res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Cross-Origin-Resource-Policy','same-origin');
  const url=req.url.split('?')[0];
  let file;
  if(url.startsWith('/_local/')){
    res.setHeader('Cache-Control','no-store');
    const site=req.headers['sec-fetch-site'];
    if(site && !['same-origin','none'].includes(site))return error(403);
    if(url==='/_local/files'){
      res.setHeader('Content-Type','application/json; charset=utf-8');
      return res.end(JSON.stringify(local.map(({id,name})=>({id,name}))));
    }
    if(!/^\/_local\/\d+$/.test(url))return error(404);
    file=local[Number(url.slice(8))]?.file;
  }else{
    if(!/^\/[a-zA-Z0-9@_.\/-]*$/.test(url)||url.includes('..'))return error(400);
    file=path.join(root,url==='/'?'index.html':url);
  }
  if(!file||!fs.existsSync(file)||!fs.statSync(file).isFile())return error(404);
  const type=types[path.extname(file).slice(1).toLowerCase()];
  if(!type)return error(404);
  const size=fs.statSync(file).size;
  res.setHeader('Content-Type',type);res.setHeader('Accept-Ranges','bytes');
  const range=req.headers.range?.match(/^bytes=(\d+)-(\d*)$/);
  const start=range?Number(range[1]):0, end=range?.[2]?Math.min(size-1,Number(range[2])):size-1;
  if(start>end)return error(416);
  if(range)res.setHeader('Content-Range','bytes '+start+'-'+end+'/'+size);
  res.writeHead(range?206:200,{'Content-Length':end-start+1});
  if(req.method==='HEAD')return res.end();
  const stream=fs.createReadStream(file,{start,end});
  res.on('close',()=>stream.destroy());stream.on('error',()=>res.destroy());stream.pipe(res);
});
server.listen(port,'127.0.0.1',()=>{
  const url='http://'+host+'/';
  console.log('Gallery preview',url,' / local files:',local.length);
  if(process.argv.includes('--open')&&process.platform==='win32')
    spawn('explorer.exe',[url],{windowsHide:true,stdio:'ignore'}).unref();
});
