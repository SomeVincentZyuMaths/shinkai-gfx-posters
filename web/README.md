# 光と風の記憶 · 光与风的记忆

[打开九宫格](https://somevincentzyumaths.github.io/shinkai-gfx-posters/) · [回到海报项目](../README.md)

一排一部电影。点进海报，可以看见字标、人物与远景以各自的速度移动。常世之门的门框、铃芽和倒影共用位移，手和门把保持对齐，水面另有一层细波纹。点右上角的风形按钮可暂停动效。浏览器启用减少动态效果时默认静止。

## 看图和播放

- 点海报或按数字键 1–9 放大并选择对应电影的声音。点单图或按 Esc 返回。在单图中滑动或用左右方向键翻页。九宫格中方向键切换曲目。
- 播放键控制声音，默认等待用户操作。支持列表循环、单曲循环和顺序播放。切换播放中的曲目时约用 1.45 秒交叉淡化。
- 公开版随附「黄昏之时」「云间放晴」「常世之门」三段独立合成的环境声。合成器见 [ambience.cjs](tools/ambience.cjs)，使用噪声、慢变泛音和钟声，无电影录音或采样。

## 使用自己的音乐

在「本地音乐」中选择音乐和歌词，或将文件拖入网页。音乐和歌词分属两个文件夹时，可以选择共同的上一级文件夹。页面只从所选文件中匹配音频和字幕，文件留在当前浏览器，刷新即可解除关联。

每部电影一个位置，共三个。识别曲名后自动匹配，也可以从播放列表里更改所属电影。「词」可切换日中双语、单语、罗马音三语，支持前后 5 秒的时间偏移。

同名音乐与字幕放在一起即可。以 `sample.mp3` 为例，支持 `sample.srt`（日文、罗马音、中文）、`sample.bilingual.srt`（日文、中文）、`sample.trilingual.lrc`，也可用 `sample.lrc` 配合 `sample.zh.lrc` 和 `sample.romaji.lrc`。三语 LRC 在同一时间戳按日文、罗马音、中文的顺序排列。

## 本机预览

使用 Node.js 运行，无需安装播放器依赖。Windows 上可以直接双击「本地播放.cmd」。也可以从仓库根目录运行以下命令。

```sh
node web/tools/preview.cjs --open
```

默认只监听本机 `127.0.0.1:4717`，按 Ctrl+C 停止。检测到仓库下的 `v3/assets/music/` 和 `v3/assets/lyric/` 时，预览服务会列出本地曲目。也可以把环境变量 `GALLERY_MEDIA` 指向含有 `music/`、`lyric/` 的目录。添加 `--public` 可按公开版试听环境声。预览服务只提供静态页面和按编号读取的媒体，不能写入文件。

## 图层和部署

九张海报由 59 个透明或不透明的 WebP 图层组成。九宫格用 720 像素版，单张浏览时按需加载 1620 像素版。原始 PSD 的颗粒层只用于比对原稿。运行时不需要 PSD、字体、第三方 CDN 或外部播放器。

如有对应的 V3 PSD 及项目的 Node 依赖，可用 `node web/tools/split.cjs path/to/psd` 重新拆层。脚本检查 PSD 合成结果与预览是否逐像素一致。三段环境声可用 Node.js 和含 libmp3lame 的 FFmpeg 运行 `node web/tools/ambience.cjs` 生成，改变编码环境时请复核音频后再更新摘要。

[部署工作流](../.github/workflows/pages.yml)只将 [stage.cjs](tools/stage.cjs) 核准的网页、图层和三段环境声送到 Pages。它会校验音频摘要。个人歌曲、字幕、PSD 和本地服务脚本不进入 Pages。请勿将个人媒体加入 Git。

本项目是非官方海报习作，人物、电影画面和第三方素材的权利归各自权利人所有。若需更正署名或移除内容，请[联系维护者](https://github.com/SomeVincentZyuMaths/shinkai-gfx-posters/issues/new)。
