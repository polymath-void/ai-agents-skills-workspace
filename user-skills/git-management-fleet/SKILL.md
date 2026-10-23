---
name: git-management-fleet
description: Standard Operating Procedure (SOP) for operating the Cloud Git Repository Fleet Management tool (wc-cloud-repo-watch) and Git Branch Synchronizer (wc-git-sync).
---

# Git Management Fleet Standard Operating Procedure

This skill provides comprehensive instructions on how to interact with, synchronize, and monitor local and cloud-native Git repositories across the Android Termux workspace.

---

## 1. Tool Suite Overview

The workspace provides two specialized, lightweight CLI utilities located in `~/bin/` (and `~/Workspace/AI-Agents-Workspace-Tools-Library/bin/`):

1. **`wc-cloud-repo-watch`**: Autonomously monitors remote GitHub repositories without cloning them locally via `git ls-remote`. Detects branch drift, cascades dependency updates, and triggers self-healing remediation.
2. **`wc-git-sync`**: Rapid local repository inspection and automated zero-conflict branch synchronization (e.g. fast-forwarding `master` to match `main`).

---

## 2. Key Locations & Configuration

- **CLI Binaries**:
  - `wc-cloud-repo-watch` (`~/bin/wc-cloud-repo-watch`)
  - `wc-git-sync` (`~/bin/wc-git-sync`)
- **Fleet Configuration File**: `~/repo_fleet.json` (Maps tracked repositories, remote URLs, and branches).
- **Library Helpers**: `~/Workspace/AI-Agents-Workspace-Tools-Library/lib/git_helper.py`

---

## 3. Cloud Fleet Management (`wc-cloud-repo-watch`)

### A. View Cloud Fleet Status Matrix
Query the remote commit SHAs and health of all fleet repositories without cloning:
```bash
wc-cloud-repo-watch --status
```
*(Add `--json` for programmatic JSON output parsing)*

### B. Run the Watcher Daemon
Continuously poll cloud remotes for divergence:
```bash
wc-cloud-repo-watch --watch --interval 60
```
*Note: Run as a background task if launching via an agent.*

### C. Trigger Autonomous Self-Healing
If a CI/CD build fails on GitHub Actions, the watcher fetches logs, analyzes tracebacks, and applies remediation patches:
```bash
wc-cloud-repo-watch --heal --repo "<repository-name>"
```

### D. Cascade Updates Across the Fleet
Propagate dependency changes from upstream repositories down through the fleet:
```bash
wc-cloud-repo-watch --cascade --auto-push
```

---

## 4. Local Git Synchronization (`wc-git-sync`)

### A. Quick Repository Status Inspection
Inspect working tree status, branch name, staged/modified files, and latest commit:
```bash
wc-git-sync status [repo_path]
```
*Example: `wc-git-sync status ~/Projects/CrescentDeck`*

### B. Fast-Forward Branch Sync
Fast-forwards a target branch to match a source branch cleanly without merge conflicts:
```bash
wc-git-sync sync [repo_path] [source_branch] [target_branch]
```
*Example: `wc-git-sync sync . main master`*

---

## 5. Android Termux Environment Safety

1. **Library Path Conflict Resolution**: If git operations or external tools trigger glibc/bionic link errors (`libc.so`), always ensure `LD_LIBRARY_PATH` is unset:
   ```bash
   unset LD_LIBRARY_PATH
   ```
2. **No Unbounded Scans**: Avoid running recursive git status or log commands across the umbrella root `~/Projects`. Always scope commands strictly to the specific sub-project repository.
3. **Authentication**: For authenticated operations on private fleet repositories, export `GITHUB_TOKEN`:
   ```bash
   export GITHUB_TOKEN="<your_pat_token>"
   ```
