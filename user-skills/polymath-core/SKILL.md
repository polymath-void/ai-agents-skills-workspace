---
name: polymath-core
description: >-
  Deep developer workkit, telemetry engine, and hardware HUD for Polymath & NodeOS environments.
  Use to inspect hardware metrics (Dimensity 7200 Pro, Mali-G610, battery, memory), manage
  intake/habit counters, monitor NodeOS AST topology (agy_nodeos.db), and capture agent session telemetry.
---

# 🌐 Polymath Core v2.0 - Developer Workkit & Telemetry Engine

The **Polymath Core Engine** provides a resilient, event-driven developer framework tailored for Android Termux on the **Nothing Phone (2a)** (MediaTek Dimensity 7200 Pro MT6886, Mali-G610 MC4). It links shell-level telemetry directly to the **NodeOS dynamic linker**, **AST spatial database** (`agy_nodeos.db`), and the **Antigravity agent mesh**.

---

## 🛠️ CLI Reference (`polymath` / `pm`)

The CLI is globally available as both `polymath` and `pm`:

| Command | Action | Output / Behavior |
| :--- | :--- | :--- |
| `pm hud` / `polymath hud` | Render Full Terminal HUD | Visual multi-panel ASCII dashboard with hardware, battery, swarm, and habit stats. |
| `pm status` / `polymath status` | Quick Telemetry Snapshot | Concise 2-line summary of CPU, RAM, battery temp, NodeOS status, and session hours. |
| `pm swarm` / `polymath swarm` | Swarm & Workspace Inspector | Shows NodeOS daemon status, total AST nodes in `agy_nodeos.db`, pending intents in `workflow.json`, and git status. |
| `pm log <amount> [note]` | Log Habit / Intake Metric | Appends integer to persistent SQLite database with instant confirmation (no subshell re-exec). |
| `pm track <on\|off\|reset>` | Manage Habit Tracker | Toggles tracking state between Baseline mode (disabled) and Active mode (enabled). |
| `pm track intercept <on\|off>` | Bare-Integer Interception | Configures whether bare integer inputs in the interactive terminal log intake directly. |
| `pm event <type> [payload]` | Telemetry Event Logger | Records an agent execution or system event into `telemetry_events` in `polymath_core.db`. |
| `pm sync` | Flush RAM Buffers | Flushes volatile session heartbeats from `$TMPDIR` into durable SQLite storage. |

---

## 💾 Storage Architecture (`polymath-db`)

Database Location: `~/.polymath/data/polymath_core.db`
- **Write-Ahead Logging (WAL)**: `PRAGMA journal_mode = WAL` ensures zero database locks and protects Android physical UFS flash storage from excessive wear.
- **Dual-Tier Buffering**: Real-time shell heartbeats buffer in memory (`$TMPDIR/polymath_ram/`) and sync periodically to disk.
- **Mathematical Accuracy**: Session durations calculate authentic elapsed seconds from session opening to closing via bash `trap EXIT` (no hardcoded multipliers).

---

## 🤖 Antigravity Agent Guidelines

When operating within this workspace:
1. **Pre-flight Telemetry Check**: Before running compute-intensive tasks, agents can query `pm status` to check battery level and temperature.
2. **Event Emission**: When an agent completes a major task or milestone, emit a telemetry event:
   ```bash
   pm event "agent_milestone" "Completed AST refactor for polymath-nodeos"
   ```
3. **AST Spatial Queries**: Use `pm swarm` or `nodeos -c search "<symbol>"` to inspect code architecture rather than performing unbounded grep operations.
