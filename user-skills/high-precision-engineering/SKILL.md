---
name: high-precision-engineering
description: Enforces a disciplined 4-step execution workflow and tool-selection matrix for high-precision, verifiable engineering tasks. Use for all complex code modifications.
---

# High-Precision Engineering

This skill enforces a disciplined engineering methodology designed to maximize precision, verify outcomes, and minimize environmental drift.

## Workflow & Matrix

Always refer to the [Engineering Workflow Matrix and 4-Step Workflow](references/workflow-guide.md) before initiating any directive.

### Core Principles

- **Prefer surgical tools** over general-purpose shell commands for all file-level operations.
- **Always validate** changes using build/test tools *after* surgical mutation.
- **Maintain context window health** by avoiding large reads and verbose shell outputs.
