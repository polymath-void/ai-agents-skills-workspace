---
name: apex-fabric
description: >-
  Compiles disciplined personas, ordered domain reasoning protocols, bounded
  loops, token/latency budgets, and per-model skill adaptations so low-cost agents
  (OpenCode free models, Muse, AGY/Gemini) produce frontier-class, confidently
  calibrated output. Use for elite system architecture, development, coding,
  mathematics, physics, algorithm design, and system design reasoning.
version: 1.0.0
triggers: [apex, persona, reasoning_protocol, loop_control, token_budget, skill_adaptation, agent_uplift]
worker:
  name: "apexfabric"
  cmd: "apexctl compile --agent developer --task"
  gates: ["qa", "tests"]
  max_repair: 2
  triggers: ["ARCHITECT.SYSTEM_DESIGN", "CODING.COMPLEX_LOGIC", "ANALYSIS.DEEP_RESEARCH"]
  env:
    thermal_limit_c: 39
    lmk_safe: true
    requires_gpu: false
---

# ApexFabric — Agent Uplift Fabric

ApexFabric is the **prompt / loop / budget layer** that upgrades low-cost agents
to frontier-class behaviour. It does not train weights; it *compiles* the
scaffolding weak models lack.

## When to use

Load this skill when the task requires any of:

- Elite **system architecture** or **system design** reasoning.
- Rigorous **mathematics**, **physics**, or **algorithm design** reasoning.
- **Confident, accurate, grounded** output from a cheap or unreliable model.
- **Bounded autonomous loops** that must not spin, OOM (LMK), or overheat.
- **Low token cost / low latency** without sacrificing correctness.

## How to invoke

```bash
# Compile a full system prompt (persona + reasoning + contract + directives)
apexctl compile --agent system-architect --task "Design the ingest pipeline" \
    --model tokenharbor-free --reasoning 07_system_designer

# Route automatically (zero-token classification)
apexctl route "Prove the convergence of this series"

# Override routing explicitly (bypass classification)
apexctl route "..." --worker mathematician

# Reinforce routing from feedback (learned keywords in configs/routing_keywords.json)
apexctl learn "stochastic resonance in resonators" -w physicist
apexctl keywords -a physics

# Inspect the bounded loop for an agent
apexctl loop --agent algorithm-designer

# Plan a token/latency budget for a model
apexctl budget --model local-litert --agent developer

# Show per-model skill adaptation (how the same skill is reshaped)
apexctl adapt --model opencode-lightning --skill coding

# Self-install into the host system library + register the unified `apex` subagent
apexctl bootstrap --host auto --register-agent
```

## The model-agnostic contract

1. **Persona (L0)** — stable, cacheable identity + invariants.
2. **Reasoning (L2)** — ordered, domain-specific protocol.
3. **Loop** — cap + progress detector + no-progress breaker + honest BLOCKED.
4. **Budget** — tiered context; trim volatile first; never trim L0.
5. **Adaptation** — per-tier transforms reshape the *instruction*, never the goal.

## Agents

`system-architect`, `developer`, `algorithm-designer`, `mathematician`,
`physicist`, `system-designer`, `reviewer` (aliases: `architect`, `dev`, `algo`,
`math`, `physics`, `designer`, `critic`).

## Invariants (enforced)

Sequential-only (LMK) · grounded-only · confidence-calibrated · no phantom work ·
bounded loops · honest failure over confident garbage.

## Files

- `apex.json` — manifest, invariants, tiers.
- `configs/` — agents, model profiles, loop/budget/adaptation policy.
- `personas/` — L0 identity blocks.
- `reasoning/` — L2 domain protocols.
- `core/` — compiler, router, loop, budget, adapt, cli.
- `AGENTS.md` — runtime operating contract.