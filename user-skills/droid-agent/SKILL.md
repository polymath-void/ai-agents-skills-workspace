---
name: droid-agent
description: Standard Operating Procedure for operating, testing, and diagnosing Android applications using the low-token droid-agent-engine suite (droid-screen, droid-log, droid-act, droid-perf, and droid-mcp).
---

# Low-Token Android Agent Operations Protocol (`droid-agent`)

The `droid-agent-engine` provides a 3-tier operational stack for AI agents to inspect Android screens, triage runtime logs, and execute batched test plans with strict token ceilings ($\le 300$ tokens per action).

---

## 1. Core Directives

1. **Never Send Full Screenshots**: Always inspect the screen via `droid-screen --compact` (or `get_screen_state` in MCP). It returns a clean semantic Accessibility Tree with Ref-IDs.
2. **Never Dump Raw Logcat**: Use `droid-log --crash` or `droid-log --exit-info <pkg>`.
3. **Execute Actions in Batches**: Do not roundtrip after every tap. Use `droid-act batch '<json_array>'` to execute multi-step flows in a single turn.

---

## 2. CLI Tooling Quick Reference

| Tool | Primary Command | Purpose | Token Cost |
| :--- | :--- | :--- | :--- |
| **`droid-screen`** | `droid-screen --compact` | Dump semantic Ref-ID tree | $<250$ tokens |
| | `droid-screen --diff` | Dump only UI elements that changed | $<50$ tokens |
| | `droid-screen --crop-probe "[x1,y1][x2,y2]"` | Local on-device PIL color/status check | $0$ tokens |
| **`droid-log`** | `droid-log --crash` | Dump fatal crash buffer & stack trace | $<100$ tokens |
| | `droid-log --exit-info <pkg>` | Read kernel/ActivityManager exit reason (LMK/ANR) | $<50$ tokens |
| | `droid-log --pid <pid> --lines 20` | Sliced logs with loop deduplication | $<150$ tokens |
| **`droid-act`** | `droid-act launch -W <component>` | Launch app and return cold/warm start time | $<25$ tokens |
| | `droid-act wait-focus <pkg>` | Edge-wait until window focus settles | $0$ tokens |
| | `droid-act batch '<json>'` | Execute tap, type, scroll, keyevent | $<50$ tokens |
| **`droid-perf`** | `droid-perf --jank <pkg>` | Frame drops and P90/P95 latency stats | $<40$ tokens |
| | `droid-perf --mem <pkg>` | Total PSS, Native Heap, Dalvik Heap | $<40$ tokens |

---

## 3. Standard Model Context Protocol (MCP) Integration

The MCP server is runnable via:
```bash
droid-mcp
```

### Exposed MCP Tools:
- `get_screen_state(mode="semantic|diff")`
- `execute_action_plan(actions=[{"act": "click", "ref": 1}, {"act": "type", "text": "foo"}])`
- `diagnose_runtime(package_name, scope="crashes_only|exit_info|recent_logs|jank_stats|memory")`
- `app_control(package_name, action="launch_and_settle|force_stop|clear_data")`
