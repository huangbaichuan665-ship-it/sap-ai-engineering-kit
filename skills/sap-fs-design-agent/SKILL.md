---
name: sap-fs-design-agent
description: Turn a confirmed SAP workshop quantity rule into a functional specification draft and flag missing fields or changed exceptions. Use for SAP 功能规格书 FS 设计、审稿、原话追溯和遗漏复核。课堂离线版。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# SAP 功能规格 · 一句要求，写到其他人能检查

先拿到受访者确认的范围和例外。写清谁执行什么动作、数量按什么算、允许哪些值、成功或拒绝后能观察到什么。不要凭借这份练习推断 SAP 标准功能能否满足要求。

## 怎样做

1. 只接收虚构练习记录。让学员逐条标明依据，字符串须从相应原话中摘取。数字要有对应的阿拉伯数字原文。每条来源编号唯一，确认状态是布尔值，版本变动要保留旧文件。
2. 用[规格脚本](scripts/spec.py)检查输入。缺字段、未确认、冲突或下限大于上限，就退回去问。遇到不含端点的区间、多个单位或不同越界结果，单列未覆盖条件，不能强套本模型。
3. 生成后检查 quantity 的类型、单位、上下限和 inclusive。分别说明 outcomes 里的允许、越界与输入无效。用 sources 中的编号回到 quotes。逐条复核否定词、时间和适用范围，程序只能判断字面匹配。
4. 审稿时把原始确认记录留在手边，使用 review 对照候选。字段变更或例外被删，按返回的字段路径追溯到来源，标记要重问和重测的地方。
5. 交付“确认来源、规格草稿、差异、未决、建议测试”。不要把草稿写成配置决定、开发结论或系统验收。

## 用这段完整的课堂答复练习

把以下内容保存为 confirmed.json。所有角色、数字和结果均为虚构。数量字段明确使用包含两端的整数区间。

```json
{"id":"R1","revision":"V2","topic":"每次提交练习卡的张数","respondent":"课堂主持人","notes":[
  {"id":"S1","quote":"学员提交练习卡，按张计。","confirmed":true,
   "answers":{"actor":"学员","action":"提交练习卡","unit":"张"}},
  {"id":"S2","quote":"最少 1 张，最多 3 张，两个端点都能交。","confirmed":true,
   "answers":{"minimum":1,"maximum":3}},
  {"id":"S3","quote":"合规就显示已接收。","confirmed":true,"answers":{"inside":"显示已接收"}},
  {"id":"S4","quote":"越界就提示张数超出范围。","confirmed":true,"answers":{"outside":"提示张数超出范围"}},
  {"id":"S5","quote":"空白、小数或文字都提示请填整数。","confirmed":true,
   "answers":{"invalid":"提示请填整数"}}
]}
```

## 生成和对照

在本 Skill 目录用 Python 3.10+ 标准库，保留[相邻的记录校验器](scripts/lesson.py)。

```bash
python -B -X utf8 scripts/spec.py confirmed.json --out fs.json
python -B -X utf8 scripts/spec.py confirmed.json --review fs.json
```

第一步生成新文件，已有文件不会被覆盖。第二步原样比较应得到 fields_match。另存一个副本，删除 outcomes.invalid 后重新检查，应返回 review_required 并指明字段。退出码 0 表示命令成功，1 表示有差异，2 表示输入或文件操作有问题。

本版只处理上述课堂 JSON。无法核实原话真伪，无 Word 模板、企业规范、系统连接或自动审批。

原作者 Bill。限个人非商业学习、非商业教学与非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。
