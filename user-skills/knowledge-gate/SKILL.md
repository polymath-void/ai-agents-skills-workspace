---
name: knowledge-gate
description: Unified intelligent router that classifies tasks, synthesizes cross-skill context, routes to optimal toolchain, enforces verification gates, and commits telemetry. The central nervous system of the workspace.
version: 1.1.0
depends_on: [hybrid-architect, polymath-core, polymath-jage, syntycode, muse-agent, polymath-ai-subagent, tokenharbor-agent, js-agent, safe-filesystem, init, qa-analyzer, nemotron-agent]
triggers: [task_classification, context_synthesis, tool_routing, gate_enforcement, telemetry_commit, worker_discovery]
worker:
  name: "kg"
  cmd: "kg run"
  gates: ["all"]
  max_repair: 2
  triggers: ["classification", "routing", "synthesis", "enforcement"]
---

# Knowledge Gate: Unified Intelligent Router

The **Knowledge Gate (KG)** is the central nervous system that connects all 16 skills, 10+ CLIs, 4 hooks, and 3 databases into a coherent, self-optimizing workflow. It eliminates manual skill selection, enforces the correct verification gate sequence, and ensures every action leaves auditable telemetry.

---

## 1. Core Responsibilities

| Phase | Action | Tools Involved |
|-------|--------|----------------|
| **CLASSIFY** | Analyze user task → determine category, complexity, constraints | LLM reasoning + keyword heuristics |
| **SYNTHESIZE** | Pull spatial (NodeOS), symbolic (SyntyCode), semantic (Jage), hardware (Polymath) context | `nodeos -c blast/ghost/search`, `syntycode outline/refs`, `jage push`, `pm status` |
| **ROUTE** | Select optimal skill+tool chain based on classification + context | `asym`, `muse-agent`, `polymath-ai delegate`, `th-robust`, `js-agent` |
| **ENFORCE** | Run mandatory gates in order: Context → Execute → SyntyCode → QA → Tests → Self-Repair | `syntycode check`, `qa-analyzer`, `python -m unittest`, self-repair loop |
| **COMMIT** | Persist semantic state, emit telemetry, update workflow, sync databases | `jage push`, `pm event`, `workflow.json`, `polymath sync` |

---

## 2. Task Classification Taxonomy

```
CLASSIFICATION TREE
├── CODING
│   ├── COMPLEX_LOGIC       → hybrid-architect (asym build)
│   │   (algorithms, architecture, multi-file refactors)
│   ├── LOCAL_FIRST         → polymath-ai-subagent (delegate -m gemma/e4b)
│   │   (unit tests, boilerplate, AST analysis, offline)
│   ├── FREE_CLOUD          → tokenharbor-agent (th-robust)
│   │   (large refactors, diff generation, complex reasoning)
│   ├── ZERO_DEFECT         → muse-agent
│   │   (production code requiring 5-gate verification)
│   ├── BOILERPLATE_MULTI   → js-agent
│   │   (identical logic across Android/web/desktop)
│   └── REFACTOR_SAFE       → syntycode replace + nodeos domino
│       (rename, signature change, dead code removal)
├── ANALYSIS
│   ├── DEEP_RESEARCH       → polymath-ai + synaptic-hyper-mesh
│   │   (architectural decisions, tech evaluation)
│   ├── CODEBASE_AUDIT      → nodeos blast/dead/sentinel + qa
│   │   (blast radius, dead code, brittle functions)
│   └── PERFORMANCE         → polymath-ai benchmark + pm hud
├── DEBUG
│   ├── TRACE_FAILURE       → nodeos blast + qa + polymath-ai diagnose
│   │   (test failures, runtime errors, logic bugs)
│   └── STATE_INSPECTION    → nodeos search + syntycode show + pm swarm
├── ARCHITECT
│   ├── SYSTEM_DESIGN       → hybrid-architect (asym compress → blueprint)
│   │   (new systems, API contracts, data models)
│   └── DECISION_LOG        → workflow.json + context.md + polymath event
├── DEPLOY
│   ├── APK_CI              → android-apk-ci (Gradle + GitHub Actions)
│   └── FLEET_SYNC          → git-management-fleet (wc-cloud-repo-watch)
└── SYNC
    ├── SEMANTIC_COMMIT     → jage push
    └── MESH_ORCHESTRATE    → omniswarm-mesh-orchestrator
```

