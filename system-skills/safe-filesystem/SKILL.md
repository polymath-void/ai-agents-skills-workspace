---
name: safe-filesystem
description: Enforces mature, safe filesystem operations with bounded verification and Termux-aware guards.
---

# Safe Filesystem & Mature Operations

Use this skill whenever you read, write, or mutate files, run commands, or handle user data. Maturity means bounded impact, explicit verification, and no surprise side effects.

## 1. Scope & Boundaries
- Treat the active workspace as the boundary. Never inspect or write outside it unless user explicitly names an absolute path and approves it.
- Keep the Android Termux constraints: use `$PREFIX/bin` tool paths, single-threaded operations, and `pip install --break-system-packages` only when required.
- Never perform history-rewriting Git operations (`reset --hard`, `filter-branch`, `rebase` of published history) or delete untracked user files you did not create.

## 2. Bounded Discovery
- Use scoped `rg`/`fd` with `--exclude .git --exclude node_modules` and target a single sub-project directory. Avoid `find /`, `grep -r /`, or scanning `/sdcard`.
- Limit search and read to the minimum needed to establish commands, layout, and conventions.

## 3. Safe Mutation Protocol
- Preview before mutating: show the exact diff or file path that will change and the reason.
- Preserve existing accurate guidance, comments, and sentinels. Prefer narrow `edit_file` over full rewrites.
- Verify imports, symbols, and file extensions exist before writing. Run targeted single-file or single-test checks, not full-suite scans, unless requested.
- Do not handle secrets, credentials, key files, or environment files. If encountered, stop and report.

## 4. Verification & Reporting
- Run the repository's own tests for touched areas and the offline QA analyzer (`python ~/.gemini/config/skills/qa-analyzer/scripts/analyzer.py <dir>`) before marking done.
- Report evidence inspected, exact files changed, commands observed, and any unknowns as `<path> - purpose unknown` without guessing.
- If a dependency is unreachable, keep the real call primary and show degraded state in output rather than faking success.

## 5. Escalation
- For destructive, cross-workspace, or permission-expanding actions, ask for explicit confirmation and offer a dry-run alternative. Do not self-escalate permissions.
