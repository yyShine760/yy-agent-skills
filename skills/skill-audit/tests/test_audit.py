#!/usr/bin/env python3
"""skill-audit 的回归测试。仅用标准库。

运行：
  python3 -m unittest discover -s tests
"""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import audit  # noqa: E402

RULES = audit.load_rules(audit.DEFAULT_RULES_PATH)


def write_files(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def skill_md(body: str = "按步骤执行。\n", extra: str = "") -> str:
    return (
        "---\n"
        "name: demo\n"
        "description: 一个用于测试的 skill。\n"
        f"{extra}"
        "---\n\n"
        f"# Demo\n\n{body}"
    )


class AuditTest(unittest.TestCase):
    def run_audit(self, files: dict[str, str]) -> list[dict]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_files(root, files)
            return audit.audit(root, RULES)

    def rules(self, findings: list[dict], severity: str | None = None) -> list[str]:
        return [
            f["rule"]
            for f in findings
            if severity is None or f["severity"] == severity
        ]

    def test_clean_skill(self):
        findings = self.run_audit({"SKILL.md": skill_md()})
        self.assertEqual(findings, [])

    def test_backend_name(self):
        findings = self.run_audit({"SKILL.md": skill_md("Use agent-browser here.\n")})
        self.assertIn("backend-name", self.rules(findings, "error"))

    def test_port(self):
        findings = self.run_audit({"SKILL.md": skill_md("Open localhost:3456/health\n")})
        self.assertIn("port", self.rules(findings, "error"))

    def test_unix_absolute_path(self):
        findings = self.run_audit({"SKILL.md": skill_md("Path: /home/alice/skill\n")})
        self.assertIn("absolute-path", self.rules(findings, "error"))

    def test_windows_absolute_path(self):
        findings = self.run_audit({"SKILL.md": skill_md("Path: C:\\Users\\alice\\skill\n")})
        self.assertIn("absolute-path", self.rules(findings, "error"))

    def test_harness_field(self):
        findings = self.run_audit(
            {"SKILL.md": skill_md(extra="allowed-tools: Bash(*)\n")}
        )
        self.assertIn("harness-field", self.rules(findings, "error"))

    def test_harness_substitution(self):
        findings = self.run_audit(
            {"SKILL.md": skill_md("Run ${CLAUDE_SKILL_DIR}/scripts/x.py\n")}
        )
        self.assertIn("harness-substitution", self.rules(findings, "error"))

    def test_missing_file_warns(self):
        findings = self.run_audit(
            {"SKILL.md": skill_md("See `references/nope.md`.\n")}
        )
        self.assertIn("missing-file", self.rules(findings, "warn"))

    def test_execution_layer_is_skipped(self):
        findings = self.run_audit(
            {
                "SKILL.md": skill_md("See `references/verification.md`.\n"),
                "references/verification.md": (
                    "<!-- execution-layer -->\n"
                    "# 执行层\n\nagent-browser on localhost:3456\n"
                ),
            }
        )
        self.assertNotIn("backend-name", self.rules(findings))
        self.assertNotIn("port", self.rules(findings))

    def test_pushy_description(self):
        text = (
            "---\n"
            "name: demo\n"
            "description: 必须使用所有功能，一定要这样做。\n"
            "---\n\n# Demo\n"
        )
        findings = self.run_audit({"SKILL.md": text})
        self.assertIn("description-pushy", self.rules(findings, "warn"))

    def test_script_warnings(self):
        findings = self.run_audit(
            {
                "SKILL.md": skill_md("Run `scripts/x.sh`.\n"),
                "scripts/x.sh": "echo hi\n",
            }
        )
        rules = self.rules(findings, "warn")
        self.assertIn("script-shebang", rules)
        self.assertIn("script-cwd", rules)

    def test_script_cwd_can_be_declared(self):
        findings = self.run_audit(
            {
                "SKILL.md": skill_md("Run `scripts/x.sh`.\n"),
                "scripts/x.sh": (
                    "#!/bin/bash\n"
                    "# skill-audit: allow-cwd — 输出固定写到临时目录\n"
                    "echo hi\n"
                ),
            }
        )
        rules = self.rules(findings, "warn")
        self.assertNotIn("script-cwd", rules)
        self.assertNotIn("script-shebang", rules)

    def test_tmp_path(self):
        findings = self.run_audit(
            {"SKILL.md": skill_md("Write to /tmp/opencode/out.json.\n")}
        )
        self.assertIn("tmp-path", self.rules(findings, "warn"))

    def test_tmp_path_allows_tmpdir(self):
        findings = self.run_audit(
            {"SKILL.md": skill_md("Write to ${TMPDIR:-/tmp}/opencode/out.json.\n")}
        )
        self.assertNotIn("tmp-path", self.rules(findings))

    def test_script_tmp_path(self):
        findings = self.run_audit(
            {
                "SKILL.md": skill_md("Run `scripts/x.sh`.\n"),
                "scripts/x.sh": "#!/bin/bash\ncd /tmp/opencode || exit 1\n",
            }
        )
        self.assertIn("script-tmp-path", self.rules(findings, "warn"))

    def test_script_tmp_path_allows_tmpdir(self):
        findings = self.run_audit(
            {
                "SKILL.md": skill_md("Run `scripts/x.sh`.\n"),
                "scripts/x.sh": (
                    "#!/bin/bash\n"
                    'OUT="${TMPDIR:-/tmp}/opencode"\n'
                    'cd "$OUT" || exit 1\n'
                ),
            }
        )
        self.assertNotIn("script-tmp-path", self.rules(findings))

    def test_script_tmp_path_allows_marker(self):
        findings = self.run_audit(
            {
                "SKILL.md": skill_md("Run `scripts/x.sh`.\n"),
                "scripts/x.sh": (
                    "#!/bin/bash\n"
                    "# skill-audit: allow-tmp — 固定路径\n"
                    "cd /tmp/opencode || exit 1\n"
                ),
            }
        )
        self.assertNotIn("script-tmp-path", self.rules(findings))

    def test_stale_local_claim(self):
        findings = self.run_audit(
            {
                "SKILL.md": skill_md(),
                "references/evals.md": (
                    "<!-- execution-layer -->\n"
                    "# Evals\n\n本机没有该 CLI，实测 provider 404。\n"
                ),
            }
        )
        self.assertIn("stale-local-claim", self.rules(findings, "warn"))

    def test_broken_rules_file_exits(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write("{not json")
            path = Path(fh.name)
        try:
            with redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as ctx:
                    audit.load_rules(path, explicit=True)
            self.assertEqual(ctx.exception.code, 2)
        finally:
            path.unlink()

    def test_cli_exit_codes(self):
        script = SKILL_DIR / "scripts" / "audit.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_files(root, {"SKILL.md": skill_md()})
            clean = subprocess.run(
                [sys.executable, str(script), str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_files(root, {"SKILL.md": skill_md("Use agent-browser.\n")})
            dirty = subprocess.run(
                [sys.executable, str(script), str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(dirty.returncode, 1, dirty.stdout + dirty.stderr)

    def test_corpus_recall(self):
        manifest_path = SKILL_DIR / "tests" / "corpus" / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for case in manifest["cases"]:
            root = SKILL_DIR / "tests" / "corpus" / case["name"]
            findings = audit.audit(root, RULES)
            rules = self.rules(findings)
            for expected in case.get("expect", []):
                self.assertIn(
                    expected, rules, f"{case['name']}: 缺少期望规则 {expected}"
                )
            for absent in case.get("absent", []):
                self.assertNotIn(
                    absent, rules, f"{case['name']}: 不应出现规则 {absent}"
                )
            if case["name"] == "good-minimal":
                self.assertEqual(findings, [], f"good-minimal 误报: {findings}")

    def test_self_audit_is_clean(self):
        findings = audit.audit(SKILL_DIR, RULES)
        self.assertEqual(findings, [], f"self audit findings: {findings}")


if __name__ == "__main__":
    unittest.main()
