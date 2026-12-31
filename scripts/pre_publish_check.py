#!/usr/bin/env python3
"""
Pre-publish sanitization & spec checker for Agent Skills (SKILL.md) and SAP tooling.

Zero third-party dependencies (Python 3.10+ standard library only).
Audits a skill or repo directory before open-source publishing:
  1. SKILL.md YAML frontmatter basics & relative file link integrity.
  2. Local workstation paths (Windows C:\\Users\\..., macOS /Users/..., Linux /home/...).
  3. Common secrets, API keys, private RFC1918 IPs, and SAP RFC credential patterns.
  4. Non-demo custom SAP objects (Z*/Y* identifiers not prefixed with ZDEMO_/YDEMO_).
  5. User's local-only private denylist (~/.sap-ai-denylist.txt) so client/employer
     names are blocked locally without ever committing the denylist itself to Git.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from dataclasses import dataclass

TEXT_EXTENSIONS = {
    ".md", ".txt", ".py", ".js", ".mjs", ".ts", ".json", ".yaml", ".yml",
    ".toml", ".sh", ".ps1", ".abap", ".xml", ".drawio", ".html", ".css", ".csv",
}

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}

BUILTIN_RULES: list[tuple[str, str, re.Pattern[str]]] = [
    (
        "LOCAL_USER_PATH",
        "Hardcoded local user directory path",
        re.compile(r"(?i)([A-Z]:[\\/]+Users[\\/]+(?![<\{\.])[^\\/\s\"'`<>]+|/(?:Users|home)/(?![<\{\.])[^/\s\"'`<>]+)"),
    ),
    (
        "GENERIC_SECRET",
        "Potential hardcoded API key, token, or password assignment",
        re.compile(
            r"(?i)\b(api[_-]?key|secret[_-]?key|access[_-]?token|passwd|password|client_secret)\b"
            r"\s*[:=]\s*['\"][A-Za-z0-9_\-./+=]{8,}['\"]"
        ),
    ),
    (
        "TOKEN_PREFIX",
        "Known API token prefix (OpenAI / GitHub / Anthropic / Slack / AWS)",
        re.compile(r"\b(sk-[A-Za-z0-9_\-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"),
    ),
    (
        "SAP_RFC_PARAM",
        "SAP RFC connection parameter with concrete host/system/client literal",
        re.compile(r"(?i)\b(ashost|gwhost|mshost|sysnr|saprouter)\s*[:=]\s*['\"][^'\"<>\{\}\$]+['\"]"),
    ),
    (
        "PRIVATE_IPV4",
        "Private RFC1918 IPv4 address",
        re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"),
    ),
    (
        "CN_PHONE",
        "Potential mainland China mobile number",
        re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    ),
    (
        "EMAIL_ADDRESS",
        "Concrete email address (verify if non-placeholder)",
        re.compile(r"\b[A-Za-z0-9._%+-]+@(?!example\.com\b|acme\.example\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    ),
]

# Custom SAP Z*/Y* technical names (e.g., ZDEMO_001), flagging non-demo Z*/Y* prefixes
SAP_CUSTOM_OBJ_RE = re.compile(r"\b([ZY][A-Z0-9]{1,4}_[A-Z0-9_]{2,})\b")
ALLOWED_SAP_PREFIXES = ("ZDEMO_", "YDEMO_", "Z_EXAMPLE_", "Y_EXAMPLE_")

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


@dataclass
class Finding:
    severity: str  # ERROR | WARN
    rule_id: str
    file: str
    line: int
    detail: str


def load_denylist(path: pathlib.Path) -> list[tuple[str, re.Pattern[str]]]:
    """加载本地私有敏感词表（每行一个词或 `re:<正则表达式>`，# 开头为注释）。"""
    if not path.exists():
        return []
    patterns: list[tuple[str, re.Pattern[str]]] = []
    for idx, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        entry = raw.strip()
        if not entry or entry.startswith("#"):
            continue
        if entry.startswith("re:"):
            patterns.append((f"DENYLIST_L{idx}", re.compile(entry[3:], re.IGNORECASE)))
        else:
            patterns.append((f"DENYLIST_L{idx}", re.compile(re.escape(entry), re.IGNORECASE)))
    return patterns