---

## 3. Context Synthesis Protocol (The "Knowledge Packet")

Before ANY execution, KG assembles a **Knowledge Packet** (<500 tokens) injected into the worker:

```json
{
  "task_id": "kg-<timestamp>",
  "classification": "CODING.COMPLEX_LOGIC",
  "spatial_context": {
    "blast_radius": ["file1.py:funcA", "file2.py:funcB"],
    "ghost_neighbors": ["file3.py:ClassC", "file4.py:funcD"],
    "symbol_matches": ["AuthService", "TokenValidator"]
  },
  "symbolic_context": {
    "outlines": {"src/auth/service.py": ["AuthService.authenticate", "AuthService.validate"]},
    "callers": {"verify_token": ["AuthService.authenticate", "Middleware.check"]},
    "refs": {"DatabaseClient": ["src/db/client.py", "src/auth/service.py"]}
  },
  "semantic_context": {
    "jage_status": "clean",
    "pending_changes": 0,
    "parent_node": "ac0b36d8"
  },
  "resource_context": {
    "battery_pct": 78,
    "temp_c": 34,
    "ram_free_mb": 2048,
    "nodeos_status": "alive",
    "polymath_ai_status": "warm (gemma)"
  },
  "constraints": {
    "lmk_safe": true,
    "sequential_only": true,
    "no_stubs": true,
    "verify_interfaces": true
  }
}
```

**Synthesis Commands (run sequentially, LMK-safe):**
```bash
# 1. Spatial (NodeOS)
nodeos -c blast <target_file> 2>/dev/null | head -20
nodeos -c ghost <target_file> 2>/dev/null | head -10
nodeos -c search <key_symbol> 2>/dev/null | head -15

# 2. Symbolic (SyntyCode)
syntycode outline <target_file> --json 2>/dev/null
syntycode callers <key_func> --json 2>/dev/null
syntycode refs <key_class> --json 2>/dev/null

# 3. Semantic (Jage)
jage push 2>/dev/null  # ensures sync

# 4. Resource (Polymath)
pm status 2>/dev/null
polymath-ai status 2>/dev/null | head -5
```

---

## 4. Routing Decision Matrix

| Classification | Primary Worker | Fallback | Verification Gates | Max Repair |
|----------------|----------------|----------|-------------------|------------|
| CODING.COMPLEX_LOGIC | `asym build --worker muse` | `muse-agent` | SyntyCode → QA → Tests | 2 |
| CODING.LOCAL_FIRST | `polymath-ai delegate -m gemma` | `polymath-ai delegate -m e4b` | SyntyCode → QA → Tests | 1 |
| CODING.FREE_CLOUD | `th-robust --tools read,write,edit,bash` | `th-agent --deepseek` | SyntyCode → QA → Tests | 2 |
| CODING.ZERO_DEFECT | `muse-agent --max-repairs 2` | `asym build --worker muse` | All 5 Gates | 2 |
| CODING.BOILERPLATE_MULTI | `node builder.js` (js-agent) | `muse-agent` | SyntyCode → QA | 1 |
| CODING.REFACTOR_SAFE | `syntycode replace --apply` + `nodeos -c domino` | `muse-agent` | SyntyCode → QA | 1 |
| ANALYSIS.DEEP_RESEARCH | `polymath-ai run -s <symbol>` | `synaptic-hyper-mesh` | QA (output) | 0 |
| ANALYSIS.CODEBASE_AUDIT | `nodeos -c blast/dead/sentinel` + `qa` | `asym verify` | QA | 0 |
| DEBUG.TRACE_FAILURE | `asym diagnose` → `muse-agent` | `polymath-ai delegate` | SyntyCode → QA → Tests | 2 |
| ARCHITECT.SYSTEM_DESIGN | `asym compress` → `asym build` | `hybrid-architect` manual | SyntyCode → QA → Tests | 1 |

