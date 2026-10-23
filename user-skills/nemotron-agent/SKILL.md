---
name: nemotron-agent
description: Advanced Autonomous Reasoning and Coding Agent powered 100% by NVIDIA Nemotron 3 Ultra Free on OpenCode. Specialized for complex engineering, architectural planning, and deep algorithmic synthesis with zero cloud token consumption and 3-Tier deterministic verification gates.
---

# Nemotron Agent: Advanced Autonomous Engineering Agent

**Nemotron Agent** is an advanced autonomous reasoning and coding agent powered by **NVIDIA Nemotron 3 Ultra Free** (`opencode/nemotron-3-ultra-free`) on OpenCode. Engineered for complex, multi-module architectures, mathematical algorithmic synthesis, and zero-defect delivery at **zero cloud token cost**.

---

## 1. Capabilities & Specialization

Nemotron 3 Ultra features state-of-the-art reasoning and large-context synthesis:
- **Complex Multi-Module Synthesis**: Building interconnected distributed services, mathematical engines, and low-level protocols.
- **Architectural Planning (`--plan`)**: Formulating formal contracts, invariant definitions, and component interfaces before writing code.
- **Automated 3-Tier Verification**: Built-in verification gates (SyntyCode AST + Universal QA Analyzer + Unittest Suite).
- **Autonomous Self-Repair**: Recursively diagnoses and repairs failing test assertions and tracebacks.

---

## 2. CLI Tooling: `nemotron-agent`

Global executable located at [`$PREFIX/bin/nemotron-agent`](file:///data/data/com.termux/files/usr/bin/nemotron-agent):

### Commands:
```bash
# 1. Execute an autonomous coding task with zero-defect gates
nemotron-agent -p "Implement distributed consensus algorithm with unit tests"

# 2. Deep architectural planning mode (blueprints & contracts)
nemotron-agent --plan "Design multi-tenant event streaming architecture"

# 3. Target a specific project directory
nemotron-agent --dir ~/Projects/hyperbolic-db -p "Add Lorentz hyperboloid conversion utilities"

# 4. Interactive OpenCode session with Nemotron 3 Ultra
nemotron-agent
```

### Models Supported (All Free):
- `opencode/nemotron-3-ultra-free` (Default)
- `opencode/nemotron-3.5-lightning-free`
- `console-openrouter/nvidia/nemotron-3-ultra-550b-a55b:free`
- `console-openrouter/nvidia/nemotron-3-super-120b-a12b:free`

---

## 3. Integration with Hybrid Architecture (`asym`)

Nemotron Agent is natively integrated into the **Unified Asymmetric Hybrid Cognitive Engine (`asym`)**:

```bash
# Dispatch blueprint directly to Nemotron Agent
asym build --blueprint blueprint.json --worker nemotron-ultra
asym build --blueprint blueprint.json --worker nemotron
```

---

## 4. Deterministic Verification Gates

1. **Gate 1: Pre-Flight Context**: Extracts SyntyCode outline & NodeOS graph telemetry.
2. **Gate 2: SyntyCode AST Check**: Verifies Python AST parseability and syntax trees.
3. **Gate 3: Universal QA Analyzer**: Audits bracket balance and structural integrity.
4. **Gate 4: Unit Test Suite**: Executes `python3 -m unittest` with zero tolerance for stubs/mocks.
5. **Gate 5: Autonomous Self-Repair**: Recursively feeds failures back to Nemotron 3 Ultra for instant repair.
