<!-- execution-layer -->
<!-- no-stale-scan -->
# 审计规则目录

> 本文件是执行层配置，不参与自身的任务层扫描。`scripts/audit.py` 会读取下面的 JSON 块作为规则源。

## 规则说明

| 规则 | 默认级别 | 含义 |
|---|---|---|
| `backend-name` | error | 任务层出现具体浏览器/自动化后端名 |
| `cdp` | error | 任务层出现调试协议或扩展调试细节 |
| `port` | error | 任务层出现端口 |
| `absolute-path` | error | 任务层出现绝对路径或用户目录 |
| `tmp-path` | warn | 任务层出现硬编码临时目录 |
| `harness-field` | error | 使用当前 harness 不支持的 frontmatter 字段 |
| `harness-substitution` | error | 使用 harness 专属替换语法 |
| `claude-cli` | warn | 依赖特定 CLI 或配置目录 |
| `missing-file` | warn | 引用的文件不在本 skill 内（可能是其他 skill 的文件） |
| `script-cwd` | warn | 脚本未切到自身目录，换工作目录会失效；可用 `# skill-audit: allow-cwd` 声明刻意约定 |
| `script-tmp-path` | warn | 脚本硬编码 `/tmp`，没有 TMPDIR/TEMP 回退 |
| `stale-local-claim` | warn | 执行层文档包含“本机 / 实测 / 某版本不可用”等易过期断言 |
| `script-shebang` | warn | shell 脚本缺少 shebang |
| `description-length` / `description-pushy` | warn | description 过长或强制措辞过多 |
| `skill-md-length` | warn | SKILL.md 超过建议行数 |

`harness-field` 以及 frontmatter 的 name/description 检查由脚本结构化完成，不在下面的 `patterns` 列表中；其余规则由正则驱动。

执行层文档默认跳过这些规则，但会做一次 `stale-local-claim` 轻量扫描；不想被扫的执行层文件可在开头标 `<!-- no-stale-scan -->`。

脚本的 CWD 是刻意约定时（例如固定写到临时目录），不要强行 `cd` 到脚本目录；在脚本里加 `# skill-audit: allow-cwd` 并写明原因，审计会跳过 `script-cwd` 警告。

## 机器可读配置

```json
{
  "patterns": [
    {
      "id": "backend-name",
      "severity": "error",
      "regex": "(?i)\\b(web-access|web_access|webaccess|agent-browser|agent_browser|playwright|chrome-devtools|opencode browse|browse relay|browse extension|browse mcp)\\b",
      "message": "任务层出现具体后端名",
      "hint": "改成能力描述（如 BROWSER / NETWORK / HANDOFF），后端名移到执行层文档或适配器"
    },
    {
      "id": "cdp",
      "severity": "error",
      "regex": "\\bCDP\\b|chrome\\.debugger|remote-debugging-port",
      "message": "任务层出现调试协议细节",
      "hint": "改成能力描述；协议细节属于执行层"
    },
    {
      "id": "port",
      "severity": "error",
      "regex": "(?i)(?:localhost|127\\.0\\.0\\.1):\\d{2,5}|:\\d{4,5}\\b",
      "message": "任务层出现端口",
      "hint": "端口属于环境配置，移到执行层或解析器"
    },
    {
      "id": "absolute-path",
      "severity": "error",
      "regex": "(?:/home/|/Users/|[A-Za-z]:\\\\|~/|\\$HOME/)",
      "message": "任务层出现绝对路径或用户目录",
      "hint": "改成就近相对路径，或由执行层解析"
    },
    {
      "id": "tmp-path",
      "severity": "warn",
      "regex": "(?i)(?:/tmp/|%TEMP%|%TMP%)",
      "message": "任务层出现硬编码临时目录",
      "hint": "改用 ${TMPDIR:-/tmp} 或运行时解析；不要在任务层写死临时目录"
    },
    {
      "id": "harness-substitution",
      "severity": "error",
      "regex": "\\$\\{CLAUDE_SKILL_DIR\\}|\\$ARGUMENTS|!`[^`]+`",
      "message": "使用 harness 专属替换语法",
      "hint": "改成相对路径或纯文本步骤"
    },
    {
      "id": "claude-cli",
      "severity": "warn",
      "regex": "claude\\s+-p|~/\\.claude|\\.claude/",
      "message": "依赖特定 CLI 或配置目录",
      "hint": "在执行层提供等价命令，或明确这是可选路径"
    }
  ],
  "unsupported_frontmatter": ["allowed-tools", "context", "agent", "model", "hooks", "argument-hint"],
  "description_warn_length": 1200,
  "skill_md_warn_lines": 500,
  "missing_file_severity": "warn",
  "pushy_words": ["必须", "所有", "一定", "绝对", "务必"],
  "stale_claim_patterns": [
    "本机没有",
    "本机不可用",
    "本机实测",
    "当前机器",
    "provider 404",
    "实测[^\\n]{0,30}(?:404|不可用)"
  ],
  "script_tmp_allow": ["TMPDIR", "tempfile", "%TEMP%", "$TEMP"]
}
```
