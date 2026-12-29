#!/usr/bin/env node
/**
 * LRC -> SRT（零第三方依赖，Node >= 16）
 *
 * 用法:
 *   node lrc_to_srt.cjs <lrc...> [--out FILE] [--duration SEC]
 *
 * 一个或多个 lrc 按传入顺序合并到同一时间戳：
 *   - 三语: node lrc_to_srt.cjs "曲.trilingual.lrc" --out "曲.srt" --duration 128.4
 *   - 双语: node lrc_to_srt.cjs "曲.lrc" "曲.zh.lrc" --out "曲.bilingual.srt" --duration 128.4
 *
 * 同一时间戳的多行原始/罗马音/译文会合并为同一条字幕。
 * 每条字幕的结束时间取下一条的开始时间；最后一条用 --duration，未给出则延后 5 秒。
 */
const fs = require('fs');
const path = require('path');

const TIME_TAG = /\[(\d+):(\d+(?:\.\d+)?)\]/g;

function parseLrc(text) {
  const rows = [];
  for (const raw of String(text || '').split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('{')) continue;
    TIME_TAG.lastIndex = 0;
    const stamps = [];
    let m;
    while ((m = TIME_TAG.exec(line))) stamps.push(Number(m[1]) * 60 + Number(m[2]));
    if (!stamps.length) continue;
    const content = line.replace(TIME_TAG, '').trim();
    if (!content) continue;
    for (const t of stamps) rows.push({ time: t, text: content });
  }
  return rows;
}

function srtTime(sec) {
  let ms = Math.max(0, Math.round(sec * 1000));
  const h = Math.floor(ms / 3600000);
  ms -= h * 3600000;
  const m = Math.floor(ms / 60000);
  ms -= m * 60000;
  const s = Math.floor(ms / 1000);
  ms -= s * 1000;
  return (
    String(h).padStart(2, '0') +
    ':' +
    String(m).padStart(2, '0') +
    ':' +
    String(s).padStart(2, '0') +
    ',' +
    String(ms).padStart(3, '0')
  );
}

function buildCues(lrcFiles, duration) {
  const cues = new Map();
  for (const file of lrcFiles) {
    const rows = parseLrc(fs.readFileSync(file, 'utf8'));
    for (const row of rows) {
      const key = Math.round(row.time * 100);
      let cue = cues.get(key);
      if (!cue) {
        cue = { time: key / 100, lines: [] };
        cues.set(key, cue);
      }
      if (!cue.lines.includes(row.text)) cue.lines.push(row.text);
    }
  }
  const list = [...cues.values()].sort((a, b) => a.time - b.time);
  for (let i = 0; i < list.length; i++) {
    const next = list[i + 1];
    let end = next ? next.time : duration != null ? duration : list[i].time + 5;
    if (duration != null && end > duration) end = duration;
    if (end <= list[i].time) end = list[i].time + 0.2;
    list[i].end = end;
  }
  return list;
}

function toSrt(cues) {
  return (
    cues
      .map((cue, i) => `${i + 1}\n${srtTime(cue.time)} --> ${srtTime(cue.end)}\n${cue.lines.join('\n')}\n`)
      .join('\n')
  );
}

function parseArgs(argv) {
  const opts = { out: null, duration: null, inputs: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--out') opts.out = argv[++i];
    else if (a.startsWith('--out=')) opts.out = a.slice(6);
    else if (a === '--duration') opts.duration = Number(argv[++i]);
    else if (a.startsWith('--duration=')) opts.duration = Number(a.slice(11));
    else if (a.startsWith('--')) throw new Error(`未知选项: ${a}`);
    else opts.inputs.push(a);
  }
  if (!opts.inputs.length) throw new Error('需要至少一个 .lrc 输入文件');
  if (opts.duration !== null && !Number.isFinite(opts.duration)) throw new Error('--duration 需要秒数');
  return opts;
}

if (require.main === module) {
  try {
    const opts = parseArgs(process.argv.slice(2));
    for (const f of opts.inputs) if (!fs.existsSync(f)) throw new Error(`找不到输入文件: ${f}`);
    const out = opts.out || opts.inputs[0].replace(/\.trilingual\.lrc$|\.lrc$/i, '.srt');
    const cues = buildCues(opts.inputs, opts.duration);
    if (!cues.length) throw new Error('没有解析到带时间戳的歌词行');
    fs.writeFileSync(out, toSrt(cues), 'utf8');
    console.log(`SRT: ${cues.length} 条 -> ${path.resolve(out)}`);
  } catch (err) {
    console.error('失败:', err.message);
    process.exit(1);
  }
}

module.exports = { parseLrc, srtTime, buildCues, toSrt };
