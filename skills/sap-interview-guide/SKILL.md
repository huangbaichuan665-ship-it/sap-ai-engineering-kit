---
name: sap-interview-guide
description: Prepare a focused SAP workshop interview, separating evidence from unresolved questions. Use for SAP 顾问调研提纲、数量规则、访谈追问、口径冲突和会议复述。仅用虚构练习资料。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# SAP 调研访谈 · 把“别交太多”问到能举例

听到一个模糊要求时，先请对方带你走一遍最近的操作。别把自己猜的数字塞进问题里。这里练习的是数量规则，目标是拿到能复述、能举反例的答案。

## 怎么问

1. 先说清要了解的动作和受访角色。请对方从一次具体操作讲起，把实际做法和希望改变的做法分开记。
2. 把直接引文放进记录，不要替对方写回答。标明每条信息的来源和确认状态。只有一个话题也可以开始，把 notes 留成空数组。
3. 运行[问题整理脚本](scripts/guide.py)。按返回的 questions 逐个追问。若同一问题有两种说法，按 check_notes 找出原话，先问适用条件，不自动采用最后一个答案。
4. 收尾请对方各举一个刚好允许、刚好拒绝的数。原话还没说清就列为未决。把新答案记在新版本中，旧记录保留。不要直接改成已确认。
5. 回复时把受访者、依据、已有答案、下一问和待确认事项分开。允许进入草稿阶段前，逐句检查摘录的含义、端点和例外。

## 练习记录格式

用 UTF-8 JSON，每份文件只处理一条数量规则。填入虚构题目、受访角色、稳定编号和版本。notes 中一条原话有一个唯一编号。每条 answers 都由人从原话摘录。下例可保存为 first.json。

```json
{"id":"R1","revision":"V1","topic":"每次提交练习卡的张数","respondent":"课堂主持人","notes":[
  {"id":"S1","quote":"学员提交练习卡，按张计，一次别交太多。","confirmed":true,
   "answers":{"actor":"学员","action":"提交练习卡","unit":"张"}}
]}
```

题目与来源编号用字母开头，后接字母、数字、短横线或下划线。只在受访者明确认可时写布尔值 true。confirmed 表示这段课堂原话已确认，不能代替项目签字。未确认的信息用 false，缺少的信息省略对应的回答字段。

八个字段分别是 actor、action、unit、minimum、maximum、inside、outside 和 invalid。下限和上限填非负整数，其余填原话中的短语。只支持含两端的整数区间，两个方向越界共用一种处理，空白、小数和文字共用另一种处理。条件更复杂时先停下来，记录无法表示的差别。

## 运行和验收

在本 Skill 目录使用 Python 3.10+ 标准库，保留[相邻的记录校验器](scripts/lesson.py)。

```bash
python -B -X utf8 scripts/guide.py first.json
```

上例会保留三个已确认字段，再追问两端、区间内、越界和无效输入五项。返回 ask_again 表示还需要问，review_meaning 表示可以人工复核含义。加 `--out guide.json` 保存到新文件。格式错误返回 2。

脚本只按人工标记整理，不会自动理解自然语言，无法辨别未标记的矛盾。涉及实际客户、企业模板或系统账号时停止这套公开练习。

原作者 Bill。限个人非商业学习、非商业教学与非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。
