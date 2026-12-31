# SAP AI Engineering Kit · Bill 的 SAP 咨询练习

做 SAP 咨询时，怎么把一句模糊的要求问清楚、画出流程、查明数字为什么不对？Bill 用三组虚构练习，带你从原话一步步查到可以验证的结果。

| 从哪开始 | 能动手做什么 |
| --- | --- |
| [访谈、功能规格与测试设计](examples/limits/README.md) | 把“别交太多”问到能写成规则，再检查有没有漏测正好到上限的情形 |
| [调研纪要与流程图](examples/output/review.drawio) | 按本页下方的示例，把三行纪要整理成有原文依据的可编辑泳道图 |
| [报表排查与变更验收](examples/counting/README.md) | 用两张虚构练习卡，查清为什么数出 3，保留原稿并验证修改 |

**原作者 Bill**　仅供个人非商业学习、非商业教学和非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。

## “最多三张”，正好三张该不该收？

只试两张和四张，分不出“少于三张”和“最多三张”。三个 Skill 帮你追到原话，找到最能说明差别的测试。

![虚构练习卡的访谈、规格和八条用例](examples/limits/lesson.svg)

1. [sap-interview-guide · 调研访谈](skills/sap-interview-guide/SKILL.md)　找出还需追问的地方，有冲突就列出两条原话的编号。
2. [sap-fs-design-agent · 功能规格](skills/sap-fs-design-agent/SKILL.md)　根据答复生成草稿，检查上下限有没有被改、异常处理有没有漏。
3. [sap-test-management · 测试设计](skills/sap-test-management/SKILL.md)　列出允许、越界和无效输入的预期，指出漏测的具体编号。

[用一分钟试一遍，再故意删掉“正好三张”](examples/limits/README.md)。练习只做离线设计和复核，未连接 SAP，八条用例均未执行。

## 报表多算了一张卡，怎么查？

同一张练习卡写了两行。先弄明白要数行还是数卡，再决定是否要改。下面三个 Skill 可以独立使用。只读本地虚构文本，不连接 SAP。

1. [sap-readonly-analysis · 只读排查](skills/sap-readonly-analysis/SKILL.md)　找到哪一行决定结果，举一个能区分两种口径的例子。
2. [sap-abap-maintenance · 提出改法](skills/sap-abap-maintenance/SKILL.md)　确认按卡计数后，只修改一处表达式，保留原稿。
3. [change-acceptance-review · 对照验收](skills/change-acceptance-review/SKILL.md)　核对修改前后数字，检查旧版确认和测试场景有没有丢失。

[60 秒跑完计数练习，查看 Bill 的思路与工具对比](examples/counting/README.md)。这里的 ABAP 只用于讲解，脚本做离线模拟，未在 SAP 中执行。

## 调研纪要怎么变成流程图？

**开完 SAP 调研会，怎么把纪要画成一张能改、也能说清每条线从哪来的流程图？**

这两个 Skill 分两步帮你练习。先把谁做什么、做完交给谁、哪些事没问清楚整理出来。再画成能在 draw.io 里修改的泳道图。有人问“这一步为什么要退回”，沿着线上的编号就能找到原话。

[可编辑示例](examples/output/review.drawio) · [三行练习纪要](examples/notes.txt) · [流程模型](examples/process.json) · [非商业许可](LICENSE)

## 先看一次退回

以下是虚构的课堂练习。它不代表任何企业的实际流程或 SAP 标准配置。

| 来源 | 练习纪要 |
| --- | --- |
| S1 | 申请人在 SAP 提交练习卡，交给复核人判断是否通过。 |
| S2 | 复核人选择通过，练习结束。 |
| S3 | 复核人选择退回，申请人修改并重新提交，交回原复核人判断是否通过。 |

![两条泳道展示提交、通过和退回重审。橙色回线从修改并重新提交指向原判断点，依据是 S3。](examples/output/preview.svg)

看图时留意两处。**退回后还要再审**，所以橙色的线从 030 回到 020，依据在 S3。**只有提交这一步写了 SAP**，所以 020 和 030 都没标系统名，图下方把这个问题留给下一轮访谈。

## 60 秒跑通示例

下载仓库 ZIP 并解压，或克隆仓库。进入仓库根目录，用 Python 3.10 或更高版本运行下面两行。命令只用标准库，可以断网运行，无需 SAP 账号或模型密钥。

```bash
python -B skills/sap-requirements-analysis/scripts/validate_model.py examples/process.json examples/notes.txt
python -B skills/ai-drawio/scripts/render_model.py examples/process.json examples/notes.txt my-review
```

