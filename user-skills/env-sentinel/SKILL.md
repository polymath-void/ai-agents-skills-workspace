---
name: env-sentinel
version: 1.0.0
description: Semantic Environment Guardian — Prevents env var drift, endpoint mismatches, wrong git commits, and secret leaks through AST-aware validation, NodeOS spatial context, and Jage semantic versioning.
triggers:
  - CODING.ENV_GUARD
  - DEBUG.ENV_DRIFT
  - SECURITY.SECRET_SCAN
  - DEPLOY.ENDPOINT_VALIDATE
depends_on:
  - syntycode
  - polymath-jage
  - polymath-nodeos
  - polymath-core
worker:
  name: env-sentinel
  cmd: env-sentinel
  gates:
    - syntycode
    - qa
    - tests
    - semantic-validate
  max_repair: 2
  triggers:
    - CODING.ENV_GUARD
    - DEBUG.ENV_DRIFT
    - SECURITY.SECRET_SCAN
    - DEPLOY.ENDPOINT_VALIDATE
  env:
    ENV_SENTINEL_MODE: "strict"
---

# EnvSentinel — Semantic Environment Guardian

## Problem Statement

In the AI-era development workflow, developers face:
- **Env var drift**: `.env.local` vs `.env.production` vs CI secrets mismatch
- **Wrong git commits**: Accidental commits to `main` instead of feature branch, or committing secrets
- **Endpoint mismatches**: Dev API URL in production, stale endpoints after refactor
- **Secret leaks**: API keys in code, `.env` files committed, hardcoded credentials
- **Semantic drift**: Config schema changes without corresponding code updates

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        EnvSentinel Core                          │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │  AST Guard  │  │  Git Guard  │  │  Net Guard  │              │
│  │ (SyntyCode) │  │  (Jage)     │  │ (NodeOS)    │              │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘              │
│         │                │                │                      │
│         └────────────────┼────────────────┘                      │
│                          ▼                                       │
│              ┌───────────────────────┐                           │
│              │   Policy Engine       │                           │
│              │   (Semantic Rules)    │                           │
│              └───────────┬───────────┘                           │
│                          ▼                                       │
│              ┌───────────────────────┐                           │
│              │   Action Dispatcher   │                           │
│              │  (Fix/Block/Alert)    │                           │
│              └───────────────────────┘                           │
└─────────────────────────────────────────────────────────────────┘
```

## Components

### 1. AST Guard (SyntyCode Integration)
- Parses config files (`.env*`, `config.*`, `settings.*`, `docker-compose.*`, `k8s/*.yaml`)
- Extracts semantic schema: required keys, types, validation rules
- Cross-references with code usage (imports, `os.getenv()`, `process.env`)
- Detects: unused vars, missing vars, type mismatches, deprecated keys

### 2. Git Guard (Jage Integration)
- Pre-commit hook: semantic diff analysis before commit
- Branch protection: validates target branch matches intent
- Secret scanning: entropy-based detection + pattern matching
- Commit message validation: conventional commits + Jage semantic versioning

### 3. Net Guard (NodeOS Integration)
- Spatial analysis: endpoint definitions vs usage across codebase
- Blast radius: which files break when endpoint changes
- Ghost neighbors: stale endpoint references in dead code
- Health checks: optional runtime probe of configured endpoints

### 4. Policy Engine
- Declarative rules in `.envsentinel/policy.yaml`
- Schema validation (JSON Schema / CUE / Pydantic)
- Environment-specific policies (dev/staging/prod)
- Auto-fix suggestions with confidence scores

### 5. Action Dispatcher
- **Block**: Hard stop (secrets, prod endpoint in dev)
- **Warn**: Soft alert with auto-fix preview
- **Fix**: Apply safe transformations (rename, reorder, dedupe)
- **Sync**: Push validated config to secret managers (1Password, Bitwarden, Vault)

## Installation

```bash
# Install as KG worker
kg registry-update  # Discovers this skill

# Install git hooks
env-sentinel install-hooks

# Install as pre-commit
env-sentinel install-precommit
```

## Usage

### CLI Commands

```bash
# Scan a specific sub-project (NEVER run unbounded on umbrella ~/Projects)
env-sentinel -w ./<subproject> scan

# Validate specific file
env-sentinel validate .env.production

# Check git commit safety (staged only)
env-sentinel git-check --staged

# Validate endpoints
env-sentinel endpoint-check

# Auto-fix safe issues
env-sentinel fix --dry-run
env-sentinel fix

# Generate policy from existing config
env-sentinel policy-gen --from .env.example

# Sync secrets to manager
env-sentinel sync --to 1password --vault "Production"
```

### KG Integration

```bash
# Plan env guard task for a sub-project
kg plan "Scan subproject for env drift and secret leaks" --worker env-sentinel --target ./<subproject>

# Run full validation pipeline
kg run "Validate all endpoints match OpenAPI spec" --worker env-sentinel

# Preflight before deploy
kg run "Pre-deploy env validation for production" --worker env-sentinel --target .env.production
```

### Pre-commit Hook (`.pre-commit-config.yaml`)

```yaml
repos:
  - repo: local
    hooks:
      - id: env-sentinel
        name: EnvSentinel Semantic Check
        entry: env-sentinel git-check --staged
        language: system
        types: [text, python, javascript, typescript, yaml, toml]
        stages: [commit, push]
```

## Policy Configuration (`.envsentinel/policy.yaml`)

```yaml
version: 1
environments:
  - name: development
    prefix: "DEV_"
    allow_insecure: true
  - name: staging
    prefix: "STAGING_"
    require_approval: true
  - name: production
    prefix: "PROD_"
    require_approval: true
    block_on_warn: true

schemas:
  - pattern: "**/.env*"
    required_keys:
      - DATABASE_URL
      - REDIS_URL
      - API_BASE_URL
    types:
      DATABASE_URL: "postgresql://"
      REDIS_URL: "redis://"
      API_BASE_URL: "https://"
    forbidden_patterns:
      - "localhost"
      - "127.0.0.1"
      - "test"
      - "mock"

  - pattern: "**/config/*.py"
    extract_from: "pydantic.BaseSettings"
    validate_against: "env"

  - pattern: "**/docker-compose*.yaml"
    services:
      - name: "api"
        required_env: ["DATABASE_URL", "SECRET_KEY"]

