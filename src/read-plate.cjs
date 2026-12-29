// Supply selected V1 layers to the curve fitter without exporting a bitmap.
const fs = require('node:fs');
const path = require('node:path');
const gfx = process.env.GFX_SCRIPTS;
const {ag} = require(path.join(gfx, 'studio.cjs'));
const {sampleDocument} = require(path.join(gfx, 'verify.cjs'));
const file = process.argv[2];
const number = Number(path.basename(file).slice(0, 2));
const ps = ag.readPsd(fs.readFileSync(file), {useImageData:true, useRawData:true, skipThumbnail:true});
const extra = {
  2: ['日暮 · 山坡与城市', '下缘入夜'],
  4: ['云层 · 身前', '蓝色水幕'],
  5: ['雨停 · 栏杆与背影', '脚下余荫'],
  8: ['倒影 · 水波', '铃芽与草太 · 门槛']
};
for (const group of ps.children) {
  if (!group.children) continue;
  for (const node of group.children) {
    if (group.name.startsWith('01')) {
      if (/网点|散焦|星尘|远水光影|高空 · 水汽/.test(node.name)) node.hidden = true;
    } else if (!extra[number]?.includes(node.name)) {
      node.hidden = true;
    }
  }
}
if (ps.width !== 1800 || ps.height !== 1800) throw Error('Expected V1 at 1800 × 1800');
const data = sampleDocument(ps,1);
process.stdout.write(Buffer.from(data.buffer));
