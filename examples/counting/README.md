# SAP 顾问怎么查清报表多算的一张卡？

虚构课堂里只有 A、B 两张练习卡。A 写了两行，B 写了一行。报表显示 3，老师说应该是 2。**先问一句，这里要数明细行，还是数不同的卡？** 如果要数行，3 就是对的。只有约定每张卡算一次，才需要改。

[三行练习代码](before.abap) · [独立写好的预期](cases.json) · [旧版要求](baseline.json) · [故意漏掉用例的新版](revision.json)

## 60 秒跑一轮

下载整个仓库，在仓库根目录用 Python 3.10+ 运行。只用标准库。所有输入都是虚构文本，不需要 SAP 账号。课堂本轮明确约定按卡计数。

```bash
python -B skills/sap-readonly-analysis/scripts/inspect_report.py examples/counting/before.abap
python -B skills/sap-abap-maintenance/scripts/propose.py examples/counting/before.abap draft.abap --count-cards
python -B skills/change-acceptance-review/scripts/verify.py examples/counting/before.abap draft.abap examples/counting/cases.json
```

第一步在第 2 行找到 COUNT( * )，它数的是行。第二步把计数表达式改成 COUNT( DISTINCT card_id )，写到新草稿，原稿保留。已有同名文件请换一个名字并同步修改第三条命令。第三步在本地模拟两份代码的计数方式，并按预先写下的要求核对。

| 单独准备的场景 | 应该数出几张卡 | 原稿 | 新草稿 |
| --- | --- | --- | --- |
| 一行都没有 | 0 | 0 | 0 |
| A、B | 2 | 2 | 2 |
| A、A、B | 2 | 3 | 2 |

看到 `offline_match` 说明这次离线练习符合预期。把第三条命令的两版都指向原稿，应该出现 `review_required`。如果删掉重复场景，程序会拒绝给出通过结论。

如果数字都对，`only_planned_change` 却是 false，请逐行对照。除了约定的计数表达式，其他内容包括注释、换行格式都应该保持原样。用同一份下载里的原稿和它生成的草稿做对比，避免混用不同平台的副本。

## 再试一次，代码没问题就能验收吗？

```bash
python -B skills/change-acceptance-review/scripts/compare.py examples/counting/baseline.json examples/counting/revision.json
```

新版漏掉重复卡场景，还丢了原来的确认记录。应看到 `missing_tests` 列出 `repeat`、`lost_confirmation` 提醒和复测清单。比较命令返回 1 代表有待复核项，返回 2 表示输入无效。重新找回依据、确认适用版本后再讨论验收。两份要求清单可以单独比较，不依赖 ABAP。

## Bill 的思路

做 SAP 咨询时，我喜欢先找一个能让两种说法得出不同答案的例子。只看 A、B，数行和数卡都得到 2。多放一行 A，大家马上就能看出分歧。把这行留在复测清单里，下次改版才不会又漏掉。

[abaplint](https://github.com/abaplint/abaplint/blob/cd454276d2a037634c9b79a8064b82550c4588ba/README.md) 提供 ABAP 静态检查，[Spec Kit 的需求模板](https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/spec-template.md) 用场景描述验收条件。这套练习把顾问常做的三件事放在一起，让你逐步核对旧代码为什么给出这个数字、草稿究竟改了哪里、原来确认的测试有没有留下。这里只作方法对照，未引入上述项目的代码或模板。

## 三句可以直接用的提问

- “先当只读分析员，解释为什么能数出 3。没有确认口径之前先别改。”
- “现在明确按卡计数。请保留原稿，只改计数项，列出要复测的例子。”
- “帮我对照两版要求，找出丢掉的确认和用例，分开写已验证与未验证的事。”

## 边界

报表和表名都是虚构的。脚本只识别这套三句练习语法。每个 Skill 带有一份相同的课堂解析器，可以独立使用。未提供连接、真实表结构、企业源码、内部参数、开发与传输工具。未执行 ABAP、编译、登录 SAP 或验证任何系统结果。预期由人提供，仍需核对依据。

原作者 Bill。仅供个人非商业学习、非商业教学和非商业研究。收费咨询、公司内部业务使用及转售等用途须事先取得 Bill 的书面授权。许可全文见仓库根目录及每个 Skill 目录的 LICENSE。
