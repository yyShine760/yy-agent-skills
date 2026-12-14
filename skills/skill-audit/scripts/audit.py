#!/usr/bin/env python3
"""审计 skill 的跨环境可移植性。仅用标准库。

用法：
  python3 scripts/audit.py <skill-dir|SKILL.md> [--json] [--rules PATH]

退出码：
  0  无 error（可能有 warn）
  1  存在 error
  2  参数或目标无效
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# skill-audit: allow-tmp — 规则文本本身包含 /tmp 示例

AUDIT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES_PATH = AUDIT_ROOT / "references" / "rules.md"

DEFAULT_RULES = {
    "patterns": [
        {
            "id": "backend-name",
            "severity": "error",
            "regex": r"(?i)\b(web-access|web_access|webaccess|agent-browser|agent_browser|playwright|chrome-devtools|opencode browse|browse relay|browse extension|browse mcp)\b",
            "message": "任务层出现具体后端名",
            "hint": "改成能力描述（如 BROWSER / NETWORK / HANDOFF），后端名移到执行层文档或适配器",
        },
        {
            "id": "cdp",
            "severity": "error",
            "regex": r"\bCDP\b|chrome\.debugger|remote-debugging-port",
            "message": "任务层出现调试协议细节",
            "hint": "改成能力描述；协议细节属于执行层",
        },
        {
            "id": "port",
            "severity": "error",
            "regex": r"(?i)(?:localhost|127\.0\.0\.1):\d{2,5}|:\d{4,5}\b",
            "message": "任务层出现端口",
            "hint": "端口属于环境配置，移到执行层或解析器",
        },
        {
            "id": "absolute-path",
            "severity": "error",
            "regex": r"(?:/home/|/Users/|C:\\|~/|\$HOME/)",
            "message": "任务层出现绝对路径或用户目录",
            "hint": "改成就近相对路径，或由执行层解析",
        },
        {
            "id": "tmp-path",
            "severity": "warn",
            "regex": r"(?i)(?:/tmp/|%TEMP%|%TMP%)",
            "message": "任务层出现硬编码临时目录",
            "hint": "改用 ${TMPDIR:-/tmp} 或运行时解析；不要在任务层写死临时目录",
        },
        {
            "id": "harness-substitution",
            "severity": "error",
            "regex": r"\$\{CLAUDE_SKILL_DIR\}|\$ARGUMENTS|!`[^`]+`",
            "message": "使用 harness 专属替换语法",
            "hint": "改成相对路径或纯文本步骤",
        },
        {
            "id": "claude-cli",
            "severity": "warn",
            "regex": r"claude\s+-p|~/\.claude|\.claude/",
            "message": "依赖特定 CLI 或配置目录",
            "hint": "在执行层提供等价命令，或明确这是可选路径",
        },
    ],
    "unsupported_frontmatter": [
        "allowed-tools",
        "context",
        "agent",
        "model",
        "hooks",
        "argument-hint",
    ],
    "description_warn_length": 1200,
    "skill_md_warn_lines": 500,
    "missing_file_severity": "warn",
    "pushy_words": ["必须", "所有", "一定", "绝对", "务必"],
    "stale_claim_patterns": [
        r"本机没有",
        r"本机不可用",
        r"本机实测",
        r"当前机器",
        r"provider 404",
        r"实测[^\n]{0,30}(?:404|不可用)",
    ],
    "script_tmp_allow": ["TMPDIR", "tempfile", "%TEMP%", "$TEMP"],
}

REF_RE = re.compile(r"`((?:references|scripts|assets)/[A-Za-z0-9_./-]+)`")
EXECUTION_MARKERS = ("execution-layer", "执行层")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="审计 skill 的跨环境可移植性")
    ap.add_argument("target", help="skill 目录，或它的 SKILL.md")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--rules", help="规则文件（.md 内含 json 块，或 .json）")
    return ap.parse_args()


def resolve_target(target: str) -> Path:
    path = Path(target).expanduser().resolve()
    if path.is_file() and path.name == "SKILL.md":
        path = path.parent
    if not path.exists():
        print(f"目标不存在：{path}", file=sys.stderr)
        raise SystemExit(2)
    if not path.is_dir():
        print(f"目标不是目录：{path}", file=sys.stderr)
        raise SystemExit(2)
    if not (path / "SKILL.md").exists():
        print(f"不是 skill 目录（缺少 SKILL.md）：{path}", file=sys.stderr)
        raise SystemExit(2)
    return path


def fail_rules(path: Path, message: str) -> None:
    print(f"error: 规则文件不可用（{path}）：{message}", file=sys.stderr)
    raise SystemExit(2)


def load_rules(path: Path | None, explicit: bool = False) -> dict:
    rules = dict(DEFAULT_RULES)
    rules["patterns"] = list(DEFAULT_RULES["patterns"])
    if path is None:
        return rules
    if not path.exists():
        if explicit:
            fail_rules(path, "文件不存在")
        return rules
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        fail_rules(path, str(exc))
        return rules
    block = None
    if path.suffix == ".json":
        block = text
    else:
        m = re.search(r"```json\s*(.*?)```", text, re.S)
        if m:
            block = m.group(1)
    if not block:
        fail_rules(path, "找不到 ```json 规则块")
    try:
        data = json.loads(block)
    except json.JSONDecodeError as exc:
        fail_rules(path, f"JSON 解析失败：{exc}")
        return rules
    if not isinstance(data, dict):
        fail_rules(path, "规则块必须是 JSON 对象")
    rules.update(data)
    return rules


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}, text
    fm_text = m.group(1)
    body = text[m.end():]
    fm: dict[str, str] = {}
    lines = fm_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        km = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not km:
            i += 1
            continue
        key, value = km.group(1), km.group(2).strip()
        i += 1
        if value in (">", "|", ">-", "|-", ">+", "|+"):
            buf = []
            while i < len(lines) and (lines[i].startswith(" ") or not lines[i].strip()):
                buf.append(lines[i].strip())
                i += 1
            value = " ".join(part for part in buf if part)
        fm[key] = value
    return fm, body


def is_execution_layer(path: Path) -> bool:
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:1200]
    except OSError:
        return False
    return any(marker in head for marker in EXECUTION_MARKERS)


def task_files(root: Path) -> list[Path]:
    files: list[Path] = []
    skill_md = root / "SKILL.md"
    if skill_md.exists():
        files.append(skill_md)
    refs = root / "references"
    if refs.is_dir():
        for path in sorted(refs.rglob("*.md")):
            if is_execution_layer(path):
                continue
            files.append(path)
    return files


def add(
    findings: list[dict],
    seen: set[tuple],
    severity: str,
    path: Path,
    root: Path,
    line: int,
    rule: str,
    message: str,
    hint: str = "",
) -> None:
    rel = path.relative_to(root).as_posix()
    key = (rel, line, rule, message)
    if key in seen:
        return
    seen.add(key)
    findings.append(
        {
            "severity": severity,
            "file": rel,
            "line": line,
            "rule": rule,
            "message": message,
            "hint": hint,
        }
    )


def scan_text(path: Path, root: Path, rules: dict, findings: list[dict], seen: set[tuple]) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    rel = path.relative_to(root).as_posix()
    for lineno, line in enumerate(text.splitlines(), 1):
        for rule in rules.get("patterns", []):
            regex = rule.get("regex")
            if not regex:
                continue
            try:
                matched = re.search(regex, line)
            except re.error:
                continue
            if matched:
                add(
                    findings,
                    seen,
                    rule.get("severity", "warn"),
                    path,
                    root,
                    lineno,
                    rule.get("id", "rule"),
                    rule.get("message", "命中规则"),
                    rule.get("hint", ""),
                )
    return text


def check_frontmatter(
    root: Path, rules: dict, findings: list[dict], seen: set[tuple]
) -> None:
    skill_md = root / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    fm, _ = split_frontmatter(text)

    if not fm.get("name"):
        add(findings, seen, "error", skill_md, root, 1, "frontmatter-name", "缺少 name", "补一个稳定的 skill 名称")
    if not fm.get("description"):
        add(findings, seen, "error", skill_md, root, 1, "frontmatter-description", "缺少 description", "补触发条件与能力说明")

    for field in rules.get("unsupported_frontmatter", []):
        if field in fm:
            add(
                findings,
                seen,
                "error",
                skill_md,
                root,
                1,
                "harness-field",
                f"frontmatter 使用了不支持的字段：{field}",
                "删除该字段，改用运行时的权限或配置",
            )

    desc = fm.get("description", "")
    warn_len = int(rules.get("description_warn_length", 1200))
    if len(desc) > warn_len:
        add(
            findings,
            seen,
            "warn",
            skill_md,
            root,
            1,
            "description-length",
            f"description 偏长（{len(desc)} 字符）",
            "只保留触发条件与能力说明，细节移到正文",
        )

    words = rules.get("pushy_words", [])
    pushy = sum(desc.count(word) for word in words)
    if pushy >= 3:
        add(
            findings,
            seen,
            "warn",
            skill_md,
            root,
            1,
            "description-pushy",
            f"description 中强制措辞较多（{pushy} 处）",
            "用具体触发条件替代“所有 / 必须 / 一定”",
        )

    limit = int(rules.get("skill_md_warn_lines", 500))
    lines = len(text.splitlines())
    if lines > limit:
        add(
            findings,
            seen,
            "warn",
            skill_md,
            root,
            1,
            "skill-md-length",
            f"SKILL.md 有 {lines} 行，超过 {limit} 行",
            "把细节移到 references/，正文只留流程与索引",
        )


def check_references(
    files: list[Path], root: Path, rules: dict, findings: list[dict], seen: set[tuple]
) -> None:
    severity = rules.get("missing_file_severity", "warn")
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        for m in REF_RE.finditer(text):
            ref = m.group(1)
            if any(ch in ref for ch in "<>*"):
                continue
            if (root / ref).exists() or (path.parent / ref).exists():
                continue
            line = text[: m.start()].count("\n") + 1
            add(
                findings,
                seen,
                severity,
                path,
                root,
                line,
                "missing-file",
                f"引用的文件不存在：{ref}",
                "确认它是本地文件（改成实际路径）还是其他 skill 的文件（改成跨 skill 引用并说明）",
            )


def check_scripts(
    root: Path, rules: dict, findings: list[dict], seen: set[tuple]
) -> None:
    scripts = root / "scripts"
    if not scripts.is_dir():
        return
    allow_tmp_markers = rules.get("script_tmp_allow", [])
    for path in sorted(scripts.rglob("*")):
        if path.suffix not in (".sh", ".py"):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix == ".sh":
            lines = text.splitlines()
            if not lines or not lines[0].startswith("#!"):
                add(
                    findings,
                    seen,
                    "warn",
                    path,
                    root,
                    1,
                    "script-shebang",
                    "shell 脚本缺少 shebang",
                    "在首行加 #!/usr/bin/env bash",
                )
            allow_cwd = "skill-audit: allow-cwd" in text
            if "dirname" not in text and not allow_cwd:
                add(
                    findings,
                    seen,
                    "warn",
                    path,
                    root,
                    1,
                    "script-cwd",
                    "脚本没有切到自身目录",
                    '使用 cd "$(dirname "$0")" 后再引用相对路径；若 CWD 是刻意约定，标注 # skill-audit: allow-cwd',
                )
        allow_tmp = "skill-audit: allow-tmp" in text or any(
            marker in text for marker in allow_tmp_markers
        )
        if "/tmp/" in text and not allow_tmp:
            line_no = next(
                (
                    lineno
                    for lineno, line in enumerate(text.splitlines(), 1)
                    if "/tmp/" in line
                ),
                1,
            )
            add(
                findings,
                seen,
                "warn",
                path,
                root,
                line_no,
                "script-tmp-path",
                "脚本硬编码了 /tmp",
                "改用 ${TMPDIR:-/tmp} 或 os.environ.get('TMPDIR', '/tmp') 作为回退",
            )


def check_execution_docs(
    root: Path, rules: dict, findings: list[dict], seen: set[tuple]
) -> None:
    """对执行层文档做一次轻量时效扫描；其余规则仍然跳过这些文件。"""
    refs = root / "references"
    if not refs.is_dir():
        return
    patterns = rules.get("stale_claim_patterns", [])
    for path in sorted(refs.rglob("*.md")):
        if not is_execution_layer(path):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "no-stale-scan" in text[:1200]:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for pattern in patterns:
                try:
                    matched = re.search(pattern, line)
                except re.error:
                    continue
                if matched:
                    add(
                        findings,
                        seen,
                        "warn",
                        path,
                        root,
                        lineno,
                        "stale-local-claim",
                        "执行层文档包含可能过期的本机断言",
                        "改成条件式（若 X 存在则用 X，否则…），或标注日期与适用范围",
                    )
                    break


def audit(root: Path, rules: dict) -> list[dict]:
    findings: list[dict] = []
    seen: set[tuple] = set()
    files = task_files(root)
    for path in files:
        scan_text(path, root, rules, findings, seen)
    check_frontmatter(root, rules, findings, seen)
    check_references(files, root, rules, findings, seen)
    check_scripts(root, rules, findings, seen)
    check_execution_docs(root, rules, findings, seen)
    order = {"error": 0, "warn": 1}
    findings.sort(key=lambda f: (order.get(f["severity"], 2), f["file"], f["line"], f["rule"]))
    return findings


def main() -> int:
    args = parse_args()
    root = resolve_target(args.target)
    rules_path = Path(args.rules).expanduser() if args.rules else DEFAULT_RULES_PATH
    rules = load_rules(rules_path, explicit=bool(args.rules))
    findings = audit(root, rules)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warns = sum(1 for f in findings if f["severity"] == "warn")

    if args.json:
        print(
            json.dumps(
                {
                    "target": str(root),
                    "scope": "当前规则集（不等于全对）",
                    "summary": {"error": errors, "warn": warns},
                    "findings": findings,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 1 if errors else 0

    print(f"目标：{root}")
    print("范围：当前规则集（不等于全对）")
    if not findings:
        print("机械检查：未发现问题")
        return 0
    for f in findings:
        print(f"{f['severity'].upper():5} {f['file']}:{f['line']}  {f['rule']}")
        print(f"      {f['message']}")
        if f["hint"]:
            print(f"      hint: {f['hint']}")
    print(f"汇总：error={errors} warn={warns}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
