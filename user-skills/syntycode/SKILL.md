---
name: syntycode-engine
description: >-
  Standard Operating Procedure for the SyntyCode Real-World AST Agent Coding Engine.
  Instructs agents on how to index codebases, search symbols, extract token-budgeted outlines,
  trace cross-file callers, validate syntax, and safely replace AST symbols with validation gates.
version: 4.0.0
worker:
  name: "syntycode"
  cmd: "syntycode replace"
  gates: ["syntycode", "qa"]
  max_repair: 1
  triggers: ["CODING.REFACTOR_SAFE", "CODING.LOCAL_FIRST"]
  env:
    thermal_limit_c: 39
    lmk_safe: true
    requires_gpu: false
---

# SyntyCode Engine: Agent Operating Procedure

SyntyCode is an advanced, production-grade AST coding engine built for autonomous AI agents in Android Termux. It indexes codebases into a high-performance SQLite WAL database (`agy_nodeos.db`), parses multiple languages with native Tree-Sitter binaries, and enforces strict syntax validation gates on code edits.

---

## 1. Fast Agent Workflows & Commands

All commands support `--json` for machine-readable output:
```json
{
  "ok": true,
  "command": "find",
  "data": [...],
  "errors": [],
  "meta": {"db": ".../agy_nodeos.db"}
}
```

### Step 1: Workspace Indexing
Recursively scan and index codebases into `agy_nodeos.db`:
```bash
# Index current workspace incrementally (skips unchanged files)
syntycode index

# Inspect workspace health & symbol counts
syntycode status --json
```

### Step 2: Symbol Search & Callers
Find exact functions, classes, and cross-file callers without grepping:
```bash
# Search for symbol by exact name or prefix
syntycode find authenticate --json
syntycode find get_ --mode prefix --kind function --json

# Find all callers of a function across the codebase
syntycode callers verify_token --json

# Find all imports, calls, or reads of an identifier
syntycode refs DatabaseClient --json
```

### Step 3: Token-Budgeted Outline Extraction
Extract a structural skeleton of a file (classes, methods, signatures, docstrings, line numbers) **without** pulling full file bodies, saving up to 80% prompt tokens:
```bash
syntycode outline src/auth/service.py --json
```

### Step 4: Precise Code Inspection
Pull the exact raw code for a single function or class from disk:
```bash
syntycode show src/auth/service.py::AuthService.authenticate --json
```

### Step 5: Syntax Diagnostic Checking
Verify whether a file has any syntax errors or missing tokens:
```bash
syntycode check src/auth/service.py --json
```

### Step 6: Safe AST-Aware Symbol Replacement
Safely replace a function or method on disk with automatic indentation alignment, unified diff preview, and **syntax validation gates**:
```bash
# 1. Preview changes (Dry Run - default)
syntycode replace src/auth/service.py::AuthService.authenticate --code "    def authenticate(self, token: str) -> bool:
        # Verified patch
        return self.validator.verify(token)"

# 2. Apply changes atomically to disk
syntycode replace src/auth/service.py::AuthService.authenticate --apply --code "..."
```

> **Validation Gate**: If the new code contains syntax errors or fractures the parse tree, SyntyCode **strictly rejects the replacement** with exit code 2 and leaves the file on disk untouched.

---

## 2. In-Process Python SDK (For Sub-Agents)

Agents running Python scripts can import SyntyCode directly:

```python
from syntycode import open_db, find_symbols, get_outline, show_symbol, replace_symbol, check_file

conn = open_db()

# Search
results = find_symbols(conn, "fetch_user")

# Outline
outline = get_outline(conn, "src/api.py")

# Check syntax
diag = check_file("src/api.py")

# Safe replace
res = replace_symbol(conn, "src/api.py", "fetch_user", new_code="...", apply=True)
```

---

## 3. Exit Code Contract

| Code | Meaning | Agent Action |
|---|---|---|
| `0` | Success | Proceed with workflow. |
| `1` | Usage error / File not found | Check paths and parameters. |
| `2` | Validation Gate Rejection | Parse error in proposed code. Fix syntax before retrying. |
| `3` | Conflict / Concurrency Drift | SHA256 mismatch; re-read file and rebase changes. |