---

## 5. Gate Enforcement Protocol (Mandatory Sequence)

```
┌────────────────────────────────────────────────────────────────┐
│ GATE 0: PRE-FLIGHT (Before any code generation)                │
│   ✓ Knowledge Packet assembled                                 │
│   ✓ Thermal check: pm status → temp < 39°C                     │
│   ✓ NodeOS alive: nodeos -c ping → "pong"                      │
│   ✓ Imports verified: syntycode outline / nodeos -c search     │
│   ✓ Jage clean: jage push → no pending                         │
└────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│ GATE 1: SYNTYCODE AST SYNTAX (Zero tokens, native Python AST)  │
│   syntycode check <target_file> --json                         │
│   Exit 0 = pass, Exit 2 = syntax error → REPAIR               │
└────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│ GATE 2: UNIVERSAL QA ANALYZER (Brackets, braces, cross-lang)   │
│   python ~/.gemini/config/skills/qa-analyzer/scripts/analyzer.py <dir> │
│   Exit 0 = pass, Exit 1 = structural error → REPAIR           │
└────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│ GATE 3: UNIT TEST SUITE (Real tests, no mocks)                 │
│   python3 -m unittest discover -s tests -v                     │
│   Exit 0 = pass, Exit 1 = test failure → REPAIR               │
└────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│ GATE 4: SELF-REPAIR (Max 2 iterations per gate failure)        │
│   Capture stderr + traceback → micro-diagnostic (<200 tokens)  │
│   Re-invoke worker with targeted repair directive              │
│   Re-run failed gate only                                      │
└────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│ GATE 5: COMMIT & TELEMETRY (Atomic, survives LMK)              │
│   jage push                         # semantic commit          │
│   pm event "kg_complete" "..."      # telemetry                │
│   workflow.json status = "completed" # intent resolution       │
│   polymath sync                     # flush RAM buffers        │
└────────────────────────────────────────────────────────────────┘
```

---

## 6. CLI: `kg` (Knowledge Gate)

**Location:** `$PREFIX/bin/kg` (Python, installed by skill)

### Commands

```bash
# Classify a task and show execution plan (dry run)
kg plan "Implement rate limiting with token bucket in src/limiter.py"

# Execute full KG pipeline: classify → synthesize → route → enforce → commit
kg run "Implement rate limiting with token bucket in src/limiter.py"

# Execute with explicit worker override
kg run "Write unit tests for parser" --worker polymath-ai
kg run "Refactor authenticate method" --worker syntycode

# Show knowledge packet for a target file (context inspection only)
kg context src/auth/service.py

# Verify gates only (no execution)
kg verify src/auth/service.py

# Show routing decision matrix
kg matrix

# Update skill registry (after adding/removing skills)
kg registry-update
```

### Output Format (JSON for machine parsing)

```json
{
  "ok": true,
  "task_id": "kg-1791800000",
  "classification": "CODING.COMPLEX_LOGIC",
  "worker": "muse-agent",
  "knowledge_packet": {...},
  "gates": {
    "preflight": {"passed": true, "latency_ms": 45},
    "syntycode": {"passed": true, "latency_ms": 120},
    "qa": {"passed": true, "latency_ms": 85},
    "tests": {"passed": true, "latency_ms": 210},
    "repair_iterations": 0
  },
  "telemetry": {
    "jage_push": true,
    "pm_event": true,
    "workflow_completed": true
  },
  "artifacts": ["src/limiter.py", "tests/test_limiter.py"]
}
```

