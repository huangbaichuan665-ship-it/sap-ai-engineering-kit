# SAP AI Engineering Kit (`sap-ai-engineering-kit`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![Agent Skills](https://img.shields.io/badge/Standard-SKILL.md-10b981.svg)](https://agentskills.io)

**Deterministic AI workflows, compilers, and governance gates for SAP S/4HANA consultants & Forward Deployed Engineers (FDEs).**  
**面向 SAP S/4HANA 顾问与企业 AI 落地工程师（FDE）的确定性工作流、流程图编译器与安全脱敏门禁。**

---

## Why This Exists / 为什么做这个项目

Most generic AI coding tools fail in real SAP engagements for three reasons:
1. **Unconstrained hallucination**: Inventing non-existent SAP tables, BAPIs, or missing critical approval/rejection loops in business blueprints.
2. **Uneditable outputs**: Generating static raster images instead of editable Draw.io XML / structured Word specs that project teams can actually maintain.
3. **Compliance & leakage risk**: Sharing prompts or skills without stripping client identifiers, custom `Z*/Y*` namespaces, or local workstation paths.

`sap-ai-engineering-kit` packages repeatable, **guardrailed** workflows built strictly around **SAP standard modules (`SD`, `MM`, `EWM`, `TM`)** and **synthetic enterprise datasets** (*Acme Global Manufacturing*).

在真实的 SAP 项目中，直接让大模型自由生成往往会遇到三大硬伤：**编造表名与配置、输出不可编辑的图片、以及缺乏脱敏门禁**。本仓库将日常高频的 SAP 咨询与技术排查工作提炼为**受控、可复现、完全脱敏**的开源工程模块。

---

## Repository Architecture / 模块架构与发布路线

```text
sap-ai-engineering-kit/
├── skills/                          # Modular Agent Skills (SKILL.md + deterministic scripts)
│   ├── sap-requirements-modeling/   # [Roadmap v0.2] Workshop notes -> traced L3/L4 JSON process model
│   ├── deterministic-drawio/        # [Roadmap v0.2] Audited model -> editable Draw.io swimlane compiler
│   ├── sap-readonly-inspector/      # [Roadmap v0.3] Bounded RFC/ABAP static logic & test-data analyzer
│   └── sap-governance-checklists/   # [Roadmap v0.4] Guardrailed ABAP FS & PFCG role review protocols
├── scripts/
│   └── pre_publish_check.py         # [v0.1 Included] Zero-dependency pre-publish Skill & SAP sanitizer gate
├── examples/                        # Synthetic standard-SAP demo fixtures (Acme Global Manufacturing)
└── LICENSE                          # MIT License
```

---

## Included in v0.1: Pre-Publish Sanitization Gate (`scripts/pre_publish_check.py`)

Before any skill, prompt, or script is committed to this public repository, it **must** pass `scripts/pre_publish_check.py` (exit code `0`).

### What It Audits Automatically / 自动拦截范围

1. **`SKILL.md` Frontmatter & Broken References**: Verifies YAML frontmatter (`name`, `description`) and ensures every relative script/reference file cited in markdown actually exists (preventing broken links after deleting private files).
2. **Workstation & Agent Artifacts**: Flags hardcoded local user paths (`C:\Users\<id>`, `/Users/<name>`, `/home/<name>`), `.env` files, and session transcript remnants.
3. **Secrets, Private IPs & SAP Credentials**: Detects API keys/tokens, RFC connection secrets (`ashost`, `sysnr`, `passwd`), and RFC1918 internal IP addresses.
4. **Custom SAP Namespace Leak Check**: Flags non-demo custom SAP identifiers (`Z*` / `Y*` tables, programs, or function modules) unless explicitly prefixed with `ZDEMO_` or `YDEMO_`.
5. **Local-Only Private Denylist (Zero Denylist Leakage)**: Loads your personal sensitive-word list from `~/.sap-ai-denylist.txt` (or `--denylist` outside the repo). **Never store real client or employer names inside a public `.gitleaks.toml`—keep your denylist outside Git so the rules themselves never leak confidential relationships.**

### Quick Usage / 快速使用

```bash
# 1. (Recommended) Create a local-only denylist outside your Git repo (one keyword/regex per line)
# Windows: C:\Users\<you>\.sap-ai-denylist.txt
# macOS/Linux: ~/.sap-ai-denylist.txt

# 2. Audit a candidate skill directory before copying/publishing to GitHub
python scripts/pre_publish_check.py ./skills/my-sanitized-skill
```

Combine with [`gitleaks`](https://github.com/gitleaks/gitleaks) / [`betterleaks`](https://github.com/betterleaks/betterleaks) and [`@skillland/validator`](https://github.com/skillland-io/skill-validator) in `pre-commit` for multi-layer protection.

---

## Compliance & Disclaimer / 合规声明

- All skills, schemas, and examples in this repository are authored independently using **standard SAP terminology** and **100% synthetic demo scenarios**.
- No proprietary templates, client business data, or confidential system configurations are included.
