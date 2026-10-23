---
name: freeagent-mesh
description: Standard Operating Procedure for delegating engineering, research, and analysis tasks to the FreeAgentMesh zero-token runtime powered by OpenCode free models and alternative free APIs.
---

# FreeAgentMesh Delegation Protocol

FreeAgentMesh (`freeagent`) is an on-device autonomous Python agent engine running 100% on **zero-cost free models** (OpenCode free models as primary Tier 1, with Groq and OpenRouter as alternative fallbacks).

---

## 1. When to Delegate to FreeAgentMesh

Always prioritize delegating to FreeAgentMesh when:
1. **Token Conservation**: Large-scale boilerplate generation, test suites, or iterative multi-turn debugging where cloud tokens should not be consumed.
2. **Web Research & Scraping**: Gathering intelligence using the native terminal-browser (`tb fetch` / `browse_url`) across documentation or podcast sites.
3. **Repository Auditing & Code Search**: Traversing codebases using `search_code` and `find_files`.
4. **AST Syntax Validation**: Validating code with `check_syntax`.

---

## 2. CLI Execution Standard

The binary is globally symlinked into `$PATH` at `$PREFIX/bin/freeagent` and `~/bin/freeagent`.

### Basic Execution:
```bash
freeagent run "Task instructions here"
```

### Options:
- `--model <slug>`: Force a specific free model:
  - `opencode/nemotron-3-ultra-free` (Default / Tier 1 Primary)
  - `opencode/nemotron-3.5-lightning-free` (Fast reasoning)
  - `opencode/mimo-v2.6-flash-free` (Large context)
  - `groq/qwen/qwen3.8-27b` (Alternative API)
- `--turns <int>`: Set turn budget (default: 12)
- `--quiet`: Suppress verbose turn logs and output only the final synthesized response.

```bash
# Example: Silent structured run for script piping
freeagent run --quiet "Analyze mental health podcasts and return markdown table"
```

---

## 3. Programmatic Python API

Any agent or daemon script can invoke FreeAgentMesh directly:

```python
from freeagent import FreeAgent, AgentConfig

config = AgentConfig(
    temperature=0.15,
    max_turns=10,
    preferred_model="opencode/nemotron-3-ultra-free"
)
agent = FreeAgent(config=config)
result = agent.run("Create unit tests for auth module and verify syntax", verbose=False)
```

---

## 4. Safety & Verification Invariants

- **Ground-Truth First**: The agent discovers reality using `search_code` or `find_files` before proposing changes.
- **Strict No-Mocking**: Never stubs or leaves `# TODO` placeholders.
- **Verification Gate**: Automatically parses AST syntax (`check_syntax`) before concluding tasks.
- **LMK Memory Safety**: Single-threaded and bounded execution under Android Termux.
