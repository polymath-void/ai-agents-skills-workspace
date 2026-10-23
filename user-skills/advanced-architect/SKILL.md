---
name: advanced-architect
description: A rigorous multi-agent methodology for designing, reasoning, and implementing complex software architectures with deep context retention.
---

# Advanced Architect Swarm Protocol

This skill replaces premature celebration workflows with a rigorous, high-precision methodology for building complex architectures, maintaining deep context, and ensuring actual implementation completeness.

## Core Philosophy
1. **No Premature Victory:** A task is never "complete" until the architecture is implemented, integrated, and empirically proven to work.
2. **Deep Context Retention:** Agents must map the existing project state and maintain a persistent `ARCHITECTURE.md` ledger.
3. **Reasoning Over Execution:** Before any code is written, agents must construct a multi-step execution graph.

## 4-Phase Architecture Workflow

### Phase 1: Contextual Deep-Dive & Blueprinting
- **Action:** Do not write code. Analyze the entire workspace.
- **Output:** Generate `architecture_blueprint.json` defining the module boundaries, data flow, and external integrations (e.g., OAuth, APIs).
- **Reasoning:** Agents must explicitly state *why* a particular architectural pattern is chosen over alternatives, noting constraints like the Termux environment or API limits.

### Phase 2: Core Implementation
- **Action:** Agents are dispatched to implement specific nodes from the blueprint.
- **Context Handling:** Each agent must read the blueprint and only implement their assigned module.
- **Rule:** If an agent encounters a missing dependency, it must pause and update the blueprint, rather than hallucinating a fix.

### Phase 3: Integration & Connective Tissue
- **Action:** A dedicated `Integration Agent` binds the isolated modules together.
- **Focus:** API boundaries, state management, and authentication handoffs (e.g., passing Google OAuth tokens to the Gemini client).

### Phase 4: Ruthless Adversarial Verification
- **Action:** The system is stress-tested against the original requirements.
- **Rule:** The auditor agent is NOT allowed to check boxes. It must run the code, simulate failures, and provide a stack trace if it breaks.
- **Victory Condition:** Victory is only claimed when the user explicitly agrees the architecture meets their needs and runs without errors. 

## When to Use
Invoke this skill when building complex features (like OAuth flows, LLM native tool integrations, or multi-service backends) that require deep reasoning and multi-file coherence.
