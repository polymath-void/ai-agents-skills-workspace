---
name: polymath-ai-subagent
description: Standard Operating Procedure for delegating coding sub-tasks to the on-device Polymath-AI runtime (Gemma 2B/4B, SmolLM2, Phi-3) to conserve cloud API tokens.
---

# Polymath-AI Sub-Agent Delegation Skill

Use this skill when you want to execute a self-contained coding, analysis, or extraction task using the on-device local model, preserving cloud tokens and executing with zero network latency.

## Delegation Decision Matrix

| Task Type | Best Model | Shorthand Flag | Execution Command | Why Local? |
|---|---|---|---|---|
| **Unit Test Generation** | Google Gemma 2B | `-m gemma` | `polymath-ai delegate "<task>" -m gemma` | Highly repetitive, zero cloud token burn. |
| **Boilerplate / CRUD Code** | Google Gemma 2B | `-m gemma` | `polymath-ai delegate "<task>" -m gemma` | Standard code template synthesis. |
| **Deep Logic / Algorithmic Code**| Google Gemma 4B | `-m e4b` | `polymath-ai delegate "<task>" -m e4b` | Stronger reasoning capabilities. |
| **AST Symbol Analysis** | Google Gemma 2B | `-m gemma` | `polymath-ai delegate "<task>" -s "<Symbol>" -m gemma` | Combines NodeOS AST with local reasoning. |
| **Device / Tool Function Calls** | MobileActions | `-m mobile` | `polymath-ai delegate "<task>" -m mobile` | Sub-second latency, lightweight footprint. |
| **Large Text Summarization** | Google Gemma 2B | `-m gemma` | `polymath-ai delegate "<task>" -m gemma` | Local offline summarization. |

---

## Execution Methods for Antigravity & Agents

### 1. Direct Headless CLI Delegation
Use the `delegate` command via `run_command`. It suppresses all C++ engine banners, GPU logs, and streaming artifacts, returning only clean text/code on stdout.
When `-m` is omitted, it executes automatically on the persistent active default model (e.g. Google Gemma 2B):

```bash
# Execute on currently active default model
polymath-ai delegate "Write 3 pytest unit tests for a function that parses CSV headers."

# Switch persistent default to Gemma 4B and execute
polymath-ai delegate "Implement a red-black tree rotation in Python." -m e4b
```

### 1.1 Managing the Active Default Model
Once selected on the CLI, the chosen model is persisted to `config.json` and stays default until changed again:

```bash
# List all models with active indicator
polymath-ai models

# Switch active default model by name or index
polymath-ai model gemma
polymath-ai model 1

# Check currently remembered default model
polymath-ai model current
```


### 2. Delegated AST Symbol Context Injection
Pass the `-s` flag to inject spatial codebase context directly from [`agy_nodeos.db`](file:///data/data/com.termux/files/home/Projects/agy_nodeos.db):

```bash
polymath-ai delegate "Explain how this class manages execution wakelocks." -s "PowerManager" -m gemma
```

### 3. In-Process Python SDK Delegation
From any Python script or agent harness, invoke `delegate_task`:

```python
from polymath_ai.subagent import delegate_task

result = delegate_task(
    task="Write a docstring and type hints for the following function",
    context=code_snippet,
    model="gemma",
    symbol="PowerManager",
    max_tokens=256
)
print(result)
```

### 4. FastMCP Tool Delegation (via ComputeRes)
Any agent connected to the ComputeRes FastMCP gateway can invoke:
```json
{
  "tool": "local_model_generate",
  "arguments": {
    "prompt": "Write a regex to validate ISO-8601 dates.",
    "model_path": "gemma",
    "max_tokens": 128
  }
}
```

### 5. Autonomous Agent Brain & Interactive Cockpit (`poly`)
To execute full autonomous tasks with tool calling, launch the on-device Agent Brain:
```bash
# Launch interactive TUI cockpit
poly

# Run single-shot task with ReAct loop and tool execution
poly "Check environments"
poly "What is the battery level?"

# Fast inspection of tools, models, and runtime status
poly status
poly models
poly tools
```

---

## Safety & Lifecycle Rules
- **Automatic Sleep**: The model automatically frees memory and enters dormant sleep (0% CPU) after 60s of inactivity. You do not need to manually kill background processes.
- **Thermal Awareness**: If the battery temperature exceeds 41°C, the governor automatically pauses inference to protect device battery life.
- **Clean Output**: Always prefer `polymath-ai delegate` over `polymath-ai run` when scripting or capturing output inside tools.