---

## 7. OpenCode Command: `/kg`

**File:** `.opencode/commands/kg.md`

```markdown
---
description: Knowledge Gate — classify task, synthesize context, route to optimal worker, enforce gates, commit telemetry
---

Usage: `/kg <task description> [--worker <name>] [--dry-run]`

Examples:
- `/kg Implement OAuth2 PKCE flow in src/auth/oauth.py`
- `/kg Write unit tests for the CSV parser --worker polymath-ai`
- `/kg Analyze blast radius of changing DatabaseClient --dry-run`
- `/kg Refactor verify_token signature across codebase --worker syntycode`

Flags:
- `--worker`: Override routing (muse, polymath-ai, tokenharbor, syntycode, js-agent, asym)
- `--dry-run`: Show classification, knowledge packet, and routing plan without execution
- `--no-verify`: Skip gates (rapid prototyping only)
- `--max-repairs <N>`: Override self-repair limit (default: 2)
```

---

## 8. Hook Integration (`.agents/hooks.json`)

```json
{
  "knowledge-gate-preflight": {
    "PreInvocation": [
      {
        "type": "command",
        "command": "kg preflight >/dev/null 2>&1 || true",
        "timeout": 3
      }
    ]
  },
  "knowledge-gate-post": {
    "PostInvocation": [
      {
        "type": "command",
        "command": "kg commit >/dev/null 2>&1 || true",
        "timeout": 5
      }
    ]
  },
  "knowledge-gate-verify": {
    "PreVerification": [
      {
        "type": "command",
        "command": "kg verify . >/dev/null 2>&1 || true",
        "timeout": 10
      }
    ]
  }
}
```

**Hook Flow:**
1. `PreInvocation` → `kg preflight` (thermal, nodeos, imports, jage)
2. Agent executes task
3. `PreVerification` → `kg verify` (syntycode + qa + tests)
4. `PostInvocation` → `kg commit` (jage push + pm event + workflow + sync)

---

## 9. Skill Registry Integration

**File:** `.agents/skills/registry.json`

```json
{
  "version": "1.0",
  "skills": {
    "hybrid-architect": {"version": "1.0", "cli": "asym", "gates": ["syntycode", "qa", "tests"], "triggers": ["complex_logic", "architecture"]},
    "muse-agent": {"version": "1.0", "cli": "muse-agent", "gates": ["syntycode", "qa", "tests", "self-repair"], "triggers": ["zero_defect", "production"]},
    "polymath-ai-subagent": {"version": "1.0", "cli": "polymath-ai delegate", "gates": ["syntycode", "qa", "tests"], "triggers": ["local_first", "offline", "unit_test", "boilerplate"]},
    "tokenharbor-agent": {"version": "1.0", "cli": "th-robust", "gates": ["syntycode", "qa", "tests"], "triggers": ["free_cloud", "large_refactor", "diff_gen"]},
    "js-agent": {"version": "1.0", "cli": "node <script>", "gates": ["syntycode", "qa"], "triggers": ["boilerplate_multi", "proc_gen", "cross_env_sync"]},
    "syntycode": {"version": "4.0", "cli": "syntycode", "gates": ["self"], "triggers": ["refactor_safe", "symbol_replace", "outline"]},
    "polymath-jage": {"version": "1.0", "cli": "jage", "gates": ["self"], "triggers": ["semantic_commit", "semantic_sync"]},
    "polymath-core": {"version": "2.0", "cli": "pm", "gates": [], "triggers": ["telemetry", "hud", "habit", "hardware"]},
    "compute_res_os": {"version": "1.0", "cli": "mcp", "gates": [], "triggers": ["stateful_os", "webhook", "wasm"]},
    "omniswarm-mesh-orchestrator": {"version": "1.0", "cli": "pc_agent.py", "gates": [], "triggers": ["multi_device", "zero_hil", "telemetry"]},
    "init": {"version": "1.0", "cli": "/init", "gates": ["qa"], "triggers": ["bootstrap", "health_check"]},
    "safe-filesystem": {"version": "1.0", "cli": "n/a", "gates": [], "triggers": ["fs_ops", "bounded_discovery"]},
    "qa-analyzer": {"version": "1.0", "cli": "analyzer.py", "gates": ["self"], "triggers": ["structural_check", "brackets", "cross_ref"]},
    "synaptic-hyper-mesh": {"version": "1.0", "cli": "n/a", "gates": [], "triggers": ["cognitive_load", "fractal_ui", "swarm_broker"]},
    "android-apk-ci": {"version": "1.0", "cli": "gradle", "gates": [], "triggers": ["apk_build", "ci_cd"]},
    "knowledge-gate": {"version": "1.0", "cli": "kg", "gates": ["all"], "triggers": ["classification", "routing", "synthesis", "enforcement"]}
  },
  "dependencies": {
    "hybrid-architect": ["syntycode", "qa-analyzer", "muse-agent"],
    "muse-agent": ["syntycode", "qa-analyzer"],
    "polymath-ai-subagent": ["polymath-ai", "syntycode", "qa-analyzer"],
    "tokenharbor-agent": ["syntycode", "qa-analyzer"],
    "knowledge-gate": ["all"]
  }
}
```

