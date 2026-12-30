---
name: agent-workflow-maintenance
description: Conservatively maintain an established lean AI-agent collaboration system (AGENTS.md, Docs/PROJECT.md, DECISIONS.md, TASKS.md) through trigger-driven, source-of-truth-oriented minimal updates. Use when code architecture, build commands, hardware constraints, protocols, or active tasks change and require targeted documentation alignment.
---

# Agent Workflow Maintenance (Trigger-Driven)

Maintain an established, lean AI-agent collaboration system. Work strictly from a **concrete change trigger** and target the **single source of truth** identified in `AGENTS.md`. Propose the smallest auditable change set without performing broad workspace scans.

---

## Core Maintenance Principles

### 1. Trigger-Driven Direct Lookup
Never perform a broad multi-file survey. Execute a fast, single-lookup resolution flow:
```text
Change Trigger (e.g. "OTA flash partition changed" or "Build command updated")
       ↓
Read `AGENTS.md` (Project Knowledge Map)
       ↓
Identify Single Source of Truth (e.g. `Docs/PROJECT.md` -> Section: Build & Verification)
       ↓
Inspect Code / Toolchain Evidence
       ↓
Targeted Minimal Edit on that Single Section
```

### 2. Single Source of Truth & Division of Responsibilities
- **`AGENTS.md`:** Agent behavioral rules, safety boundaries, permissions, Git branching & Conventional Commits policies, and verification mandate.
- **`Docs/PROJECT.md`:** All technical facts: architecture, component mapping, exact build/run/test/verification commands, hardware maps, protocols, OTA, and debugging notes.
- **`Docs/DECISIONS.md`** *(if present)*: Architectural Decision Records & rationale.
- **`TASKS.md`** *(if present)*: Active task backlog and execution progress.
- Platform adapters (`CLAUDE.md`, etc.) are thin pointers; never store duplicated technical facts or rules inside them.

### 3. Promote-on-Pressure (Grow, Then Split)
- By default, maintain information within its existing section in `Docs/PROJECT.md`.
- Propose promoting a section into a standalone document (e.g. `Docs/OTA.md`) only when one or more heuristic criteria are met:
  - The section becomes difficult to navigate;
  - It has independent ownership or distinct team maintainers;
  - It has a substantially different update cadence;
  - It requires independent access or security control;
  - Its size materially reduces usability (*line count, e.g. ~300+ lines, is a heuristic, not a rigid threshold*).
- When a document is promoted, update the corresponding row in the `AGENTS.md` Project Knowledge Map.

### 4. Zero Derived State
- Maintain active tasks and progress exclusively in `TASKS.md`. Never create, update, or sync separate status files.

### 5. Compatibility with Existing Split Document Structures
The Lean default is `AGENTS.md` + `Docs/PROJECT.md`, but when the project already maintains mature multi-file `Docs/*.md` structures (e.g. `architecture.md`, `build-guide.md`, `protocol.md`, or documents previously split via Promote-on-Pressure), locate the true source strictly through the document entry points / Knowledge Map in `AGENTS.md` and perform local updates there. **Never force-merge them into a single file.**

### 6. Owning Repo × Ownership Gate
Before every maintenance action, identify the target file's **owning repo** (code-repo tracked / external docs repo / non-Git `Docs/References/`) and its **ownership type** (Workflow-managed / User-owned / Repo-tracked / Non-Git Reference), then respect the boundary:

| Category | Owning repo | Maintenance policy |
|---|---|---|
| **Repo-tracked (仓内受控文档)** | Code repo (`git ls-files` tracked, e.g. `README.md`, module READMEs, team `docs/`) | Also a source of truth; **never relocate, never overlay with a symlink**. Changes are code-repo changes and follow the code repo's commit flow, only with explicit user authorization |
| **External Workflow-managed (外置托管文档)** | External docs repo (local Git tracked) | Incrementally maintain after user confirmation |
| **External User-owned (外置用户手写文档)** | External docs repo (local Git tracked) | Read-only reference by default; report drift with suggestions only — rewrite only after the user explicitly names the file for modification |
| **Non-Git References (二进制参考资料)** | `Docs/References/` in the external docs repo (ignored by its root `.gitignore`) | Read-only; record origin & version, never rewrite, never commit |

Never mix code-repo document changes with external-doc changes; never modify user-owned notes or binary reference material without being explicitly named.

The external docs repo uses the shared convention: root defaults to `<user-home>/Documents/Projects` (configurable via `<external_docs_root>`; never hardcode machine-specific absolute paths), with per-project paths `<external_docs_root>/<project>[/<domain>]`, where `<domain>` is a stable documentation domain / product line shared by all worktrees of the same architecture.

---

## Non-negotiable Safety Rules