git:
  protected_branches: ["main", "master", "release/*"]
  require_signed_commits: true
  conventional_commits: true
  jage_semantic_versioning: true
  secret_scan:
    enabled: true
    entropy_threshold: 4.5
    patterns:
      - "AKIA[0-9A-Z]{16}"  # AWS Access Key
      - "ghp_[a-zA-Z0-9]{36}"  # GitHub PAT
      - "sk-[a-zA-Z0-9]{48}"  # OpenAI API Key

endpoints:
  validate_against_openapi: true
  openapi_spec: "docs/openapi.yaml"
  health_check_timeout: 5
  allow_http_in_dev: true
  block_http_in_prod: true

secrets:
  managers:
    - name: "1password"
      vaults: ["Development", "Production"]
    - name: "bitwarden"
      collections: ["Projects"]
  auto_sync: false
  rotate_on_leak: true
```

## Semantic Rules (Built-in)

| Rule ID | Description | Severity | Auto-fix |
|---------|-------------|----------|----------|
| `ENV001` | Required env var missing in current environment | Error | ❌ |
| `ENV002` | Env var defined but never used in code | Warning | ✅ (remove) |
| `ENV003` | Type mismatch (expects URL, gets string) | Error | ❌ |
| `ENV004` | Dev endpoint (`localhost`) in production config | Error | ✅ (replace) |
| `ENV005` | Secret detected in staged files | Critical | ❌ |
| `ENV006` | Commit to protected branch without review | Error | ❌ |
| `ENV007` | Endpoint URL not found in OpenAPI spec | Warning | ❌ |
| `ENV008` | Config schema drift (code expects key not in .env) | Error | ❌ |
| `ENV009` | Duplicate env keys across files | Warning | ✅ (merge) |
| `ENV010` | Jage version bump required for breaking config change | Warning | ✅ (suggest) |

## Integration Points

### NodeOS Spatial Context
```python
# Blast radius of endpoint change
nodeos -c blast src/config/endpoints.py
# → Shows all files importing this config
```

### SyntyCode Symbolic Analysis
```bash
# Find all callers of get_api_url()
syntycode callers get_api_url --json
# → Returns files that would break on endpoint change
```

### Jage Semantic Versioning
```bash
# Check if config change requires version bump
jage status
# → Shows pending semantic changes
```

### Polymath Telemetry
```bash
# Log env validation event
pm event "env_validation" "EnvSentinel scan completed: 3 warnings, 0 errors"
```

## Telemetry & Reporting

- **Workflow.json**: Each scan creates intent with status
- **PM Events**: Real-time telemetry to Polymath HUD
- **Jage Push**: Semantic commit on config changes
- **KG Gates**: Integrated into Knowledge Gate pipeline

## Example Workflow

```bash
# 1. Developer makes changes
git add .env.production src/config.py

# 2. Pre-commit runs EnvSentinel
> env-sentinel git-check --staged
❌ ENV004: Production config contains 'localhost:3000'
   File: .env.production:3
   Fix: Replace with 'https://api.prod.example.com'
   
❌ ENV005: Secret detected in src/config.py:12
   Pattern: sk-proj-... (OpenAI API Key)
   Action: Move to secret manager, use ENV var

# 3. Developer fixes issues
env-sentinel fix --apply ENV004
# → Updates .env.production automatically

# 4. Commit proceeds with semantic version bump
git commit -m "feat(config): update production endpoints [minor]"
jage push  # Semantic version bump recorded
```

## Security Model

- **Zero-trust**: No plaintext secrets in memory longer than necessary
- **Ephemeral**: Decrypted secrets exist only during validation
- **Audit trail**: All actions logged to `workflow.json` + Polymath DB
- **RBAC**: Policies can restrict who can override blocks
- **Supply chain**: Validates npm/PyPI package integrity via sigstore

## Roadmap

- [ ] VS Code / OpenCode extension for inline diagnostics
- [ ] GitHub Action for PR validation
- [ ] Kubernetes operator for runtime config validation
- [ ] AI-assisted policy generation from codebase analysis
- [ ] Multi-repo fleet sync via `git-management-fleet`