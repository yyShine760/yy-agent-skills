---
name: agent-workflow-onboarding
description: Interactively survey an unfamiliar code project or multi-project workspace, produce a read-only diagnosis, and propose a lean, source-of-truth-oriented AI-agent collaboration setup (AGENTS.md, Docs/PROJECT.md, optional DECISIONS.md / TASKS.md, and thin platform adapters). Use when asked to onboard, initialize, document, prepare, or establish collaboration guidance for Codex, Claude Code, Cursor, Gemini CLI, OpenCode, or compatible coding agents.
---

# Interactive Project Onboarding (Lean Knowledge Architecture)

Establish a durable, source-of-truth-oriented AI-agent collaboration system for a code project or multi-software workspace. Work interactively: inspect first, diagnose second, ask the user to choose the scope/profile, and generate files only after explicit confirmation.

Do not run this Skill merely because a user asks to browse, explain, diagnose, or modify an existing project. Use it when they ask to set up, improve, or initialize project collaboration guidance and documentation.

This Skill establishes a lean foundation. If the project already has an intentional `AGENTS.md` and coherent knowledge setup, stop after Phase 0 (Maturity Routing) and recommend `agent-workflow-maintenance`.

---

## Core Architectural Principles

### 1. Source-of-Truth-Oriented (3+1 Core Files)
Avoid pre-fragmenting project documentation into dozens of topical files. Consolidate knowledge into a maximum of 3+1 core artifacts:

```text
Project/
├── AGENTS.md             # Rulebook: agent behavioral rules, constraints, verification mandate & Knowledge Map
├── Docs/
│   ├── PROJECT.md        # Single consolidated technical facts: Architecture, Build & Verification, Hardware, Protocols, OTA, etc.
│   └── DECISIONS.md      # (Optional) Architecture Decision Records & rationale for non-obvious choices
└── TASKS.md              # (Optional) Active task list, progress, and backlog (replaces separate status files)
```

### 2. Explicit Division: Behavioral Rules vs. Technical Facts
- **`AGENTS.md` (Behavioral Rules):** Governs agent conduct, safety prohibitions, boundaries, Git & commit policies, and the mandate to verify changes (e.g. *"Always run project verification after code changes; see Docs/PROJECT.md -> Build & Verification for exact commands"*), plus the project Knowledge Map.
- **`Docs/PROJECT.md` (Technical Facts):** The single source of truth for technical facts, including the exact build, run, test, and verification commands/toolchain steps (`## Build & Verification`), system architecture, hardware mappings, protocols, and debugging notes.
- *Rule:* Never duplicate concrete build/test commands in `AGENTS.md`. `AGENTS.md` mandates *that* verification must occur; `Docs/PROJECT.md` specifies *how* to execute it.

### 3. Promote-on-Pressure (Grow, Then Split)
- **Do NOT split documents prematurely (KISS / YAGNI).** Start with sections inside `Docs/PROJECT.md`.
- Propose splitting a section into a standalone document (e.g. `Docs/OTA.md` or `Docs/PROTOCOL.md`) only when one or more conditions become true:
  - The section becomes difficult to navigate within a single file;
  - It has independent ownership or distinct team maintainers;
  - It has a substantially different update cadence;
  - It requires independent access or security control;
  - Its size materially reduces usability (*line count, e.g. ~300+ lines, is a heuristic, not a rigid threshold*).

### 4. Zero Derived State Duplication
- **No `status.md`**. Task states, notes, and progress are tracked strictly in `TASKS.md`.
- *Rule:* A fact that can be derived from another managed artifact must not be stored separately.

