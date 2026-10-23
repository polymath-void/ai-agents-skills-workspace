---
name: tokenharbor-agent
description: Autonomous Coding Agent powered 100% by TokenHarbor free models (Claude Haiku 5.5, DeepSeek V4.1 Flash, MiMo V2.6). Use to delegate coding, review, and execution tasks with zero cloud token consumption.
version: 1.0.0
worker:
  name: "tokenharbor"
  cmd: "th-robust --tools read,write,edit,bash"
  gates: ["syntycode", "qa", "tests"]
  max_repair: 2
  triggers: ["CODING.FREE_CLOUD", "CODING.COMPLEX_LOGIC"]
  env:
    thermal_limit_c: 39
    lmk_safe: true
    requires_gpu: false
---

# TokenHarbor Autonomous Agent Skill

This skill allows agents to run and delegate tasks to autonomous coding agents powered by TokenHarbor's free models without consuming any AGY / Google tokens.

## Available Free Models

| Flag | Model Name | Endpoint ID | Best For |
|---|---|---|---|
| *(Default)* or `--haiku` | Claude Haiku 5.5 (Limited Free) | `tokenharbor/claude-haiku-5.5:free` | Complex coding, reasoning, diff generation |
| `--deepseek` | DeepSeek V4.1 Flash (Free) | `tokenharbor/deepseek-v4.1-flash:free` | Fast code search, refactoring, analysis |
| `--mimo` | MiMo V2.6 Flash (Free) | `tokenharbor/mimo-v2.6-flash:free` | Lightweight tasks, quick scripts |
| `--mimo25` | MiMo V2.5 (Free) | `tokenharbor/mimo-v2.5:free` | General analysis |

---

## Headless Execution Guardrails & Shell Quoting

When invoking `th-agent` or `th-robust` from automated bash commands:

1. **Avoid Bash Variable Expansion in Double Quotes:**
   If your prompt contains syntax like `${context.packageName}` or code snippets with `$`, using double quotes `th-agent -p "..."` will trigger bash bad substitution. Always use single quotes `th-agent -p '...'` or pass the prompt via a temporary file or heredoc.

2. **Termux `$TMPDIR` and File Prompt Ingestion (`@$TMPDIR/file`):**
   - In Android Termux, `/tmp` does **NOT** exist and will fail with `Permission denied`. Always use `$TMPDIR` (`/data/data/com.termux/files/usr/tmp`).
   - Do **NOT** use CLI command substitution `-p "$(cat ...)"`. It expands newlines and unescaped quotes, corrupting the prompt or triggering bash argument limits.
   - Use native `@$TMPDIR/prompt_file` ingestion with `< /dev/null` to prevent background TTY detachment (`SIGTTIN`/`SIGHUP`):
     ```bash
     cat << 'EOF' > "$TMPDIR/th_prompt.txt"
     Refactor FileSystemRepository to handle chmod '$mode' '$path'
     EOF
     th-agent --tools read,write,edit,bash --haiku -p "@$TMPDIR/th_prompt.txt" < /dev/null
     ```

3. **Model Failover & Timeout Recovery:**
   - If DeepSeek (`--deepseek`) times out or experiences high latency, immediately switch to Claude Haiku (`--haiku`).
   - For complex multi-file tasks, run phased executions (e.g., Phase 0 -> Phase 1 -> Phase 2) rather than a single monolithic command.
   - Verify every phase with the Universal QA Analyzer (`python ~/.gemini/config/skills/qa-analyzer/scripts/analyzer.py .`) before proceeding.

---

## CLI Execution (`th-agent`)

The `th-agent` executable is installed globally at `$PREFIX/bin/th-agent`.

### 1. Autonomous Headless Coding Tasks
Run single-shot tasks with full tools enabled (`read`, `write`, `edit`, `bash`):
```bash
th-agent --tools read,write,edit,bash -p "Implement error handling in src/api.py and run tests"
```

### 2. Read-Only Code Review & Analysis
```bash
th-agent --tools read,grep,find,ls -p "Inspect the repository architecture"
```

### 3. Model Selection
```bash
# Using Claude Haiku 5.5 Free
th-agent -p "Explain this function"

# Using DeepSeek V4.1 Flash Free
th-agent --deepseek -p "Write unit tests for parser"

# Using MiMo V2.6 Flash Free
th-agent --mimo -p "Summarize README.md"
```

### 4. Interactive Agent TUI
```bash
th-agent
```

### 5. OpenCode Integration
```bash
# In OpenCode CLI:
opencode run -m tokenharbor/claude-haiku-5.5:free "Your prompt here"

# Or shortcut command in OpenCode session:
/th "Your prompt here"
```

### 6. Limit-Proof Runs (`th-robust`)
Free-tier calls stop on 429/quota/rate-limit messages. `th-robust`
(installed globally at `$PREFIX/bin/th-robust`) ignores the limit message
and continues the job: it backs off exponentially and rotates to the next
free model, resuming with `--continue` so work is not lost.
```bash
# Long job that must survive free-tier limits:
th-robust --tools read,write,edit,bash -p "Implement error handling in src/api.py and run tests"

# Tune retries/backoff (defaults: 8 attempts, 30s base, 300s cap):
th-robust --max-attempts 12 --backoff 60 -p "Big refactor task"

# Start on a specific model; rotation order is haiku -> deepseek -> mimo -> mimo25:
th-robust --deepseek -p "Write unit tests for parser"
```
Notices go to stderr; task output goes to stdout. Exit 3 means the limit
persisted across all attempts. Interactive use (no `-p`) passes through
to `th-agent` unchanged.
