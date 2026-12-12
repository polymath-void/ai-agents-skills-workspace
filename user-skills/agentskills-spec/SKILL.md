---
name: agentskills-spec
description: The open Agent Skills specification (agentskills.io) adopted by Anthropic Claude, Google Gemini CLI, OpenAI Codex, and Antigravity AGY. Use when authoring, validating, or standardizing cross-platform SKILL.md packages.
license: Apache-2.0
metadata:
  source: https://github.com/agentskills/agentskills
  standard: https://agentskills.io/specification
---

# Agent Skills Open Standard (`agentskills-spec`)

The **Agent Skills Specification** (`agentskills.io`) defines a portable, cross-platform format for packaging domain expertise and procedural workflows so a single skill works across **Claude Code**, **Gemini CLI**, **Antigravity AGY**, and **OpenAI Codex**.

## Directory Structure

```text
skill-name/
├── SKILL.md          # Required: YAML frontmatter + Markdown instructions
├── scripts/          # Optional: self-contained executable scripts
├── references/       # Optional: focused on-demand documentation
└── assets/           # Optional: templates, schemas, static data
```

## `SKILL.md` Frontmatter Rules

| Field | Required | Constraints |
| :--- | :--- | :--- |
| `name` | **Yes** | 1–64 chars. Lowercase `a-z`, `0-9`, and `-` only. No leading/trailing `-` or `--`. **Must match parent directory name.** |
| `description` | **Yes** | 1–1024 chars. Non-empty. Must state both **what** the skill does and **when** to activate it. |
| `license` | No | SPDX license identifier or reference to bundled `LICENSE.txt`. |
| `compatibility` | No | 1–500 chars. Environment requirements (e.g., `git`, `python3`, network). |
| `metadata` | No | Arbitrary `string -> string` key-value mapping (e.g., `author`, `version`, `source`). |
| `allowed-tools` | No | Space-separated pre-approved tool list (experimental). |

## Progressive Disclosure Architecture

1. **Metadata (~100 tokens)**: `name` and `description` are loaded at session startup for all discovered skills.
2. **Instructions (< 5,000 tokens recommended)**: Full `SKILL.md` body is injected only when the agent activates the skill. Keep `SKILL.md` under 500 lines.
3. **Resources (on demand)**: Files in `scripts/`, `references/`, and `assets/` are read only when needed. Keep file references one level deep from `SKILL.md`.

## Validation

Validate skills with the official `skills-ref` CLI or workspace linter:

```bash
skills-ref validate ./user-skills/<skill-name>
python3 organize_skills.py --audit
```
