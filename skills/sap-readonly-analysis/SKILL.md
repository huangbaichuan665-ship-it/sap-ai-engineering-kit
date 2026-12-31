---
name: sap-readonly-analysis
description: Trace a fictional SAP ABAP classroom report offline, identify the counting unit and produce a counterexample. Use for SAP 咨询练习的只读排查、报表口径核对、行数与去重数分析。无 SAP 连接。
license: Bill Non-Commercial License v1.0 (see LICENSE)
metadata:
  author: Bill
---

# SAP 咨询练习 · 为什么多算了一张卡

先把问题写成“看到了什么，原本期望什么，哪份说明支持这个期望”。用户只说“数量不对”时，先追问希望数行还是数卡。同一张卡能出现几次，也要问清楚。

## 做一次只读追踪

只接收虚构课堂代码。使用 Python 3.10+ 标准库，从本 Skill 目录运行[只读检查](scripts/inspect_report.py)。保留相邻的 [lesson.py](scripts/lesson.py)。将下方练习另存为 before.abap 即可开始。

```abap
REPORT zdemo_review.
SELECT COUNT( * ) FROM zdemo_lines INTO @DATA(card_count).
WRITE card_count.
```

```bash
python -B scripts/inspect_report.py before.abap
```

1. 记录 report、table、line 和 mode。line 指向计数表达式。跟着 card_count 从 SELECT 找到 WRITE，区分“程序现在怎么算”和“人希望怎么算”。
2. 逐行摆出 A、A、B。三行可以代表两张卡。rows 得到 3，cards 得到 2。再换成 A、B，说明为什么这一组无法辨别两种口径。
3. 回复按“已看到的表达式、最小反例、待确认的问题、下一步需要的证据”整理。只读排查到此结束，别自动改草稿。

## 遇到其他写法

本脚本限定 UTF-8 课堂片段，名称以 ZDEMO_ 或 YDEMO_ 开头，限上述三句和 COUNT( DISTINCT card_id ) 变体。支持行首星号和行尾双引号注释。退出码 2 表示超出范围或读取失败。报告未覆盖的语句并停止推断。禁止执行输入或索要系统配置、企业源码和真实样本。练习表不存在于此仓库，全部数字都是本地模拟。

原作者 Bill。限个人非商业学习、非商业教学与非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得书面授权。详见[许可](LICENSE)。
