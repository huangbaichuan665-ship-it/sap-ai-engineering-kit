---
name: ai-drawio
description: Render a reviewed SAP workshop model and its fictional notes as an editable draw.io swimlane, SVG preview and source index. Use for SAP 咨询流程图、泳道交接、核对判断分支与退回重审。只读已有模型，原始纪要需先整理。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# SAP 咨询练习 · 从流程模型到可编辑泳道图

一条线代表一次交接。画之前先确认它从哪来、交给谁、在什么条件下发生。只用虚构材料，遵守 [Bill 的非商业许可](LICENSE)。

## 输入

需要同一版本的 `process.json` 和 `notes.txt`，格式见 [公开模型格式](references/process-model.md)。只有纪要时先交给 `sap-requirements-analysis` 整理，或请对方提供核对过的模型。仅有图或口头描述时不要杜撰证据。

## 生成

从本 Skill 目录运行命令。前两个参数换成实际文件位置，最后一个参数指定尚不存在的输出目录。使用 Python 3.10 或更高版本，无需联网或安装库。

```bash
python -B scripts/render_model.py process.json notes.txt review-output
```

脚本会重新检查原句、引用、问题状态和流程结构。遇到阻塞项、超出单页容量、文字太长或无法安全走线时，报告具体原因。保持输入不变，不得删减分支、改动系统归属或直接手写 XML 绕过检查。

## 回看结果

1. 在 `preview.svg` 上核对岗位、箭头方向、分支条件、回路和未决问题。它和原图使用同一布局，不代表原生编辑器已经验证。
2. 在 `review.drawio` 中核对泳道及其子节点、可编辑文字和两端绑定的连线。字体、换行和样式可能因编辑器版本而异。若未在 draw.io 中打开，说明实际做过的检查。
3. 查看 `trace.json`。例如 `flow-F5` 对应的来源编号和行号可在练习原文中核实。实际内容以输入为准。
4. 交付时注明版本和未决问题。发现业务含义错误时，先回到模型核实原句，更新修订号后重新生成。手动编辑图形不会更新模型和来源索引。
