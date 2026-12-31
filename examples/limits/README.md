# “一次别交太多”，到底能交几张？

SAP 顾问听到这句话，最有用的下一步是请对方举两个例子。正好到上限能不能交？再多一张会看到什么？这三个 Skill 帮你把没问清的事列出来，把答复写成功能规格草稿，再核对测试清单里有没有漏掉关键的一张。

![从访谈到八条测试预期](lesson.svg)

## 一分钟跑一遍

使用 Python 3.10 及以上版本，在仓库根目录运行。只用标准库和两个虚构的课堂文件。输出默认写到屏幕，指定文件时只会新建。重做请换新文件名。

```bash
python -B -X utf8 skills/sap-interview-guide/scripts/guide.py examples/limits/first.json
python -B -X utf8 skills/sap-fs-design-agent/scripts/spec.py examples/limits/confirmed.json --out fs.json
python -B -X utf8 skills/sap-fs-design-agent/scripts/spec.py examples/limits/confirmed.json --review fs.json
python -B -X utf8 skills/sap-test-management/scripts/plan.py examples/limits/confirmed.json fs.json --out tests.json
python -B -X utf8 skills/sap-test-management/scripts/plan.py examples/limits/confirmed.json fs.json --review tests.json
```

1. [第一轮原话](first.json)只确认了谁、做什么和单位。还有 5 个问题。直接拿这份记录生成规格会停止，不能从“别太多”猜一个上限。
2. [第二轮答复](confirmed.json)由人补录。打开 fs.json，在 quantity 里看上下限，再沿着 sources 中的 maximum 找到 S2 对应的原话。规格与记录一致时返回 `fields_match`。
3. 打开 tests.json。0 和 4 张应提示越界，1、2、3 张应接收。空白、小数、文字应提示填整数。8 条用例的状态都是 `not_run`。最后一步返回 `plan_matches` 和 `executed: false`，说明清单一致，测试尚未执行。

## 试着把它改错

把 tests.json 另存为 fewer.json，在 cases 数组中删去编号为 R1-upper 的整个对象，保留有效的 JSON，再运行下面这条命令。

```bash
python -B -X utf8 skills/sap-test-management/scripts/plan.py examples/limits/confirmed.json fs.json --review fewer.json
```

应返回 `missing:R1-upper` 和退出码 1。若有人把“最多三张”实现成“少于三张”，只试两张和四张都发现不了。**正好三张**才是能区分这两种写法的例子。

## 可以直接这样问 AI

- “只看第一轮记录，我还得向课堂主持人问什么？别替对方填答案。”
- “按第二轮答复写一份功能规格草稿。每条处理结果都标明来自哪句原话。”
- “帮我检查测试清单。如果恰好到上限这个例子没了，哪种错误会被放过？”

## Bill 为什么把这三步放在一起

Bill 给学员留了一条回查的路。拿到 R1-upper，先找规格里是否包含上限，再找 S2 的原话。哪一步缺了依据，就回到那一步核实。读者还能自己删一条用例，观察少了这条证据会怎样。

| 对照的公开资料 | 适合练什么 | 这组 SAP 咨询练习多问一步 |
| --- | --- | --- |
| [Interview Guide Builder](https://github.com/SkillMedev/ux-research-discovery/blob/ddd4999a789eb81ac1f70d89ff3adb6f17d07153/skills/interview-guide-builder/SKILL.md) | 设计访谈和追问，减少诱导 | 哪个问题还缺答复？两种说法冲突时该找哪两条记录？ |
| [GitHub Spec Kit 的规格示例](https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/spec-template.md) | 组织需求场景和验收条件 | 哪个字段被误改了？无效输入的处理还在吗？ |
| [Acceptance Test Authoring](https://github.com/intent-driven-dev/intent-driven-template/blob/70bd9429fe1242eb5ec1c6baaa92109d755f5ad7/.agents/skills/acceptance-test-authoring/SKILL.md) | 用 Gherkin 表达验收场景 | 上下限、越界和异常输入都在清单里吗？漏了哪一条？ |

以上链接用于比较方法。示例、脚本和图均为本练习独立编写，运行时无需访问外部服务。

## 适用范围

这里只练一条含两端的非负整数范围规则。高低越界共用一种提示，三种无效输入共用一种提示。原话和字段由人对应，程序只做字面核对。请人工确认否定词、单位、端点和例外，不能仅凭字段匹配判断需求正确。若两个方向有不同处理，应先另行描述。

请只用虚构记录。公开版不含业务数据、企业文档模板、内部调优参数或系统连接，不会执行 SAP 测试。文件大小上限只用于限制课堂练习文件。

原作者 Bill。仅供个人非商业学习、非商业教学和非商业研究。收费咨询、公司内部业务使用及转售等用途须事先获得书面授权。详细条款见仓库和各 Skill 目录内的 LICENSE。