def check_skill_frontmatter_and_links(skill_md: pathlib.Path) -> list[Finding]:
    """检查 SKILL.md 的 YAML Frontmatter 与相对路径链接是否断链。"""
    findings: list[Finding] = []
    text = skill_md.read_text(encoding="utf-8-sig", errors="replace")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        findings.append(Finding("ERROR", "SKILL_FRONTMATTER", str(skill_md), 1, "Missing YAML frontmatter ('---')"))
    else:
        end = text.find("\n---", 3)
        if end == -1:
            findings.append(Finding("ERROR", "SKILL_FRONTMATTER", str(skill_md), 1, "Unclosed YAML frontmatter"))
        else:
            fm = text[4:end]
            for req in ("name:", "description:"):
                if req not in fm:
                    findings.append(Finding("ERROR", "SKILL_FRONTMATTER", str(skill_md), 1, f"Missing '{req}' in frontmatter"))

    for lineno, line in enumerate(text.splitlines(), start=1):
        for match in MD_LINK_RE.finditer(line):
            target = match.group(1).strip().split("#", 1)[0].strip()
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            resolved = (skill_md.parent / target).resolve()
            if not resolved.exists():
                findings.append(
                    Finding("ERROR", "BROKEN_LINK", str(skill_md), lineno, f"Referenced path does not exist: '{target}'")
                )
    return findings


def scan_directory(root: pathlib.Path, denylist: list[tuple[str, re.Pattern[str]]]) -> list[Finding]:
    findings: list[Finding] = []
    files = [root] if root.is_file() else [p for p in root.rglob("*") if p.is_file()]

    for file_path in files:
        if any(part in SKIP_DIRS for part in file_path.parts):
            continue
        if file_path.name in {".env", ".env.local", "id_rsa"}:
            findings.append(Finding("ERROR", "SENSITIVE_FILE", str(file_path), 1, f"Forbidden file present: {file_path.name}"))
            continue
        if file_path.suffix.lower() not in TEXT_EXTENSIONS:
            continue

        if file_path.name == "SKILL.md":
            findings.extend(check_skill_frontmatter_and_links(file_path))

        text = file_path.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for rule_id, desc, pattern in BUILTIN_RULES:
                if pattern.search(line):
                    sev = "WARN" if rule_id in {"EMAIL_ADDRESS", "CN_PHONE"} else "ERROR"
                    findings.append(Finding(sev, rule_id, str(file_path), lineno, desc))

            for m in SAP_CUSTOM_OBJ_RE.finditer(line):
                token = m.group(1)
                if not token.startswith(ALLOWED_SAP_PREFIXES):
                    findings.append(
                        Finding(
                            "WARN",
                            "SAP_CUSTOM_NAMESPACE",
                            str(file_path),
                            lineno,
                            f"Custom SAP identifier '{token}' detected; rename to ZDEMO_*/YDEMO_* if client-specific",
                        )
                    )

            for deny_id, deny_re in denylist:
                if deny_re.search(line):
                    findings.append(
                        Finding("ERROR", deny_id, str(file_path), lineno, "Matched local private denylist keyword (redacted)")
                    )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-publish Skill & SAP desensitization gate.")
    parser.add_argument("target", type=pathlib.Path, help="Skill directory or repository path to audit")
    parser.add_argument(
        "--denylist",
        type=pathlib.Path,
        default=pathlib.Path.home() / ".sap-ai-denylist.txt",
        help="Path to local private denylist file outside the repository (default: ~/.sap-ai-denylist.txt)",
    )
    parser.add_argument("--strict-warnings", action="store_true", help="Treat WARN findings as blocking errors")
    args = parser.parse_args()

    if not args.target.exists():
        print(f"[ERROR] Target path not found: {args.target}", file=sys.stderr)
        return 2

    denylist = load_denylist(args.denylist)
    if denylist:
        print(f"[INFO] Loaded {len(denylist)} private denylist rule(s) from {args.denylist}")
    else:
        print(f"[INFO] No local denylist found at {args.denylist} (create one locally to block client/company names)")

    findings = scan_directory(args.target, denylist)
    errors = [f for f in findings if f.severity == "ERROR"]
    warns = [f for f in findings if f.severity == "WARN"]

    for f in findings:
        print(f"[{f.severity}] {f.rule_id} @ {f.file}:{f.line} -> {f.detail}")

    print(f"\nSummary: {len(errors)} error(s), {len(warns)} warning(s).")
    if errors or (args.strict_warnings and warns):
        print("Result: BLOCKED — sanitize reported items before publishing to GitHub.")
        return 1

    print("Result: PASSED — safe to stage for manual final review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
