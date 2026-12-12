---
name: gemini-behavioral-evals
description: Guidance for creating, running, fixing, and promoting behavioral evaluations (evals) for AI agents. Use when verifying agent decision logic, tool selection, prompt steering, or adding workspace regression tests.
license: Apache-2.0
metadata:
  source: https://github.com/google-gemini/gemini-cli/tree/main/.gemini/skills/behavioral-evals
---

# Gemini Behavioral Evals (`gemini-behavioral-evals`)

## Overview

Behavioral evaluations (evals) validate an **agent's decision-making** (e.g., tool choice, prompt steering, refusal boundaries) rather than pure unit-level functionality. They are essential for verifying prompt changes, debugging steerability, and preventing behavioral regressions in enterprise agent workflows.

---

## Workflow Decision Tree

1. **Does a prompt or tool change need behavioral validation?**
   - *No* -> Write standard unit/integration tests.
   - *Yes* -> Continue below.
2. **Is the scenario UI/interaction-heavy?**
   - *Yes* -> Use `appEvalTest` (`AppRig`).
   - *No* -> Use `evalTest` (`TestRig`).
3. **Is it a newly introduced eval?**
   - *Yes* -> Set policy to `USUALLY_PASSES` while calibrating flakiness.
   - *No* -> Set policy to `ALWAYS_PASSES` to lock in regression protection.

---

## Quick Checklist

### 1. Setup Ephemeral Workspace
Seed the test workspace with realistic files (e.g., `package.json`, `SKILL.md`, source files) so the agent operates in a reproducible environment without relying on external state.

### 2. Write Decision Assertions
Audit agent decisions using:
- Breakpoint inspection (`rig.setBreakpoint()` for interactive `AppRig` tests).
- Tool-call log verification (`rig.readToolLogs()`) to assert exact tool names, argument schemas, and ordering.

### 3. Verify Locally Before CI
Run single behavioral evals locally with your test runner (e.g., `npx vitest run <eval-file>`) and verify stability across multiple runs before promoting to `ALWAYS_PASSES` in CI.