第一行会报告 `ready_for_draft`、5 个节点、5 条线和未决问题 `Q1`。第二行在新目录 `my-review` 里生成三个文件。再次运行请换一个新目录，避免覆盖手工改过的图。

| 打开哪个文件 | 可以做什么 |
| --- | --- |
| [review.drawio](examples/output/review.drawio) | 下载原文件，用 draw.io 打开。试着移动“修改并重新提交”，再检查两端的连线。 |
| [preview.svg](examples/output/preview.svg) | 直接在浏览器看流程。预览和图源共用布局，字体和换行可能因编辑器而异。 |
| [trace.json](examples/output/trace.json) | 查找 `flow-F5`，确认它对应 `S3` 和练习原文第 3 行。 |

**换一份纪要时，谁来读懂原文？** 由支持 Agent Skills 的助手按下方说明整理，或由你手工填写模型。上面的命令从已经整理好的 JSON 开始，负责核对和画图。即使每句引文都能匹配，仍要逐句检查业务含义。

## 两个 Skill 怎样配合

把需要的 Skill 目录连同里面的脚本、说明和许可保留在一起。在支持本地 Skill 的助手中加载目录，也可以直接按下面的说明操作。请只用虚构材料。若使用在线助手，请先了解它如何处理输入。

1. [sap-requirements-analysis · 整理需求](skills/sap-requirements-analysis/SKILL.md)　区分现状和目标，按角色拆步骤，标出来源和待确认项。拿不准修改后交给谁，就停下来问。可参考[最小模型](skills/sap-requirements-analysis/references/process-model.md)。
2. [ai-drawio · 画可编辑泳道图](skills/ai-drawio/SKILL.md)　用同一份纪要和模型复查关系，画出分支和回路，保留未决问题。改了图上的文字不会自动回写模型。

### 三条可以直接试的提问

> 请用 sap-requirements-analysis 读取 examples/notes.txt，按原句列出角色、动作和交接关系。把没说清楚的系统单独列成问题，输出一份新模型。

> 请用 ai-drawio 把 examples/process.json 和 examples/notes.txt 画成泳道图。告诉我退回后回到哪一步，并指出原句。

> 假设练习的第三行只剩下“复核人可以退回”。现在能确定谁来修改、改完交给谁吗？请先列出需要追问的内容，暂时不要画图。

## Bill 的设计思路

如果有人指着图上的一条线问“我们什么时候这么说过”，顾问应该能翻回当时那句话。找不到，就把它记成下次要问的问题。为此，Bill 把整理纪要和绘图拆成了两步，让顾问在画图之前就有机会发现缺口。

[draw.io 官方绘图 Skill](https://github.com/jgraph/drawio-mcp/blob/498802db996139712fc9579eab3adc0f1c38b5a9/plugins/codex/drawio/skills/drawio/SKILL.md) 已经支持通过 Mermaid 或 XML 制作可编辑图。这里多做的一步是把 **SAP 调研里的每次交接和原话连起来**。脚本逐行核对引用，找不到依据编号、分支条件重复或存在阻塞问题就停止。

## 流程图练习的范围

- 适合小型单页练习，最多 4 条泳道、16 个节点。只有开始、活动、判断和结束四种节点。排不下、找不到清晰走线时会报错，保留原模型供复核。
- 不含真实项目材料、企业模板、私有排版库、自动分页或 SAP 连接。示例仅说明方法，不代表顾问已经确认、客户已经签字或系统已经验证。
- 两个目录各带一份相同的格式说明和校验器，可单独使用。运行 `python -B -m unittest discover -s tests -v` 可复查示例、异常处理和两份校验器的一致性。
- 原有[发布前检查工具](scripts/pre_publish_check.py)继续保留。可运行 `python scripts/pre_publish_check.py skills --strict-warnings` 检查常见敏感信息和失效链接。个人词表请放在仓库外，扫描不能代替人工审阅。

## License and attribution

**Bill · Source available for non-commercial use only.** Eight SAP consulting practice skills cover interviews, functional specifications, test design, workshop notes, editable diagrams, offline report analysis, a proposed ABAP change and acceptance review. Paid consulting, internal business use and resale require prior written permission.

本次发布的 Skill、示例、测试和新增说明采用 [Bill 非商业使用许可](LICENSE)。原发布检查工具及根目录的 `.gitignore` 适用 [MIT 许可](scripts/LICENSE)。旧版已经授予的 MIT 权利保持不变。可通过 [Issues](https://github.com/huangbaichuan665-ship-it/sap-ai-engineering-kit/issues) 询问授权，请勿附上任何公司资料。

本项目由 Bill 独立制作，与 SAP 或 draw.io 没有隶属或背书关系。