### 5. Platform Adapters: Thin & Strictly On-Demand
- `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, etc. are **thin adapters**, not knowledge stores.
- Only generate an adapter when the selected platform actually requires one. Do not create adapter files for platforms that natively consume `AGENTS.md` (e.g. OpenCode, Codex).
- When generated, adapters must strictly point to `./AGENTS.md` and `Docs/PROJECT.md` without duplicating rules or facts.

### 6. Role Boundaries: Global Skills vs. Project Assets
- **Global Skills:** Cross-project methodology & execution workflows (e.g., `systematic-debugging`, `write-agent-prompts`). Do not generate redundant project-level skills by default.
- **Project Assets (`AGENTS.md` + `Docs/PROJECT.md`):** Concrete project-specific rules, facts, and verification commands.

### 7. Documentation Hosting & Ownership Boundaries
Support three documentation hosting modes (user selects via Phase 3 option 3):
- **A. External local Git repo + workspace absolute symlinks:** documents live in a separate local Git repo and are mounted into the code workspace.
- **B. Repo-managed (仓内直管):** documents live in the code repo and are committed with the code.
- **C. Hybrid:** public / version-bound documents stay repo-managed; private and AI-collaboration documents go to the external repo.

Classify every document into exactly one of four ownership categories and never blur the boundary:

| Category | Owning repo | Maintenance policy |
|---|---|---|
| **Repo-tracked (仓内受控文档)** | Code repo (`git ls-files` tracked, e.g. `README.md`, module READMEs, team `docs/`) | Also a source of truth; **never relocate, never overlay with a symlink**. Modify only when the user explicitly authorizes a code-repo change |
| **External Workflow-managed (外置托管文档)** | External docs repo (local Git tracked) | Created by onboarding; incrementally maintained by `agent-workflow-maintenance` after confirmation |
| **External User-owned (外置用户手写文档)** | External docs repo (local Git tracked) | Read-only reference by default; report drift with suggestions only — never rewrite without explicit named authorization |
| **Non-Git References (二进制参考资料)** | `Docs/References/` in the external docs repo (ignored by its root `.gitignore`, not committed) | Read-only reference material (PDF/docx/chip manuals/archives); record origin & version, never rewrite, never enter text Git history |

- **Single Source of Truth across repos:** Content already accurately covered by Repo-tracked documents must **not be copied** into external documents — link/index it and add only what the repo lacks or must not go to a remote (local debugging habits, cross-branch global view, troubleshooting logs, private decisions). When repo and external documents conflict, expose the conflict per the Knowledge Authority Order and mark it **需要用户确认**; never silently pick one side.
- **External repo layout (configurable default convention — never hardcode machine-specific absolute paths):** external docs root defaults to `<user-home>/Documents/Projects`. Structure: `<external_docs_root>/<project>/` for single-domain projects; `<external_docs_root>/<project>/<domain>/` when the same repository contains divergent architecture branches / product lines (e.g. `linux` vs `mcu`). Split by **stable documentation domain / product line**, never by temporary feature branches or worktree names; multiple worktrees sharing one architecture share the same `<domain>` directory. If subproject-level `AGENTS.md` files exist (e.g. `<subproject>/AGENTS.md`), mirror the same relative path hierarchy in the external repo so relative links work in both the workspace and the external repo.
- **Symlink rule:** workspace links are **absolute-path symlinks** into the external repo; never use fragile cross-worktree relative links (e.g. `../sibling_worktree/...`).
- **Mount collision avoidance:** if the code repo does **not** track `Docs`/`AGENTS.md`, mount directly as `Docs`, `AGENTS.md` (plus `TASKS.md`, platform adapters, subdirectory `AGENTS.md` as needed). If the code repo **already tracks** a same-name `Docs/` (or case-conflicting `docs/`) or `AGENTS.md`, keep the repo-tracked files untouched and mount external documents under fallback names: `.local-docs` (→ external `Docs/`) and `AGENTS.local.md` (→ external `AGENTS.md`, with an explicit proposal note that some agent platforms only auto-load `AGENTS.md` and will not auto-discover `AGENTS.local.md`).
- **Ignore mechanism priority:** reuse an existing `.gitignore` entry if present; otherwise, when the committed `.gitignore` must not change (e.g. multi-maintainer repos), write local rules to the code repo's **`.git/info/exclude`** (effective for all worktrees of the repo, no `git diff` pollution).
- **Large binary reference material** belongs in `Docs/References/` and stays out of the external repo's Git history: its root `.gitignore` ignores `**/References/` plus binary formats such as `*.pdf`, `*.docx`, `*.doc`, `*.pptx`, `*.xlsx`, `*.zip`, `*.7z`, `*.tar.*`, `*.bin`, `*.hex`, `*.elf`.

---

## Non-negotiable Safety Rules

- During and after the initial scan, do not create, overwrite, move, delete, or modify project files unless the user has explicitly confirmed the Phase 4 proposal.
- Do not invent project facts. Mark unknown or ambiguous facts as **TODO** or **需要用户确认**.
- Do not fill `AGENTS.md` with generic boilerplate. Record only rules that are specific, actionable, and supported by code evidence or explicit user direction.
- Do not restructure directories without approval. If the user permits directory organization, identify the exact moves and request separate confirmation before performing them.
- Do not overwrite or update existing `AGENTS.md`, `CLAUDE.md`, `README.md`, docs, rules, or skills unless the user explicitly authorizes that operation.
- Treat every repository in a workspace independently. Preserve existing uncommitted user changes and report them without altering them.
- Do not read, print, copy, summarize, or place credentials, private keys, tokens, passwords, certificates, or production-secret values in generated artifacts. Report only their path, file type, and risk classification, then mark them as skipped.

---

## Evidence and Scope Rules

- Tie every diagnostic fact and generated rule to concrete evidence: a file path and line/section, a version-control result, a build/test artifact, a user statement, or an authoritative external source.
- Label conclusions as **fact**, **inference**, or **需要用户确认**. When sources conflict, identify both sources and do not select one as authoritative without evidence or user direction.
- For a multi-repository workspace, produce a scope map that names each subproject, its owning instructions, its build boundary, and its relationship to shared interfaces.
- Root `AGENTS.md` covers confirmed workspace-wide conventions; keep subproject-specific rules, build steps, and safety constraints within that subproject's scope.
- Treat cross-repository protocols, shared libraries, generated interfaces, release artifacts, and hardware/firmware boundaries as explicitly shared.

---

## Knowledge Authority Order

When information conflicts, apply this precedence order unless the user specifies otherwise:

1. Explicit user instruction.
2. Current source code and active build/runtime configuration.
3. Maintained project documentation (`Docs/PROJECT.md`, `Docs/DECISIONS.md`).
4. Design specifications and vendor material confirmed as applicable.
5. Code comments.
6. Historical documents, release notes, and commit history.
7. File names, directory names, and unstated assumptions.

Never resolve a material conflict silently. Include an authority-conflict entry with the sources, their evidence, affected scope, and the question requiring user confirmation.

---

## Scan Budget

Start with a shallow scan: inspect the workspace root and descend no more than three levels inside a detected project boundary. Deepen the scan only when diagnosis requires a specific source, build, test, or interface path.

By default, skip hidden build/cache directories, generated output, dependency trees, large archives, and binary files (`node_modules`, `build`, `out`, `dist`, `target`, `.vscode`, `.idea`, `vendor`, `.bin`, `.hex`, `.elf`, `.map`, `.zip`, `.pdf`).

Do not automatically skip `README` files, existing docs, build scripts, manifests, configuration files, tests, or CI definitions.

---

## Workflow Phases

### Phase 0 — Maturity Routing
Classify the existing collaboration setup:
1. **Bootstrap candidate:** No meaningful `AGENTS.md`, `CLAUDE.md`, or docs structure; build/test guidance is absent or weak.
2. **Reconcile candidate:** Guidance exists, but is fragmented, duplicated across multiple docs/adapters, stale, or conflicting.
3. **Maintenance candidate:** An intentional `AGENTS.md` (or `AGENTS.local.md`) and a coherent `Docs/PROJECT.md` (or `.local-docs/`, or a mature split `Docs/*.md` set indexed by a Knowledge Map) already exist and need incremental care.

*For a Maintenance candidate, report the classification and recommend `agent-workflow-maintenance`.*

### Phase 1 — Survey (Read-Only)
Inspect the workspace without modifying it:
- Directory structure, package manifests, toolchains, build scripts, and test commands.
- Main entry points, source trees, CI/CD workflows, and hardware/runtime configurations.
- Existing instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, etc.).
- Version-control status (uncommitted changes, branches).
- **Documentation inventory via `git ls-files`:** explicitly distinguish repo-tracked documents, untracked local documents, and existing symlinks (resolve their targets with `realpath`). Also report the same repo's `git worktree list` distribution.
- **Ignore coverage:** check whether the code repo's `.gitignore` and `.git/info/exclude` cover `Docs`, `AGENTS.md`, and related documentation paths.
- **Existing external docs repo:** if an external documentation directory for this project already exists (e.g. under the default root `<user-home>/Documents/Projects/<project>`), report its presence, structure, and `git status`.

### Phase 2 — Diagnosis (Read-Only)
Present a concise diagnosis in the conversation:
1. Project/workspace type and primary purpose.
2. Technology stack, toolchains, build/test entry points.
3. Subprojects / module boundaries and responsibilities.
4. Existing collaboration guidance state.
5. Missing or weak documentation areas.
6. Potential risks (uncommitted changes, secrets, fragile interfaces, conflicting rules).
7. **Repo-tracked document inventory**, with **mount-collision risks** flagged early (e.g. the repo already tracks `docs/` or `AGENTS.md`, including case-conflicting variants) and **multi-worktree documentation-domain suggestions** (which worktrees should share one `<project>/<domain>` external directory, per the hosting-boundary principles).

Use **需要用户确认** for anything not established by evidence.

### Phase 3 — Ask the User (Mandatory Pause)
Stop and present the structured configuration options.

```text
1. 初始化范围：
   A. 根目录工作区 (Recommended)
   B. 当前子项目
   C. 根目录加指定子项目
   D. 自定义

2. 文档方案（Lean 架构）：
   A. Lean 方案（推荐：AGENTS.md + Docs/PROJECT.md）
   B. Tracked 方案（Lean + TASKS.md 任务追踪）
   C. Evolving 方案（Lean + TASKS.md + Docs/DECISIONS.md 架构决策）
   D. 自定义

3. 文档托管模式：
   A. 外置本地 Git 总仓 + 工作区绝对路径软链（默认根目录 <user-home>/Documents/Projects/<project>[/<domain>]）
   B. 仓内直管（文档直接留在代码仓，随代码提交到远程）(Recommended)
   C. 混合模式（公开/版本强绑定文档留代码仓，私有与 AI 协作文档走外置总仓）
   D. 自定义（指定外置根目录、文档域或避让名称）

4. 平台适配器（仅为不支持原生读取 AGENTS.md 的平台生成极简 Adapter）：
   A. 按需生成（默认：原生支持 AGENTS.md 的平台不生成额外文件，其余生成极简 Adapter） (Recommended)
   B. 仅 AGENTS.md（平台中立标准，不生成任何 Adapter 文件）
   C. 指定平台 Adapter（如 Claude Code / Cursor）
   D. 自定义

5. 文档语言：
   A. 中文 (Recommended)
   B. 英文
   C. 中英双语
   D. 自定义

6. 文件操作策略：
   A. 仅新增文件 (Recommended)
   B. 允许更新已确认的现有文档
   C. 允许整理/合并旧文档（每次变动需单独确认）
   D. 自定义

7. Onboarding 模式：
   A. Bootstrap（从零建立 Lean 架构）
   B. Reconcile（收敛/合并已有碎片文档至 PROJECT.md）
   C. 自定义
```

Ask the user to reply compactly (e.g., `1A, 2A, 3B, 4A, 5A, 6A, 7A`).

Follow-up questions when hosting mode A or C is selected:
- If multiple worktrees or divergent architecture branches/product lines were detected, confirm the `<project>/<domain>` name this initialization belongs to (remember: split by stable domain, not by feature branch or worktree name).
- If workspace symlinks (`Docs`, `AGENTS.md`, `.local-docs`, `AGENTS.local.md`, etc.) are not already covered by the code repo's `.gitignore`, confirm whether ignore rules go into the code repo's `.git/info/exclude` (default recommendation — no remote pollution) or the project `.gitignore`.

### Phase 4 — Proposal (Mandatory Second Pause)
Prepare a concrete file plan based on user choices. State:
- Files to create with one-line purpose each.
- Planned sections inside `Docs/PROJECT.md` based on tech stack (Architecture, Build & Verification, Hardware, Protocol, OTA, etc.).
- Dynamic Knowledge Map table to be placed in `AGENTS.md` (containing only rows for artifacts actually present).
- Standard Baseline Rules to be embedded into `AGENTS.md` (adaptive Git branching matched to the repo's actual branch model, operation approvals, Conventional Commits).
- Files to update or merge (if Reconcile mode).
- Files explicitly out of scope / untouched.
- Assumptions, evidence, and unresolved TODO markers.

When hosting mode A (external) or C (hybrid) is selected, the proposal must additionally list:
- The external source-of-truth path (`<external_docs_root>/<project>[/<domain>]`) and the check/init status of the external repo's Git and its root `.gitignore` (excluding `**/References/` and the binary formats listed in the hosting-boundary principles).
- The workspace absolute-path **symlink mapping table**, including collision fallback names `.local-docs` / `AGENTS.local.md` when applicable, plus the platform note that some agent platforms only auto-load `AGENTS.md` and will not auto-discover `AGENTS.local.md`.
- The ignore-rule target: reuse the existing `.gitignore` entry, or write to the code repo's `.git/info/exclude` (default when the committed `.gitignore` must not change).
- The explicit list of all **Repo-tracked documents left untouched** in the code repo (never relocated, never overlaid).
- The explicit list of large binary files to be placed under `Docs/References/` (if any), to be excluded from the external repo's Git history.

Wait for explicit user confirmation before writing any file.

### Phase 5 — Generate (Only After Confirmation)
Create only the approved files:
- **`AGENTS.md`**: Contains agent rules, standard baseline rules (Git branching & Conventional Commits), verification mandate (pointing to `Docs/PROJECT.md`), and the dynamic Knowledge Map.
- **`Docs/PROJECT.md`**: Single consolidated technical source of truth. Include stack-specific sections:
  - Architecture & Component Map
  - Build, Run & Verification Guide (exact commands, environments, and test steps)
  - Hardware & Peripheral Boundaries (if embedded/hardware)
  - Memory Map & Partition Layout (if firmware/embedded)
  - Communication Protocols & APIs (if network/inter-process)
  - OTA / Update Flow (if applicable)
  - Debugging & Known Workarounds
  - Testing & Quality Plan
- **`Docs/DECISIONS.md`** (if Evolving profile selected): Architectural Decision Records.
- **`TASKS.md`** (if Tracked/Evolving profile selected): Structured task tracker.
- **Platform Adapters** (only if requested and platform cannot read `AGENTS.md` natively): Short references pointing to `AGENTS.md` and `Docs/PROJECT.md`.

For external/hybrid hosting modes, additionally:
- Write the generated files to the external repo paths (`<external_docs_root>/<project>[/<domain>]`) and create **absolute-path symlinks** in the code workspace, then write the agreed ignore entries (existing `.gitignore` or `.git/info/exclude`).
- Verify: symlinks resolve to their targets, relative links inside documents work in the workspace, and the code repo's `git status` introduces no unignored noise.
- **Do not run `git commit` in the external repo** — the Git-operation authorization principle applies to the external docs repo as well.
- When writing `AGENTS.md` and its Knowledge Map: if the `.local-docs` fallback name is used, every Knowledge Map path must reference it accordingly; key Repo-tracked documents may be indexed in the Knowledge Map labeled as `Repo-tracked`.

### Phase 6 — Review & Handoff
Report:
1. Created/updated files and their roles.
2. Content marked as **TODO** or requiring user confirmation.
3. Recommended next actions (e.g., using `write-agent-prompts` for task delegation or `agent-workflow-maintenance` for ongoing updates).

For external/hybrid hosting modes, additionally:
- Provide follow-up commit suggestions **separately for the code repo and for the external docs repo** (the user commits in each repo themselves).

---

## Standard Baseline Rules in Generated `AGENTS.md`

Every generated `AGENTS.md` must automatically incorporate these baseline engineering collaboration rules (phrased idiomatically in the target project language):

### 1. 分支与 Git 操作 (Branching & Git Operations)
- **自适应分支策略：** 遵循仓库现有分支模型（单主干项目默认以 `main`/`master` 为基线；仅当仓库实际采用 `develop` 工作流时才从 `develop` 切出）。
  - **以下场景必须切短期独立分支（做完即合即删），严禁直接修改受保护主干：** 多人协作或受保护主干、多 Agent / worktree 并行任务、大型重构或高风险/实验性改动。
  - **以下场景允许直接在当前分支修改：** 单人维护的未受保护仓库中，微小、线性、低风险改动（如 typo、文档/配置微调、单文件小修），通过 `git diff` 审查兜底。
  - 若分支归属或保护策略不明确，先向用户询问确认。
- **Git 操作授权审批：** 不自动执行 `git commit`、`git merge`、`git rebase`、`git push`、`git tag` 等变更版本历史或远端状态的操作。这些 Git 操作必须事先获得用户明确批准。

### 2. 提交规范与版本 (Commits & Versioning)
- **Conventional Commits 规范：** 提交信息必须遵循 `<type>(<scope>): <description>` 格式。
- **常用类型（type）：** 包括 `feat`（新功能）、`fix`（Bug修复）、`chore`（构建依赖/杂项）、`build`（构建系统）、`refactor`（代码重构）、`test`（测试用例）、`docs`（文档）、`style`（代码格式）等常规类型。
- **范围（scope）：** 使用受影响的模块/子系统名称命名。

### 3. 代码变更验证机制 (Verification Mandate)
- 代码修改完成后，必须执行项目规定的构建与测试验证流程。
- 具体构建与验证命令见 `Docs/PROJECT.md` -> `Build, Run & Verification` 章节。

---

## Dynamic `AGENTS.md` Knowledge Map Rules

Every generated `AGENTS.md` must include a Project Knowledge Map table. **Include only rows whose source-of-truth artifacts actually exist or are included in the approved generation plan.** Never generate ghost entries or dead links.

### Base Knowledge Map (Lean Profile: `AGENTS.md` + `Docs/PROJECT.md`)

```markdown
## Project Knowledge Map

