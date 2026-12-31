---
name: change-acceptance-review
description: Compare SAP consulting exercise requirements, test coverage, prior confirmations and a proposed counting fix. Use for SAP 变更复核、历史确认遗漏、缺失用例、验收范围和离线回归。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# SAP 咨询练习 · 改完以后，原来的承诺还在吗

先明确用户要复核哪个版本、哪一条要求、哪一组预期。按稳定编号对照，旧版没有依据时列为缺证。只处理虚构练习，使用 Python 3.10+，以下命令从本 Skill 目录运行。

## 比较两版要求

为每一版准备一份 JSON 数组。每项含唯一编号 id、依据 source、规则 rule、测试编号列表 tests 和用户已确认与否 confirmed。例如把这一行保存为 baseline.json，再复制为 revision.json 并删掉 repeat。

```json
[{"id":"R1","source":"Lesson 1","rule":"Count cards once","tests":["empty","separate","repeat"],"confirmed":true}]
```

```bash
python -B scripts/compare.py baseline.json revision.json
```

[对比脚本](scripts/compare.py) 标出增删、来源或规则变化、确认丢失、测试增减与空缺。missing_tests 列出漏掉的编号，added_tests 列出新增编号，retest 是前后测试编号的并集。逐项说明哪些需要找回、重问、重跑。布尔值只反映输入记录，不能证明实际签字，也不能替代依据原文。

## 验证一处计数修改

准备练习报表前后两版，配套独立写好的 cases.json。保留[校验脚本](scripts/verify.py)旁的 [lesson.py](scripts/lesson.py)。每个案例用唯一编号，行内的卡号只用大写英文字母。示例中空输入应为 0，两张不同卡为 2，重复一张卡仍为 2。

```json
{"id":"R1","source":"Lesson 1","rule":"count_distinct_cards","cases":[
  {"id":"empty","rows":[],"expected":0},
  {"id":"separate","rows":["A","B"],"expected":2},
  {"id":"repeat","rows":["A","A","B"],"expected":2}
]}
```

```bash
python -B scripts/verify.py before.abap draft.abap cases.json
```

仅支持本套课堂语法，从 COUNT( * ) 变成 COUNT( DISTINCT card_id )，其余字节须保留。场景须含空输入、至少两张互不重复的卡、出现重复卡这三类，单行可额外测试。编号首尾不留空格。核对修改前至少失败一项、修改后全部符合独立预期。另用上一步检查用例编号有无删减，逐条核对要求、测试和结果，不能只看类别。

## 报告

1. 先检查退出码。0 表示所做的比较未发现问题，1 表示需复核，2 表示输入无效。输入无效时先说明缺哪项证据。
2. 按“要求与来源、差异、原结果、新结果、未验证事项、下一步”回复。使用通用要求对比时，未执行的案例不要填通过。
3. 即使出现 offline_match，仍需单列尚未验证的系统行为、权限和人工验收。若两份检查给出不同信号，分别报告并保留未决项。

原作者 Bill。限个人非商业学习、非商业教学与非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。