- Do not reinitialize a project or regenerate its collaboration system.
- Do not rewrite entire documents when a sectional update suffices.
- Do not modify third-party, vendor, generated, build-output, or packaged files.
- Do not invent architecture, protocol, build, hardware, memory-layout, or operational facts. Mark uncertainty as **TODO** or **需要用户确认**.
- Do not expand the user's requested scope. If no concrete maintenance trigger exists, provide findings and recommendations only.
- Do not read, print, copy, or place credentials, keys, tokens, passwords, certificates, or secrets in maintenance artifacts.

---

## Maintenance Workflow Phases

### Phase 1 — Locate via Knowledge Map (Read-Only)
1. **Detect entry points & resolve ownership first:** determine which entry files actually exist — `AGENTS.md` and/or the fallback `AGENTS.local.md`, `Docs` and/or the fallback `.local-docs` (a repo-tracked `AGENTS.md` and an external `AGENTS.local.md` may coexist). Check whether each is a symlink and resolve its real target with `realpath` to determine the actual owning repo (external docs repo vs. code repo).
2. Read the detected entry file(s) and inspect the **Project Knowledge Map**.
3. Identify the authoritative document and section responsible for the triggered change (follow the Knowledge Map paths, including `.local-docs/` and mature split `Docs/*.md` files; do not assume a single `Docs/PROJECT.md`):
   - **Agent rules / permissions / Git policies / verification mandate:** `AGENTS.md` (or `AGENTS.local.md`)
   - **Build, run, test & verification commands / toolchain facts:** `Docs/PROJECT.md` (Section: Build, Run & Verification) or the split document the Knowledge Map names
   - **System architecture / components / hardware / protocols / OTA / debugging:** `Docs/PROJECT.md` (Relevant section) or the split document the Knowledge Map names
   - **Architectural decisions / trade-offs:** `Docs/DECISIONS.md` (if present)
   - **Active tasks / progress:** `TASKS.md` (if present)
4. **Dual-Git-repo status check:** run read-only `git status` separately in the code repo and in the external docs repo. Report pre-existing uncommitted changes and never mix into or overwrite them.
5. **Shared-worktree impact check:** if the document lives in an external shared documentation domain (`<external_docs_root>/<project>/<domain>`), use `git worktree list` (plus the symlink setup of neighboring worktrees) to identify and flag every worktree sharing the same `<project>/<domain>` directory, so a one-sided edit does not silently affect sibling worktrees.

### Phase 2 — Inspect Evidence (Read-Only)
Inspect only the relevant source code, configuration, header, manifest, or build/linker script needed to verify the trigger. Do not perform a workspace-wide scan.

### Phase 3 — Diff-Oriented Diagnosis
Formulate the minimal change set. Distinguish:
- **Fact:** File-backed evidence from inspected code/config.
- **Inference:** Reasonable interpretation requiring confirmation.
- **Question:** Specific point requiring user input (**需要用户确认**).

**Cross-repo conflicts:** if a Repo-tracked document (e.g. `README.md`) and an external document disagree on the same fact, never silently overwrite or pick one side. Apply the evidence priority (user instruction > source code & effective build config > maintained documentation > historical material), expose both sources, and mark it **需要用户确认**.

If the drift is found in a **Repo-tracked document** (e.g. `README.md`) or an **External User-owned document**:
- Repo-tracked document: mark it separately as “代码仓受控变更，需按代码仓提交流程处理” — it is a code-repo change, not an external-doc change.
- External User-owned document: provide the drift explanation and a modification suggestion only; rewrite it only after the user explicitly names and approves the change.

### Phase 4 — Minimal Proposal (Mandatory Pause)
Present the exact targeted change plan:
- Target document and section to update.
- Proposed diff summary (before vs. after).
- Code evidence supporting the change.
- Any promote-on-pressure split proposal (if a section has grown too large, including proposed Knowledge Map row update).
- For **each file to be changed**, label its: **owning repo** (code repo / external docs repo), **ownership type** (Repo-tracked / External Workflow-managed / External User-owned / Non-Git Reference), and the **list of sibling worktrees affected** (when the file lives in a shared `<project>/<domain>` external documentation domain).

*Wait for user confirmation before making any file modifications.*

### Phase 5 — Apply Approved Changes
Apply only the approved minimal changes to the single source of truth. Validate markdown formatting, headings, and referenced paths. Additionally:
- Verify that workspace symlinks (`AGENTS.local.md`, `.local-docs`, or their un-fallback counterparts) remain unbroken after the edit (`realpath` resolves to the expected external target).
- Verify the code repo was not accidentally polluted (no unintended files appearing in `git status`; external-doc symlinks stay ignored via the existing `.gitignore` or the repo's `.git/info/exclude`, never committed to the code repo).

### Phase 6 — Maintenance Report
Provide a concise summary:
1. Updated document and section.
2. Verified facts vs. outstanding TODOs.
3. Handoff or next suggested development action.
4. **Per-repo next steps (never auto-run `git commit` in either repo):**
   - External docs repo: list the changed file paths for the user to review and commit in the external repo.
   - Code repo (if any Repo-tracked documents were changed): list the pending code-repo commit items separately, following the code repo's commit flow.
