---
name: sap-test-management
description: Design SAP consulting tests for inclusive integer rules and review coverage, exceptions, expected outcomes and revision drift. Use for SAP 离线测试设计、边界值、负例与复测清单，不能执行 SAP 操作。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# SAP 测试设计 · 为什么正好三张也要测

只测正常数量，无法发现程序把“最多三张”写成了“少于三张”。先让学员自己写下几个预期，再生成用例对照。

## 执行顺序

1. 只用虚构的确认记录和同一版本的结构化规格。确认是整数、两端都允许，低于和高于范围共用一个结果，无效输入也只有一个结果。若实际条件不同，另列差异，不运行这套演示。
2. 在本目录用 Python 3.10+ 标准库运行[用例脚本](scripts/plan.py)，保留相邻的[规则校验器](scripts/lesson.py)。先核对规格和原话，版本不符或例外缺失时停止设计。
3. 查看 cases 中的 input、expected、covers 和 sources。核对下限前一项、两个端点、中间值、上限后一项，另测空白、小数和文字。两个端点相同时合并输入，保留两个覆盖标签。
4. 用独立写好的预期复核，再在副本中删掉一项重跑 review。检查缺少的编号、误改的预期、遗漏的来源与版本变化。把未运行和需要复测的事项单列。
5. 交付用例说明和证据清单。每一条的 state 都为 not_run。没有系统结果时不判通过，不尝试登录、写入或发起交易。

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

## 命令

已有配套的 fs.json 时用后两条命令。单独使用本 Skill 时，第一条命令用随附的课堂模型为演示生成一份新草稿，请先人工检查再继续。

```bash
python -B -X utf8 scripts/plan.py confirmed.json --draft-out fs.json
python -B -X utf8 scripts/plan.py confirmed.json fs.json --out tests.json
python -B -X utf8 scripts/plan.py confirmed.json fs.json --review tests.json
```

示例应有 8 条用例。3 张允许，4 张越界。将测试清单另存副本，删去 R1-upper 后复查，应出现 missing:R1-upper。返回 0 表示命令成功，1 表示复核有差异，2 表示输入、参数或文件无效。输出只写新文件。

只核对测试设计和覆盖范围。plan_matches 表示清单和当前规则一致。它不验证测试是否实际执行，也不验证顾问给出的规则是否正确。

原作者 Bill。限个人非商业学习、非商业教学与非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。
