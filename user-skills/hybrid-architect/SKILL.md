---
name: hybrid-architect
description: Standard Operating Procedure for the Unified Asymmetric Hybrid Cognitive Architecture combining Frontier Brain reasoning, Delta-AST context compression, zero-token worker execution, and deterministic verification gates.
---

# Unified Asymmetric Hybrid Cognitive Architecture (`asym`)

This skill defines the complete operational protocol for building software with **Frontier-Class Intelligence** (Gemini 3.1 Pro / Claude Sonnet) at **near-zero token cost** without hitting mobile phone hardware bottlenecks.

---

## 1. System Architecture & Flow

```mermaid
flowchart TD
    User["User Goal / Task"] --> Architect["🧠 Frontier Architect (Gemini 3.1 Pro)"]
    
    subgraph TokenOptimization ["Token Compression Layer (Delta-AST)"]
        Architect --> Compress["asym compress --dir <target><br/>(Extracts AST Signatures, drops 75-90% of boilerplate)"]
    end
    
    Compress --> Blueprint["Blueprint Specification (blueprint.json)<br/>- Target Files & Class Contracts<br/>- Exact Unit Test Assertions"]
    
    subgraph ExecutionLayer ["Zero-Token Worker Engine"]
        Blueprint --> Dispatch["asym build --blueprint <file> --worker muse|nemotron<br/>(Muse Spark 1.3 Free / Nemotron 120B Free)"]
    end
    
    subgraph VerificationGates ["Deterministic Verification Gates (Zero Tokens)"]
        Dispatch --> Gate1["Gate 1: SyntyCode AST Check (syntycode check)"]
        Dispatch --> Gate2["Gate 2: Universal QA Analyzer (analyzer.py)"]
        Dispatch --> Gate3["Gate 3: Unit Test Suite (python3 -m unittest)"]
        Gate1 --> Eval{"All Gates Passed?"}
        Gate2 --> Eval
        Gate3 --> Eval
    end
    
    Eval -- "Yes" --> Done["100% Functional Production Code (0 Mistakes)"]
    Eval -- "No" --> Diag["asym diagnose --dir <target><br/>(Extracts <200-token Micro-Diagnostic Packet)"]
    Diag --> Architect
```

---

## 2. CLI Tooling: `asym`

Global binary located at [`$PREFIX/bin/asym`](file:///data/data/com.termux/files/usr/bin/asym):

### Commands:
```bash
# 1. Compress codebase context to AST signatures (measure token reduction)
asym compress --dir ~/Projects/prompt-firewall

# 2. Inspect compressed signature block
asym compress --dir ~/Projects/prompt-firewall --show

# 3. Run the 3 deterministic verification gates
asym verify --dir ~/Projects/prompt-firewall

# 4. Extract micro-diagnostic packet (<200 tokens) if tests fail
asym diagnose --dir ~/Projects/target-project

# 5. Dispatch blueprint to zero-token worker
asym build --blueprint blueprint.json --worker muse
asym build --blueprint blueprint.json --worker nemotron
```

---

## 3. The 3-Tier Verification Gates

Code is never marked complete until all 3 gates pass:
1. **Gate 1: SyntyCode AST Syntax Gate**:
   Verifies Python AST parseability, ensuring zero missing colons, indentation errors, or unclosed quotes.
2. **Gate 2: Universal QA Analyzer**:
   Audits balanced brackets, braces, and structural integrity across multi-language projects.
3. **Gate 3: Unit Test Suite**:
   Runs `python3 -m unittest discover -s tests`. Stubs and mocked behaviors are strictly prohibited.

---

## 4. Micro-Diagnostic Protocol

When a test fails, **never** send full 5,000-line terminal logs to the Frontier Architect.
Run:
```bash
asym diagnose --dir <project>
```
This isolates *only*:
- The failing test name
- The specific `AssertionError` line
- The 4-line traceback snippet
- Packaged into a **<200-token prompt** for an instant 1-shot fix.