| Knowledge Domain | Source of Truth | Scope & Notes |
|---|---|---|
| Agent Rules & Safety | `AGENTS.md` | Behavioral rules, safety boundaries, Git policies, verification mandate |
| System Architecture & Components | `Docs/PROJECT.md` | Section: Architecture & Component Map |
| Build, Run & Verification Facts | `Docs/PROJECT.md` | Section: Build, Run & Verification |
| Hardware & Memory Map | `Docs/PROJECT.md` | Section: Hardware & Memory Map (if applicable) |
| Protocols & APIs | `Docs/PROJECT.md` | Section: Communication Protocols (if applicable) |
| Debugging & Workarounds | `Docs/PROJECT.md` | Section: Debugging & Known Workarounds |
```

### Conditional Additions (Only if Artifacts Exist):
- If `TASKS.md` exists or is approved:
  `| Active Tasks & Progress | TASKS.md | Current task backlog and execution progress |`
- If `Docs/DECISIONS.md` exists or is approved:
  `| Architectural Decisions | Docs/DECISIONS.md | Non-obvious trade-offs and rationale |`
- If a section was promoted to a standalone doc under pressure (e.g. `Docs/OTA.md`):
  `| OTA & Firmware Update | Docs/OTA.md | Promoted dedicated specification |`
