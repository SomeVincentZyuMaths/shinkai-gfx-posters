# 制作记录

2026 年 12 月 27 日完成九张 1800 × 1800 像素的 GFX 海报。角色与场景来自电影官网。人物蒙版、光效、色彩和排版由脚本分层制作，最后用 GFX Studio 输出 PNG 和 PSD。

[查看九张海报](../README.md) · [输入文件索引](sources.json) · [图层布局](layouts/) · [交付校验报告](reports/)

## 从一张图开始

以 03 宫水三叶为例，在[布局记录](layouts/03%20你的名字%20·%20宫水三叶.json)中搜索「结绳 · 后环」「三叶 · 回头」「组纽 · 回环」。三个图层依次叠放，前后两段红绳把人物夹在中间。人物层使用 `m16.png` 蒙版并保留为智能对象。[校验报告](reports/03%20你的名字%20·%20宫水三叶.json)里的 31 个图层包括 30 个素材层和合成时添加的底层。

只想修改成品时，可以从 [v1.0.0 Release](https://github.com/SomeVincentZyuMaths/shinkai-gfx-posters/releases/tag/v1.0.0) 下载对应 PSD。以下步骤用于从素材重新合成。

## 准备输入和依赖

1. 准备一个独立的工作目录。按 [sources.json](sources.json) 中的文件名放入有权使用的图片和字体，全部九张共涉及 11 张图片和 5 个字体文件。可按记录的 SHA-256 核对版本。原始输入未随仓库分发，外部链接的内容可能变化。
2. 准备 [GFX Studio v1.0.0](https://github.com/SomeVincentZyuMaths/gfx-studio-skill/tree/v1.0.0) 的 `gfx-studio/scripts`。将 `GFX_SCRIPTS` 指向这个目录。脚本运行无需全局安装 Skill。
3. 制作时使用 Python 3.13.11 和 Node.js 24.23.0。Python 的 Pillow、NumPy 和 aggdraw 版本见 [requirements.txt](../requirements.txt)。Node.js 的 sharp、ag-psd 和 @napi-rs/canvas 版本见 [package.json](../package.json)。

以下 PowerShell 示例从项目根目录执行。将两个示例路径换成本机的脚本目录和已备好素材的工作目录。`NODE_PATH` 让外部的 GFX Studio 脚本也能找到本项目安装的依赖。

```powershell
$project = (Get-Location).Path
$env:GFX_SCRIPTS = (Resolve-Path '../gfx-studio-skill/gfx-studio/scripts').Path
$env:NODE_PATH = Join-Path $project 'node_modules'
$inputs = (Resolve-Path './work').Path

python -m venv .venv
$python = Join-Path $project '.venv/Scripts/python.exe'
& $python -m pip install -r requirements.txt
npm ci

Push-Location -LiteralPath $inputs
try {
    & $python "$project/src/posters.py" 3
    if ($LASTEXITCODE) { throw '分层素材生成失败' }
    node "$project/src/compose.cjs" 3
    if ($LASTEXITCODE) { throw '合成失败' }
    & $python "$project/src/verify_set.py" proofs
    if ($LASTEXITCODE) { throw '校验失败' }
} finally {
    Pop-Location
}
```

把前两条制作命令末尾的 `3` 都换成 `1 2 3 4 5 6 7 8 9`，即可生成整组单图。使用新的工作目录可避免覆盖已有结果。九宫格是另行拼合的展示图，单图脚本不会自动生成它。

## 输出与复查

- `layers/03/` 下是程序生成的图层 PNG、蒙版和 `layout.json`。仓库中的 `src/layouts/` 保存了最终布局快照，不包含中间图层图片。
- `proofs/` 同时保存同名 PNG 和 PSD。`verify_set.py` 会检查同一目录下的文件对，并在这个目录写出 JSON 报告。仓库展示用的 `image/` 与本地 `assets/psd/` 已经分开存放，不能直接作为同一个校验目录。
- 复查下载的附件时，可先用 Release 中的 `SHA256SUMS` 对照英文附件名。若要重新运行像素校验，请把 PSD 和对应 PNG 复制到单独目录，将 PSD 改成与 PNG 相同的主文件名，再运行校验脚本。
- 九张原稿各检查 324 万个像素。重建时智能对象 ID 可能改变，新的 PSD 即使画面一致，文件哈希也可能与交付版本不同。字标是独立的点阵图层。

## 制作时的素材尝试

曾尝试生成山坡与湖面、分裂彗星的黄昏天空、东京铁路的傍晚反光，以及星海与银河背景。这些尝试没有产出可保存的独立素材。最终九张均使用素材索引中的官网画面，没有调用付费生图 API。
