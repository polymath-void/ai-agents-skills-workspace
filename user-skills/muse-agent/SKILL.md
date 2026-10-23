---
name: muse-agent
description: Advanced Zero-Defect Autonomous Coding Agent powered 100% by Muse Spark 1.3 Free on OpenCode. Zero cloud token consumption with built-in AST verification gates and automated self-repair.
---

# Muse Agent: Zero-Defect Autonomous Hybrid Coding System

This skill empowers AI agents and developers to delegate complex coding tasks to **Muse Spark 1.3 Free** on OpenCode with near-zero mistakes and zero cloud token consumption.

---

## 1. Core Architecture & Zero-Defect Philosophy

The Muse Agent is engineered with a **5-Tier Quality Gate & Self-Repair Pipeline** that eliminates hallucinated interfaces, syntax fractures, and broken test assertions:

```mermaid
flowchart TD
    Task["User Task / Directive"] --> Preflight["Gate 1: Pre-Flight AST Context (SyntyCode)"]
    Preflight --> MuseExec["Muse Spark 1.3 Autonomous Generation"]
    MuseExec --> Postflight{"Automated Post-Flight Verification Gates"}
    Postflight --> Gate2["Gate 2: SyntyCode AST Check (syntycode check)"]
    Postflight --> Gate3["Gate 3: Universal QA Analyzer (Bracket & Syntax)"]
    Postflight --> Gate4["Gate 4: Unit Test Suite (python3 -m unittest)"]
    Gate2 --> Evaluator{"All Gates Pass?"}
    Gate3 --> Evaluator
    Gate4 --> Evaluator
    Evaluator -- Yes --> Success["Verified Delivery (Zero Mistakes)"]
    Evaluator -- No --> SelfRepair["Gate 5: Autonomous Self-Repair Loop (Max 2 iterations)"]
    SelfRepair --> MuseExec
```

### The 5 Quality Gates:
1. **Pre-Flight Context Grounding**: Before editing, the workspace AST status and symbol outlines are injected, preventing Muse from inventing non-existent function signatures.
2. **SyntyCode AST Syntax Gate**: Immediately parses AST trees using native Python `ast` and tree-sitter. Unclosed quotes, missing colons, or invalid syntax are instantly flagged.
3. **Universal QA Analyzer**: Audits all files with `qa-analyzer/scripts/analyzer.py` ensuring zero bracket/brace mismatches across Python, JS/TS, Kotlin, and C/C++.
4. **Test-Driven Verification**: Enforces unit test execution (`python3 -m unittest discover -s tests`). Code cannot be marked complete if any assertion fails.
5. **Autonomous Self-Repair**: If any gate fails, `muse-agent` captures the exact stderr and traceback, re-invokes Muse with a targeted repair directive, and re-validates.

---

## 2. CLI Usage & Flags

### Headless Autonomous Task with Full Verification:
```bash
muse-agent -p "Implement the rate-limiting token bucket in src/limiter.py with unit tests"
```

### Scoped to a Target Directory:
```bash
muse-agent --dir ~/Projects/prompt-firewall -p "Add rotation policy to the vault with test assertions"
```

### Interactive REPL Mode:
```bash
muse-agent
```

### Key CLI Flags:
- `-p <prompt>`: Non-interactive batch execution.
- `--dir <path>`: Sets target working directory.
- `--no-verify`: Disables post-execution verification gates (for rapid brainstorming).
- `--max-repairs <N>`: Sets the maximum self-repair attempts upon verification failures (default: `2`).

---

## 3. Strict Operating Directives for Muse

1. **Strict No-Mocking Protocol**: Stubs, simulated functions, and empty `pass` statements are strictly prohibited. Implement production-grade logic.
2. **Android Termux & LMK Awareness**: Sequential tool execution only. Unbounded directory scans (`find /`, `grep -r /`) and unrestricted parallel jobs are prohibited.
3. **Interface Reference Integrity**: Method calls to external modules must be verified against their real definitions using `syntycode outline` or `syntycode callers`.
4. **Never Remove Features to Fix Errors**: Always diagnose and fix the root algorithmic problem.
