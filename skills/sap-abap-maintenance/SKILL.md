---
name: sap-abap-maintenance
description: Prepare a separate reviewable ABAP exercise draft for a confirmed count rule. Use for SAP 咨询教学、最小改动、保留原稿与复测建议。离线生成课堂草稿，不登录、写入或激活 SAP。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# SAP 咨询练习 · 把确认过的口径改进草稿

先确认到底要数什么。只有明确要求“同一张练习卡只算一次”时，才给出下面的建议。若数的是明细行，保留原稿。口径未定时列出对 A、A、B 的两种预期并等待澄清。

## 先看影响，再写新文件

1. 输入限虚构 UTF-8 例子。只支持下方结构，报表及表名以 ZDEMO_ 或 YDEMO_ 开头。假设 card_id 是非空的课堂卡片标识，未验证任何数据库对象。

```abap
REPORT zdemo_review.
SELECT COUNT( * ) FROM zdemo_lines INTO @DATA(card_count).
WRITE card_count.
```

2. 核实前提后，说明建议只把星号改成 DISTINCT card_id。保留数据来源、输出变量和注释。将示例另存为 before.abap。在 Skill 目录用 Python 3.10+ 运行[生成器](scripts/propose.py)，并保留相邻的 [lesson.py](scripts/lesson.py)。

```bash
python -B scripts/propose.py before.abap draft.abap --count-cards
```

3. 对比两份文件，列出行号、原表达式、新表达式、为何要改、还有哪些假设。原文件应保持不变。原稿与新稿均限 16 KiB。退出码 2 时检查参数、长度、语法范围或文件是否已存在，禁止覆盖。已有草稿可换新名称。
4. 用空输入、两张不同卡和重复卡分别验证，预期为 0、2、2。若需要撤回，继续使用未动过的原稿。把两版、独立写好的预期和未验证事项交给 change-acceptance-review。

这里只写本地文本草稿，无编译、激活、传输、表结构核对或系统性能测试。不能将模拟结果写成上线结论。

原作者 Bill。限个人非商业学习、非商业教学与非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。
