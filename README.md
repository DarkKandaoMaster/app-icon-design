# app-icon-design

给 Windows 应用设计图标。除了大图，也单独画 16、20、24 和 32 像素的版本，看看在浅色窗口和深色任务栏上是否清楚。

## 安装

把仓库里的 `app-icon-design/` 文件夹复制到 `~/.claude/skills/`，让 `SKILL.md` 位于 `~/.claude/skills/app-icon-design/SKILL.md`。渲染和打包需要 Windows、Microsoft Edge 和装有 Pillow 的 Python。

## 使用

在 Claude Code 里给出应用名、用途和旧图标，告诉它哪里看不清或想改成什么样。选定方案后，可以让它生成浅色与深色对比图，并打包成多尺寸 ICO。
