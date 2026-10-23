---
name: init
description: Initialize and verify Android Termux environment, NodeOS background daemon, hooks, QA analyzer, and workspace state. Triggered via /init.
---

# Workspace Initialization & System Verification Protocol (`/init`)

Execute this procedure whenever `/init` is invoked, or when resuming/starting work in any workspace.

## 1. Environment & Path Verification
- **Architecture**: Android Termux on Linux/Bionic (`aarch64`).
- **Path Standard**: Verify shells and binaries live in `$PREFIX/bin` (`/data/data/com.termux/files/usr/bin`).
- **Core Binaries**: Verify existence of `python3`, `node`, `sqlite3`, `fd`, `rg`, and `nodeos`.
- **Memory Guard**: Keep execution lean. Android's Low Memory Killer (LMK) terminates memory-heavy processes. Avoid unbounded directory scans.

## 2. NodeOS Daemon & Spatial Graph Check
NodeOS provides background state orchestration and AST graph intelligence.
1. Check daemon status:
   ```bash
   nodeos -c ping
   ```
2. If offline or not running, boot the daemon in the background:
   ```bash
   nohup nodeos -d > daemon.log 2>&1 &
   ```
3. Verify the state database `agy_nodeos.db`:
   ```bash
   sqlite3 agy_nodeos.db "SELECT count(*) FROM nodes;" 2>/dev/null || echo "Graph DB ready for indexing"
   ```

## 3. Lifecycle Hooks Verification
Ensure `.agents/hooks.json` is present and properly boots the daemon:
```bash
test -f .agents/hooks.json || cp ~/.gemini/config/skills/agy-nodeos-installer/hooks.json .agents/hooks.json
```

## 4. Universal Static QA Analyzer Smoke Check
Run the offline static QA analyzer across the target project directory:
```bash
python ~/.gemini/config/skills/qa-analyzer/scripts/analyzer.py .
```
Verify zero unmatched brackets or structural errors before proceeding.

## 5. Workspace Context Briefing
Check for active `workflow.json` intents:
- If `"status": "pending"`, parse task intent and execute via subagent or ReAct loop.
- Output a concise environment health report with clickable markdown links (`file://...`).