---

## 10. Integration with `/init`

**Modified `.opencode/commands/init.md` adds:**

```markdown
### 6. Knowledge Gate Initialization
- Verify `kg` CLI exists at `$PREFIX/bin/kg`
- Run `kg registry-update` to sync skill registry
- Run `kg preflight` to validate environment health
- Output KG readiness in status briefing
```

---

## 11. Python SDK (For Sub-Agents)

```python
# ~/.gemini/config/skills/knowledge-gate/sdk/kg_sdk.py
from kg_sdk import KnowledgeGate

kg = KnowledgeGate()

# Full pipeline
result = kg.run(
    task="Implement rate limiting in src/limiter.py",
    worker="auto",  # or "muse", "polymath-ai", "tokenharbor", "syntycode", "js-agent", "asym"
    max_repairs=2,
    dry_run=False
)

# Context only
packet = kg.synthesize_context("src/auth/service.py")

# Classification only
cls = kg.classify("Write unit tests for parser")

# Verification only
gates = kg.verify("src/auth/service.py")
```

---

## 12. Anti-Patterns (What KG Prevents)

| Anti-Pattern | KG Prevention |
|--------------|---------------|
| Manual skill selection → wrong tool | Auto-classification + routing matrix |
| Skipping verification gates | Mandatory gate sequence in `kg run` |
| No context → hallucinated interfaces | Knowledge Packet synthesis (mandatory) |
| Parallel execution → LMK kill | Sequential-only enforcement |
| No telemetry → invisible work | `pm event` + `jage push` + `workflow.json` in commit gate |
| Unbounded grep/find → hang | NodeOS graph + SyntyCode outline only |
| Stubs/mocks in production | No-mocking protocol enforced at Gate 3 |
| Thermal throttle ignored | Pre-flight thermal check (Gate 0) |
| Skill version drift | Registry with versions + `kg registry-update` |

---

## 13. Installation & Activation

```bash
# 1. Install skill (creates directory + SKILL.md)
mkdir -p .agents/skills/knowledge-gate
# (this file written to .agents/skills/knowledge-gate/SKILL.md)

# 2. Install CLI
cp /path/to/kg.py $PREFIX/bin/kg
chmod +x $PREFIX/bin/kg

# 3. Install OpenCode command
cp /path/to/kg.md .opencode/commands/kg.md

# 4. Update hooks
# (merge hooks from Section 8 into .agents/hooks.json)

# 5. Update registry
kg registry-update

# 6. Test
kg plan "Test task"
kg preflight
```

---

## 14. Dynamic Worker Discovery (v1.1+)

Skills can declare their **worker capabilities** in their `SKILL.md` frontmatter. KG reads this at `registry-update` time and builds `WORKER_MAP` automatically — no CLI edits needed.

### Frontmatter Schema

```yaml
worker:
  name: "unique-worker-id"      # Used in routing (e.g., --worker nemotron)
  cmd: "cli-command --flags"    # Base command (task appended or via stdin)
  gates: ["syntycode", "qa"]    # Verification gates to run after execution
  max_repair: 2                 # Self-repair iterations for this worker
  triggers: ["CATEGORY.SUBCAT"] # Classification keys this worker handles
  env:                          # Optional environment requirements
    thermal_limit_c: 39
    lmk_safe: true
    requires_gpu: false
```

### Example: Nemotron Agent Skill

```yaml
---
name: nemotron-agent
description: Advanced Autonomous Reasoning and Coding Agent powered 100% by NVIDIA Nemotron 3 Ultra Free...
version: 1.0.0
worker:
  name: "nemotron"
  cmd: "opencode run -m nemotron-3-ultra-free"
  gates: ["syntycode", "qa", "tests"]
  max_repair: 2
  triggers: ["CODING.COMPLEX_LOGIC", "ARCHITECT.SYSTEM_DESIGN", "DEBUG.TRACE_FAILURE"]
  env:
    thermal_limit_c: 39
    lmk_safe: true
    requires_gpu: false
---
```

### Registry Update Flow

```bash
kg registry-update
# 1. Scans .agents/skills/*/SKILL.md
# 2. Parses frontmatter (YAML)
# 3. Extracts worker block if present
# 4. Builds registry.json with:
#    - skills: {name: {version, path, worker: {...}}}
#    - dependencies: {...}
#    - workers: {worker_name: {cmd, gates, max_repair, triggers, env}}
# 5. kg CLI loads workers from registry at startup
```

### Classification → Worker Resolution (Dynamic)

At runtime, KG resolves worker for a classification:

```python
# 1. Get classification from task
classification = classify(task)  # e.g., "CODING.COMPLEX_LOGIC"

# 2. Find workers that declare this trigger
candidates = [w for w in registry.workers.values() 
              if classification in w.triggers]

# 3. Score by: gate coverage, max_repair, env match, priority
# 4. Select best (or use --worker override)
```

### Override Priority

1. `--worker <name>` explicit flag
2. Classification → best matching worker (by triggers + score)
3. Fallback: `asym` (general purpose)

---

## 15. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-10-12 | Initial release: classification, synthesis, routing, gates, CLI, hooks, registry |
| 1.1.0 | 2026-10-12 | Dynamic worker discovery from SKILL.md frontmatter; auto WORKER_MAP build |

---

## 16. Related Skills (Auto-Loaded by KG)

When KG classifies a task, it **auto-loads** dependent skills via OpenCode's skill system:

- `CODING.COMPLEX_LOGIC` → loads `hybrid-architect`, `syntycode`, `qa-analyzer`, `muse-agent`
- `CODING.LOCAL_FIRST` → loads `polymath-ai-subagent`, `polymath-ai`, `syntycode`, `qa-analyzer`
- `CODING.FREE_CLOUD` → loads `tokenharbor-agent`, `syntycode`, `qa-analyzer`
- `CODING.ZERO_DEFECT` → loads `muse-agent`, `syntycode`, `qa-analyzer`
- `CODING.REFACTOR_SAFE` → loads `syntycode`, `polymath-jage`, `hybrid-architect`
- `ARCHITECT.SYSTEM_DESIGN` → loads `hybrid-architect`, `syntycode`, `qa-analyzer`
- `DEBUG.TRACE_FAILURE` → loads `hybrid-architect` (diagnose), `muse-agent`, `qa-analyzer`

This ensures the agent has all relevant SOPs loaded before execution begins.